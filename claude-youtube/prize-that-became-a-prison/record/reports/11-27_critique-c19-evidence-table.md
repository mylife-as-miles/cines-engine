# critique:C19:evidence_table

*Helper report, 2026-11-27 10:23 UTC*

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

C19: evidence_table at f720f32. Pair is now a usable compositing plate. The stage is still not at pro level.

What I reviewed:
- The published pair.png was committed in f720f32 at 09:56. pair.corners.json picked up the optics and depth data in 190c7d0, and it is otherwise the same.
- pair.mask.png is in 570728f, which is not in this checkout, so I did not see it.
- Every other published frame is stale:
  - page.jpg dates from 09:22, so it still shows the khaki marker. The new highlighter and the boards in 8deb50b and later are code only.
  - screen is the 1280x720 render from 07:54.
  - overhead, push, laptop, purses and passport are the round-4 renders.

The pair plate, measured on the raw 2560x1440 frame.

The r6 P1 failures are fixed:
- The cushioned edges, dark rims and rounded corners are gone.
- The pen sits about 40 mm clear of document_left.
- Paper texture is nil: high-pass std 0.40 on both sheets.
- Graded pixels with luma below 8 are 0.19% of the frame.

The pins are good:
- Every corner is within 1.1 px of the visible corner, and every visible edge sits 0.2-0.7 px outside its pinned line.
- The compositor multiplies a white-margined page into the plate, so a sliver of blank plate paper outside the page is invisible. Tracking is ready.

The right sheet reads as lamp falloff, not as a different paper:
- On the raw, luma runs on continuously across the gap: about 187 at the left sheet's right edge, about 182 at the right sheet's left edge.
- At matched luma (178-190) the chromaticity is the same: r/g 1.104 against 1.111, b/g 0.877 against 0.870.
- The darker side is a little warmer, as wood bounce would make it.

What still fights a pinned page:

(1) A soft shadow wedge sits on document_left's top-left corner. Nothing in frame explains it.
- Raw luma is 152 at 5x5 mm in, against about 197 a few cm in: 0.77.
- The 3 mm/20 mm ratio is 0.918 at the head station nearest the corner and 0.938 on the left edge.
- The same falloff shows as the dark rounded shape in the frame's top-left corner, the old 'lamp-base arc'. The wood there is raw 25-30, against about 40 elsewhere.
- The lamp meshes are hidden from camera but still cast shadows, and the spot cone ends behind the lamp. A letterhead pinned there would sit in a dim wedge that has no source.

(2) The wood still reads procedural in this render. These are fixed in code but not yet rendered:
- Scratches are at 0.5. Pale near-vertical and diagonal ones run along the top band and between the sheets.
- Board 2's end-joint runs down to almost exactly the left sheet's top-left corner (tangent, about x 520, y 0-195).
- Board 1's end-joint and its tight, ruler-straight striped grain show right of the right sheet (y about 730). They read as a different material from the swirled boards above.

(3) There is no contact anywhere. The wood 1 mm outside every edge is 0.82-1.13 of the wood 10 mm out, so the sheets look laid on as flat cards.

(4) The plate still renders through the 'table air' volume (density 0.013). That adds haze which a multiplied page darkens along with the paper.

(5) Graded, the vignette takes the right sheet's right column to about 95-105, against 165-178 on its left. That is half the light across one page. It is real falloff, but heavy for a document the voice reads from. Only a full-frame hold shows it, because the compositor grades its own crop.

Against fern's document inserts and the koi-pond stills, the paper is clean but the wood is still flat CG, and the stage's other seven frames are stale. Two of them are failed frames: overhead (27.8% of graded pixels below luma 8, with straight tone steps) and screen (pale keys, blotchy bezel, 1280 px). One good plate, plus code changes nobody has seen, does not lift the stage's scores.

## answers

