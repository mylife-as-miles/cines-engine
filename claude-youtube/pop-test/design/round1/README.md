# Round 1 (scrapped)

Round 1 followed the author's reference too closely: its beats, its colour mapping and four of its characters. It was replaced by round 2 and must not be published. It is kept only so the author can look back at it.

**What is kept:**
- the three style frames and the ident's contact sheet, in commit `d8a7ce8b` (`frames/`);
- the ident's page, as commit `5a2e1105` plus `round1_final_page.patch` (the Look agent's last three round-1 edits).

**To re-render the ident:**

```
git worktree add --detach ../cines-pop-r1 5a2e1105
cd ../cines-pop-r1 && git apply <this folder>/round1_final_page.patch
cd claude-youtube/pop-test
node ../../.claude/skills/cines-engine/scripts/canvas_render.js src/SF_pop.html seq ident 0 10 out/pop_round1_raw.mp4
```

Then encode it as in `design/LOOK.md`. The result matches the round-1 frames pixel for pixel. It has no sound, because round 1 was never mixed.
