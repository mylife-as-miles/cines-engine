# Stitch Test: the look

Hand embroidery on warm linen, stitched in code. Three style frames and a 10 s ident, made by the Look agent from the team's kits. The reference is Bea Lema's *El Cuerpo de Cristo*. We take its style only; every character, set and word here is ours.

| Deliverable | Path |
| --- | --- |
| The page (all modes) | `src/SF_stitch.html` |
| Style frames | `frames/SF_stitch_1.png` (title card), `_2.png` (kitchen), `_3.png` (garden path) |
| Ident, silent | `out/stitch_ident_test.mp4`: 1920×1080, 24 fps, H.264 High, 240 frames, 10.0 s |
| Ident with sound | `out/stitch_ident_test_sound.mp4`: the same picture, with `audio/ident_mix.wav` as AAC 256k (−14.0 LUFS, −2.0 dBFS peak) |
| Contact sheet | `frames/SHEET_ident.jpg`: one frame every 0.5 s |

## What defines the look

- **Linen everywhere.** The engine's plain weave is tuned whiter and brighter than its default: `[243, 239, 227]`, with a 0.045 vignette. Next to the reference poster, the default read as beige at 480 px. The weave shows at full size, and large areas of bare linen are left on purpose.
- **Satin fills with one thread direction per shape.** Walls and dresses run vertical, skies horizontal, a roof steep. Each thread has a dark edge and a lighter core. The ends are uneven where they meet the outline. Clothes and curtains use striped satin in alternating thread colours.
- **Black backstitch outlines, laid twice.** The ident draws the outline, then fills the shape, then re-lays the outline on top, so the satin and the line overlap unevenly the way real work does.
- **Nothing is ruler-straight.** Every set shape is subdivided and pushed by a smooth wobble field of about ±2 px. Because the field depends on position, a fill and its outline bend together. The title's satin columns wobble too.
- **Plants in open stitches.** Stems are stem stitch, leaves are lazy daisies, flowers are lazy-daisy rings round a French knot, and grass is straight-stitch tufts. Tree crowns are sprays of fern stitch with French-knot fruit on a satin trunk. They are deliberately not the reference's outlined trunk with bark lines.
- **Small details** are running stitch (ground, smoke, roof tiles, floorboards), cross-stitch (the tablecloth border) and French knots (eyes, knobs, buds).
- **A small, warm palette:** brick `#a53c30`, wine `#7f2b2b`, rose `#dc8885`, blush `#eeb3a8`, mustard `#d9a52c`, straw `#ecc95e`, leaf `#5f9a5d`, moss `#3e7650`, ink `#221d1d` and cream `#f7f0e2`, with sky `#8fb3cc` now and then. Each hue has a light and a dark thread, and nothing else.
- **Lettering.** The big title is my own lowercase single-stroke skeletons (x-height 140 px), stitched as satin columns with threads crossing the stroke and slanted 18°. Captions use the engine's thread font in backstitch.
- **Motion is stop-motion.** Everything holds on a 12 fps clock inside the 24 fps file. Each 12 fps step re-lays every stitch: 40% of the satin pixels change per step, and each pair of 24 fps frames is identical. The linen never changes: 0 pixels differ between 0.1 s and 9.9 s. The walk is 4 held drawings and the wave 2. In the ident, a small steel needle with its thread leads whatever is being stitched.

## How it is built

`src/SF_stitch.html` follows the `canvas_render.js` contract: canvas `#c` 1920×1080, `window.draw(mode, t)` and `window.READY`. The modes are `sf1`, `sf2`, `sf3` and `ident`. For `tools/shoot.js`, open the page as `?mode=sf2` and it sets `FRAME_READY`.

- **Kits.** The page loads `kit/stitch.js`, `kit/stitch_people.js` and `kit/stitch_world.js` in order.
  - Every stitch goes through one adapter, `E`, which calls `STITCH`: satin, stripes, column, back, stem, running, frenchKnot, lazyDaisy, daisy, fern, straight and text.
  - Figures are `SPEOPLE`: Mira walking and waving, Mira and Elsa seated with cups, Joe walking.
  - `SWORLD` supplies the bushes, tulips, clock and potted fern.
  - If a kit is missing, a stand-in layer in the page (`LS`: its own fabric, satin, stitches and figures) draws instead, so the page never breaks.
- **Scenes are lists of ops.** Each op is `{k, id, t0, t1, ...}`. In `ident` mode, an op's progress runs from t0 to t1 on the 12 fps clock.
  - A line stitch is drawn along a shortened path.
  - A fill is revealed thread by thread by a clip that sweeps across its threads.
  - A letter is stitched stroke by stroke.
  - Ids are namespaced per scene (`T:`, `K:`, `G:`). The seed is a hash of the id, so a shape keeps its thread layout and only the jitter boils.
- **Speed.** A finished, still fill is drawn through `STITCH.cached(..., cycle 4)`. A frame takes 10–170 ms to draw (`sf2` 170–210 ms, because the seated figures are not cached). The full ident renders in 66 s.
- **The walk** is stride-locked: x = x0 + `SPEOPLE.stride('mira', 'walk', 0.9)` × phase (188 px per cycle), with each drawing held 2 steps. The entry time is solved so she arrives at 6.3 s.
- **Render commands:**
  - Stills: `node .claude/skills/cines-engine/scripts/canvas_render.js src/SF_stitch.html stills <dir> sf1:0 sf2:0 sf3:0`
  - Ident: `... seq ident 0 10 out/stitch_ident_test.mp4`
  - Sheet: `contact_sheet.py out/stitch_ident_test.mp4 frames/SHEET_ident.jpg 0.02 0.52 ... 9.52 --cols 5 --width 384`
  - Mux: `ffmpeg -i out/stitch_ident_test.mp4 -i audio/ident_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k out/stitch_ident_test_sound.mp4`

