//! One cast of a skill at one monster, without a client and without the maps, for the skill preview
//! of `tools/art/art see`: `gameserver DATA skill-scene SKILL TURN DISTANCE` prints what the server
//! sends to the caster. `bins/client/src/skill_scene.rs` draws it.
//!
//! Each line starts with `@` and the tick: `@0 cast SKILL LEVEL X Y AIM_X AIM_Y [srv]`, then the
//! messages of the game (`mnew`, `mend`, `mhit`, `hit`), `npc X Y` when the monster walks, and `end`.

use super::*;
use crate::combat::NpcInstance;

const ACCT: &str = "caster";
const MONSTER: u32 = 1;
const LEVEL: i32 = 20;
/// The caster and the monster stand on both sides of this point, on 4x2 open regions.
const CENTRE: (f64, f64) = (1024.0, 1024.0);
/// Longer than each effect up to 9x, apart from a trap that nobody touches.
const MAX_TICKS: u64 = 18 * 8;
/// A monster walks onto a trap from this tick on, with this speed in scene px per tick.
const WALK_FROM: u64 = 18;
const WALK_SPEED: f64 = 6.0;
/// 302 throws the knives of 301 from its own middle. `KMissle::StepFly` (`0x0808cbd0`) looks for a hit
/// before it moves, so a monster in the middle stops all of them at once and nobody sees them. This
/// skill comes down one step in front of the monster: one knife hits it, the others fly.
const IN_FRONT: &[u16] = &[302];
const STEP: f64 = 64.0;

/// A world with one role and no map.
pub(super) fn world_with_role_from_root(acct: &str, root: DataRoot) -> World {
    let player_tables = PlayerTables::load(&root);
    let item_catalog = ItemCatalog::load(&root);
    let data = jx_role::starter_role_data(acct, "Tester", 1, 0, 53);
    let role = Role::from_role_data(&data, &player_tables, &item_catalog, &HashMap::new(), (53, 1, 1));
    let account = Account { password: String::new(), role: Some(role), active_session: Some(1) };
    World {
        accounts: Mutex::new(HashMap::from([(acct.to_string(), account)])),
        admin_card_accounts: Default::default(),
        spawn_world: 53,
        spawn_x: 1,
        spawn_y: 1,
        frames: AtomicU64::new(0),
        projectiles: Mutex::new(Vec::new()),
    missiles: Mutex::new(Vec::new()),
        laid_traps: Default::default(),
        next_session: AtomicU64::new(2),
        push_txs: Mutex::new(HashMap::new()),
        goddess: None,
        ladder: Default::default(),
        save_tx: None,
        tickets: Default::default(),
        online_count: Default::default(),
        bishop_tx: None,
        gold_templates: NpcGoldTemplateTable::load(&root),
        quest_guide: QuestGuideIndex::build(&root, &[], &[], &HashMap::new()),
        root: Mutex::new(root),
        player_tables,
        loaded_worlds: HashMap::new(),
        indoor_worlds: HashSet::new(),
        revive_positions: HashMap::new(),
        default_revive: HashMap::new(),
        npcs: Mutex::new(Vec::new()),
        map_objs: Vec::new(),
        item_catalog,
        repair_params: Default::default(),
        ground_items: Mutex::new(Vec::new()),
        next_uid: AtomicU32::new(1),
        obstacles: HashMap::new(),
        trades: Default::default(),
        teams: Default::default(),
        missions: Default::default(),
        traps: HashMap::new(),
        trap_scripts: HashMap::new(),
        safe_zones: HashMap::new(),
        toggle_gate_tids: HashSet::new(),
    }
}

