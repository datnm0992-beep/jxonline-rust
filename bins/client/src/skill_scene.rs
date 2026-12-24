//! One cast of a skill without a window, for the skill preview of `tools/art/art see`.
//!
//! It runs the systems of the game itself on the messages that `gameserver DATA skill-scene ...` printed
//! into the file MESSAGES, so the preview cannot differ from the game:
//! `client DATA skill-scene MESSAGES SEX OUT` writes `OUT/scene.json` and the sprites that it uses.
//! `JX_NEW_RES` selects the art as in the game.

use std::collections::HashMap;
use std::fmt::Write as _;
use std::path::PathBuf;
use std::time::Duration;

use bevy::prelude::*;

use crate::files::Files;
use crate::hud_ui::{HudActions, PlayerStats, SkillCatalog, SkillEntry, GAME_FPS};
use crate::jx_features::{ImpactBurst, MissleCatalog, SkillMissile, StateGraphicCatalog};
use crate::npcres::{dir8_from_screen, NpcAction, NpcTables, PlayerRes, PLAYER_PARTS};
use crate::server_missile::{MissileOp, ServerMissile};
use crate::{AnimCache, NpcMark, Player, PlayerHorse, PlayerPart, PlayerShadow, RemotePlayers};

const FPS: u32 = 60;
/// The longest effects are cut at 3.2 s by `spawn_skill_visuals`, plus what they start.
const MAX_FRAMES: usize = 10 * FPS as usize;
/// Frames after the last effect, before the cast repeats.
const REST: usize = FPS as usize / 2;
/// Row of `NpcS.txt`: Gấu nâu, a common monster.
const MONSTER: usize = 15;

pub struct Cast {
    skill: u16,
    level: i32,
    from: Vec2,
    to: Vec2,
    /// The server sends the missiles.
    srv: bool,
    sex: i32,
    /// Tick and message, in order.
    messages: Vec<(f32, String)>,
    out: PathBuf,
}

impl Cast {
    pub fn from_args(args: &[String]) -> Option<Self> {
        if args.get(2)? != "skill-scene" {
            return None;
        }
        let parsed = (|| {
            Self::read(&std::fs::read_to_string(args.get(3)?).ok()?, args.get(4)?.parse().ok()?, args.get(5)?.into())
        })();
        Some(parsed.unwrap_or_else(|| fail("usage: client DATA skill-scene MESSAGES SEX OUT")))
    }

    fn read(text: &str, sex: i32, out: PathBuf) -> Option<Self> {
        let mut messages = text.lines().filter_map(|l| {
            let (tick, message) = l.strip_prefix('@')?.split_once(' ')?;
            Some((tick.parse::<f32>().ok()?, message.to_string()))
        });
        let (_, cast) = messages.next()?;
        let f: Vec<&str> = cast.strip_prefix("cast ")?.split(' ').collect();
        let at = |i: usize| Some(Vec2::new(f.get(i)?.parse().ok()?, f.get(i + 1)?.parse().ok()?));
        Some(Self {
            skill: f[0].parse().ok()?,
            level: f.get(1)?.parse().ok()?,
            from: at(2)?,
            to: at(4)?,
            srv: f.last() == Some(&"srv"),
            sex,
            messages: messages.collect(),
            out,
        })
    }
}

fn fail(why: &str) -> ! {
    eprintln!("skill-scene: {why}");
    std::process::exit(2)
}

#[derive(Component)]
struct Monster;

/// The messages that are still to come.
#[derive(Resource)]
struct Messages {
    skill: u16,
    queue: std::collections::VecDeque<(f32, String)>,
    /// Seconds since the last hit.
    hurt: Option<f32>,
}

/// A sprite of one frame of the scene; `x`, `y` is its top left corner on the screen.
struct Drawn {
    image: AssetId<Image>,
    x: f32,
    y: f32,
    z: f32,
    alpha: f32,
}

