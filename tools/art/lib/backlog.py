"""What can still be upgraded: one unit for each skill sprite, effect, NPC, building folder and batch of icons.
It is read live from the game data, so there is no list to keep up to date."""
import collections, random, re, string, unicodedata
from pathlib import Path

FACTIONS = 'shaolin tianwang tangmen wudu emei cuiyan gaibang tianren wudang kunlun'.split()


PINYIN = dict(l.split('\t') for l in Path(__file__).with_name('pinyin.tsv').read_text(encoding='utf-8').splitlines())   # every Chinese character in the names of the game sprites


def slug(s):   # Chinese becomes pinyin, a word for each character: 丐帮 -> gai-bang
    s = ''.join(f'-{PINYIN[c]}-' if c in PINYIN else c for c in s)
    s = unicodedata.normalize('NFD', s.replace('đ', 'd').replace('Đ', 'D'))
    return re.sub(r'[^a-z0-9]+', '-', ''.join(c for c in s if not unicodedata.combining(c)).lower()).strip('-')


def split(ks, depth):   # a folder, split until it has at most 24 files
    if len(ks) <= 24:
        return [ks]
    sub = collections.defaultdict(list)
    for k in ks:
        sub[k.split('/')[depth] if k.count('/') > depth else ''].append(k)
    if len(sub) == 1 and '' in sub:
        return [ks[i:i + 24] for i in range(0, len(ks), 24)]
    return [x for v in sub.values() for x in split(v, depth + 1)]


