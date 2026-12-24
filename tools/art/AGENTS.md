# AGENTS.md for tools/art

These rules add to the root `AGENTS.md`, which also holds the task workflow. `README.md` here explains the commands to people.

## Read the guide for your work first

| Work | Guide |
|---|---|
| Skill, effect, building, tree, map piece | `prompts/upgrade-res.md` |
| Person or other NPC | `prompts/npc.md`, and the names in `prompts/upgrade-res.md` |
| Picture of an item in the bag, the stash and the shops | `prompts/item.md`, and the names in `prompts/upgrade-res.md` |
| Many resources, one after the other | `prompts/upgrade-all.md` |

## Rules for all art

1. **Same soul, more detail.** A player must know the thing at once. Keep the outline, size, place, colours and movement of the original. Do not add parts that the original does not have.
2. **Between cartoon and ruin.** Flat clean colours with an even white or black outline look like a cartoon. Rust and dirt on everything look like scrap. The aim is a real thing that somebody uses and takes care of. Buildings of an old town may be more worn than weapons.
3. **Realistic, not cute.** No cartoon faces, no balls as nose, ears or decoration, no shape that looks like a face or an animal by accident.
4. **Own art.** Build a model. Do not paint on, trace or scale original pixels.
5. **Behaviour stays.** Art changes no damage, speed, collision, path or sound. Skills keep their visible size.
6. **Never edit `data/`.** New art goes into `res/`. The client shows it only with `JX_NEW_RES=1`.
7. **Pinyin names** for folders, IDs, scripts and paths. The Vietnamese name goes in `name` of `res.toml`.

## Work with the user

- Look at the original enlarged before you model, and at your own result beside the original before you show it. Correct the faults that you see first.
- Show one family or one unit at a time in `./art see`, and wait for the user's yes. Commit approved versions only.
- When the user corrects something, check the other pictures of the same family for the same fault.
- When a correction is a rule for later work too, add it to the guide above, in the section about faults. Write the rule, not the chat.

## Checks before you ask for approval

- `cargo test -p client new_res` passes with the new version active.
- After a change in `lib/`, draw one resource of each family that uses the changed function.
- Say what you did not check, for example that you did not see the art in the running game.

## Limits of the tools

- Do not start `./art item` two times at once for one family: both runs use the same work folder, and one of them fails. Name all IDs in one call.
- Start at most two Blender jobs at the same time.
