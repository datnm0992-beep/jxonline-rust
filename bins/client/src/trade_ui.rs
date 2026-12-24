use bevy::input::keyboard::{Key, KeyboardInput};
use bevy::prelude::*;

use crate::bitmap_font::BitmapText;
use crate::hud_ui::{InGameUiState, PlayerStats, UiBlocker};
use crate::inv_ui::{HeldOrigin, InventoryState};
use crate::ui_manager::{UiPointerState, UiSurface, UiSurfaceKind};
use crate::{Form, Net, TradeUiState};

const ROWS: usize = 3;
const LAYER: i32 = 32;

#[derive(Component)]
pub(super) struct Panel;

#[derive(Component, Clone, Copy)]
pub(super) enum Action {
    Accept,
    Decline,
    Cancel,
    Bag,
    Offer(bool),
    Quantity,
    Remove(u32),
    Cash,
    Lock,
    Confirm,
    Send,
    Invite(u32),
    ClosePicker,
    Page(bool, i32),
}

#[derive(Default)]
pub(super) struct Editor {
    cash: Option<String>,
    quantity: Option<(u32, u16, String)>,
    confirm: bool,
    pages: [usize; 2],
    session: Option<u32>,
    picker: bool,
}

fn button(parent: &mut ChildSpawnerCommands, title: impl Into<String>, action: Action) {
    parent
        .spawn((
            action,
            Node {
                padding: UiRect::axes(Val::Px(8.0), Val::Px(4.0)),
                ..default()
            },
            BackgroundColor(Color::srgb(0.20, 0.27, 0.34)),
        ))
        .with_child(BitmapText::label(title, 13.0, Color::WHITE));
}

fn cash_command(input: &str) -> Option<String> {
    input
        .parse::<i32>()
        .ok()
        .filter(|&n| n >= 0)
        .map(|n| format!("trade_cash {n}"))
}

