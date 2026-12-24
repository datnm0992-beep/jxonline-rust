# Prompt: upgrade many resources

Copy this into your agent, started in the root of the repository. Change the last line.

```text
Upgrade the art of one group, one unit at a time, priority 1 first. Follow tools/art/prompts/upgrade-res.md, npc.md in the same folder for an NPC, and item.md for a picture of an item.
Get the units with "tools/art/art todo <group>". For each unit: "tools/art/art task <unit>" prints the title (first line)
and the text of a GitHub issue. Search for a duplicate first, create the issue, then follow the task workflow of AGENTS.md. Skip a unit that has a branch or an open pull request.
Tell me in one line that it is ready in "tools/art/art see", and wait for my yes before you finish it.

Group now: <skill | effect | building | npc | item>
```
