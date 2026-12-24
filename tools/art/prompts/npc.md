# Prompt: upgrade one NPC

Copy the block below into your coding agent, started in the root of the repository. Replace the words in `<...>`.

```text
Upgrade the NPC <name>. Follow tools/art/prompts/npc.md.
```

---

# Rules for the agent

The approved examples are `tools/art/res/npcres/li-guan.py` (Lễ Quan, an official) and `ye-sou.py` (Bạch Bào Tẩu, an old man). For an NPC that walks and fights, also read `long-wu.py` (Long Ngũ, a swordsman, five actions from one script). Read the one that is closer to your NPC before you start, and reach the same level of detail. General rules, such as names, are in `upgrade-res.md`. The shapes of a person (body, limbs, hands, face, hair) are in `lib/figure.py`. `art draft` uses the GPU and draws only the frames that you name, so use it before a full render.

## What the user wants

- **The same person.** Keep the clothes, colours, body shape, hair and pose of the original. Do not add a beard, a gesture or new colours.
- **More detail than the original.** Two pixels for one, patterns on the cloth, folds, edges, a face that you can read.
- **Simple animation, like the original.** Do not invent complex movements: no turns, looks or gestures that the original does not have. The same movement as the original is enough, with smooth steps between the poses. Standing has 16 frames for each direction and only breathes, 32 frames are enough for walking, 12 to 24 for attack, wound and death. Keep the main movements of the original, such as a turn before the cut, but use fewer poses between them. Fewer frames also render faster.
- **Movement from the original.** Before you write a walk or a fight, draw all frames of the original in a side direction (2 or 6) in one row, and read the poses from it: length of the step, bend of the knee, which part of the foot lands first. In a walk the leg on the ground is almost straight.
- **A natural face, not a cartoon.** No balls for the nose or the ears. Use `man_face` with `side_hair` and `locks`: a narrow nose bridge, small deep eyes, a firm jaw, and hair over the ears. Hair needs many fine locks with different length and colour, in a dark muted tone.
- **The same speed.** Only standing gets a longer loop. Walking, wound and death keep the total time of the original. An attack keeps it too, or is shorter if the user asks for it. More frames mean shorter ones (30 ms or more). `new-npc` sets this.
- **Old, not clean.** Muted colours, worn cloth, dirt at the hem.
- **Own art.** Build a model. Do not paint on, trace or scale the original pixels.

A version at the original size, with less detail than the original, was refused as "worse than the original". A version with a slow attack with too many poses, short walking steps with bent knees, and balls as ears was refused too.

## Steps

1. **Find the sprite set.** `data/client/settings/NpcS.txt` has the set of each NPC in the column `NpcResType`, for example `enemy081`. Its actions are in `settings/NpcRes/普通npc资源.txt`. The files are in `Spr/npcres/`. Some listed files do not exist; then the client shows the standing action.
2. **Start.** `tools/art/art new-npc <pinyin-name>-st <set> NormalStand1`. It writes the folder, the tables and the size, and lists all NPCs that share this look. Tell the user about them. An action such as walking is one more resource, for example `<pinyin-name>-wlk` with `NormalWalk`. Make all actions that exist together, or the NPC changes its look when it moves.
3. **Look.** Open `original.png`. Draw the original large, all 8 directions, and some frames of one direction to see what moves, and write in `brief.md`: soul, weak points, what must not change. A standing person does only what the standing file (`_st.spr`) shows, and that is often only breathing. Ignore the second standing file (`_pst.spr`): the client never plays it, so do not add its hand gesture. Things that stand still in the original, such as a net or a tub, stay still. One breath takes as long as in the original: its frames for one direction times its frame time (if the table gives 1, `StandFrame` of `settings/NpcS.txt` divided by 18 seconds). Set `interval` in `res.toml` for that: the time of one breath divided by 16.
   **Small files.** The size of a sprite grows with the number of frames. A standing person needs one breath, 16 frames, and nothing else: no second breath, no blink, no look to the side. In the script, `t = .5 * f / FRAMES` and `math.sin(TAU * 2 * t)` give one breath. A sprite is then about 1 to 1.5 MB; with 48 or 64 frames it was 3 to 6 MB. If a new version has another number of frames, write the old number into `v<old>/params.toml` under `[sprite]` (`frames`, `interval`), so that the old version still plays in `art see`.
