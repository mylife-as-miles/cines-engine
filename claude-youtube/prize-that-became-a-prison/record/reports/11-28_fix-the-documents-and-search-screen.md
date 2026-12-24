# Fix the documents and search screen

*Helper report, 2026-11-28 03:09 UTC*

## Summary

All three faults are fixed. One part of fault 2 is not met as asked: page 2 sits at 31 px x-height, not 40, and that was deliberate. At 40 px its lit phrase is about 2,250 px wide and cannot fit the frame. Any crop that keeps the end of the phrase drops "not going" and reads "…live long enough to see his daughter free", the opposite of the statement.

Nothing is committed by me. Your snapshot commits `58ff2c9` and `fcba38c` ("not yet reviewed") already contain all five of my files, and the working tree equals HEAD for them. `gfx/seam.html` has an uncommitted change that is not mine; I left it alone. I re-rendered the search texture `out/gfx/screen/search.mp4` with your command.

## 1. Search (`screen.html`, `screen_search.json`)

**Dropdown fix:**
- The suggestion list now drops on the frame the fourth letter lands. That frame is at 55% opacity and the list is opaque from the next.
- The tiles are hidden from the first frame of the list.
- Texture probe: before, frames 9-11 showed tiles and the list together. After, no frame does.

**Query and layout:**
- The query is 32 px Inter Medium, ink `#0f1114`, the same on both pages; the fields are 72 px tall.
- The home field moved up (y 210, 860 wide) so one fixed camera centre frames it at the start and the results field at the top at the end.
- Zoom changed from 2.75→1.55 to 3.1→2.8. The end is 1.8x tighter, and with the larger type the query is 2.0x bigger on screen.

**End frame (frame 131).** Same method before and after; my method reads the reel-8 frame at 16 px where the reviewer measured 14.

| | Before | After |
|---|---|---|
| Query x-height (glyph heights) | 16 px | 32 px |
| Stroke-core luma | 51 | 12 |
| Ink-pixel median luma | 61 | 26 |
| Field luma | 139 | 121-142 |

## 2. Statement pages

**Page 1 (`s1_yes`):**
- Zoom is now 8.2→8.75, about 2.13x the old hold.
- Lit-line x-height at the hold (frame 123 = reel frame 2000) is 41-42 px; it was 19 px.
- The lines are wider than the frame at this size, so the hold keeps both "yes" endings in frame and the strokes enter from the left edge.
- Cost: "the luggage bel…" and "multiple times a…" are never on screen in this shot; the voice carries them.

**Page 2 (`s1_father`):**
- Zoom is now 6.35→6.75, about 1.65x the old hold.
- x-height is 31 px; it was 18 px.
- The whole phrase stays in frame through the end creep.
- Alternative if you prefer 40 px: a slow track along the line. No single frame would then show the whole phrase.

**Depth of field:** I scaled `blur_px` from 3.6 to 7.7 (page 1) and 5.9 (page 2), so the soft lines keep the same softness relative to the type. This is a judgement call; revert it if you want the old value.

**Marker ends:** measured at the yellow's 50% point against the last character's ink, from pixels. New `pad_em` right values: 0.022, 0.0383 and 0.0684.

| Stroke | Before | After | Gap to next word, after |
|---|---|---|---|
| Page 1, "responded “yes”." | about +5 px | +5 px past the period | 32 px |
| Page 1, "said “yes”" | +39 px, ran 24 px into the "n" of "not" | +3 px past the closing quote | 27 px |
| Page 2, "free," | ran 1.5 px into the "s" of "safe" | +5 to +7 px past the comma | 21-23 px |

The page-space mask edge sits about 6 px further out than the pixel reading because of the marker's soft edge; I calibrated to the pixels.

## 3. End-push jolt (`doc_composite.py`)

- The creep after landing now eases in over 12 frames: a smoothstep on the log-zoom rate, from the push's own landing rate up to 1.2 per mille per frame.
- Every shot whose `length` outlasts its `duration` gets it.
- New `--camlog` option prints the zoom and its rate per frame.

**Rate per frame, frames 143→156 (per mille):**
- Before: 0.04, then 1.20 in a single frame.
- After (computed): 0.043, 0.050, 0.094, 0.173, 0.281, 0.409, 0.549, 0.693, 0.834, 0.962, 1.070, 1.149, 1.193, 1.201.
- Largest single-frame change in rate: 1.158 before, 0.144 after.
- Measured from the rendered pixels, page 1: 0.053, 0.077, 0.097, 0.167, 0.273, 0.436, 0.539, 0.710, 0.829, 0.969, 1.081, 1.145, 1.195, 1.210. The same measurement on reel 8 shows 0.06 jumping to 1.22 at frame 144→145. Page 2 and s1_gene ramp the same way.

## Backward compatibility and rules

- **Scale shot:** bit-identical to reel 8 (`01_scale`).
- **s1_gene:** old and new code give pixel-identical frames before landing (t=3.0, max difference 0); they differ only by the eased creep.
- **Email shot:** old and new code are identical at t=3.0. The full render differs from reel 8's `09_email` by grain-level noise on every frame from frame 1 (mean difference 2.1 luma, no structure), so it comes from outside this change. Its last 12 frames now ease.
- **Rules:**
  - No labels, brands or new red.
  - The marker colour and `grade_filter` are untouched.
  - No black frames: per-frame mean luma is 124 or above in all new renders.

## Still weak

- **Search, home page:** the top third of the frame is empty screen.
- **Search, Enter:** the query jumps about 215 px up when the results page loads. It did before too, but less visibly at the old size.
- **Search, end frame:** the results field's left end sits only 66 px from the frame edge.
- **Edit pieces:** `tools/assemble.py` renders `doc_yes` at 2.75 s, which compresses the camera move. The first-frame motion is 11.9 px/frame, about the same as before (12.4). The pieces in `out/film/pieces` need re-rendering.
- **Not watched in playback:** I checked everything as stills, crops and measurements.

## Files

All under `$WORK/r9/docs/`:
- `before/`: reel-8 frames, crops and 480x270 phone downscales.
- `after/`: `screen_search.mp4`, `s1_yes.mp4`, `s1_father.mp4`, `screen_email.mp4`, `scale_overweight.mp4`, `s1_gene.mp4`, plus frames, crops and phone downscales.
- `compare_search_dropdown_f9-11.png`, `compare_search_end.png`, `compare_page1_hold.png`, `compare_page2_hold.png`
- `compare_phone_search_end.png`, `compare_phone_page1_hold.png`, `compare_phone_page2_hold.png`
- `compat_email_scale_gene.png`
- `rate_s1_yes_before.tsv`, `rate_s1_yes_after.tsv`, `rate_s1_father_before.tsv`, `rate_s1_father_after.tsv`
- `work/`: the measurement scripts (`xh2.py`, `qmeas.py`, `ends.py`, `zoomrate.py`, `geom.py`).

Memory notes used: "verify video edits before reporting" (I checked crops across frames before reporting) and "check design before removing" (the tiles are kept and only hidden under the dropdown). Nothing new to save.
