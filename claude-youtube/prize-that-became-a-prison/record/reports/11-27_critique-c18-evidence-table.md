# critique:C18:evidence_table

*Helper report, 2026-11-27 09:23 UTC*

## scores

**composition:** 6

**lighting:** 6

**materials:** 5

**set_dressing:** 5

**grounding_scale:** 6

**cast:** 6

**story_read:** 6

**technical:** 6

**pro_level:** False

## verdict

C18, evidence_table at 75c2212. The page camera is now a usable compositing plate. The stage as a whole is not at pro level, because only page was re-rendered.

The page plate: all three P1s from r5 are fixed, and I measured each one.

(1) Cushion shading is gone.
- On the raw frame, luma 3 mm inside each edge is 0.981 to 1.012 of luma 20 mm inside. Head averages 0.993, right 0.985, foot 0.994, left 1.008.
- The paper has no dark rim. The far right edge now has a faint contact shadow on the wood instead: raw about 38-40 within 0.6-2 mm of the edge, against 49 at 8 mm out.
- All four corners are sharp points.

(2) The bulb glint is gone.
- The wood around the pen grades about 30-32 and is matt.
- The brightest non-paper area in frame is now the highlighter itself (80 px block mean, raw 118). Wood p99 grades about 70.

(3) The paper is warm again.
- Graded centre is 184.8/181.1/178.0. The sheet averages R-B +8.4 and G-B +3.8.
- Graded luma on the sheet runs 142 to 184 (p1 to p99): a gentle falloff from left of centre toward the head-right corner.
- Paper texture is essentially nil (raw high-pass std 0.51), which is right for a plate.

The geometry is good:
- The sheet turn is now 14-17 degrees on screen.
- Margins are 10% at the top and 8% at the bottom.
- The paper-to-wood contrast is at least 2.7:1 on every side.

What still keeps the page frame below fern:
- The highlighter grades as a pastel khaki tube (hue 43 degrees, saturation 0.20-0.26). It reads as a glue stick, not a fluorescent marker. It is chunky and toy-like, with no chisel tip and no clip, and it is the second brightest object in frame.
- The wood still reads as procedural. The grain is a repeating sinuous band. White diagonal scratches remain below and right of the sheet's foot. The plank end-joint at the top left, with its rounded, light-catching bevels, reads as laminate decking.
- The pen-sheet-highlighter layout is a symmetric stock-mockup composition.
- No depth of field data ships with the pins. The head edge measures 2.5-2.9 px (10-90%) against 1.5-1.9 px at the foot.

The rest of the stage has not moved since r5:
- pair.jpg is still the 08:00 render made before d25cd94. Both sheets still have cushioned, dark-rimmed edges and dark rounded foot-right corners. The lamp-base arc still shows at the top left.
- screen.jpg is still 1280x720.
- overhead, push, laptop, purses and passport are the 06:14 round-4 renders.
  - Overhead has 25.8% of graded pixels below 8, and board-tone steps read as rectangular patches in the dark.
  - Purses still has the ring crescent and the haze bank on the burgundy bag.
- Against the koi-pond stills' surface craft, the wood and paper here are still flat CG.

One good plate does not lift a stage whose other seven frames are stale. Two of those are broken plates (pair and screen).

## answers

1. Score evidence_table at 75c2212: see the scores. Only page.jpg/page.png changed in this commit. Pair and screen are the 08:00 renders, and the five story cameras are the 06:14 round-4 renders. I scored what is published, not the code.

2. Tracking: I verified the single-page pins independently.

Method:
- Sampled 120 luma profiles across each edge of the raw page.png, bilinear at 0.1 px steps.
- Took the half-maximum crossing between paper (20-40 px inside) and wood (20-40 px outside).
- Fitted a line to each edge (residual RMS 0.06-0.11 px, max 0.37 px) and intersected neighbouring lines.

Visible corners against the JSON pins (top-left pixel-edge origin):