pub(crate) fn make_test_npc(id: u32, world: i32, x: i32, y: i32, hp: i32) -> NpcInstance {
    NpcInstance {
        id,
        world,
        template: 1,
        name: "Quái Test".into(),
        base_name: "Quái Test".into(),
        script: String::new(),
        kind: 0,
        level: 30,
        elite: 0,
        can_be_gold: false,
        gold_type: None,
        cur_frame: 0,
        spawn_x: x,
        spawn_y: y,
        x,
        y,
        hp,
        hp_max: hp,
        exp: 100,
        ar: 50,
        def: 10,
        min_dmg: 5,
        max_dmg: 10,
        walk_speed: 4,
        run_speed: 10,
        attack_frame: 20,
        cast_frame: 20,
        ai_mode: 4,
        ai_params: [0; 9],
        ai_max_time: 25,
        vision_radius: 400,
        active_radius: 700,
        current_active_radius: 700,
        skills: [(0, 0); 4],
        aura_skill: (0, 0),
        passive_skill: (0, 0),
        phys_res: 0,
        fire_res: 0,
        cold_res: 0,
        light_res: 0,
        poison_res: 0,
        phys_res_max: 0,
        fire_res_max: 0,
        cold_res_max: 0,
        light_res_max: 0,
        poison_res_max: 0,
        life_replenish: 0,
        hit_recover: 0,
        hurt_frame: 10,
        base_hp_max: hp,
        base_exp: 100,
        base_ar: 50,
        base_def: 10,
        base_min_dmg: 5,
        base_max_dmg: 10,
        base_walk_speed: 4,
        base_has_drops: false,
        base_treasure: 0,
        base_phys_res: 0,
        base_fire_res: 0,
        base_cold_res: 0,
        base_light_res: 0,
        base_poison_res: 0,
        base_phys_res_max: 0,
        base_fire_res_max: 0,
        base_cold_res_max: 0,
        base_light_res_max: 0,
        base_poison_res_max: 0,
        base_life_replenish: 0,
        series: 0,
        treasure: 0,
        revive_ticks: 360,
        has_drops: false,
        drop_rate_file: String::new(),
        state: crate::combat::NpcState::Stand,
        aggro: None,
        next_attack_tick: 0,
        patrol_target: None,
        next_patrol_tick: 100,
        status: crate::combat::CombatStatus::default(),
        death_calc_exp: Default::default(),
        cur_camp: None,
    }
}

/// Caster and monster. `turn` is the direction on the screen in 1/16 turns: 0 = down, 4 = left.
fn places(turn: u8, distance: f64) -> ((i32, i32), (i32, i32)) {
    let (s, c) = (f64::from(turn) * std::f64::consts::TAU / 16.0).sin_cos();
    let half = distance / 2.0 / s.hypot(c * 2.0);
    let at = |sign: f64| {
        ((CENTRE.0 - s * half * sign).round() as i32, (CENTRE.1 + c * 2.0 * half * sign).round() as i32)
    };
    (at(-1.0), at(1.0))
}

fn play(root: DataRoot, skill: u16, turn: u8, distance: f64) -> Option<Vec<String>> {
    let (from, monster) = places(turn, distance);
    let mut to = monster;
    if IN_FRONT.contains(&skill) {
        let (dx, dy) = (f64::from(from.0 - to.0), f64::from(from.1 - to.1));
        let part = STEP / dx.hypot(dy).max(STEP);
        to = (to.0 + (dx * part).round() as i32, to.1 + (dy * part).round() as i32);
    }
    let mut world = world_with_role_from_root(ACCT, root);
    for rx in 0..4 {
        for ry in 0..2 {
            world.obstacles.insert((53, rx, ry), Box::new([0; 16 * 32]));
        }
    }
    {
        let mut accounts = world.accounts.lock().expect("accounts");
        let role = accounts.get_mut(ACCT)?.role.as_mut()?;
        (role.world, role.x, role.y) = (53, from.0, from.1);
        role.stats.fight_state = 1;
    }
    world.npcs.lock().expect("npcs").push(make_test_npc(MONSTER, 53, monster.0, monster.1, 100_000_000));
    let (tx, sent) = mpsc::channel();
    world.push_txs.lock().expect("push").insert(1, tx);

    let def = {
        let root = world.root.lock().expect("root");
        world.player_tables.skill_def(skill)?.resolved_at_level(&root, LEVEL)
    };
    let srv = if crate::player::is_server_drawn_skill(skill) { " srv" } else { "" };
    let mut out = vec![format!("@0 cast {skill} {LEVEL} {} {} {} {}{srv}", from.0, from.1, to.0, to.1)];
    if to != monster {
        out.push(format!("@0 npc {} {}", monster.0, monster.1));
    }
    let take = |now: u64, out: &mut Vec<String>| {
        for text in sent.try_iter() {
            out.extend(text.lines().map(|line| format!("@{now} {line}")));
        }
    };
    let eval = crate::player::EvaluatedSkillDamage { phys_dmg: 100, ..Default::default() };
    spawn_skill_missiles(
        &world, ACCT, 53, skill, from.0, from.1, from.0, from.1, to.0, to.1, Some(MONSTER), LEVEL, &def, 100, 7,
        false, 100, 0, None, &eval, [0; 3], 0, 0,
    );
    take(0, &mut out);
    let mut end = 0;
    for now in 1..=MAX_TICKS {
        if crate::player::is_trap_skill(skill) && now >= WALK_FROM {
            let mut npcs = world.npcs.lock().expect("npcs");
            let (dx, dy) = (f64::from(from.0 - npcs[0].x), f64::from(from.1 - npcs[0].y));
            let far = dx.hypot(dy);
            if far > WALK_SPEED {
                npcs[0].x += (dx / far * WALK_SPEED).round() as i32;
                npcs[0].y += (dy / far * WALK_SPEED).round() as i32;
                out.push(format!("@{now} npc {} {}", npcs[0].x, npcs[0].y));
            }
        }
        world.frames.store(now, Ordering::Relaxed);
        tick_missiles(&world, now);
        take(now, &mut out);
        end = now;
        if world.missiles.lock().expect("missiles").is_empty() {
            break;
        }
    }
    out.push(format!("@{end} end"));
    Some(out)
}

