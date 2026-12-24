# Prompt: upgrade pictures of items

Copy the block below into your coding agent, started in the root of the repository. Replace the words in `<...>`.

```text
Upgrade the item pictures of <family, for example the hammers>. Follow tools/art/prompts/item.md.
```

---

# Rules for the agent

These pictures show an item in the bag, the stash and the shops. They are not the equipment on a person. Names and other general rules are in `upgrade-res.md`.

## What the user wants

- **The same item.** Keep the slope, both end points, the outline, the size, the colours, and the sign that makes the item special: a ring, a gem, teeth, a cord.
- **More detail than the original.** Three pixels for one. The game shows the picture in the same area, so no table changes.
- **A real weapon.** It is used and cared for: ground steel, small scratches, uneven light. It is not a drawing, and it is not scrap.
- **Higher levels look stronger.** The last items of a family have richer metal and finer carving.

## Steps

1. **Find.** The tables in `data/client/settings/item/` give the picture of each item, for example `meleeweapon.txt`. Several items can share one picture. Tell the user about them. The order in the table is the order of the levels.
2. **Look.** Enlarge the originals six to twelve times with a grid. Read the end points, the widths and the place of each part in original pixels.
3. **Start.** `./art new-item <id> <path>` for each picture. The ID is the pinyin of the family and the number of the original file, for example `chui-01`. Fill in `brief.md`.
4. **Model.** Write one function for each picture in `res/item/<family>.py`. One unit is one original pixel. Read the closest example first.
5. **Draw.** `./art item v1 <id> <id> ...` draws and packs. Give all IDs of the family in one call.
6. **Compare.** Look at the new picture beside the enlarged original. Correct several things between two looks.
7. **Activate and test.** `./art use <id> v1`, then `cargo test -p client new_res`.
8. **Group.** Add the family to `SETS` in `lib/see.html`, so that `./art see` shows it as one group.
9. **Ask.** Show the family in `./art see <id>` and write the verdict in `brief.md`.

## Examples

| Family | Script | Good example for |
|---|---|---|
| Swords | `res/item/jian.py` | straight blades with two edges, guards, tassels |
| Sabres | `res/item/dao.py` | broad curved blades, carved bronze, a lion head |
| Spears | `res/item/qiang.py` | slim sharp points, painted shafts, horse hair |
| Staffs | `res/item/gun.py` | wood, bark, bamboo, tiger stripes |
| Hammers | `res/item/chui.py` | round heads, spikes, crystal, a chain, two weapons in one picture |
| Double blades | `res/item/shuang.py` | the balance of wear: `edges` and `keen` for steel, `aged` for all other parts |

## The kit: `lib/item3d.py`

| Part | Use |
|---|---|
| `Long`, `Bent` | a straight or a curved axis; `at(l, a, h)` gives a point along it, across it and above it |
| `blade`, `plate`, `rod`, `ball` | blades, flat pieces, round parts, stones |
| `carve` with `ridge`, `volute`, `curve` | cast and carved relief; `deep` sets the contrast between hollow and ridge |
| `cut_in` with `clouds`, `meander`, `scales`, `braid`, `lattice` | signs that are cut into metal |
| `steel`, `sabre`, `wrapped`, `metal`, `bands` | colours of steel, grips and metal rings |
| `pole`, `collar`, `foot`, `spike`, `hair`, `carved_rod`, `cord`, `tassel`, `ring` | parts of shafts and grips |
| `Item.wear(gloss)` | how much the next parts shine |
| `Item.move` | puts the next parts aside or above, for a second weapon |

The light comes from the upper left. Only the half of a rod that looks to the viewer is visible, so put a pattern there.

## Faults that happened before

**The look**

- **Cartoon.** The causes were one flat colour for a blade, an even white line around it, strong clean colours, and carving with hard black and white contours. Use a bevel with uneven light, a blunt dark back, slightly muted colours and a low `deep` (about 1.25).
- **Too old.** Rust, brown spots and grey colours on everything were refused too. Use no rust on a good weapon, only light dirt, and keep most of the colour (in `shuang.py`: `colour` .88, `dirt` .20, `rough` .45).
- **A ragged edge.** Strong noise in the width of the ground edge makes it look torn. Keep the line smooth and change only the light on it.
- **Meat.** Soft spotted pink with red streaks looks like meat. A red or pink blade needs deep colours, two hard planes with a sharp ridge, a narrow dark groove and a bright cutting edge (`keen` in `shuang.py`).
- **Plastic.** High gloss with pale colours looks like a toy, most of all on pink, gold and silver parts.

**The shape**

- **A sabre is not a sword.** It has one cutting edge, a thick blunt back and a broad head. The edge sweeps up to the back. Do not make its end thin and pointed like a sword.
- **A spear point is slim and sharp.** Points that were too large or too round were refused.
- **Parts sit on one axis.** Check that the blade, the guard, the grip and the shaft are in line, and that there is no gap between them.
- **No thin waist** in a blade, and no curl that the original does not have.
- **A soft part is not metal.** Fur, hair and cloth at the neck of a weapon must look soft.

**The decoration**

- **Accidental faces.** Two spirals and a stone look like a face, a round end with a stone and a point looks like a bird, and two corners on top look like cat ears. Look at each guard and each end for this.
- **Beads, stars, daisies and coins** look cheap, also as a grip with round swellings or a guard with round knobs. A stone is cut and has a setting (`gem` in `shuang.py`). Use carving, leaves, flames or clouds that lie flat in the metal.
- **Bright spirals on a shaft** look like a candy cane. Use worn paint.
- **Many thin equal spikes** look like a hedgehog or barbed wire. Thin bent spurs look like ribs. Use flat pointed steel teeth with a clear direction (`point_of` in `shuang.py`).
- **Leopard spots on a grip** come from two colours of cloth that are too different.