def units(data, table, vpath, resources):
    """[{group, name, title, priority, facts, start}] without what tools/art/res has already."""
    have = {r.c['install']['file'].lower() for r in resources if r.file} | {('missile', r.c['target']['key']) for r in resources if not r.file}
    sprites = {}
    for top in (d for d in data.iterdir() if d.name.lower() in ('spr', '游戏资源')):   # "Spr" or "spr": the game ignores upper and lower case
        for p in top.rglob('*.spr'):
            q = p.relative_to(data).as_posix()
            sprites[q.lower()] = q
    names, out = sorted(sprites.values()), []
    ids = {r.id for r in resources}

    def add(group, name, title, priority, facts, paths=(), start=None, prefix=''):
        cmds = list(start or [])
        for k in paths:
            base = i = slug(prefix + Path(k).stem) or prefix.strip('-') or 'part'
            n = 1
            while i in ids:
                n += 1
                i = f'{base}-x{n}'
            ids.add(i)
            if k.lower() not in have:
                cmds.append(f'tools/art/art new-file {i} "{k}"')
        if cmds:
            out.append(dict(group=group, name=name, title=title, priority=priority, facts=facts, start=cmds))

    missiles = {m['MissleId']: m for m in table('settings/Missles.txt').rows()}
    flights, effects = collections.OrderedDict(), collections.OrderedDict()
    for s in table('settings/Skills.txt').rows():
        f = re.search(r'skill[\\/](\w+)\.lua', s.get('LvlSetScript', ''), re.I)
        lv = int(s.get('ReqLevel') or 0)
        if not f or f[1].lower() not in FACTIONS or not 10 <= lv <= 90 or '##' in s['SkillName']:
            continue
        one = (f[1].lower(), lv, s['SkillId'], ' '.join(s['SkillName'].split()))
        m = missiles.get(s.get('ChildSkillId', ''), {})
        if vpath(m.get('AnimFile2', '')).lower() in sprites:
            flights.setdefault(m['MissleId'], []).append(one)
        for c in (s.get('PreCastSpr', ''), m.get('AnimFile4', '')):
            if vpath(c).lower() in sprites:
                effects.setdefault(sprites[vpath(c).lower()], []).append(one)
    for mid, users in flights.items():
        fac, lv, sid, name = max(users, key=lambda u: u[1])
        if ('missile', mid) in have:
            continue
        also = ', '.join(f'{u[2]} {u[3]}' for u in users if u[2] != sid)
        add('skill', f'{fac}-{sid}', f'Skill {sid} {name}', 1 if lv >= 80 else 2 if lv >= 50 else 3,
            f'Phái {fac}, cấp {lv}, missile {mid}. Sprite gốc: `{sprites[vpath(missiles[mid]["AnimFile2"]).lower()]}`.' + (f' Đổi luôn: {also}.' if also else ''),
            start=[f'tools/art/art new {sid} {slug(''.join(c if c in PINYIN else ' ' for c in Path(vpath(missiles[mid]["AnimFile2"])).stem)) or slug(name)} {mid}'])
    for n, (k, users) in enumerate(effects.items(), 1):
        who = sorted({f'{u[2]} {u[3]}' for u in users})
        add('effect', f'e{n:03}', f'Hiệu ứng {Path(k).stem}', 1 if any(u[1] >= 80 for u in users) else 2,
            f'{len(who)} skill dùng chung: {", ".join(who[:12])}{", ..." if len(who) > 12 else ""}. Hình mới đổi ở tất cả các skill này.', [k], prefix=f'e{n:03}-')
    npcs = collections.defaultdict(list)
    for k in names:
        q = k.split('/')
        if q[1].lower() == 'npcres' and q[2].lower() in ('enemy', 'animal', 'passerby', 'critter') and len(q) > 4:
            npcs[q[2].lower(), q[3]].append(k)
    folders = {}     # folder of the sprites -> the sprite sets of the NPC tables
    kinds = table('settings/NpcRes/人物类型.txt')
    for line in kinds.lines[1:]:
        c = line.decode(kinds.enc, 'replace').split('\t')
        if len(c) > 2 and c[0].strip():
            folders.setdefault(vpath(c[2]).lower(), []).append(c[0].strip())
    actions = {r['NpcList'].strip(): r for r in table('settings/NpcRes/普通npc资源.txt').rows()}
    for (kind, npc), ks in npcs.items():
        start, other = [], []
        for k in ks:
            folder, file = k.lower().rsplit('/', 1)
            uses = [(s, a) for s in folders.get(folder, []) for a, f in actions.get(s, {}).items() if a != 'NpcList' and f.strip().lower() == file]
            uses.sort(key=lambda u: u[1] != 'NormalStand1')
            if not uses:
                other.append(k)
            elif k.lower() not in have and any(a != 'NormalStand2' for _, a in uses):     # the client never plays the second standing action
                start.append(f'tools/art/art new-npc {slug(Path(k).stem)} {uses[0][0]} {uses[0][1]}')
        add('npc', slug(npc), f'NPC {npc} ({len(ks)} file)', {'enemy': 2, 'passerby': 2, 'animal': 3, 'critter': 4}[kind],
            'Làm theo `tools/art/prompts/npc.md`. Mọi file là động tác của cùng một NPC, nên hình dáng và màu phải khớp nhau. Nếu biết tên gốc của NPC thì dùng phiên âm của tên đó làm ID.', other, start=start)
    areas, n = collections.defaultdict(list), 0
    for k in names:
        q = k.split('/')
        if q[:2] == ['游戏资源', '美术图素']:
            areas['/'.join(q[2:5])].append(k)
    for area, ks in areas.items():
        for part in split(ks, 5):
            n += 1
            folder = part[0].rsplit('/', 1)[0] if len({p.rsplit('/', 1)[0] for p in part}) == 1 else f'游戏资源/美术图素/{area}'
            add('building', f'b{n:03}', f'Công trình b{n:03} ({len(part)} file)', 1 if area.startswith('城市') else 3,
                f'Thư mục: `{folder}`. Các file là từng phần ghép lại, nên phải giữ nguyên đường viền.', part, prefix=f'b{n:03}-')
    items = collections.defaultdict(list)
    for k in names:
        q = k.split('/')
        if q[1].lower() == 'item':
            items['-'.join(q[2:-1]).lower() or 'other'].append(k)
    for g, ks in items.items():
        for i in range(0, len(ks), 20):
            add('item', f'{slug(g) or "misc"}-{i // 20 + 1:02}', f'Icon {g}, đợt {i // 20 + 1} ({len(ks[i:i + 20])} file)', 3, 'Icon nhỏ, phải nhận ra ngay ở kích thước thật.', ks[i:i + 20])
    return out


def task_file(folder, u, parent):
    """Writes the unit as a task in the format of tasks/README.md."""
    title = f'# [Art] Nâng cấp hình: {u["title"]}'
    for p in folder.glob('*.md'):
        if title in p.read_text(encoding='utf-8').splitlines():
            return p, False
    while True:
        i = ''.join(random.choices(string.ascii_lowercase + string.digits, k=4))
        if not list(folder.glob(f'{i}-*')):
            break
    p = folder / f'{i}-res-{u["name"]}.md'
    nl = '\n'
    p.write_text(f'''---
status: open
type: task
priority: {max(2, u["priority"])}
parent: {parent}
deps: []
owner:
---

{title}

## Bối cảnh

{u["facts"]}

## Việc cần làm

Làm theo `tools/art/prompts/upgrade-res.md`. Bắt đầu bằng:

```bash
{nl.join(u["start"])}
```

## Hoàn thành khi

- [ ] Hình mới chi tiết hơn và vẫn giữ "hồn" của hình gốc.
- [ ] Đã so sánh hình cũ và mới trong `tools/art/art see`, người dùng đồng ý.
- [ ] Đã chạy `tools/art/art use`, và `cargo test -p client new_res` đạt.

## Ngoài phạm vi

Sát thương, tốc độ, đường bay, âm thanh và dữ liệu trong `data/`.
''', encoding='utf-8')
    return p, True