fn scene(files: Files, cast: &Cast) -> App {
    let skills = SkillCatalog::load(&files);
    let Some(meta) = skills.0.get(&cast.skill) else { fail("no such skill") };
    let (from, to) = (cast.from, cast.to);
    let res = PlayerRes::load(&files);
    let weapon = match meta.eqt_limit {
        limit @ 0..=5 => Some((0, limit, 5)),
        limit @ 100..=102 => Some((1, limit - 100, 5)),
        _ => None::<(i32, i32, i32)>,
    };
    let ranged_weapon = weapon.is_some_and(|(detail, ..)| detail == 1);
    let action = meta.cast_action(ranged_weapon, 0);
    let mut player = Player::at(from);
    player.dir = dir8_from_screen(to.x - from.x, (to.y - from.y) * 0.5);
    player.attack_anim_action = Some(action);
    let mut inventory = crate::inv_ui::InventoryState::default();
    inventory.equipped[2] = weapon.and_then(|(detail, particular, level)| {
        let line = format!("1 {detail} {particular} 0 {level} 0 -1 0 0 1 0 0 0 none none -");
        crate::inv_ui::ClientItem::parse_fields(&line.split(' ').collect::<Vec<_>>())
    });
    // `attack_interval_ms` of the server, for a character without speed bonuses
    let secs = (if meta.is_physical { res.attack_frame } else { res.cast_frame } as f32 / 18.0).clamp(0.18, 1.2);
    (player.attack_anim_t, player.attack_anim_dur) = (secs, secs);

    let mut app = App::new();
    app.add_plugins(MinimalPlugins)
        .insert_resource(Assets::<Image>::default())
        .insert_resource(crate::Form { in_game: true, ..default() })
        .insert_resource(PlayerStats {
            sex: cast.sex,
            hp: 1,
            ranged_weapon,
            skills: vec![SkillEntry {
                id: cast.skill,
                level: cast.level,
                max_level: cast.level,
                req_level: 0,
                skill_style: 0,
                is_aura: false,
            }],
            ..default()
        })
        .insert_resource(inventory)
        .insert_resource(res)
        .insert_resource(MissleCatalog::load(&files))
        .insert_resource(StateGraphicCatalog::load(&files))
        .insert_resource(NpcTables::load(&files))
        .insert_resource(crate::audio::Audio::silent())
        .insert_resource(if cast.srv {
            HudActions { pending_cast_effects: vec![(cast.skill, from, to)], ..default() }
        } else {
            HudActions { pending_missiles: vec![(cast.skill, from, to)], ..default() }
        })
        .insert_resource(Messages { skill: cast.skill, queue: cast.messages.iter().cloned().collect(), hurt: None })
        .insert_resource(skills)
        .insert_resource(files)
        .init_resource::<crate::dialog_ui::DialogState>()
        .init_resource::<RemotePlayers>()
        .init_resource::<AnimCache>()
        .add_systems(
            Update,
            (
                advance,
                receive,
                crate::animate_player,
                crate::jx_features::tick_skill_missiles,
                crate::server_missile::tick_server_missiles,
                animate_monster,
            )
                .chain(),
        );
    let world = app.world_mut();
    let part = || (Sprite::default(), Transform::default(), Visibility::Hidden);
    let depth = crate::world::depth(from.y * 0.5) + 0.0001;
    world.spawn((player, Transform::from_xyz(from.x, -from.y * 0.5, depth), Visibility::Visible)).with_children(|p| {
        p.spawn((part(), PlayerShadow));
        p.spawn((part(), PlayerHorse));
        for id in PLAYER_PARTS {
            p.spawn((part(), PlayerPart(id)));
        }
    });
    world
        .spawn((Transform::from_xyz(to.x, -to.y * 0.5, crate::world::depth(to.y * 0.5)), Visibility::Visible, NpcMark::at(1, MONSTER, to)))
        .with_children(|p| {
            p.spawn((part(), Monster));
        });
    app
}

/// The part of `move_player` that a cast needs: the clocks of the animation.
fn advance(time: Res<Time>, mut players: Query<&mut Player>) {
    for mut p in &mut players {
        p.anim_t += time.delta_secs();
        p.attack_anim_t = (p.attack_anim_t - time.delta_secs()).max(0.0);
    }
}