4. **Model.** Copy the closer example to `res/npcres/<pinyin-name>.py`. Measure the original first: height of belt, shoulders, chin and hem, and the widths. One unit is one pixel of the original.
5. **Draft.** `tools/art/art draft <id> 0,8` takes about 20 seconds. The first row of the picture is the original. Look at all directions, the back too, and at a frame in the middle of a breath. Correct several things between two looks.
6. **Render.** `tools/art/art render <id> v1` makes all frames, the sprite and the checks. For 16 frames it takes about 2 minutes on an Apple M1 Pro; the first run on a graphics chip takes some minutes more. Correct each line that ends with `<-`. Then look at the sheet once.
7. **Activate and test.** `tools/art/art use <id> v1`, add the NPC to the list in the test `npcs_get_the_new_sprites` (`bins/client/src/new_res.rs`), and run `cargo test -p client new_res`.
8. **Ask.** Tell the user to compare in `tools/art/art see <id>`. Write the verdict in `brief.md`. For a correction make a new version, so that the user can compare: `tools/art/art render <id> v2`.

## The kit: `lib/person3d.py`

| Part | Use |
|---|---|
| `Body.grid`, `tube`, `ball` | the surfaces; give each point its own colour for patterns, edges and seams |
| `worn(colour, seed)` | faded and stained cloth; the stains stay on the cloth when the person moves |
| `limb`, `easy_hand` | an arm that keeps its length, with the elbow to a side that you choose; a natural hand, loose (`bend` .2) or round a grip (`bend` .85). `hand` is the older, stiffer hand |
| `woman_face`, `ears` | the face of a woman; flat ears for a shaved head or tied hair. Look first if the NPC is a woman. A woman has a neck of less than half the width of the head, a visible gap between chin and collar, and narrower shoulders |
| | A standing person has relaxed arms: put the wrist at 97 to 99 % of the arm length from the shoulder, and point the elbow to the back, not to the side |
| `face`, `strands`, `hair_mass` | face, eyes open or closed; combed hair; long hair as one surface |
| `man_face`, `side_hair`, `locks` | a natural face of a man; loose hair beside the face; fine locks over all hair |
| `nod_and_turn`, `turn` | moves the head or the chest |
| `rot`, `between` | turn a part of the body; smooth poses between key frames, for fights and falls |
| `Body.light` | a shining, partly clear surface, for example the trail of a sword |
| `spec`, `render` | size and frame count from `res.toml`; all directions, light and ground shadow |

The person looks to -y, the left hand is at +x, and up is +z. Direction 0 looks at the viewer, 2 to the left, 4 shows the back, 6 looks to the right.

## Faults that happened before

- **Hair as separate thick tubes looks like sticks**, and two pieces look like a helmet with a rim. Use `hair_mass`: one surface from the crown to the tip. A cap may cover the crown.
- **Long hair sinks into the coat when the head turns.** Use `nod_and_turn`, and look at directions 4 and 5 in the middle of the look to the side.
- **An inner robe comes through the coat as light patches.** Keep the outer layer at least 1 unit outside the inner one, folds included.
- **The camera looks down, so a cap hides the face.** Tilt the head up a little: `nod` of about -0.15.
- **White of the eyes and white brows look like glasses.** Make them darker and thinner.
- **The loop jumps at its end.** Each movement must be a sine with a whole number of periods in the loop, or start and end at zero (`ease`).
- **Noise that moves over the cloth.** Do not use textures in world position; use `worn` and `noise`.
- **Colours are too bright and clean.** Compare the `colour` line, then set `GAIN` and `GAMMA`. `GAMMA` above 1 gives more contrast.
