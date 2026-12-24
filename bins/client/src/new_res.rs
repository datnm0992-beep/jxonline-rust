//! Optional new art from `tools/art/res`, on top of the original files of `data/client`.
//!
//! Off by default. `JX_NEW_RES=1` turns it on for one run; a path instead of `1` names another folder.
//! Each resource folder holds an `active.tsv`, written by `tools/art/art use`:
//!   `file <TAB> game path <TAB> sprite in the resource folder`
//!   `cell <TAB> table <TAB> key column <TAB> key <TAB> column <TAB> value`

use std::collections::HashMap;
use std::path::{Path, PathBuf};

use bevy::prelude::*;

use crate::files::key;

const DEFAULT_DIR: &str = "tools/art/res";

struct Cell {
    table: String,
    key_col: String,
    key: String,
    col: String,
    value: String,
}

#[derive(Default)]
pub struct NewRes {
    /// Game path (see [`key`]) -> sprite on disk.
    pub files: HashMap<String, PathBuf>,
    cells: Vec<Cell>,
}

/// The folder that a `JX_NEW_RES` value asks for.
fn folder(value: Option<&str>) -> Option<PathBuf> {
    match value.map(str::trim).unwrap_or_default() {
        "" | "0" => None,
        "1" => Some(PathBuf::from(DEFAULT_DIR)),
        dir => Some(PathBuf::from(dir)),
    }
}

impl NewRes {
    /// Runs before Bevy starts its logger, so it reports on stderr.
    pub fn from_env() -> Option<Self> {
        let dir = folder(std::env::var("JX_NEW_RES").ok().as_deref())?;
        let res = Self::load(&dir);
        eprintln!("new art: {} sprites from {}", res.files.len(), dir.display());
        Some(res)
    }

    pub fn load(dir: &Path) -> Self {
        let mut out = Self::default();
        let mut stack = vec![dir.to_path_buf()];
        while let Some(d) = stack.pop() {
            let Ok(rd) = std::fs::read_dir(&d) else {
                eprintln!("new art: cannot read {}", d.display());
                continue;
            };
            stack.extend(rd.flatten().map(|e| e.path()).filter(|p| p.is_dir()));
            if let Ok(text) = std::fs::read_to_string(d.join("active.tsv")) {
                out.add(&d, &text);
            }
        }
        out
    }

    /// Takes a resource whole or not at all, so a missing sprite leaves the original art.
    fn add(&mut self, dir: &Path, text: &str) {
        let (mut files, mut cells) = (Vec::new(), Vec::new());
        for line in text.lines().filter(|l| !l.is_empty()) {
            match line.split('\t').collect::<Vec<_>>()[..] {
                ["file", game, sprite] if dir.join(sprite).is_file() => files.push((key(game), dir.join(sprite))),
                ["cell", table, key_col, row, col, value] => cells.push(Cell {
                    table: key(table),
                    key_col: key_col.into(),
                    key: row.into(),
                    col: col.into(),
                    value: value.into(),
                }),
                _ => {
                    eprintln!("new art: {} is not used, bad line or missing sprite: {line}", dir.display());
                    return;
                }
            }
        }
        self.files.extend(files);
        self.cells.append(&mut cells);
    }

