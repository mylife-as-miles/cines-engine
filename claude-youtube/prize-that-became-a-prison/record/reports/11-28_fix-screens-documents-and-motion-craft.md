# Fix screens, documents and motion craft

*Helper report, 2026-11-28 06:00 UTC*

## Report: reel 9 graphics faults fixed (renders in out/gfx/r10/, no commits by me)

I fixed all six faults. Each was measured on reel 9 and again on the new renders, which are in `out/gfx/r10/`: `01_scale.mp4`, `09_email.mp4`, `10_search.mp4`, `14_doc.mp4`, `19_father.mp4`. Frame counts match reel 9 (120, 180, 132, 168, 168).

I made no commits. Your snapshot commits (214e1ff, 9951713, cbb0bb5) already contain my changes. The only uncommitted diff is a comment and a camlog number-format tweak in `doc_composite.py`, which doesn't change any render. I rebuilt both screen textures (`out/gfx/screen/email.mp4` and `search.mp4`); the search content is unchanged. Other agents' files that are modified in the tree (route.html, scale.html, seam.html, split.py) are not mine and I didn't touch them.

### 1. Scale camera jolt
- **Cause:** `start_center` [960,540] at zoom 1.0 lay outside the plate's allowed crop, and the end centre's y (376.6) was outside it at zoom 1.35. The per-frame clamp in `frame()` held the camera on the moving crop edge, then let go at frame 16. Focus_uv, the rack and the plate move were not involved.
- **Fix in code:** `doc_composite.py` now clamps the push's two ends, not its path. The centre then moves on one straight eased line, and the crop's allowed region stays valid all along it. Shots that never hit the clamp render identically; I checked all S1 page shots, including those in `design/edit/shots`, and none of them hit it.
- **Fix in the shot file:** `scale_overweight.json` now gives the real ends: start 1440,810 and `end_offset` [-120, 283.4]. The first and last frames are identical to reel 9 (differences are grain only).
- **Before → after, horizontal velocity at frames 15→16→17:**

| | Reel 9 | New |
|---|---|---|
| Model | +5.84 → +3.62 → −11.52 | −4.74 → −4.62 → −4.51 |
| Measured on video | +3.49 → −11.46 | −5.18 → −5.14 |

- The new curve eases one way only: −6.7 px/frame at the start to −0.12 at frame 112, with no reversal.

### 2. Mail prize line too small
- Zoom is now [1.4, 3.2], 1.83x the old end. `end_offset` is [−98.2, −2.8].
- To fit the bezel sliver as well as a line that wide, I had to change the layout in `screen.html`: the sidebar is narrower (250 → 190 px) and the letter starts 70 px further left.
- **At 6.8 s:** cap height went from 24 px to 45 px. The line used to span 34.4% of the width (x 691–1351); it now spans 64.2% (x 555–1787), with a 132 px right margin. The display's edge sits about 70 px from the left frame edge, with the bezel band beyond it.

### 3. Mail push hitch
- **Cause:** the same clamp as fault 1. The start was clamped in y until 0.46 s, then the centre stopped.
- **Fix:** the endpoint clamp from fault 1. The model's vertical velocity at frames 10→11→12 went from +2.21 → +2.10 → 0.00 to an unbroken ease from +0.66 to +0.04 at landing.
- **On video, at (960,330):** reel 9 drops from +1.19 to −0.22 in one frame (f11→12). The new render has no step; the variation is within ±0.2 px measurement noise.

### 4. Weight flicker in the rolling prize line
- Each phrase is now drawn once at full opacity into its own bitmap. The bitmaps roll up 52 px in 0.45 s through a window with 10 px soft edges, so only position and opacity animate.
- **Measured on the texture, frames 40–61:**
  - Reel 9: the phrase's darkest ink went 29 → 255 → 29, and its thresholded stroke width dipped from 3.07 to 2.65–2.74 px.
  - New: darkest ink stays at 28–30 on every frame, and stroke width stays at 2.9–3.15 px.

### 5. Search result out of focus in the caption band
- I added a new `drift` key: from 3.35 s to 4.55 s the camera eases until the point uv (0.08, 0.556) sits at screen (260, 550). The focus rack now goes to v 0.556 between 3.5 and 4.4 s.
- Results actually load at 3.53 s, not 2.9 s as the review estimated.
- **The title:** its centre moved from y ≈ 980 to y 548, where it holds from frame 110 to 131. My sharpness measure (gradient divided by contrast) went from 0.43 to 2.40.
- Peak drift speed is about 25 px/frame. No frame needed the clamp.

### 6. Highlighter
- **Timing:** a mark still ends at t + dur × lines, so it still lands on its spoken word. Each line's stroke now uses a ramped speed and spends `swipe_frames` (20) crossing the screen. Where a line's start is off frame, the stroke starts earlier, off screen, and enters at speed. This is now the default for all S1 pages, including `design/edit/shots`, because I can't edit those files.

  | Swipe frames | Reel 9 | New |
  |---|---|---|
  | Page 1, first visible to complete | 7 and 8 | 19 and 18 |
  | Page 1, 10%–90% covered | 5 | 13 |
  | Page 2, first visible to complete | 16 | 18 |
  | Page 2, 10%–90% covered | 10 | 13 |