| Corner | Visible corner (px) | JSON pin (px) | Distance |
| --- | --- | --- | --- |
| Top left | 1088.01, 149.36 | 1088.515, 150.501 | 1.25 px |
| Top right | 1815.07, 336.40 | 1814.544, 336.860 | 0.70 px |
| Bottom right | 1512.01, 1320.14 | 1512.010, 1319.701 | 0.44 px |
| Bottom left | 676.97, 1065.37 | 677.293, 1065.108 | 0.42 px |

- Your "within 1.27 px" holds; the worst is 1.25 px at the top left.
- Every visible edge sits outside the pinned quad, by 0.78 px at the head, 0.25 px on the right, 0.39 px at the foot and 0.56 px on the left.
- A page pinned exactly to the JSON will leave a sub-pixel to 1 px sliver of blank paper. It is worst along the head, where the blank paper is brightest against the wood. Dilate the pinned page by 1 px, or pin to the corners above (fix 4).
- It is a still, so tracking means a static pin. Any 2D push added in post must apply the same transform to the pins.

3. Graded centre RGB 185/181/178: confirmed, 184.8/181.1/178.0 (10x10 px at the homography centre, 1280, 679).
- Raw there is 202/184/161.
- The warmth survives the grade at R-B +7 at the centre and +8.4 over the sheet. It is slightly warm, as the brief asks.
- The peak is about 184 (72% of white). That is dim for a fern document insert but right for this noir grade.

4. 3 mm edge samples within 1.5% of the 20 mm samples: true on average, not at every sample.

On the raw frame (9 stations per edge, ratio of 3 mm to 20 mm):

| Edge | Range | Mean |
| --- | --- | --- |
| Head | 0.985-0.998 | 0.993 |
| Right | 0.981-0.988 | 0.985 |
| Foot | 0.990-0.998 | 0.994 |
| Left | 1.001-1.012 | 1.008 |

- The worst single sample is 1.9% darker, on the right edge. That is far inside the 5% target, so I pass it.
- At 1 mm and 0.5 mm the worst samples are 0.979 and 0.961. The 0.5 mm sample is 1.7 px from the edge and inside the edge's own defocus.
- On the graded frame, the 3 mm/20 mm ratio is 0.954-0.992. That drop comes from the vignette and the lamp falloff and belongs in the comp.

5. The r5 P1s:

- Cushion shading: fixed.
  - document_plates() now sets use_smooth = False on each sheet.
  - plate_paper has no edge_tone.
  - There is no dark rim and no rounded corner.
  - The far edges get a faint contact shadow on the wood: raw 38-40 within 0.6-2 mm of the edge against 49 at 8 mm out.
- Bulb glint by the pen: fixed.
  - visible_glossy is off on lamp_spot, lamp_glow and lamp_bulb, specular_factor is 0, and the table uses plate_wood at roughness 0.63.
  - The wood by the pen grades about 30.
  - Wood beside the lit left edge is raw 64 against paper at 190 (3:1).
- Grade turning the paper neutral: fixed. The centre grades R-B +7, G-B +3.

The lamp-base arc is also gone from page, and the sheet turn is now -18 degrees (text at 14-17 degrees on screen).

6. Still open on page:
- The highlighter reads khaki: graded mean 86/80/64, peak 162/153/130, hue 43 degrees, saturation 0.20-0.26.
- The wood has its scratches, end-joint and repeating grain.
- The corners JSON carries no focus or depth data. The head edge is 2.5-2.9 px (10-90%) against 1.5-1.9 px at the foot, so a pinned page needs about 1 px more blur at the head.
- The top-right frame corner grades 7/6/7, just under video black. 0.23% of pixels are below 8 in all three channels.
- page_foot exists in code (loc (0.03, -0.306, TOP+0.346), f/8) but has not been published.

7. Pair, screen and page_foot (still rendering):
- Nothing new is published for pair, so it still fails on the old build: cushioned sheet edges, dark rounded foot-right corners and the lamp-base arc. The code at HEAD addresses all three and places the pen at (-0.21, 0.02, 80), clear of document_left's edge at x of about -0.169. Re-measure it the same way once it lands.
- screen.png is still 1280x720, though CAMERAS['screen'] now asks for 2560.

## fixes