    /// `bytes` of the game file `file` (a [`key`]) with the new table cells in it.
    pub fn patch(&self, file: &str, bytes: Vec<u8>) -> Vec<u8> {
        if !self.cells.iter().any(|c| c.table == file) {
            return bytes;
        }
        let text = jx_data::decode_text_utf8_first(&bytes);
        let mut lines: Vec<String> = text.split('\n').map(str::to_owned).collect();
        let head: Vec<String> = lines[0].trim_end_matches('\r').split('\t').map(str::to_owned).collect();
        for c in self.cells.iter().filter(|c| c.table == file) {
            let at = |name: &str| head.iter().position(|h| h == name);
            let (Some(k), Some(i)) = (at(&c.key_col), at(&c.col)) else {
                warn!("new art: {file} has no column {} or {}", c.key_col, c.col);
                continue;
            };
            for line in lines.iter_mut().skip(1) {
                let end = if line.ends_with('\r') { "\r" } else { "" };
                let mut cells: Vec<&str> = line.trim_end_matches('\r').split('\t').collect();
                if cells.len() > i && cells.get(k).is_some_and(|v| v.trim() == c.key) {
                    cells[i] = &c.value;
                    *line = cells.join("\t") + end;
                }
            }
        }
        lines.join("\n").into_bytes()
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::files::Files;

    const RES: &str = concat!(env!("CARGO_MANIFEST_DIR"), "/../../tools/art/res");

    fn temp(name: &str) -> PathBuf {
        let d = std::env::temp_dir().join(format!("jx-new-res-{name}-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&d);
        std::fs::create_dir_all(d.join("game/settings")).unwrap();
        std::fs::create_dir_all(d.join("res/skill/1/v1")).unwrap();
        d
    }

    #[test]
    fn off_unless_asked() {
        assert_eq!(folder(None), None);
        assert_eq!(folder(Some("0")), None);
        assert_eq!(folder(Some(" ")), None);
        assert_eq!(folder(Some("1")), Some(PathBuf::from(DEFAULT_DIR)));
        assert_eq!(folder(Some("x/y")), Some(PathBuf::from("x/y")));
    }

    #[test]
    fn replaces_a_file_and_one_cell_only() {
        let d = temp("swap");
        let table = "\u{feff}Id\tName\tSpr\r\n1\tA\told.spr\r\n2\tB\told.spr\r\n";
        std::fs::write(d.join("game/settings/T.txt"), table).unwrap();
        std::fs::write(d.join("game/a.spr"), "old").unwrap();
        std::fs::write(d.join("res/skill/1/v1/s.spr"), "new").unwrap();
        let active = "file\tA.spr\tv1/s.spr\ncell\tsettings/T.txt\tId\t2\tSpr\tnew.spr\n";
        std::fs::write(d.join("res/skill/1/active.tsv"), active).unwrap();

        let old = Files::scan_with_pak(&d.join("game"), None);
        assert_eq!(old.read(r"\a.spr").unwrap(), b"old");
        let new = Files::scan_with_pak(&d.join("game"), None).with_new_res(NewRes::load(&d.join("res")));
        assert_eq!(new.read(r"\a.spr").unwrap(), b"new");
        assert_eq!(new.text("settings/t.txt").unwrap(), "Id\tName\tSpr\r\n1\tA\told.spr\r\n2\tB\tnew.spr\r\n");
        assert_eq!(std::fs::read_to_string(d.join("game/settings/T.txt")).unwrap(), table);

        std::fs::remove_file(d.join("res/skill/1/v1/s.spr")).unwrap();
        let gone = NewRes::load(&d.join("res"));
        assert!(gone.files.is_empty() && gone.cells.is_empty(), "a missing sprite keeps the original art");
        std::fs::remove_dir_all(&d).unwrap();
    }

    #[test]
    fn every_active_resource_of_the_repo_loads() {
        let res = NewRes::load(Path::new(RES));
        assert!(!res.files.is_empty());
        for (game, file) in &res.files {
            let spr = jx_spr::decode(&std::fs::read(file).unwrap()).unwrap_or_else(|e| panic!("{game}: {e}"));
            assert!(!spr.frames.is_empty(), "{game}");
        }
    }

    #[test]
    fn skills_get_the_new_sprites() {
        let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../data/client");
        if !root.is_dir() {
            return;
        }
        let load = |f: &Files, missile: u16| {
            let m = crate::jx_features::MissleCatalog::load(f);
            let fly = m.0[&missile].fly_spr.clone();
            let s = f.spr(&fly).expect("flight sprite");
            (fly, s.directions, s.frames.len())
        };
        let old = Files::scan_with_pak(&root, None);
        let new = Files::scan_with_pak(&root, None).with_new_res(NewRes::load(Path::new(RES)));
        // Phi Long Tại Thiên, Băng Tung Vô Ảnh, Băng Tâm Tiên Tử, Phong Tuyết Băng Thiên, Băng Tâm Tuyết Liên,
        // the seven missiles of the level 90 skills of Đường Môn, Thiên Ngoại Lưu Tinh and Nghiệp Hỏa Phàn Thành
        for (missile, dirs, frames, new_frames) in [(166, 16, 80, 160), (146, 16, 48, 192), (147, 16, 128, 256), (148, 1, 40, 40), (188, 1, 22, 22), (96, 1, 16, 24), (126, 16, 16, 128), (149, 1, 18, 18), (150, 1, 16, 16), (152, 1, 8, 8), (161, 1, 30, 30), (162, 1, 27, 27), (171, 1, 18, 18), (170, 1, 35, 54)] {
            let (o, n) = (load(&old, missile), load(&new, missile));
            assert_eq!((o.1, o.2), (dirs, frames), "{missile}");
            assert_eq!((n.1, n.2), (dirs, new_frames), "{missile}");
            assert!(n.0.ends_with("@2x.spr"), "{}", n.0);
        }
    }

    #[test]
    fn npcs_get_the_new_sprites() {
        let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../data/client");
        if !root.is_dir() {
            return;
        }
        let old = Files::scan_with_pak(&root, None);
        let new = Files::scan_with_pak(&root, None).with_new_res(NewRes::load(Path::new(RES)));
        let load = |f: &Files, template: usize| {
            let a = crate::npcres::NpcTables::load(f).stand_anim(template).expect("template");
            let s = f.spr(&a.path).expect("standing sprite");
            (a.path, a.dirs, s.frames.len(), a.frame_secs)
        };
        // Lễ Quan, Bạch Bào Tẩu, Đệ tử Võ Đang, Đệ tử Thiên Vương, Đệ tử Đường Môn,
        // Đệ tử Nga Mi, Đệ tử Thiên Nhẫn, Đệ tử Ngũ Độc, Nam trung niên, Tiểu Ngư,
        // Thư ký, Bán tôm cá 2 (one direction), Đệ tử Thiếu Lâm, Đệ tử Thúy Yên, Đệ tử Côn Lôn
        for (template, dirs, frames, secs, new_frames, new_secs) in [
            (377, 8, 152, 0.08, 128, 0.095),
            (108, 8, 80, 0.15, 128, 0.094),
            (188, 8, 112, 0.15, 128, 0.131),
            (184, 8, 152, 0.16, 128, 0.19),
            (177, 8, 112, 0.128, 128, 0.112),
            (83, 8, 112, 0.133, 128, 0.116),
            (181, 8, 160, 0.08, 128, 0.1),
            (186, 8, 104, 0.08, 128, 0.065),
            (373, 8, 152, 0.08, 128, 0.095),
            (362, 8, 88, 0.155, 128, 0.107),
            (219, 8, 144, 25.0 / 18.0 / 18.0, 128, 0.087),
            (298, 1, 20, 15.0 / 18.0 / 20.0, 16, 0.052),
            (189, 8, 120, 0.09, 128, 0.084),
            (171, 8, 152, 0.08, 128, 0.095),
            (309, 8, 120, 0.08, 128, 0.075),
        ] {
            let (o, n) = (load(&old, template), load(&new, template));
            assert_eq!((o.1, o.2, o.3), (dirs, frames, secs), "{template}");
            assert_eq!((n.1, n.2, n.3), (dirs, new_frames, new_secs), "{template}");
            assert!(n.0.ends_with("@2x.spr"), "{}", n.0);
        }
    }

    /// Long Ngũ and Đệ tử Cái Bang have five files. Apart from standing, an action takes as long as in the original.
    #[test]
    fn five_actions_keep_the_time_of_the_original() {
        use crate::npcres::NpcAction::*;
        let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../data/client");
        if !root.is_dir() {
            return;
        }
        let old = Files::scan_with_pak(&root, None);
        let new = Files::scan_with_pak(&root, None).with_new_res(NewRes::load(Path::new(RES)));
        let load = |f: &Files, template: usize, action| {
            let a = crate::npcres::NpcTables::load(f)
                .action_anim(template, action)
                .expect("action");
            let s = f.spr(&a.path).expect("sprite");
            (a.path, a.dirs, s.frames.len() / a.dirs, a.frame_secs)
        };
        for (template, action, frames) in [
            (663, Stand, 32),
            (663, Walk, 32),
            (663, Attack, 24),
            (663, Hurt, 12),
            (663, Dead, 16),
            (103, Stand, 16),
            (103, Walk, 51),
            (103, Attack, 23),
            (103, Hurt, 14),
            (103, Dead, 22),
        ] {
            let (o, n) = (load(&old, template, action), load(&new, template, action));
            assert!(n.0.ends_with("@2x.spr"), "{}", n.0);
            assert_eq!((n.1, n.2), (8, frames), "{template} {action:?}");
            let (before, after) = (o.2 as f32 * o.3, n.2 as f32 * n.3);
            // standing may take longer; the attack of Long Ngũ is shorter on purpose
            let good = match action {
                Stand => true,
                Attack if template == 663 => (0.5..before).contains(&after),
                _ => (before - after).abs() < 0.03,
            };
            assert!(good, "{template} {action:?}: {before} s, then {after} s");
        }
    }
}