- **Colour:** the default marker reflectance is now [1.0, 1.0, 0.35]. At frame centre the marker went from (173,157,102) to (221,209,133). The grade's 0.55 saturation forced a strongly saturated value before grading.
- **Feather:** the edge is now sized on screen (`marker_feather_px` 0.35, sigma) and antialiased in page space. The dry-edge wobble is slower and smaller (0.06 → 0.035 em), and is now fixed along the line; before, it stretched as the stroke grew.
  - Reel 9: 14.6–19.5 px (10–90%).
  - Composite before encoding: 2.4–2.7 px.
  - Encoded mp4: 2.6–3.7 px, because H.264 stores colour at half resolution.
- **Paper:** a new `page_gain` of 1.6 applies only inside the page area, in linear light, with a shoulder that keeps the warm sheet's red from clipping. Peak luma went from 186–188 to 222–226. The grade function is unchanged.

### New and changed keys in `doc_composite.py`
- New: `drift`, `swipe_frames` (shot or per mark), `marker_feather_px`, `page_gain`.
- `--camlog` now prints the centre, screen velocity, any clamp, and each stroke's timing.
- `marker_mask` was replaced by `stroke_band` and `stroke_mask`; nothing outside this file used it.
- `grade_filter` and `ease_push` are unchanged; `montage.py`, `split.py` and `plate_type.py` import them.
- Stills of the edit's `s1_fee`, `s1_emails` and `s1_gene` render correctly with the new defaults (in the docs folder). I didn't render them as video.

### Still weak
- **Mail push speed:** 1.4 → 3.2 with the standard exponential-out ease starts at about 1.9% zoom per frame, against 0.5% before; most of the move happens in the first 1.75 s. If it reads too fast, start tighter (about 1.7), at the cost of laptop context at the start.
- **Bezel sliver:** it reads mainly as a dark screen edge. The plate's lid glint is only about 25/255. A hinge or keyboard can't be in frame at this zoom without moving the line off centre or into the caption band.
- **Line width and the email layout:** the line spans 64% rather than exactly 60%. The text is a 1500 px texture enlarged about 2.1x, so it's slightly soft at full size but fine at phone size. The narrower layout also shows in the edit's other two uses of the email (02-08 and 05-04).
- **Search hold in the edit:** shot 01-12 uses the piece only to 5.08 s, so the sharp hold lasts about 0.5–0.7 s. The piece itself holds to 5.5 s, so if the cut allows, extend 01-12 by about 0.4 s.
- **Swipe count:** 18–19 frames of visible growth is at or just over the top of the 14–18 range by that measure, and 13 frames by the 10–90% measure. The result depends on which metric the reviewer used.
- **S1 edit shots:** their strokes are now 20 frames, which shortens `s1_emails` from about 29 frames per line.
- **Checking:** everything was checked as stills, frame strips, crops and measurements. Nothing was watched in real-time playback. No labels, no red and no dissolves were added.

Files are in `$WORK/r10/docs/`:
- `phone_email_search_r9_left_r10_right.png`
- `phone_pages_r9_left_r10_right.png`
- `email_r10_still_6.8s.png`
- `crop_email_r10_prizeline_fullsize.png`
- `crop_email_r10_left_bezel_2x.png`
- `email_r10_roll1_frames46-59.png`
- `email_r10_roll2_frames99-112.png`
- `email_r10_frames_0_24_48_96_130_179.png`
- `search_r10_still_4.8s.png`
- `search_r10_frames_70_84_92_100_110_121.png`
- `scale_r10_frames_0_16_17_60_100_119.png`
- `page1_r10_swipe1_every2nd_frame16-36.png`
- `page2_r10_swipe_every2nd_frame28-48.png`
- `cmp_crop4x_page1_marker_edge_r9_top_r10_bottom.png`
- `cmp_crop4x_page2_marker_edge_r9_top_r10_bottom.png`
- `page1_r9_still_5.0s.png`, `page1_r10_still_5.0s.png`
- `page2_r9_still_5.0s.png`, `page2_r10_still_5.0s.png`
- `edit_s1_fee_r10_5.5s.png`, `edit_s1_emails_r10_5.5s.png`, `edit_s1_gene_r10_5.5s.png`

The scale, email and search phone downscales (480x270, reel 9 and new) are there as single files too (`phone_*`).

**Memory used:** the notes on checking edits before reporting, no on-screen labels, no black transitions, and checking the design before removing. Following the last one, I kept the prize line's designed change of wording and reworked it as a roll instead of removing it. Nothing new to save.

Changed files (all under `/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/`):
- `gfx/doc_composite.py`
- `gfx/screen.html`
- `gfx/shots/scale_overweight.json`
- `gfx/shots/screen_email.json`
- `gfx/shots/screen_search.json`
- `gfx/shots/s1_yes.json` (about text only)
- `gfx/shots/s1_father.json` (about text only)