- **priority:** 1
  
  **camera:** pair
  
  #### problem
  
  The published pair plate (08:00, before d25cd94) still has the old sheet build:
  - Both sheets darken over their last 12-15 mm on the right and foot edges.
  - The foot-right corners are dark and rounded.
  - The lamp-base double arc shows at the top left.
  - 1.7% of graded pixels are below 8.
  As published it cannot carry a pinned page.
  
  #### fix
  
  Publish the pair render from HEAD at 2560x1440 with a fresh pair.corners.json. HEAD already has use_smooth=False, plate_paper without edge_tone, the lamp meshes hidden from camera for beat 'plate', and the pen at (-0.21, 0.02, 80).
  
  Then run the same checks as page:
  - Luma 3 mm inside each edge of both sheets within 3% of luma 20 mm inside.
  - No prop inside either pinned quad.
  - Each visible corner within 1.5 px of its pin.
  - Graded sheet centres R-B +6 to +10.
- **priority:** 2
  
  **camera:** page
  
  #### problem
  
  The document_highlighter reads as a pastel khaki glue stick, not a fluorescent marker:
  - Graded body mean 86/80/64, peak 162/153/130: hue 43 degrees, saturation 0.20-0.26.
  - The 'yellow document marker' plastic (0.80, 0.60, 0.035) is desaturated by grade A's 0.55 saturation.
  - pp.highlighter is a 16 mm oval tube with a rounded end, no chisel tip and no clip, so it reads as a toy.
  - It is the brightest non-paper object in frame and pulls the eye off the sheet.
  
  #### fix
  
  Either drop it from the page camera (show=('page sheet', 'document tools')), or rebuild it as a real highlighter.
  
  To rebuild:
  1. Material: base (0.95, 0.86, 0.02), roughness 0.6. Add an emission of the same colour at strength 0.25-0.35 to stand in for fluorescence; it survives the grade where plain albedo does not.
  2. Geometry, in a page-only builder (do not change pp.highlighter for other cameras):
     - Reduce r from 0.0082 to 0.0062.
     - Replace the rounded tail with a flat end cap.
     - Add a 6 mm wedge chisel nib, visible under the cap's open end, or leave the cap off and lay it beside the marker.
     - Add a 2 mm x 30 mm clip on the cap.
  3. Target on the graded frame: body hue 52-58 degrees, saturation at least 0.45, peak luma no higher than about 0.8 of the paper beside it.
- **priority:** 2
  
  **camera:** page
  
  #### problem
  
  The plate_wood still reads as procedural:
  - One repeating sinuous grain band runs across every board.
  - White diagonal scratches remain below and right of the sheet's foot (about x 900-1200, y 1060-1240 at 2560).
  - The board end-joint at the top left (x about 460-490, y 0-680) has rounded, light-catching bevels and reads as laminate decking.
  - A broad dark grain sweep along the bottom edge (x 1450-2100, y 1340-1440) reads like the shadow of an off-frame object.
  
  #### fix
  
  1. In materials(), set plate_wood scratches=0.5 to 0.15.
  2. In worn_wood (a plate-only variant, or a new argument), cut the ring-band contrast for the plate by about 30% and add a fine pore noise (Noise scale about 400 on object x, y*8, multiplying base colour by 0.92-1.0), so the grain reads as oak or walnut, not painted waves.
  3. Get the end-joint out of frame: move the sheet, pen, marker, fx_page, fx_page_foot and the page, pair and page_foot cameras together by +0.05 m in x, or offset the plate wood's board pattern in x by +0.06.
  4. Check on the graded frame: no single scratch line longer than 60 px within 300 px of the sheet, and no board end-joint in frame.
