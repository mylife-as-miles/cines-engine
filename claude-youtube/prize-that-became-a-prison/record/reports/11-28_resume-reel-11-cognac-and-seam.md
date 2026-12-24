# Resume reel 11: cognac and seam

*Helper report, 2026-11-28 08:10 UTC*

**Faults 1 and 4 are fixed in the encoded clips, measured the same way as reel 10's clips (decoded by their tag).** I edited only `gfx/seam.html` and `gfx/split.py`. Nothing is committed and no `/tmp/split-*` folders are left. All clips are deleted; only stills remain. I checked everything as stills taken from the clips, at full size and at 480x270; I did not watch it in playback.

**Kept from snapshot 2a2ac1b:**
- The seam as one quartic spline, clipped over the handle tabs.
- The core, glow and smaller head of the stroke.
- The lighter cut-away leather.
- The reframed right half (cx 2058, s 0.96), which removes the black bag at every frame of the push.
- `fit_tote`.

The snapshot had not re-measured `HALF_SEAM` after that reframe; it is now done.

**Fault 1, one cognac — what I added in `split.py`:**
- `leather_weight`: the colour changes now leave the pale stitches and metal rings alone. Without it the cream thread went cognac.
- `tote_chroma`: pulls the lit leather's hue back to the panel's.
- `tote_tone`: compresses the light on the cold tote while keeping its detail.
- The fit now works through the real encode path (`deliver_plates`), and `--still` copies it. This was needed because every encoder in the project converts with BT.601 but tags the file BT.709. Decoded files therefore show warm colours yellower than the RGB render: when fitted on the RGB, the panel was hue 22.0 there but 24.0–24.4 in the clip.
- The gift half's table pool and wall glow are stronger and kept off the tote, so the warmth sits in the room. Wall luma went from 26 to 39 and the table from 31 to 39.

**Fault 1 in `seam.html`:**
- `HALF_SEAM` is carried through the reframe and checked against stitches found afresh on the new frame: it sits 1.0 px below them, the same offset convention as before.
- The cut-away leather colours were nudged so that, as decoded, they match the totes.

| | Reel 10 | Now (clip) |
|---|---|---|
| Gift tote panel | 150,93,55 · HSL 24.0 / 0.46 / 0.40 · Lab h 57.8 C 36.9 | 100,62,40 · HSL 22.0 / 0.43 / 0.275 · Lab 30 h 55 C 24.7 |
| Evidence tote panel | 66,48,34 · HSL 26.2 / 0.32 / 0.20 · Lab h 63.6 C 13.5 | 99,62,40 · HSL 22.4 / 0.42 / 0.273 · Lab h 56 C 24.2 |
| Cut-away face, in the split's half | L 0.18 | 101,61,38 · HSL 21.9 / 0.45 / 0.273 |
| Cut-away face, standalone | L 0.18 | 103,62,39 · HSL 21.6 / 0.45 / 0.278 |
| Match cut inside the split's half | not re-measured | mean +0.46 px, max 1.08 px |

The tote numbers hold at 0, 1 and 2.17 s. In the cut-away, the grain, rounded edge, parallel lining and empty gap are unchanged.

**The Lab check does not agree.** The reviewer's HSL target (hue 20–22, L 0.25–0.30, S ≥ 0.40) works out to Lab hue 52–56 and C 21–26. The lead's Lab target (hue 60–65, C 13–14) works out to about HSL hue 26 and S 0.25–0.30, which is the taupe the reviewer rejected: reel 10's right tote measured exactly Lab h 63.6, C 13.5. Both cannot be met. I followed the HSL target. The tote in the split is now lighter and more saturated than the graded tote in the other stages' plates (about L* 20). The lead needs to decide which target stands.

**Fault 4, seam stroke — what changed:** the stroke's width now barely varies with the leather's light (`CORE_DW` 0.05). Its red is now slightly brighter in shade (`SHADE_D` −0.035), because a red drawn the same everywhere read about 10% dimmer over the shaded right once encoded. Flash and trace share the same drawing code.

| Stroke (trace, last frame, clip) | Reel 10 | Now |
|---|---|---|
| Width, luma FWHM per 40 px | 2.81–4.23 px | 2.97–3.26 px |
| Brightness along the line (width-averaged R / luma) | ±17.1% / ±16.1% | ±1.9% / ±2.1% (flash ±1.8% / ±1.7%) |
| Glow at 20% / 10% of peak | not measured | ~6.3 px / ~8.0 px |
| Path against one curve (render without plate) | not measured | rms 0.04 px |
| Step at the tabs (left / right) | 1.58 / 1.85 px | 0.18 / −0.09 px |
| Trace last frame → cut-away first frame, stills | mean 0.18, max 1.0 px | mean 0.17, max 1.0 px |
| Same, clips | mean 0.35, max 4.0 px | mean 0.13, max 1.5 px |

The head is 8–9 px, in the line's own red (200,52,44), with a hot core around (244,118,95).

**Still weak:**
- The evidence tote's lit top is still lighter than the rest: 21% of its pixels sit at L 0.34–0.50, against an overall 90th percentile of 0.38 (gift tote 0.31). Its hue is now 22 instead of 25–27, but the compression is at its floor and pushing further flattens the tote.
- Beside the warm room the gift tote can look a touch pinker than the evidence tote, although the numbers are the same.
- The evidence tote is about 4% bigger than the gift tote because of the reframe.
- In 4:2:0 encodes the red's chroma spreads to about 4 px and the peak R varies ±4–6% along the line. The width-averaged colour stays level.
- The gift half is still fairly dark overall (its 90th percentile luma is about 71).
- A split still now takes about 35 s and the clip about 4.5 min.
- `split.py` imports `grade_filter` and `ease_push` from `doc_composite.py`, which another agent is editing.
- Project-wide: the BT.601/BT.709 mismatch shifts every shot. Fixing it at the source would change the whole film, so it is the lead's call.

**Stills**, in `$WORK/r11/evidence/final/`:
- `sheet480_split_before_after.png`
- `sheet480_seam_before_after.png`
- `split_1.00.png`, `split_2.17.png`, `split_2.21.png`, `split_5.50.png` (plus `_480` versions)
- `trace_last.png`, `flash_f23.png`, `cutaway_f0.png`, `cutaway_3.00.png` (plus `_480` versions)
- `seam_zoom_flash_f10_trace_last.png`
- `cutaway_before_after_crop.png`
- `stitches_right_tote_before_after.png`
- `halfmatch_zoom_prev_vs_cut.png`
- `divider_edge_t0_before_after.png`

Reel-10 reference stills are in `$WORK/r11/evidence/before/` (the `r10clip_*.png` files). The measuring scripts are in `$WORK/r11/tools/`.

Memory: following the stored note about checking picture edits enlarged before reporting, I compared the evidence tote's stitches before and after the recolour. That is how I caught the cream thread turning cognac. No labels were added, per the stored no-labels note. Nothing new to save; the encode finding belongs to this project, not to user memory.
