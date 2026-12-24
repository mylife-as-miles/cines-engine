# Rebuild the cut-away graphic

*Helper report, 2026-11-28 03:09 UTC*

## Follow-up: trace and flash now use the cut-away's grain

`trace` and `flash` now get the same grain as the cut-away: blurred mono grain at sd 2.2 plus per-channel noise at sd 0.9, fresh each frame and over the whole frame. After a CRF 14 then CRF 19 encode they measure about 1.1 instead of about 0.6, and the red line has not moved. I edited only `gfx/seam.html` and did not commit; the uncommitted diff against HEAD (d24c0dd) is 10 lines added, 14 removed. The two untracked audio files in `git status` are from another session, not mine.

**What changed in `gfx/seam.html`**
- The old per-pixel grain function is gone. The cut-away's grain is now the single `grain()`, and `draw()` already applied it to trace and flash, so they pick it up unchanged.
- As before, trace and flash get grain only when they render over a plate (`--bg`).
- I fixed a small thing at the frame's edge: the grain's blur is now mirrored at the frame's outermost rows and columns. Before, the border pixels were about 1.6 times grainier than the rest.
- The red line's code, path, timing, glow and the match-cut code are untouched.

**Grain, measured as before** (fine-grain sigma, spatial / frame-to-frame; flat areas at luma 10–70; reel 8's plate shots measured about 1.1–1.6)

| | Before (this piece's CRF 14 encode) | After (this piece's CRF 14 encode) | Before, after the reel's CRF 19 | After, after the reel's CRF 19 |
|---|---|---|---|---|
| trace, frames 62–65 | 0.95–1.06 / 1.0–1.1 | 1.29–1.33 / 2.07–2.12 | **0.51–0.63 / 0.52–0.67** | **1.05–1.11 / 1.73–1.80** |
| flash, frames 10–13 | 0.92–1.03 / 1.0–1.1 | 1.29–1.33 / 2.04–2.09 | **0.43–0.53 / 0.43–0.55** | **1.04–1.08 / 1.65–1.75** |

- The trace frames 20–23 give the same figures.
- At luma 0–10 the values are a little lower (about 0.97 after the reel encode) because the noise clips at black. The darkest areas lift by about 0.2 code values (2.7 to 2.9 luma).

**Red line: same position as before**
- **Trace, last frame (3.5 s):** red x 1240–1750, y 378.0 to 390.0, before and after.
- **Red-line extents** are the same before and after: trace 1.0 s x 1252–1544, trace 3.4 s x 1240–1749, flash 0.5 s x 1254–1706.
- **Centre line** moves at most 0.17 px, and the red masks overlap 99.8–99.9 %.
- It is not literally pixel-identical: the fresh grain changes pixel values on the line, but not its position or shape. Apart from the grain, the two renders match.

**Cut-away unchanged**
- The cut-away renders identically to the accepted version, except its 1-px frame border (the edge fix above).

**Weak spots, honestly**
- At 1:1 in the raw PNG the grain over the plate is clearly stronger than before. That is on purpose, so that it survives the encodes; after the reel encode it sits at the plates' level.
- The trace frames carry the grain twice: the still plate's own grain, which is frozen, plus the new fresh grain.

**Files** (all in `$WORK/r9/cutaway/trace/`)
- **Stills:** `before/` and `after/` each hold `trace_1.0.png`, `trace_3.4.png`, `trace_3.5.png` and `flash_0.5.png`.
- **Side by side, full frame:** `compare_trace_1.0.png`, `compare_trace_3.4.png`, `compare_flash_0.5.png`
- **1:1 crops on the seam:** `compare_crop_trace_1.0.png`, `compare_crop_trace_3.4.png`, `compare_crop_flash_0.5.png`
- **Renders:** `before/trace.mp4`, `after/trace.mp4`, `before/flash.mp4`, `after/flash.mp4`

Nothing new for memory.
