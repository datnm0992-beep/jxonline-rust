//! One cast of a skill without a window, for the skill preview of `tools/art/art see`.
//!
//! It runs the systems of the game itself, so the preview cannot differ from the game:
//! `client DATA skill-scene SKILL SEX TURN DISTANCE OUT` writes `OUT/scene.json` and the sprites that it uses.
//! `JX_NEW_RES` selects the art as in the game.

use std::collections::HashMap;
use std::fmt::Write as _;
use std::path::PathBuf;
use std::time::Duration;

use bevy::prelude::*;

use crate::files::{self, Files};
use crate::hud_ui::{HudActions, PlayerStats, SkillCatalog, SkillEntry};
use crate::jx_features::{ImpactBurst, MissleCatalog, SkillMissile, StateGraphicCatalog};
use crate::npcres::{dir8_from_screen, NpcAction, NpcTables, PlayerRes, PLAYER_PARTS};
use crate::{AnimCache, Player, PlayerHorse, PlayerPart, PlayerShadow};

const FPS: u32 = 60;
/// The longest effects are cut at 3.2 s by `spawn_skill_visuals`, plus what they start.
const MAX_FRAMES: usize = 8 * FPS as usize;
/// Frames after the last effect, before the cast repeats.
const REST: usize = FPS as usize / 2;
const SKILL_LEVEL: i32 = 20;
/// Row of `NpcS.txt`: Gấu nâu, a common monster.
const MONSTER: usize = 15;
/// A missile this near to the monster hits it. The server decides this in the game.
const HIT_DISTANCE: f32 = 40.0;

pub struct Cast {
    skill: u16,
    sex: i32,
    /// Direction on the screen in 1/16 turns: 0 = down, 4 = left, 8 = up, 12 = right.
    turn: u8,
    distance: f32,
    out: PathBuf,
}

impl Cast {
    pub fn from_args(args: &[String]) -> Option<Self> {
        if args.get(2)? != "skill-scene" {
            return None;
        }
        let parsed = (|| {
            Some(Self {
                skill: args.get(3)?.parse().ok()?,
                sex: args.get(4)?.parse().ok()?,
                turn: args.get(5)?.parse().ok()?,
                distance: args.get(6)?.parse().ok()?,
                out: args.get(7)?.into(),
            })
        })();
        Some(parsed.unwrap_or_else(|| fail("usage: client DATA skill-scene SKILL SEX TURN DISTANCE OUT")))
    }

    /// Caster and monster in scene coordinates. The point between them is 0,0.
    fn places(&self) -> (Vec2, Vec2) {
        let (s, c) = (f32::from(self.turn) * std::f32::consts::TAU / 16.0).sin_cos();
        let half = Vec2::new(-s, c * 2.0).normalize() * self.distance * 0.5;
        (-half, half)
    }
}

fn fail(why: &str) -> ! {
    eprintln!("skill-scene: {why}");
    std::process::exit(2)
}

