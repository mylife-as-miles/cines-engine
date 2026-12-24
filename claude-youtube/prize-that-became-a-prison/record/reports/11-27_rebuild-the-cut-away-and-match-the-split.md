# Rebuild the cut-away and match the split

*Helper report, 2026-11-27 20:57 UTC*

I've fixed all four review faults, but two of your numbers didn't hold up as given: the hue shift runs the opposite way to −8°, and tA/tB themselves don't quite sit on the seams. Only `gfx/seam.html` and `gfx/split.py` changed, and flash and trace are byte-identical. I made no commit; another session's snapshot (d5f8a32 and the 21:31 merge) has already picked up both files.

**seam.html, the cut-away**
1. **Hidden space:** the pale hatched wedge is gone. The space between leather and lining now shows the ground itself (measured #0c0f14 inside, about #0b0f16), edged by a faint 1 px dashed line (16 %). Nothing is drawn inside it. I used the ground rather than a flat #0b0f16 because the flat fill showed as a slightly lighter panel where the vignette is darker.
2. **Leather:**
   - It is now 42 px thick at rest (was 92), with the lining at 18 px (was 40) and folding at the hinge instead of tilting from the end.
   - The bag's top edge (the left end) is rounded, catches the key light, and has a lit bevel along the cut face's top.
   - The grain is fainter, the sheen along the near top edge is kept, and outlines stay at 15 %.
   - The stitch rows are now 101 stitches of about 12 px, with dark holes at every stitch end, 4.4 × 3.2 px at rest. The four stitches at the fold run in dark channels.
3. **Fit and centre:** `kf`/`of` are now computed from the section's own extents when held open. That gives kf = 0.586 and a view centred on (1441, 540). In the rendered split the held section spans x 1025–1856 (832 px with the drift), leaving 63 px on each side of the right half.

**Frame-1 match** (red-pixel measurement):

| Mode | Target | Measured on frame 1 |
|---|---|---|
| `cutaway` | x 1262–1735, y 380 | hole centres at exactly 1262 / 1735, row centred on y 380.0; red thread x 1263–1733 (end holes cover the last pixel) |
| `cutaway_half` | x 1147–1673, y 424 | red thread x 1148–1671, row centred on y 424.0 |

The overlays show that tA/tB only approximate the real seams. This was already true before my change:
- **Seam slope:** the purses seam runs from (1258, 378) to (1733, 390), so the flat row is about 10 px high at its right end.
- **Trace push:** the edit's trace shot ends pushed in (z ≈ 1.07 in `r7/12_trace.mp4`, about 1.09 at the EDL's 113 frames). Its last frame has the seam at x 1240–1749, about 20 px wider than tA/tB on the left and 14 px on the right.
- **Split rim:** the right tote's rim continues to x ≈ 1740 at y ≈ 430. The row starts on its left corner, but its right end (1673, 424) sits about 6 px above the rim and about 65 px short of its end.

Fixing these means new tA/tB values, or no push at the end of the trace. That's your call.

**split.py**
- **Right-tote grade:** the hue moves 8° toward orange, saturation drops 15 %, and a mid-tone gamma of 2.45 brings the tote's median lightness to the left tote's. It applies before the film grade, through a soft key on the leather's warm hues, so the cold room is unchanged.
  - **Hue sign:** −8° in the usual convention (which I checked against ffmpeg's `hue`) turns salmon pinker, so I used +8°.
  - **Why a key:** grading the whole half to match the tote darkened the room badly.
  - **Saturation:** +12° with no saturation cut would match more closely (ΔE 2.1), if you prefer that over the −15 %.
- **Stills:** `--still` now writes the frame as the film shows it: graded, with the cut-away in the right half after `--cut`.

**Tote colours**, median of each front panel in the graded frame at 2.19 s:

| | Left tote | Right tote | Difference |
|---|---|---|---|
| Before | #402b1f | #58403b (L* 29.4, h 37°) | ΔE 10.9 |
| After | #402b1f | #3f2c25 (L* 20.0, h 46°) | ΔE 3.7 |

At 1.0 s the right tote measures #3f2b25 (ΔE 4.1). It keeps more shading from top to bottom than the left (L* spread 25.6 against 10.3); that comes from the plate's lighting, not the grade.

**Other findings**
- `gfx/README.md` line 13 still says "red-outlined space". I couldn't edit it under the brief.
- The cut-away's contact shadow has never been visible because of how its gradient is scaled. This predates my change and I left it alone.

I checked everything as stills, enlargements and contact sheets; I didn't watch the videos in real-time playback.

All outputs are in `$WORK/cutaway/` (overlays in `match/`, measuring scripts in `tools/`):
- sheet_cutaway.jpg
- sheet_split.jpg
- stills_sheet.jpg
- sheet_split_stills.jpg
- match/full_ends.png
- match/half_overlay_zoom.png
- cutaway.mp4
- split.mp4