pub(super) fn window(
    mut commands: Commands,
    form: Res<Form>,
    state: Res<TradeUiState>,
    remote: Res<crate::RemotePlayers>,
    shortcuts: Res<ButtonInput<KeyCode>>,
    chat: Res<crate::chat_ui::ChatState>,
    stats: Res<PlayerStats>,
    net: Res<Net>,
    mut editor: Local<Editor>,
    mut inventory: ResMut<InventoryState>,
    mut hud: ResMut<InGameUiState>,
    mut pointer: ResMut<UiPointerState>,
    mouse: Res<ButtonInput<MouseButton>>,
    mut keys: MessageReader<KeyboardInput>,
    panels: Query<Entity, With<Panel>>,
    buttons: Query<(&Action, &ComputedNode, &UiGlobalTransform)>,
) {
    let session = state.active.then_some(state.id);
    let mut redraw =
        state.is_changed() || form.is_changed() || (editor.picker && remote.is_changed());
    if editor.session != session {
        *editor = Editor {
            session,
            ..default()
        };
        redraw = true;
    }
    if !chat.typing
        && shortcuts.pressed(KeyCode::ControlLeft)
        && shortcuts.pressed(KeyCode::ShiftLeft)
        && shortcuts.just_pressed(KeyCode::KeyT)
        && !state.active
        && state.pending_invite.is_none()
    {
        editor.picker = !editor.picker;
        redraw = true;
    }
    let visible = form.in_game && (state.active || state.pending_invite.is_some() || editor.picker);
    if !visible {
        keys.clear();
        for entity in &panels {
            commands.entity(entity).despawn();
        }
        return;
    }
    let send = |line: String| {
        let _ = net.tx.send(line);
    };
    let on_panel = pointer.allows(UiSurfaceKind::TradePanel);
    if state.my_locked {
        editor.cash = None;
        editor.quantity = None;
    }
    if state.is_changed() || !(state.my_locked && state.their_locked) {
        editor.confirm = false;
    }
    let input = if let Some((_, _, input)) = editor.quantity.as_mut() {
        Some(input)
    } else {
        editor.cash.as_mut()
    };
    if let Some(cash) = input.filter(|_| on_panel && !chat.typing) {
        let mut finish = false;
        for event in keys.read().filter(|e| e.state.is_pressed()) {
            match &event.logical_key {
                Key::Enter => finish = true,
                Key::Backspace => {
                    cash.pop();
                }
                _ => {
                    for ch in event
                        .text
                        .iter()
                        .flat_map(|s| s.chars())
                        .filter(char::is_ascii_digit)
                    {
                        if cash.len() < 10 {
                            cash.push(ch);
                        }
                    }
                }
            }
            redraw = true;
        }
        if finish {
            if let Some((uid, max, input)) = &editor.quantity {
                if let Some(qty) = input
                    .parse::<u16>()
                    .ok()
                    .filter(|qty| (1..=*max).contains(qty))
                {
                    send(format!("trade_offer {uid} {qty}"));
                    if inventory
                        .held
                        .is_some_and(|held| held.uid == *uid && held.origin == HeldOrigin::Bag)
                    {
                        inventory.held = None;
                    }
                    editor.quantity = None;
                }
            } else if let Some(line) = editor.cash.as_deref().and_then(cash_command) {
                send(line);
                editor.cash = None;
            }
        }
    } else {
        keys.clear();
    }
    if pointer.allows_left(UiSurfaceKind::TradePanel) && mouse.just_released(MouseButton::Left) {
        let hot = buttons
            .iter()
            .find(|(_, node, transform)| {
                pointer
                    .cursor_phys
                    .is_some_and(|pt| node.contains_point(**transform, pt))
            })
            .map(|(action, ..)| *action);
        if let Some(action) = hot {
            pointer.consume_left();
            redraw = true;
            match action {
                Action::Accept => send("trade_accept".into()),
                Action::Decline => send("trade_decline".into()),
                Action::Cancel => send("trade_cancel".into()),
                Action::Bag => hud.inventory_open = true,
                Action::Offer(all) if !state.my_locked => {
                    if let Some(held) = inventory.held.filter(|h| h.origin == HeldOrigin::Bag) {
                        if let Some(item) = inventory.bag.iter().find(|it| it.uid == held.uid) {
                            let qty = if all { item.count.max(1) } else { 1 };
                            editor.quantity = None;
                            send(format!("trade_offer {} {qty}", held.uid));
                        }
                        inventory.held = None;
                    }
                }
                Action::Remove(uid) if !state.my_locked => send(format!("trade_remove {uid}")),
                Action::Quantity if !state.my_locked => {
                    if let Some(held) = inventory.held.filter(|held| held.origin == HeldOrigin::Bag)
                    {
                        if let Some(item) = inventory.bag.iter().find(|item| item.uid == held.uid) {
                            editor.cash = None;
                            editor.quantity = Some((item.uid, item.count.max(1), String::new()));
                        }
                    }
                }
                Action::Cash if !state.my_locked => {
                    editor.quantity = None;
                    if let Some(input) = &editor.cash {
                        if let Some(line) = cash_command(input) {
                            send(line);
                            editor.cash = None;
                        }
                    } else {
                        editor.cash = Some(String::new());
                    }
                }
                Action::Lock => {
                    editor.confirm = false;
                    send(
                        if state.my_locked {
                            "trade_unlock"
                        } else {
                            "trade_lock"
                        }
                        .into(),
                    );
                }
                Action::Confirm if state.my_locked && state.their_locked => editor.confirm = true,
                Action::Send if editor.confirm && state.my_locked && state.their_locked => {
                    send("trade_confirm".into());
                    editor.confirm = false;
                }
                Action::Invite(id) => {
                    send(format!("trade {id}"));
                    editor.picker = false;
                }
                Action::ClosePicker => editor.picker = false,
                Action::Page(theirs, offset) => {
                    let index = usize::from(theirs);
                    editor.pages[index] =
                        editor.pages[index].saturating_add_signed(offset as isize);
                }
                _ => {}
            }
        }
    }
    if !redraw && !panels.is_empty() {
        return;
    }
    for entity in &panels {
        commands.entity(entity).despawn();
    }
    commands
        .spawn((
            Panel,
            UiBlocker,
            UiSurface::new(UiSurfaceKind::TradePanel, LAYER),
            GlobalZIndex(LAYER),
            Node {
                position_type: PositionType::Absolute,
                top: Val::Px(90.0),
                left: Val::Px(16.0),
                width: Val::Px(374.0),
                padding: UiRect::all(Val::Px(12.0)),
                flex_direction: FlexDirection::Column,
                row_gap: Val::Px(6.0),
                ..default()
            },
            BackgroundColor(Color::srgb(0.09, 0.14, 0.18)),
        ))
        .with_children(|parent| {
            if !state.active {
                if let Some((_, name)) = &state.pending_invite {
                    parent.spawn(BitmapText::label(
                        format!("Lời mời giao dịch từ {name}"),
                        15.0,
                        Color::WHITE,
                    ));
                    button(parent, "Đồng ý", Action::Accept);
                    button(parent, "Từ chối", Action::Decline);
                } else {
                    parent.spawn(BitmapText::label("Mời giao dịch", 15.0, Color::WHITE));
                    let mut names: Vec<_> = remote.names.iter().collect();
                    names.sort_by_key(|(id, name)| (name.as_str(), **id));
                    let page = editor.pages[0].min(names.len().saturating_sub(1) / ROWS);
                    editor.pages[0] = page;
                    for (&id, name) in names.iter().skip(page * ROWS).take(ROWS).copied() {
                        button(parent, name.as_str(), Action::Invite(id));
                    }
                    if page > 0 {
                        button(parent, "Trang trước", Action::Page(false, -1));
                    }
                    if (page + 1) * ROWS < names.len() {
                        button(parent, "Trang sau", Action::Page(false, 1));
                    }
                    button(parent, "Đóng", Action::ClosePicker);
                }
                return;
            }
            parent.spawn(BitmapText::label(
                format!("Giao dịch với {}", state.other),
                16.0,
                Color::WHITE,
            ));
            for (idx, (name, items, cash, locked)) in [
                ("Bạn", &state.my_items, state.my_cash, state.my_locked),
                (
                    "Đối phương",
                    &state.their_items,
                    state.their_cash,
                    state.their_locked,
                ),
            ]
            .into_iter()
            .enumerate()
            {
                let last = items.len().saturating_sub(1) / ROWS;
                editor.pages[idx] = editor.pages[idx].min(last);
                let page = editor.pages[idx];
                let status = if locked { "Đã khóa" } else { "Đang sửa" };
                parent.spawn(BitmapText::label(
                    format!("{name} · {cash} lượng · {status}"),
                    14.0,
                    Color::WHITE,
                ));
                for (uid, label) in items.iter().skip(page * ROWS).take(ROWS) {
                    let item = (idx == 0)
                        .then(|| inventory.bag.iter().find(|item| item.uid == *uid))
                        .flatten();
                    let face = item
                        .map(|item| crate::item_face::ItemFace {
                            back: crate::item_face::item_back(item, &stats, false),
                            glow: crate::item_face::item_glow(item),
                        })
                        .unwrap_or_default();
                    parent
                        .spawn((
                            Node {
                                min_height: Val::Px(18.0),
                                ..default()
                            },
                            face,
                        ))
                        .with_children(|slot| {
                            crate::item_face::spawn_item_back(slot, 2.0);
                            if idx == 0 && !locked {
                                button(slot, format!("{label} · Gỡ"), Action::Remove(*uid));
                            } else {
                                slot.spawn(BitmapText::label(label.as_str(), 13.0, Color::WHITE));
                            }
                            crate::item_face::spawn_item_ring(slot, 2.0);
                        });
                }
                if last > 0 {
                    parent
                        .spawn(Node {
                            column_gap: Val::Px(6.0),
                            ..default()
                        })
                        .with_children(|row| {
                            if page > 0 {
                                button(row, "Trang trước", Action::Page(idx == 1, -1));
                            }
                            if page < last {
                                button(row, "Trang sau", Action::Page(idx == 1, 1));
                            }
                        });
                }
            }
            if !state.my_locked {
                parent
                    .spawn(Node {
                        column_gap: Val::Px(6.0),
                        ..default()
                    })
                    .with_children(|row| {
                        button(row, "Mở hành trang", Action::Bag);
                        button(row, "Đặt 1", Action::Offer(false));
                        button(row, "Cả chồng", Action::Offer(true));
                        button(row, "Số lượng", Action::Quantity);
                    });
                if let Some((_, max, input)) = &editor.quantity {
                    parent.spawn(BitmapText::label(
                        format!("Số lượng (1–{max}): {input} · Enter"),
                        13.0,
                        Color::WHITE,
                    ));
                }
                let title = editor.cash.as_ref().map_or_else(
                    || "Nhập ngân lượng".to_string(),
                    |n| format!("Ngân lượng: {n} · Áp dụng"),
                );
                button(parent, title, Action::Cash);
            }
            if state.my_confirmed {
                parent.spawn(BitmapText::label(
                    "Đã xác nhận · đang chờ đối phương",
                    13.0,
                    Color::WHITE,
                ));
            }
            parent
                .spawn(Node {
                    column_gap: Val::Px(6.0),
                    ..default()
                })
                .with_children(|row| {
                    button(
                        row,
                        if state.my_locked {
                            "Mở khóa"
                        } else {
                            "Khóa"
                        },
                        Action::Lock,
                    );
                    if state.my_locked && state.their_locked && !state.my_confirmed {
                        if editor.confirm {
                            button(row, "Đồng ý trao đổi", Action::Send);
                        } else {
                            button(row, "Xác nhận…", Action::Confirm);
                        }
                    }
                    button(row, "Đóng và hủy", Action::Cancel);
                });
        });
}

#[cfg(test)]
mod tests {
    #[test]
    fn cash_input_rejects_invalid_amounts() {
        for input in ["", "-1", "2147483648", "abc"] {
            assert_eq!(super::cash_command(input), None);
        }
        assert_eq!(
            super::cash_command("120").as_deref(),
            Some("trade_cash 120")
        );
        assert_eq!(super::cash_command("0").as_deref(), Some("trade_cash 0"));
    }
}