1. Score evidence_table at f720f32 from the published frames: see the scores. They are unchanged from r6:
- pair is fixed as a plate.
- page.jpg is still the 09:22 render with the khaki marker. The new marker and quieter boards in 8deb50b exist only in code.
- screen is still 1280x720.
- The five story cameras are still the round-4 renders.
- I scored what is published.

2. Both page tracks.

Method:
- 120 bilinear luma profiles across each edge at 0.1 px steps.
- The edge is the half-maximum crossing between paper (20-40 px in) and wood (20-40 px out).
- A line is fitted to each edge: RMS 0.05-0.13 px, max 0.40.
- Corners are where neighbouring lines meet.
- Origin is the top-left pixel edge.

document_left:

| Corner | Visible corner (px) | JSON pin (px) | Distance |
| --- | --- | --- | --- |
| Top left | 483.03, 199.28 | 483.429, 199.865 | 0.71 px |
| Top right | 1254.31, 204.13 | 1253.706, 205.035 | 1.09 px |
| Bottom right | 1238.27, 1208.28 | 1238.184, 1207.995 | 0.30 px |
| Bottom left | 334.00, 1201.23 | 334.348, 1200.876 | 0.49 px |

document_right:

| Corner | Visible corner (px) | JSON pin (px) | Distance |
| --- | --- | --- | --- |
| Top left | 1353.56, 235.01 | 1354.098, 235.769 | 0.93 px |
| Top right | 2133.70, 275.98 | 2133.455, 276.428 | 0.51 px |
| Bottom right | 2197.67, 1304.17 | 2197.583, 1303.933 | 0.25 px |
| Bottom left | 1281.70, 1248.18 | 1281.908, 1247.803 | 0.43 px |

- Your 0.30-1.07 px is confirmed: I get 0.25-1.09.
- Every visible edge sits outside the pinned line.
  - document_left: head +0.74, right +0.34, foot +0.32, left +0.39 px.
  - document_right: head +0.60, right +0.17, foot +0.31, left +0.39 px.
  - So the pins are the top-face vertices, and the paper's thickness shows beyond them.
- With doc_composite's multiply and a white-margined page, that sub-pixel sliver is blank plate paper either way, so it cannot be seen. No pin moves onto the wood. The tracks are ready.

3. Defocus. focus_m, fstop, lens and depth_m are now in the JSON and agree with the frame.
- Edge 10-90% widths:
  - document_left: head 2.82 px, foot 1.56 px.
  - document_right: head 2.58 px, foot 1.86 px.
- That fits f/6.3 at 0.936 m, with depths of about 1.045 m at the head and about 0.89 m at the foot.
- The compositor still applies a flat GaussianBlur of 0.55 px, so text at the head will be sharper than the paper edge around it. In the comp, ramp sigma from about 0.95 px at the head to about 0.65 px at the foot, using depth_m.

4. The 3 mm and 20 mm edge samples within 1.9%: true on 7 of the 8 edges, not on all of them.

The ratio of 3 mm to 20 mm in from the edge on the raw frame, nine stations per edge (from 10% to 90% along it):

| Sheet | Edge | Range | Mean |
| --- | --- | --- | --- |
| document_left | Head | 0.918-0.998 | 0.976 |
| document_left | Left | 0.938-0.997 | 0.983 |
| document_left | Right | 0.986-0.994 | 0.990 |
| document_left | Foot | 0.987-0.992 | 0.990 |
| document_right | Head | 0.981-0.999 | 0.992 |
| document_right | Right | 0.975-0.993 | 0.981 |
| document_right | Foot | 0.989-1.000 | 0.994 |
| document_right | Left | 1.009-1.014 | 1.011 |

- The two failures are the first stations of document_left's head and left edges.
- They are not a rim: the 1 mm samples are on the same smooth slope. They are the lamp shadow wedge on that sheet's top-left corner (raw 152 at 5x5 mm, against about 197 inside), which also makes the dark arc in the frame's top-left corner.

