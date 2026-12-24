# critique:C27:evidence_table

*Helper report, 2026-11-27 15:04 UTC*

## scores

**composition:** 6

**lighting:** 5

**materials:** 5

**set_dressing:** 5

**grounding_scale:** 6

**cast:** 6

**story_read:** 6

**technical:** 6

**pro_level:** False

## verdict

C27: evidence_table at b5233b2, judged on the purses master (2560x1440) and the new seam macro (1280x720). The tracking is excellent and the red line sits on the thread. The plates under it are not finished, so the stage stays below pro level.

What I reviewed: every JPEG in frames/graded/evidence_table/, the raw purses.png and seam.png, both .seam.json tracks, and out/gfx/cut/purses_trace.png and seam_trace.png. I measured all of them with numpy. overhead, push, laptop and passport are still the 04:54 renders, and page, pair and screen are unchanged since r8, so only purses and seam are new.

What works:
- The red trace is drawn exactly from the tracks. At 1920 the centre offset is a mean of 0.02 px on the master and 0.00 px on the macro, with p5-p95 within about ±0.2 px.
- No visible sample is missing red, and no occluded sample has any red.
- The track sits on the physical dashes in the raw frames. The dash centres are a median 0.43 px (master) and 0.78 px (macro) above the track, well inside the 2-native-pixel line.
- The breaks match the tabs to a pixel:
  - master: red stops at 1834.7-1872.0 and 2110.7-2146.7
  - macro: red stops at 234.0-334.7 and 1049.3-1150.7
- The three bags match inspection_room `handbags` in order and side (shoulder, satchel, tote), so the Ch 04 split frame will read as the same evidence.

What fails:

1. Two stitch rows on the tote, and the red rides the fainter one.
   - The tote GLB's baked lip stitching is still there: a beaded or checker row about 16-18 native px above the trace on the macro and about 5 px above it on the master. The same row runs down the tote's right edge.
   - Its local contrast is equal to or higher than the physical dashes. Left of the left tab, raw high-pass std is 10.2 against 3.8 for the dashes; graded it is 5.0 against 3.0.
   - On the macro its texels are magnified into a blocky checkerboard.
   - So the claim 'both plates show only the physical stitching' is not true. A viewer can read the red line as running below the seam.
   - The new thread is also dark tobacco, while the tab and side stitching baked into the texture is cream. That is two threads on one bag.

2. A dark kinked scratch on the macro leather.
   - It sits at x 570-590, y 352-395, starts right at the hem under the trace, and drops to raw 7 on a median of 30.
   - A fainter diagonal and a short horizontal dash sit near x 680-705, y 410.
   - It reads like a hair or a hand-drawn '7', on the path the eye follows. It is letter-like and must go.

3. The macro is too dark, and too small, to carry the full Chapter 3 trace.
   - Graded p99 is 44/255, 33% of pixels are below 8, and the leather has no highlight.
   - It is rendered at half the master's resolution, so it is upscaled 1.5x for a 1920 delivery.
   - The dashes are only 6-9 levels deep.