- **priority:** 2
  
  **camera:** page
  
  #### problem
  
  The JSON pins are the top-face vertices. The visible half-maximum paper edge sits 0.25-0.78 px outside the pinned quad on every side, 0.78 px at the head, so a page pinned exactly will leave a thin blank-paper sliver.
  
  No defocus data ships either. The head edge measures 2.5-2.9 px (10-90%), the foot 1.5-1.9 px, so a uniformly sharp pinned page will look pasted at the head.
  
  #### fix
  
  In frame_metadata(), for page, page_foot and pair:
  - Add top-level 'focus_m' (camera to its focus empty), 'fstop', 'lens_mm' and 'sensor_mm'.
  - Add per-corner 'depth_m'.
  
  Also write a paper matte next to page.png. Set pass_index=1 on document_single, enable view_layer.use_pass_object_index, and save an 8-bit page.mask.png from an IndexOB compositor node. The comp can then clip the pinned page to the real silhouette instead of the quad.
  
  As a check, the half-maximum edge line fit against the pins should be within 0.3 px, or the comp dilates by 1 px.
- **priority:** 2
  
  **camera:** page_foot
  
  #### problem
  
  The foot-of-page camera exists in code: CAMERAS['page_foot'], loc (0.03, -0.306, TOP+0.346), aim (0.03, -0.105, TOP), f/8, fx_page_foot. It is not published, so the lower-half insert still has no plate.
  
  #### fix
  
  Render page_foot at 2560x1440 and publish it with page_foot.corners.json. The head corners will be off-frame; flag them with an 'in_frame' boolean so the comp knows they are extrapolated.
  
  Check:
  - Both foot corners are at least 8% above the bottom edge and 5% from the sides.
  - Graded paper R-B +6 to +10.
  - 3 mm/20 mm edge ratio at least 0.97 on the raw frame.
  - No scratch or end-joint in frame.
- **priority:** 3
  
  **camera:** screen
  
  #### problem
  
  screen.png is still 1280x720 (published 08:00), though CAMERAS['screen'] has final_res=(2560, 1440) and frame_metadata now lists 'screen'. The plate has no corners file.
  
  In the published frame:
  - The bezel shows a blotchy lighter band on its left inner edge.
  - The keyboard keys read as bright white plastic (graded about 150-170), competing with the blank screen.
  
  #### fix
  
  Re-render screen from HEAD at 2560 and publish screen.corners.json.
  
  In the laptop build:
  - Lower the key caps' albedo to about 0.04.
  - Raise their roughness to 0.7, so the keys grade under about 90.
  
  Check at full size that the bezel next to the panel is an even dark edge, with no band brighter than 1.3x its median.
- **priority:** 3
  
  **camera:** overhead
  
  #### problem
  
  Still the round-4 render (06:14):
  - 25.8% of graded pixels are below 8.
  - The far half falls to black.
  - Board tones step in hard rectangles across the dark, which reads as tiling: raw top-band column means jump from 5.6 to 11 at x about 400 and from 12.8 to 8.6 at x about 800 in the 1280 frame.
  - The passport reads as a slate tile.
  Push, laptop, purses and passport are also round-4 renders. Purses still shows the ring crescent and the haze bank on the burgundy bag.
  
  #### fix
  
  1. Re-render overhead, push, laptop, purses and passport from HEAD at 1280x720, spp 64, and regrade with A fixed.
  2. In worn_wood, cut the per-board tone spread (the white-noise rnd term feeding board tone) by about half, so neighbouring boards differ by under 15% in raw luma.
  3. If the far wood still grades under 8, add the weak warm area light suggested in r5: about 0.6 x 0.4 m, 3 W, 1 m above (0.35, 0.15), light-linked to table_top, until it grades 12-20.
  4. Check that graded pixels below 8 are under 5% of the frame.
- **priority:** 4
  
  **camera:** page
  
  #### problem
  
  The pen, sheet and highlighter flank each other symmetrically: a stock-mockup layout with no sense of a working table, and nothing in the shot moves.
  
  The top-right frame corner grades 7/6/7, just under video black.
  
  #### fix
  
  1. Turn the pen to about 60 degrees and move it to (-0.19, -0.06), so it points into the sheet's lower-left corner rather than standing parallel to it.
  2. If the marker stays, set it at a different angle from the pen, for example (0.17, 0.05) turned 95, so the two no longer mirror each other.
  3. Raise page's exposure from -1.18 to -1.10, or lift the far wood with the plate-only bounce, so every frame corner grades at least 9.
  4. Plan the shot's movement as a 2D push in comp of at most 4% over the hold, and apply the same transform to the pins.