/// Does with the messages of the server what the game does with them.
fn receive(
    time: Res<Time>,
    mut messages: ResMut<Messages>,
    mut remote: ResMut<RemotePlayers>,
    mut actions: ResMut<HudActions>,
    mut monsters: Query<(&mut NpcMark, &mut Transform)>,
) {
    let Ok((mut npc, mut tf)) = monsters.single_mut() else { return };
    messages.hurt = messages.hurt.map(|t| t + time.delta_secs());
    while messages.queue.front().is_some_and(|(tick, _)| *tick <= time.elapsed_secs() * GAME_FPS) {
        let Some((_, line)) = messages.queue.pop_front() else { break };
        let f: Vec<&str> = line.split_whitespace().collect();
        let at = |i: usize| Some(Vec2::new(f.get(i)?.parse().ok()?, f.get(i + 1)?.parse().ok()?));
        if let Some(op) = MissileOp::parse(&f) {
            remote.missile_ops.push(op);
        } else if f[0] == "hit" {
            messages.hurt = Some(0.0);
            if f.last() != Some(&"srv") {
                actions.pending_hit_impacts.push((messages.skill, npc.render_pos));
            }
        } else if let ("mhit", Some(pos), Some(skill)) = (f[0], at(2), f.get(1).and_then(|s| s.parse().ok())) {
            actions.pending_hit_impacts.push((skill, pos));
        } else if let ("npc", Some(pos)) = (f[0], at(1)) {
            npc.render_pos = pos;
            tf.translation = Vec3::new(pos.x, -pos.y * 0.5, crate::world::depth(pos.y * 0.5));
        }
    }
}

/// The monster stands, or shows that it is hurt.
#[allow(clippy::too_many_arguments)]
fn animate_monster(
    time: Res<Time>,
    files: Res<Files>,
    tables: Res<NpcTables>,
    messages: Res<Messages>,
    mut cache: ResMut<AnimCache>,
    mut images: ResMut<Assets<Image>>,
    players: Query<&Player>,
    npcs: Query<&NpcMark>,
    mut monsters: Query<(&mut Sprite, &mut Transform, &mut Visibility), With<Monster>>,
) {
    let (Ok(player), Ok(npc), Ok((mut sp, mut tf, mut vis))) = (players.single(), npcs.single(), monsters.single_mut())
    else {
        return;
    };
    let frame_of = |action: NpcAction, t: f32| {
        let anim = tables.action_anim(MONSTER, action)?;
        let spr = files.spr(&anim.path)?;
        let per = (spr.frames.len() / anim.dirs).max(1);
        let frame = (t / anim.frame_secs) as usize;
        Some((anim, spr, frame, per))
    };
    let hurt = messages.hurt.and_then(|t| frame_of(NpcAction::Hurt, t)).filter(|(_, _, frame, per)| frame < per);
    let Some((anim, spr, frame, per)) = hurt.or_else(|| frame_of(NpcAction::Stand, time.elapsed_secs())) else { return };
    let back = player.pos - npc.render_pos;
    let dir = crate::jx_features::dir_from_screen(back.x, back.y * 0.5, anim.dirs);
    crate::apply_spr_frame(&spr, &anim.path, dir * per + frame % per, 0.0, &mut cache, &mut images, &mut sp, &mut tf, &mut vis);
}

/// All frames of the cast, until nothing of it is left.
fn play(app: &mut App, centre: Vec2) -> Vec<Vec<Drawn>> {
    let mut frames = Vec::new();
    let mut rest = 0;
    app.insert_resource(bevy::time::TimeUpdateStrategy::ManualDuration(Duration::from_secs(1) / FPS));
    while frames.len() < MAX_FRAMES && rest < REST {
        app.update();
        let world = app.world_mut();
        let busy = world.query_filtered::<(), Or<(With<SkillMissile>, With<ServerMissile>, With<ImpactBurst>)>>().iter(world).count() > 0
            || !world.resource::<Messages>().queue.is_empty()
            || world.query::<&Player>().iter(world).any(|p| p.attack_anim_t > 0.0);
        rest = if busy { 0 } else { rest + 1 };
        let mut drawn: Vec<Drawn> = Vec::new();
        for (sp, tf, vis, parent) in world.query::<(&Sprite, &Transform, &Visibility, Option<&ChildOf>)>().iter(world) {
            if *vis == Visibility::Hidden || sp.image == Handle::default() {
                continue;
            }
            let base = parent.and_then(|p| world.get::<Transform>(p.parent())).map_or(Vec3::ZERO, |t| t.translation);
            let at = base + tf.translation;
            drawn.push(Drawn { image: sp.image.id(), x: at.x - centre.x, y: -at.y - centre.y * 0.5, z: at.z, alpha: sp.color.alpha() });
        }
        drawn.sort_by(|a, b| a.z.total_cmp(&b.z));
        frames.push(drawn);
    }
    frames
}