pub(crate) fn print(args: &[String]) -> std::process::ExitCode {
    let parsed = (|| Some((args.get(2)?.parse().ok()?, args.get(3)?.parse().ok()?, args.get(4)?.parse().ok()?)))();
    let Some((skill, turn, distance)) = parsed else {
        eprintln!("usage: gameserver DATA skill-scene SKILL TURN DISTANCE");
        return std::process::ExitCode::from(2);
    };
    match DataRoot::open(&args[0]).map(|root| play(root, skill, turn, distance)) {
        Ok(Some(lines)) => {
            println!("{}", lines.join("\n"));
            std::process::ExitCode::SUCCESS
        }
        Ok(None) => {
            eprintln!("skill-scene: no skill {skill}");
            std::process::ExitCode::from(2)
        }
        Err(e) => {
            eprintln!("skill-scene: {e}");
            std::process::ExitCode::from(1)
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_scene_shows_the_hit_and_what_the_skill_starts() {
        for (skill, starts) in [(302, " 301 "), (337, " 338 "), (351, " 352 ")] {
            let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../data/server");
            let Ok(root) = DataRoot::open(path) else { return };
            let lines = play(root, skill, 12, 90.0).unwrap();
            let has = |what: &str| lines.iter().any(|l| l.contains(what));
            assert!(lines[0].starts_with(&format!("@0 cast {skill} ")) && lines[0].ends_with(" srv"), "{}", lines[0]);
            assert!(lines.iter().any(|l| l.contains(" mnew ") && l.contains(starts)), "{skill}: {lines:?}");
            assert!(has(" hit 1 ") && has(" mend "), "{skill}: {lines:?}");
        }
    }

    /// The knives fly on after the star is gone, and one of them hits the monster.
    #[test]
    fn the_knives_of_302_are_seen_at_each_distance_and_in_each_direction() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../data/server");
        let Ok(root) = DataRoot::open(&path) else { return };
        drop(root);
        for (turn, distance) in [(0, 90.0), (5, 240.0), (14, 240.0), (14, 400.0)] {
            let lines = play(DataRoot::open(&path).unwrap(), 302, turn, distance).unwrap();
            let id = lines.iter().find_map(|l| l.strip_prefix("@0 mnew ")?.split(' ').next()).unwrap();
            let star = lines.iter().position(|l| l.contains(&format!(" mend {id} "))).unwrap();
            let flown = |l: &&String| l.contains(" mend ") && l.ends_with(" expire");
            assert!(lines[star + 1..].iter().filter(flown).count() >= 5, "{turn} {distance}: {lines:?}");
            assert!(lines.iter().any(|l| l.contains(" hit 1 ")), "{turn} {distance}: {lines:?}");
        }
    }
}