#[derive(Component)]
struct Monster;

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
    let (from, to) = cast.places();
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
                level: SKILL_LEVEL,
                max_level: SKILL_LEVEL,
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
        .insert_resource(HudActions { pending_missiles: vec![(cast.skill, from, to)], ..default() })
        .insert_resource(skills)
        .insert_resource(files)
        .init_resource::<crate::dialog_ui::DialogState>()
        .init_resource::<crate::RemotePlayers>()
        .init_resource::<AnimCache>()
        .add_systems(
            Update,
            (advance, crate::animate_player, crate::jx_features::tick_skill_missiles, animate_monster).chain(),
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
        .spawn((Transform::from_xyz(to.x, -to.y * 0.5, crate::world::depth(to.y * 0.5)), Visibility::Visible))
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

/// The monster stands. The first missile that reaches it hits it, as the `Hit` message of the server does.
#[allow(clippy::too_many_arguments)]
fn animate_monster(
    time: Res<Time>,
    files: Res<Files>,
    tables: Res<NpcTables>,
    stats: Res<PlayerStats>,
    mut cache: ResMut<AnimCache>,
    mut images: ResMut<Assets<Image>>,
    mut actions: ResMut<HudActions>,
    players: Query<&Player>,
    missiles: Query<(&SkillMissile, &Transform), Without<Monster>>,
    mut monsters: Query<(&mut Sprite, &mut Transform, &mut Visibility), With<Monster>>,
    mut hurt_t: Local<Option<f32>>,
) {
    let (Ok(player), Ok((mut sp, mut tf, mut vis))) = (players.single(), monsters.single_mut()) else { return };
    let at = -player.pos;
    if hurt_t.is_none() && missiles.iter().any(|(m, _)| m.delay <= 0.0 && m.reaches(at, HIT_DISTANCE)) {
        *hurt_t = Some(0.0);
        actions.pending_hit_impacts.push((stats.skills[0].id, at));
    }
    let hurt = tables.action_anim(MONSTER, NpcAction::Hurt).zip(*hurt_t).and_then(|(anim, t)| {
        let frame = (t / anim.frame_secs) as usize;
        let spr = files.spr(&anim.path)?;
        (frame < (spr.frames.len() / anim.dirs).max(1)).then_some((anim, frame))
    });
    if let Some(t) = hurt_t.as_mut() {
        *t += time.delta_secs();
    }
    let Some((anim, frame)) =
        hurt.or_else(|| tables.stand_anim(MONSTER).map(|a| { let f = (time.elapsed_secs() / a.frame_secs) as usize; (a, f) }))
    else {
        return;
    };
    let Some(spr) = files.spr(&anim.path) else { return };
    let per = (spr.frames.len() / anim.dirs).max(1);
    let back = player.pos - at;
    let dir = crate::jx_features::dir_from_screen(back.x, back.y * 0.5, anim.dirs);
    crate::apply_spr_frame(&spr, &anim.path, dir * per + frame % per, 0.0, &mut cache, &mut images, &mut sp, &mut tf, &mut vis);
}

/// All frames of the cast, until nothing of it is left.
fn play(app: &mut App) -> Vec<Vec<Drawn>> {
    let mut frames = Vec::new();
    let mut rest = 0;
    app.insert_resource(bevy::time::TimeUpdateStrategy::ManualDuration(Duration::from_secs(1) / FPS));
    while frames.len() < MAX_FRAMES && rest < REST {
        app.update();
        let world = app.world_mut();
        let busy = world.query_filtered::<(), Or<(With<SkillMissile>, With<ImpactBurst>)>>().iter(world).count() > 0
            || world.query::<&Player>().iter(world).any(|p| p.attack_anim_t > 0.0);
        rest = if busy { 0 } else { rest + 1 };
        let mut drawn: Vec<Drawn> = Vec::new();
        for (sp, tf, vis, parent) in world.query::<(&Sprite, &Transform, &Visibility, Option<&ChildOf>)>().iter(world) {
            if *vis == Visibility::Hidden || sp.image == Handle::default() {
                continue;
            }
            let base = parent.and_then(|p| world.get::<Transform>(p.parent())).map_or(Vec3::ZERO, |t| t.translation);
            let at = base + tf.translation;
            drawn.push(Drawn { image: sp.image.id(), x: at.x, y: -at.y, z: at.z, alpha: sp.color.alpha() });
        }
        drawn.sort_by(|a, b| a.z.total_cmp(&b.z));
        frames.push(drawn);
    }
    frames
}

pub fn write(files: Files, cast: &Cast) {
    let mut app = scene(files.clone(), cast);
    let frames = play(&mut app);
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

    fn cast(skill: u16) -> (App, Vec<Vec<Drawn>>) {
        let cast = Cast { skill, sex: 0, turn: 12, distance: 240.0, out: PathBuf::new() };
        let mut app = scene(Files::scan(&PathBuf::from("../../data/client")), &cast);
        let frames = play(&mut app);
        (app, frames)
    }

    #[test]
    fn places_are_symmetric_and_follow_the_screen_direction() {
        let at = |turn| Cast { skill: 1, sex: 0, turn, distance: 200.0, out: PathBuf::new() }.places();
        let (from, to) = at(12);
        assert!((to - Vec2::new(100.0, 0.0)).length() < 0.01 && (from + to).length() < 0.01);
        let (from, to) = at(0);
        assert!(to.y > 99.0 && from.y < -99.0, "0 is down on the screen");
    }

    /// 362 falls on the monster and then starts 363, so the preview of 362 shows both.
    #[test]
    fn the_scene_plays_a_skill_with_what_it_starts() {
        if !PathBuf::from("../../data/client/settings").is_dir() {
            return;
        }
        let (app, frames) = cast(362);
        let missles = app.world().resource::<MissleCatalog>();
        let skills = app.world().resource::<SkillCatalog>();
        let used = &app.world().resource::<AnimCache>().images;
        for skill in [362, 363] {
            let path = files::key(&missles.for_skill(skills, skill).unwrap().fly_spr);
            assert!(used.keys().any(|(p, _)| *p == path), "{skill} is not in the scene");
        }
        assert!(frames.len() < MAX_FRAMES, "the cast must end");
        assert!(frames[0].len() > 3, "caster and monster stand from the first frame");
    }
}