5. Graded paper centres: confirmed.
- I measure 177.2/173.7/170.3 on the left sheet and 154.1/148.8/145.0 on the right, over 10x10 px at each homography centre.
- Over each whole sheet, R-B averages +7.1 on the left and +9.4 on the right. Both are slightly warm, as the brief asks.

6. Is the right sheet darker because of lamp falloff or a different paper? Falloff.
- On the raw, the luma steps only from about 187 at the left sheet's right edge to about 182 at the right sheet's left edge.
- At matched luma (178-190) the chromaticity is identical within 0.007.
- The farthest corner (the right sheet's top right) is the darkest, which is where it should be.
- The right sheet's raw gradient across its width is steep, 187 to 149 (0.80). On the graded full frame the vignette makes it about 0.55.
- That is fine for pushes that crop into one page. On a full-frame hold, the right page's right margin text will be dim.

7. Surface lighting and readiness: ready to composite, with these to fix:
- the shadow wedge (fix 1)
- scratches and board end-joints (fix 2)
- no contact line (fix 3)
- haze in the plate (fix 4)

The paper itself is excellent for a plate: no texture, no glint, no rim. The pen is about 40 mm clear of the sheet.

8. The screen is rendering: noted. The published screen is still the 07:54 1280x720 frame, with pale keys and a blotchy bezel, so I scored it as it stands.

## fixes

- **priority:** 1
  
  **camera:** pair
  
  #### problem
  
  A soft shadow wedge darkens document_left's top-left corner. Raw luma is 152 at 5x5 mm in, against about 197 inside: 0.77. The 3 mm/20 mm ratio is 0.918 at the head and 0.938 on the left edge.
  
  The same falloff makes a dark rounded shape in the frame's top-left corner (raw 25-30, against wood at about 40).
  
  In apply_camera() the lamp meshes get visible_camera=False for beat 'plate', but they still cast shadows, and lamp_spot's cone ends behind the lamp. A pinned letterhead would sit in an unexplained dim wedge.
  
  #### fix
  
  1. In apply_camera(), inside the loop over _STATE['lamp'].children_recursive, also set ob.visible_shadow = not plate.
  2. Re-render pair at 2560x1440.
  3. If the wedge stays, it is the spot cone's edge. For the pair camera only, do one of these:
     - Widen lamp_spot: spot_size +12 degrees and spot_blend about 0.6.
     - Move the lamp mark from (-0.35, 0.20, -122) to about (-0.46, 0.27, -128), so the cone's edge lands off the sheet.
     Keep exposure -1.22.
  4. Target on the raw frame:
     - document_left at (5 mm, 5 mm) is at least 0.92 of its value at (30 mm, 30 mm).
     - Every 3 mm/20 mm station on both sheets is within 0.97-1.03.
     - The frame's top-left 200 px reads as smooth falloff, with no curved edge.
  5. Re-export pair.corners.json and pair.mask.png from the same render.
- **priority:** 2
  
  **camera:** pair
  
  #### problem
  
  The published plate was rendered before the 8deb50b wood changes. It still shows:
  - plate_wood scratches at 0.5: pale near-vertical streaks along the top band (x about 1150-1900, y 0-200) and diagonals in the gap between the sheets and right of the right sheet.
  - Board 2's end-joint (x = -0.17) running down to almost exactly document_left's top-left corner (x about 520, y 0-195). It is tangent to the corner and pulls the eye to the pin.
  - Board 1's end-joint (x = 0.37) right of the right sheet (y about 730, x 2160-2560). The board beyond it has tight, ruler-straight stripes that read as a different material.
  
  #### fix
  
  Re-render pair from HEAD, which already has:
  - table() joints (-0.48, 0.54, -0.60, 0.69)
  - plate_wood scratches=0.15, ring_contrast=0.38, pore_contrast=0.62
  
  Then check the graded frame:
  - No board end-joint is in frame.
  - No scratch line longer than 60 px lies within 300 px of either sheet.
  - The boards right of document_right show the same open swirled grain as those above. If the stripes remain, offset the worn_wood pattern per board in x, so board 1 does not show its quarter-sawn band in frame.
- **priority:** 2
  
  **camera:** page
  
  #### problem
  
  The published page.jpg (09:22) still has the khaki glue-stick marker: graded body about 138/129/97, hue about 47 degrees. The new 'fluorescent yellow marker' with its clip, the 'page pen' at (-0.17, -0.08, 30) and the quieter boards exist in code only. There is no page_foot plate either.
  
  #### fix
  
  1. Render page and page_foot at 2560x1440 from HEAD, with corners and masks.
  2. Check the marker on the graded frame:
     - body hue 52-58 degrees
     - saturation at least 0.45
     - peak luma no more than 0.8 of the paper beside it
     If it is still dull, raise its emission strength from 0.12 to about 0.25. Do not touch the grade.
  3. Check:
     - No end-joint in frame.
     - The pen and marker are more than 20 degrees off the sheet's edge direction.
- **priority:** 3
  
  **camera:** pair
  
  #### problem
  
  There is no contact between paper and wood. Wood luma 1 mm outside each edge is 0.82-1.13 of the wood 10 mm out, with no consistent hairline shadow on the edges away from the lamp (right and foot), so both sheets read as cards pasted on.
  
  The plate also renders through the 'table air' volume (density 0.013 for every camera except purses). A multiplied page darkens that haze along with the paper, so ink will sit slightly too black for the haze in front of it.
  
  #### fix
  
  1. In document_plates(), lift each pair sheet by 0.25 mm (z += 0.00025). Alternatively, add a 0.3 mm downward fold along the right and foot edges, 2 mm wide, outside the pinned quad.
     - Aim: a 1-2 px hairline shadow on the wood, at 0.85-0.92 of the nearby wood, along the right and foot edges.
     - Check that the 3 mm/20 mm paper ratio stays at 0.97 or above.
  2. In apply_camera(), set volume.inputs['Density'] to 0.0 when plate is true, and adjust exposure so the left sheet's raw centre luma stays at about 197-212.
- **priority:** 3
  
  **camera:** screen
  
  #### problem
  
  screen.png and screen.jpg are still the 07:54 1280x720 render. In it:
  - The key tops grade about 95-115, pale grey under the 150 panel.
  - The bezel's left inner edge carries a lighter, blotchy band.
  - There is no screen.corners.json.
  The darker caps (0.023 albedo, roughness 0.77, spec 0.18) and the LCD gasket are in code only.
  
  #### fix
  
  1. Publish the screen render from HEAD at 2560x1440, with screen.corners.json and a mask.
  2. Check:
     - Key tops grade under 70.
     - No bezel band brighter than 1.3x the bezel's median.
     - The pins sit within 1 px of the panel's visible corners, measured with the same edge-fit method as pair.
- **priority:** 3
  
  **camera:** overhead
  
  #### problem
  
  Overhead is still the round-4 render:
  - 27.8% of graded pixels have luma below 8.
  - The far half of the table is black.
  - Straight vertical tone steps cross every board (x about 363 and about 760 at 1280).
  - The passport reads as a slate tile.
  
  Push, laptop, purses and passport are the same stale renders. Purses still has the haze bank on the burgundy bag.
  
  #### fix
  
  1. Re-render overhead, push, laptop, purses and passport from HEAD at 1280x720 (or 2560x1440 for finals), and regrade with A fixed.
  2. On overhead, first check whether the vertical steps survive. If they do, find which light or volume boundary falls at world x of about -0.34 and 0.19.
  3. If the far wood still grades under 8, add a 0.6 x 0.4 m warm area light, 3 W, 1 m above (0.35, 0.15), light-linked to table_top, until the far wood grades 12-20.
  4. Pixels below luma 8 must be under 5% of the frame.