pub fn write(files: Files, cast: &Cast) {
    let mut app = scene(files.clone(), cast);
    let frames = play(&mut app, (cast.from + cast.to) * 0.5);
    let names: HashMap<AssetId<Image>, (String, usize)> =
        app.world().resource::<AnimCache>().images.iter().map(|(k, h)| (h.id(), k.clone())).collect();
    let (mut sprites, mut json): (Vec<&str>, String) = (Vec::new(), String::new());
    for (i, frame) in frames.iter().enumerate() {
        json.push_str(if i == 0 { "[" } else { ",\n[" });
        for (j, d) in frame.iter().enumerate() {
            let (path, n) = &names[&d.image];
            let id = sprites.iter().position(|s| s == path).unwrap_or_else(|| {
                sprites.push(path);
                sprites.len() - 1
            });
            let comma = if j == 0 { "" } else { "," };
            let _ = write!(json, "{comma}[{id},{n},{:.1},{:.1},{:.2}]", d.x, d.y, d.alpha);
        }
        json.push(']');
    }
    let density: Vec<String> = sprites.iter().map(|s| crate::jx_features::spr_density(s).to_string()).collect();
    let text = format!("{{\"fps\":{FPS},\"density\":[{}],\"frames\":[{json}]}}\n", density.join(","));
    let saved = std::fs::create_dir_all(&cast.out).and_then(|()| {
        for (i, path) in sprites.iter().enumerate() {
            std::fs::write(cast.out.join(format!("{i}.spr")), files.read(path).unwrap_or_default())?;
        }
        std::fs::write(cast.out.join("scene.json"), text)
    });
    if let Err(e) = saved {
        fail(&format!("{}: {e}", cast.out.display()));
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn images_of(text: &str, skills: &[u16]) -> Option<Vec<usize>> {
        let data = PathBuf::from("../../data/client");
        if !data.join("settings").is_dir() {
            return None;
        }
        let cast = Cast::read(text, 0, PathBuf::new()).unwrap();
        let mut app = scene(Files::scan(&data), &cast);
        let frames = play(&mut app, (cast.from + cast.to) * 0.5);
        assert!(frames.len() < MAX_FRAMES, "the cast must end");
        assert!(frames[0].len() > 3, "caster and monster stand from the first frame");
        let (missles, catalog) = (app.world().resource::<MissleCatalog>(), app.world().resource::<SkillCatalog>());
        let used = &app.world().resource::<AnimCache>().images;
        Some(skills.iter().map(|&skill| {
            let path = crate::files::key(&missles.for_skill(catalog, skill).unwrap().fly_spr);
            used.keys().filter(|(p, _)| *p == path).count()
        }).collect())
    }

    /// 362 falls on the monster and then starts 363. The client flies both itself.
    #[test]
    fn a_skill_of_the_client_plays_with_what_it_starts() {
        let text = "[WARN] x\n@0 cast 362 20 904 1024 1144 1024\n@14 hit 1 100 900 1000\n@14 mhit 362 1144 1024\n@55 end\n";
        let Some(n) = images_of(text, &[362, 363]) else { return };
        assert!(n.iter().all(|&n| n > 5), "{n:?}");
    }

    /// The missiles of 339 and 340 are only those that the server sends.
    #[test]
    fn a_skill_of_the_server_plays_its_messages() {
        let cast = "@0 cast 339 20 904 1024 1144 1024 srv\n";
        let shadow = "@0 mnew 1 9 339 20 904 1024 32.00 0.00 1 5 16 0\n@20 mend 1 1416 1024 expire\n";
        let moon = "@11 mnew 2 9 340 20 1128 1024 0.00 0.00 0 5 16 0\n@31 mend 2 1128 1024 expire\n";
        let Some(n) = images_of(&format!("{cast}{shadow}"), &[339, 340]) else { return };
        assert!(n[0] > 5 && n[1] == 0, "{n:?}");
        let n = images_of(&format!("{cast}{shadow}{moon}"), &[339, 340]).unwrap();
        assert!(n[0] > 5 && n[1] > 5, "{n:?}");
    }
}