## The ident: cut and beat times (for Sound)

**One continuous shot, 0.00–10.00 s, with no cuts.** The fabric is still throughout.

The times below are the script's t0–t1. An event is first seen on the next 12 fps step (3.60 → 3.667). For frame-exact values, `tools/ident_beats.py` reads this page and writes `audio/ident_beats.json`.

| t (s) | What happens | Sound idea |
| --- | --- | --- |
| 0.00–0.50 | Bare linen | Room tone |
| 0.50–1.50 | Ground line: mustard running stitch, left to right across the frame. A rose row follows, 0.80–1.80. | Thread pulls, panned with x |
| 0.60–1.95 | House outlines in backstitch, led by the needle: wall 0.60, roof 0.90, chimney 1.20, door 1.35, window 1.55. Tree trunk outline 1.00–1.60, limbs 1.30–2.00, grass tufts 1.50–2.10. | Needle pierce and pull |
| 2.00–3.20 | Satin fills: chimney 2.00, roof 2.10–2.80, wall 2.30–3.00, trunk 2.50–2.90, door 2.70–3.10, window 2.90–3.20. Outlines re-laid on top. | Dense satin hush |
| 3.00–3.60 | Roof tiles 3.00–3.44; window bars and the door knob (a knot) at 3.20; window box and its flower knots 3.30–3.60 | Small pops on the knots |
| 3.00–4.58 | Tree foliage: 70 fern sprigs, one every 0.02 s. Smoke 3.50–4.20, cloud 4.00–4.70, ground flowers 4.20–4.80, fruit knots 4.30–4.60. | Light rustle; knots |
| 1.80–6.30 | **The walk.** Mira enters at the left edge (x −110) and walks right. Footfalls every 1/3 s on alternate feet: 1.83, 2.17, 2.50, 2.83, 3.17, 3.50, 3.83, 4.17, 4.50, 4.83, 5.17, 5.50, 5.83, 6.17. She stops by the house at 6.33 and stands. | Soft steps on the beat |
| 3.60–6.25 | **The title**, letter by letter, each over 0.32 s with the needle. "small": 3.60, 3.80, 4.00, 4.20, 4.40. "stories": 4.65, 4.85, 5.05, 5.25, 5.45 (dot about 5.77), 5.65, 5.85. Done at 6.25. | One stitch-run per letter; the musical phrase lands here |
| 6.50–10.00 | **The wave**: 2 drawings, alternating every 0.25 s (6.50, 6.75, 7.00 … 9.75) | — |
| 6.20–7.10 | The flower sprig grows: stem 6.20, side stems 6.32 and 6.44, leaves 6.56, flowers 6.68–6.98, buds 6.80–7.10 | Tiny bright plucks |
| 7.00–8.00 | Caption "little films, stitched by hand", backstitched left to right with the needle | Fine stitching |
| 8.30, 8.45 | Two birds appear | Two chirps |
| 8.50–10.00 | Hold: only the boil and the wave | Final chord, ring out |

## Looked at, and fixed

I compared each frame at full size and at 480 px wide with `reference_poster.jpg`, `reference_detail.jpg` and `reference_frame_03.jpg`. Rounds of fixes:

1. **Threads read as straw** (hard dark gaps between threads), and the column shadows showed as grey bands. I softened the gaps and switched to the engine's satin.
2. **The linen was beige-grey, about 8 levels too dark.** I raised the tone and halved the vignette.
3. **Figures and the house were too small to read at 480 px.** The kitchen is now at scale 2.05, Joe at 1.42, Mira at 0.9, and the house 15% larger.
4. **The trees looked digital.** Satin lollipop and blob crowns became fern-stitch crowns. The first fan of thick limbs read as coral, so the crown became a radial spray.
5. **Shapes were ruler-straight.** I added the hand wobble.
6. **Outlines were thin.** House and room outlines went from 3.4 to about 4 px.
7. **Smaller fixes.** The i-dot was a huge knot (now a small satin disc). Mira's waving arm hit the roof (she now faces left, the title moved up 30 px). Mask-cache ids collided between scenes (now namespaced).

## What to improve next

- **Puff.** The reference's satin is raised and soft: shaded at the shape's edge, slightly fuzzy. Ours is flatter, and at 480 px the fills go smooth. A per-shape raised shadow and a lighter crown in `STITCH.satin` would carry the thread at small sizes.
- **Density.** The reference fills its fabric with small motifs, and ours is airier. A next pass could scatter more small stitched things (cross-stitch stars, knots, little framed pictures) without crowding the figures.
- **Faces.** The reference leaves faces as bare linen inside a black outline. `SPEOPLE` satin-fills skin. Try a linen-face option for some scenes.
- **Trees** still lean a little towards conifer. Mix lazy-daisy leaf clusters into the fern sprays.
- **Speed.** Cache the seated figures and `SWORLD` props per step (cycle 4), to get every frame under 150 ms.
- **Walk pace.** It is brisk at 6 drawings a second. For quieter scenes, hold each drawing 3 steps, still stride-locked.
- **Lettering.** Move the title skeletons into the engine's font as a rounded lowercase face, so the whole team shares them. In `STITCH.text`, the satin 'a' reads as a 'd' at large sizes, and the i-dot is an oversized knot.
- **Originality checks for the kits.** `SWORLD.tree` (outlined pink trunk, bark lines, knot hole, fern fronds) and the kitchen's radiating dashed floor sit close to the reference's tree and poster floor. I did not use them. They could be varied.