4. The purses master still has the r8 lighting problems.
   - The lamp's cone_haze (density 0.055) shows as a grey bank on the left third: raw median 46 above the shoulder bag, against 0 above the satchel. It veils the burgundy bag.
   - The empty foreground wood at lower left (raw median 70) is brighter than any bag body (tote 51).
   - The receipt is the brightest large surface (graded median 64, p99.5 133, against the tote's 42 and 97).
   - The satchel's generated clasp is crumpled foil, and it holds the frame's brightest pixel (247), dead centre.

Craft bar: the leather and the brass handle rings of the master would sit near the koi-pond stills. The doubled stitch row, the scratch, the lumpy clasp and the haze veil would not.

## answers

1. The three bags against the script.

Neither SCRIPT_V2.md nor the PDF gives a number. They say 'designer handbags' and 'designer purses' (plural), so three is an illustrative choice. That is acceptable, because nothing on screen counts them aloud.

What three gets right:
- It matches inspection_room `handbags` in order and screen side (burgundy shoulder bag left, black satchel centre, cognac tote right).
- So the Ch 04 split frame (purses left, handbags right) reads as the same evidence.
- The tote is the one the trace is on, and the one Dawn holds in hotel_room `accept`.

Three script problems:
- (a) The burgundy bag sits inside the lamp's cone_haze. It reads as a milky mauve ghost (graded p5 6, median 37, under a raw 46 veil), so the row reads as two bags and a shadow. Fix 3.
- (b) At 1:04 the cold open cuts from evidence_table `purses` to void_stage `bags` 'match cut on the bags'. But void_stage `bags` shows the suitcase and the duffel, at about 38% and 60% of the frame, not the handbags at about 23%, 50% and 77%. Nothing is shared, so this is not a match cut. Either cut from the tote's position into the suitcase's (align the tote and the suitcase in the frame), or change the edit to cut on something that is in both frames.
- (c) The receipt the script asks for is there and blank, but it is the brightest large thing in frame (fix 4).

2. Light across the cut.

The raw frames agree in shape. On matched hem bands (macro x mapped to master by the tab edges: scale 2.952, residual about 1.4 px), macro against master raw:

| Band | Macro | Master |
| --- | --- | --- |
| Left of the left tab | 42 | 47 |
| Between the tabs | 29 | 34 |
| Right of the right tab | 20 | 25 |
| Handle shadow | 2 | 3 |

- The falloff is the same, from the lamp on the left, and the handle shadows fall to the right on both.
- But the macro is uniformly about 85% of the master in display value, about half a stop in linear. That is mostly the exposure difference (seam -1.4 against purses -1.0).
- Your 36.25 and 34.89 agree with my centre band.

The graded frames differ at the ends:

| Band | Macro | Master |
| --- | --- | --- |
| Between the tabs | 32 | 29 |
| Left end | 25 | 42 |
| Right end | 11 | 18.5 |

- The centre matches. The ends do not, because the fixed grade's vignette lands on the macro's frame edges, while those points sit near the master's centre.
- So on the cut the tote's left end drops about 40% in value, and the macro reads murkier overall (graded p99 44 against 86 on the master).
- Fix: set the seam exposure to -1.0 to match purses, and reframe so the hem's ends are not at the frame edges (fix 2).

3. The stitch path on both sides of the tabs.

- On the thread: yes. The trace centre at 1920 matches the track (mean 0.02 / 0.00 px). The physical dash centres in the raw frames sit 0.43 px (master) and 0.78 px (macro, p10-p90 0.10-1.17 px) above the track, inside the 2-native-pixel line. It is neither above nor below the physical stitching.
- Breaks: clean on both plates. No red falls in any occluded sample, no visible sample lacks red, and the gaps match the handle edges.
- After each tab the line crosses the handle's cast shadow (macro x 335-450 and 1150-1230, raw 2-8), where no stitch is visible, so the red briefly floats over black. That is physically right (the hem continues), but the dashes vanish there.
- The real problem is the second, baked stitch row 16-18 px above (macro) and 5 px above (master). It is as contrasty as the dashes or more, so the red reads as running under 'the' seam. The tabs' cream stitching also does not match the dark hem thread.

4. Is the macro clear enough to carry the trace?

- For the 1 s cold-open flash: yes. The red is the only saturated thing in a dark brown frame and will read. (In the cold open the flash is on the purses master per v2, where it reads as a thin red line along the tote's rim: also fine.)
- For the full Chapter 3 trace: not yet, for four reasons:
  - The frame is very low key (p99 44, 33% below 8) and the leather has no highlight to model it.
  - It is rendered at 1280x720, so it is upscaled 1.5x for 1920 and 3x for 4K. The dashes are only 6-9 levels deep.
  - The doubled stitch row confuses which line is the seam.
  - A letter-like black scratch sits right under the line at x 570-590.
- Fix 1, then render at 2560x1440 with the exposure and focus changes in fix 2, and it will carry the trace.

## fixes

- **priority:** 1
  
  **camera:** seam
  
  #### problem
  
  There are two stitch rows on the tote's lip:
  - The GLB's baked stitching (a beaded or checker row) sits about 16-18 native px above the physical 'tote front hem' on the macro and about 5 px above it on the purses master. It also runs down the tote's right edge.
  - Its local contrast is equal to or higher than the physical dashes. Left of the left tab, raw high-pass std is 10.2 against 3.8; graded it is 5.0 against 3.0.
  - So the red trace reads as running below 'the' seam.
  - The physical thread is dark tobacco, while the tab and side stitching baked into the texture is cream: two threads on one bag.
  
  #### fix
  
  Pick one of these two:
  
  A (preferred). Remove the baked lip row with the same mechanism that removed the maker's plate.
  1. In noir-kit/props.py, call _retouch_tote_textures(holder, box, dx) on the UV-space box covering the front lip's stitch row (find it by sampling the tote's colour texture along the front top edge), with dx along the row, so colour, roughness and normal are all painted from the plain leather just below.
  2. Do this inside tote_topstitch() or straight after props.load('handbag-tote') in bags(), only when the physical hem is built.
  3. Recolour the hem thread to match the tabs' baked stitching. Sample the tab stitch colour in the raw plate and set sk.mat('tobacco saddle thread', ...) to about (0.42, 0.33, 0.22) with roughness 0.8, so the hem is the same cream thread as the tabs.
  
  B. Keep the baked row and move the physical hem onto it. In tote_topstitch(), raise z = 0.246 + ... until the projected dashes coincide with the baked row (measure on a test render), give the thread the cream colour, and re-export both tracks.
  
  Target on the raw macro: within ±20 px of the track, only one stitch row has high-pass std above 3, and the hem and tab threads match within 10% in value.
- **priority:** 1
  
  **camera:** seam
  
  #### problem
  
  There is a dark kinked scratch on the tote's front at macro x 570-590, y 352-395:
  - It drops to raw 7 on a leather median of 30.
  - A fainter diagonal and a short horizontal dash sit near x 680-705, y 410.
  - It starts right at the hem, under the red trace, and reads as a hair or a hand-drawn '7'/'Z'. That is letter-like and on the exact path the eye follows.
  
  #### fix
  
  1. Find the UV of macro pixel (580, 375): ray-cast from the seam camera through that pixel onto the tote mesh and read the hit face's UV.
  2. Paint the mark out with _retouch_tote_textures(holder, (u0, v0, u1, v1), dx, feather=8), using a box of about 40x60 texels around it, and the same for the dash near (692, 410).
  3. Target on the raw seam plate: in x 540-720, y 345-430, no pixel more than 6 levels below its 15 px local median.
- **priority:** 2
  
  **camera:** seam
  
  #### problem
  
  The macro is too dark and too small to carry the full Chapter 3 trace, and the light jumps across the cut:
  - Graded p99 is 44, and 33% of pixels are below 8.
  - In raw it is uniformly about 85% of the master (exposure -1.4 against -1.0).
  - After the fixed grade's vignette, the hem's left end grades 25 against 42 on the master, and the right end 11 against 18.5.
  - It is rendered at 1280x720 and upscaled for delivery.
  - The hem's left end at 0.364 m gets about 2.4 px CoC at 1280 (about 4.8 px at 2560), because focus is at 0.3727 m and f/4.5.
  
  #### fix
  
  In CAMERAS['seam']:
  1. Set exposure=-1.0 (the same as purses) and add final_res=(2560, 1440).
  2. Focus at about 0.368 m along the camera's forward axis on the hem, at fstop=6.3. Do not move fx_tote_edge, because purses uses it. Instead add empty('fx_seam_mid', ...) at a hem point about 0.368 m from the camera, set focus='fx_seam_mid', and check that the CoC at the hem ends is 2 px or less at 2560.
  3. Optionally widen the lens from 63 to about 52 and re-aim so the tote's left front corner is in frame and the tabs sit near 30% and 75% of the width. The trace then has a start, and its ends are out of the vignette.
  4. Give the lip one glancing highlight from the lamp's side, so the thread crowns catch light: for this camera only, a small warm area light (about 0.15 x 0.05 m, WARM colour), low on the left at about 20 degrees grazing along the hem. Keep it motivated by the lamp direction.
  5. Re-export seam.seam.json.
  
  Targets on the graded frame:
  - the between-tab band within ±3 levels of the master's
  - frame p99 70 or more
  - dash depth 12 or more levels
- **priority:** 2
  
  **camera:** purses
  
  #### problem
  
  The lamp's cone_haze (built with the lamp at density 0.055) shows as a grey bank over the left third of the master:
  - raw median 46 above the shoulder bag, against 0 above the satchel
  - graded 26 against 6
  It veils the burgundy bag into a milky mauve ghost (graded p5 6, median 37), so the row reads as two bags and a shadow. This is the r8 issue, still present.
  
  #### fix
  
  In apply_camera, next to line 842, also hide the lamp's haze for this camera: bpy.data.objects['cone_haze'].hide_render = plate or name in ('purses', 'seam'). Keep the room volume at 0.006 for purses, or lower it to 0.003.
  
  Target on raw purses.png: the box x 60-300, y 300-700 has a median of 12 or less, and the shoulder bag's graded p5 is 10 or less, with its burgundy hue still reading.
- **priority:** 3
  
  **camera:** purses
  
  #### problem
  
  The lamp pool lands on empty foreground wood and on the receipt, not the bags:
  - The table front-left (x 100-700, y 1150-1400) is raw median 70, brighter than the tote body (51).
  - The receipt is the brightest large surface: graded median 64 and p99.5 133, against the tote's 42 and 97.
  - The eye goes to the bottom-left corner and to a blank slip.
  
  #### fix
  
  1. Narrow SPOT['ch04'] from (90.0, 0.55) to about (76.0, 0.6) and tilt the lamp's aim up about 6 degrees for ch04, so the cone's lower edge falls off before the front of the table. Alternatively add a black card (a sk.box with holdout or black emission, hidden from camera) under the shade's front lip.
  2. Move RECEIPT_C4 back into the falloff, for example (0.20, -0.40, 73.0), and drop the thermal paper's base value to about 0.6 for this beat only.
  3. Targets: table front-left raw median 0.7 or less of the tote body, and receipt graded median no more than the tote median + 10.
- **priority:** 3
  
  **camera:** purses
  
  #### problem
  
  The black satchel's gold clasp is a crumpled generated mesh, like foil. It holds the frame's brightest pixel (graded 247 at about x 1259, y 843), dead centre between the two story bags.
  
  #### fix
  
  In bags(), after loading handbag-satchel:
  1. Hide the clasp's faces (vertex group by position, or delete faces inside its bounding box).
  2. Build a clean turn-lock from sk.box: a plate about 0.034 x 0.006 x 0.040 with bevel 0.0015, and a tongue about 0.012 x 0.008 x 0.018. Use a brushed brass material: base (0.55, 0.42, 0.2), metallic 1, roughness 0.38.
  3. Alternatively, just raise that brass material's roughness by 0.25.
  4. Target: frame max at or below graded 200, and no lumpy specular.
- **priority:** 3
  
  **camera:** overhead
  
  #### problem
  
  overhead, push, laptop and passport are still the 04:54 renders. r8's issues stand:
  - overhead has 27.8% of graded pixels below 8 and a passport that reads as a slate tile
  - push has 55.7% below 8
  The stage score cannot move past these.
  
  #### fix
  
  Re-render overhead, push, laptop and passport from HEAD at 1280x720 / spp 64 (or the 2560 masters), and regrade with A fixed.
  
  Target: overhead under 5% of graded pixels below 8. If its far wood still grades under 8, add a warm 0.6 x 0.4 m area light at (0.35, 0.15), 1 m above the table.
