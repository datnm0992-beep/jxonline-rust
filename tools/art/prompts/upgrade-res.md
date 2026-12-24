# Prompt: upgrade one resource

Copy the block below into your coding agent, started in the root of the repository. Replace the words in `<...>`.

```text
Upgrade the graphic of <skill, NPC, building or item>. Follow tools/art/prompts/upgrade-res.md.

Keep (the "soul"): <for example: gold fire dragon, same colour, same flight path>
Improve: <for example: body scales, mane, claws, more flame>
Do not touch: <for example: hit effect, cast effect, sound>
```

To change a resource that exists:

```text
Change <id>: <for example: less fire, darker scales, sharper claws>.
Make a new version. Keep the old version.
```

---

# Rules for the agent

## Goal

Make the art as detailed as possible, and keep its soul: a player must know the resource at once.
Learn the subject, colours, size, direction and movement from the old sprite. A new model gives more detail than an upscale of the old pixels.

## Steps

1. **Find.** For a skill, run `tools/art/art find <id or name>`. Read which missile and sprites it uses, and which other missiles share them. For other art, find its `.spr` file in the game's `data/client`.
2. **Start.** Run `tools/art/art new <id> <slug> <missile>` for a skill, or `tools/art/art new-file <id> <path>` for other art. It makes the folder, reads the old values, and writes `original.png`.
3. **Look.** Open `original.png`. Write in `brief.md` what the soul is, what is weak, and what must not change. Ask the user only if the request does not say it.
   A skill often starts another skill at level 10, when it hits or while it flies. Look for `skill_collideevent`, `skill_flyevent`, `skill_startevent` and `skill_vanishedevent` of the skill in `script/skill/*.lua`, and for the event columns in `settings/Skills.txt`. Upgrade the sprite of that skill too, or old and new art mix. If one missile names the same sprite in `AnimFile3` or `AnimFile4`, put these cells in `res.toml` too (see `342-jiu-gong-fei-xing`).
4. **Model.** Write `v1/model.py`. Use `tools/art/res/skill/357-fei-long-zai-tian/v2/model.py` as the example for an animal, `337-feng-xue-bing-tian` for a person (with the shapes of `lib/figure.py`), `336-feng-yun-tu-qi` for a crystal and `338-xx-feng-xue-bing-tian` for many small parts. Hidden weapons, toothed rings and seals come from `lib/plate.py` (`340-bz-yin-dao-she-yue`, `351-xj-zi-se-xian-jing`). Fire comes from `lib/flame.py`, which tears soft spots into tongues and threads (`362-zd-ye-huo-fen-cheng`, `363-ye-huo-fen-cheng`); `fire_front` in `params.toml` lets a part of it burn before the body. For an effect with one direction, `test.png` shows six points in time. Colours of the mist and the glow are in `params.toml`. For buildings, items and icons, PNG files are often easier: `tools/art/art export`, draw, then `tools/art/art png` (then skip steps 5 and 6).
5. **Test.** Run `tools/art/art test <id> v1` and open `v1/test.png`, at most three times. Correct the model until the shape reads well at game size.
6. **Build.** Run `tools/art/art build <id> v1`. Do not open the images: the user compares in `tools/art/art see`.
7. **Choose.** Run `tools/art/art use <id> v1`. It writes `active.tsv`, which the client reads.
8. **Compare.** Tell the user that it is ready in `tools/art/art see`. A skill opens in the view "in the game": the game's own server and client play the cast with the original and with the active version. A skill and the effect that it starts (362 and 363) are one entry with one demo. To see it in the game: `JX_NEW_RES=1 ./start.sh -c`.
9. **Record.** Write the user's verdict in `brief.md` and in `note` of `params.toml`.

Commit and push as the root `AGENTS.md` says. Commit the approved version only.

## Use few tokens

The user compares old and new in `tools/art/art see`, so images and long text in the chat are not necessary.

- Look at `original.png` one time.
- Look at `test.png` after a change of shape, at most three times for one version. Change several things between two looks.
- Do not open `.spr` files or exported frames, and do not describe the art in the chat.
- After a build, say only that `<id> <version>` is ready in `art see`, and one line about what changed.
- For a change of glow, fire or brightness, edit `params.toml` and build. Do not look at an image.

## Facts about the game

- The camera is orthographic, 30 degrees above the ground. `lib/stage.py` sets it.
- In the model, the head points to +X, up is +Z, and 1 unit is 1 logical pixel.
- Direction 0 is down on the screen (south). Directions go clockwise. Direction 4 of 16 is left.
- `ref` is the point of the sprite that sits on the ground position of the missile.
- An SPR file has one palette of 256 colours, and an alpha value for each run of pixels. `lib/pack.py` makes it.
- The game draws with normal alpha, not additive. A glow must be in the sprite itself.
- The animation runs at 18 frames per second. The last frame must lead into the first one: use `ph=TAU*f/NF`.
- A file name that ends in `@2x.spr` has double density. Skill effects and NPCs can use it (`spr_density` in `bins/client/src/jx_features.rs`).

## NPCs, buildings, items and characters

- **Names:** write every name that we make (folder, ID, script, path of a new sprite) as the pinyin of the original Chinese name, without tone marks, in lower case, one word for each character, with `-` between words: 丐帮 is `gai-bang`, 石狮大右 is `shi-shi-da-you`, 杉树/2 is `shan-shu-2`. Do not translate the name and do not repeat words. `lib/pinyin.tsv` holds the characters. The Vietnamese name goes in `name` in `res.toml`. Chinese stays only where it is the address of an original file in the game data (`[install] file`, `[original]`, `active.tsv`).
- `new-file` puts the new sprite in the place of the original file, for each map, NPC or item that uses it.
- **Map pieces and interface:** the size, center, frame count and frame order must stay as in the original. The tool checks the size and the count. They have normal density, so more detail means better drawing in the same pixels.
- **Pictures of items (bag, stash, shops):** `art new-item ID PATH`, then a function for the item in the script of its family, then `art item v1 ID...`. They have three pixels for one, and the game shows them in the same area, so no table changes. `lib/item3d.py` has the shapes, the metal and the light from the upper left; `res/item/jian.py` (ten swords) is the example. Enlarge the originals six times first. Keep for each item the slope, both end points, the outline, the colours and the sign that makes it special (a ring, a gem, teeth), and the strong contrast between the bright left edge and the dark right side. These files show only the picture in the windows, not the equipment on a person.
- **NPC:** follow `npc.md` in this folder. It has its own commands, a kit for people and approved examples.
- **Old look:** an old town needs old things: worn stone, dirty plaster, dark wood, moss, uneven edges. Nothing clean, shiny or new, and no new colours. `lib/build3d.py` has such materials.
- **Same tone:** compare the mean colour and the contrast with the original, and set `tone` and `gamma` of `shot()` until they are close.
- **Own art:** make a new model or drawing. Do not paint on, recolour or trace the original pixels.
- **On the map:** judge a building or a tree in its scene, not alone: `tools/art/art map <id or x,y> <world>`, or the view "on the map" in `art see`. The town Ba Lăng Huyện is world 53, and its square is at `51400,50700`.
- **Examples:** `tools/art/res/map/ba-ling-xian.py` makes buildings that are cut into several files. `tools/art/res/map/shu-mu.py` makes trees with many frames. Both use `lib/build3d.py`.
- **Trees:** each frame is another tree. Keep the outline of the crown of each frame, with its gaps, the width of the trunk, the shape and size of the leaves (lobed, pointed, oval), the direction of the shadow, and the number, size and colour of fruit and flowers. Enlarge the leaves of the original six times before you start. Round balls of equal small leaves on a thick trunk were refused. The crown must have the same size as in the original: compare the left, right and top edge of the leaves in every frame, also the soft outer pixels, and stay within about 3 pixels on average. In `shu-mu.py`, `grown()` (round crowns), `maple()` (flat layers with air between them) and `fir()` (rings of branches) read these numbers from the original frame and draw their own leaves.
- **Frame boxes:** the client ignores the frame offset of fixed map pieces. The packer keeps the original top left corner and stops if the new art grows to the left or up.
- **Shared files:** the same file stands on many maps. Do not add anything that fits only one place, for example a shop sign.
- **Building:** in `游戏资源/美术图素/`. Often one building is several files, and each frame is a part. The edges must still meet, so keep the outline.
- **Character:** `Spr/npcres/man` and `woman`, about 8,300 files. Body, head, hands and weapon are separate layers that must match in each frame. Do these last.

## Rules that prevent damage

- For a skill, use a new file name (`tools/art/art new` does this). Many skills share one sprite, so an overwrite changes other skills.
- Never edit the game's `data/` folder. The client puts the new art on top of it.
- **A skill keeps its size.** The visible body of each frame must have the same width, height and place on the ground (`ref`) as in the original, in each direction. The game takes the collision from `CollidRange` and `DmgRange` in `settings/Missles.txt`, not from the sprite: a larger or smaller picture shows hits in the wrong place. Put more detail inside the same outline. With `@2x`, the size on the screen stays the same. Compare the sizes in directions 0, 4, 8 and 12 of 16: the diagonal ones of the original are turned by the angle on the ground, but the client and `lib/stage.py` use the angle on the screen. Do this for the first build, and do not change `CollidRange` or `DmgRange` to fit the art.
- Upgrade one part at a time. Do not change damage, speed, missile count, flight path or sound.
- Do not edit a version that the user approved. Run `tools/art/art copy <id> v1 v2` and edit the copy.
- Stay in the SHXT era: no graphics for skills 120, 150 or later systems.
