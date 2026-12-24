# critique:C55:home

*Helper report, 2026-11-28 17:03 UTC*

## scores

**composition:** 5.5

**lighting:** 6

**materials:** 6

**set_dressing:** 5.5

**grounding_scale:** 5.5

**cast:** 5.5

**story_read:** 6

**technical:** 6.5

**pro_level:** False

## verdict

Better than home_r2, but the stage is still split, and the four screen cameras are what keep it below a fern film. The cold dining set (dining, dining_gene, chair, chair_gene, dining_family) is near fern level: motivated stripes, real shadows, one clear subject. Of the screen angles, kitchen_over is the best. It has clean corners, Dawn's face reflected in the glass pass, and a black bezel, and it cuts with the front kitchen view on colour, mug side and light direction. The front kitchen frame works as a beat. Its laptop lid, though, is a raw 0.0 black card covering about 13% of the frame. tv is no longer a grey card filling the frame, but it still does not read as a lit television in a family's room. The TV is 27% of the frame width and hangs beside a picture frame of about the same size, at the same height, so it reads as a second, blank picture. The brightest wall (graded 71) is under the picture, about 1 m left of the TV, while the wall right of the TV grades 20. The light does not come from the screen. The foreground "chair" exists only in this camera, and it does not look like the slatted dining chairs. tv_insert is technically clean: corners 91-213 px from the edges, a black bezel at 7-15 graded, a 65-level antialiased matte. As a picture, though, it is a flat 16:9 card. Its glass pass reflects a flat trapezoid "window" with no blind slats, in the room whose identity is the blinds.

## answers

1) Do the screen, cabinet and soft foreground chair read as one room? Not yet. The sideboard, vase, brass candlesticks, framed picture and wall colour (graded rgb about 35/42/52) match chair.jpg, so the cabinet does tie tv to the dining set. Four things break it:
(a) "tv foreground chair" at (2.30, -0.90) is hidden in every other framing (`part.hide_render = framing != "tv"`). That is the spot where round 2 deliberately removed chair_n2 from the wide, because the dining camera looks almost straight through it (about 18 degrees off axis, inside the frame). Cut dining to tv and a chair appears that was not in the room.
(b) That chair does not read as the room's chairs. At 0.9 m with f/4 it is a continuous rounded slab, reddish in the raw (sat 0.72, val 0.78), graded 9 with a 24 top edge. It looks like the back of an upholstered sofa, not a spindle-back dining chair.
(c) The camera sits at (2.71, -0.10, 1.02), inside the dining table's footprint (x 1.9-3.7, y -0.485 to 0.485) and 27 cm above its top. No seated person could have that eye line, and the table that defines the room is never seen.
(d) The TV's right half hangs over bare wall past the sideboard's end, with nothing under it.

2) Does the case read as black and recessed? Black, yes. The left and bottom bezel grade 7-11 (raw 3-6), and on the insert the left, right and bottom bezel grade 7-11 with the top at 15. The top bezel in the room view catches light at graded 31, which helps the edge. Recessed only on the insert: the 6 mm lip shows as a second inner line along the top bezel at 2x. In the room view, at 345 px wide, the 44 mm case shows no depth. It casts no shadow or occlusion on the wall in either camera (the insert wall reads 22-34 all round). So it reads as a black frame flat on the wall, not as an object standing 4 cm proud of it.

3) The spill A/B. Your numbers hold: the wall right of the TV is now 19.6 graded and left of it 41.6. But the pool you raised is in the wrong place. "tv_return" sits at (2.03, -1.55, 1.36), aimed at (2.61, -2.03, 1.04). That is about 1 m left of the TV centre (x 1.62), so the brightest wall in the frame (graded 70.7) is between the candlesticks under the picture. A second glow (raw 117, graded 53) runs down the side wall at the right edge with no source. tv_spill has visible_glossy False and specular 0, so the near-black sideboard top (graded 15) shows no cold streak from the screen. The candlesticks throw no shadow away from the TV. Nothing in the frame says the light comes from the screen.

4) Dawn's hands across the kitchen cut. They work at cutting speed but not invisibly. In the over-the-shoulder, her right hand is curled over the keys right of centre (fingertips on rows 2-4). Whatever the 3.15 mm pad clearance, no trackpad reads from this angle. Her left index is stretched straight to the top row, like a stab at one key. In the front view her right index and middle fingers point straight down from a cocked wrist, a pointer pose, and her left hand is hidden by the lid. The repeated stiff, straight index is what reads as posed, in both angles. Wrists 23-24 mm above the deck read fine.

5) The darker laptop deck. In the over-the-shoulder the palm rest grades about 84 median, but the keycaps grade about 116: lighter than the deck, and brighter than the shaded side of her hand (94). That reads as a space-grey laptop with pale keys. In the front view the lid back is raw 0.0 / graded 5: no material, no rim, a hole. One machine, two materials, so the cut shows a change of object. On a black laptop the keys should be the darkest part of the deck, and the lid back needs a faint gradient and a lit edge.

6) Clean corners and glass under a 5-10% push. All three screens have four visible, unobstructed corners. A centred 10% push keeps the insert's corners at least 125 px from the edges, and tv keeps about 170 px. In kitchen_over the shoulder and head lie outward of the screen corners, so a straight push moves them away; a sideways drift to the right would bring the shoulder over the bottom-left corner. What breaks is not a corner:
(a) The grade's vignette takes the screen corners from 139 to 90 (35%). If the push is applied to graded stills, as in the 2.5D method, the vignette travels with the picture. Push the composited raw first, then grade.
(b) In depth-parallax pushes, the three big near occluders open holes with nothing behind them: the black lid in kitchen, Dawn's shoulder in kitchen_over, and the chair in tv. None has a clean background layer.
(c) The insert's glass reflection is a flat, slatless trapezoid at up to 62/255 across the left-centre of the screen. Over NBC footage it will read as a smear.

7) Screen centre median 192 and palm-rest p95 104: confirmed within noise. I get 196 median on a 120x100 centre patch, and the palm rest at 84 median.

## fixes

- **priority:** 1
  
  **camera:** tv
  
  #### problem
  
  Phantom foreground chair. "tv foreground chair" is hidden in every other framing, sits where chair_n2 was removed from the dining wide, and reads as a sofa back. The camera hovers 27 cm above the dining table inside its footprint, so the room's defining object is never seen.
  
  #### fix
  
  In build(), delete `_STATE["tv_chair"] = st.dining_chair("tv foreground chair", ...)` and the hide_render loop in apply_camera. Put the tv camera at a real seat, chair_s1 (2.48, 0.5, -90), which faces the TV wall: CAMERAS["tv"] = dict(loc=(2.42, 0.42, 1.14), aim=(1.80, -2.24, 1.36), lens=28, focus="fx_tv", fstop=4.0, ...). The far edge of the dining table (y -0.485) and any dinner object on it then form the soft foreground at the bottom of frame, and every object in the shot exists in every angle. If the table's top slab is too flat and grey there, pitch the aim up to z 1.45 until only the table's far edge and the bowl rim show. Re-solve the corner pins and re-check the dolly.
- **priority:** 2
  
  **camera:** tv
  
  #### problem
  
  The light does not come from the TV. The brightest wall (graded 71) is 1 m left of it, under the picture; the wall right of it grades 20. The black sideboard shows no screen reflection, and the candlesticks throw no shadow.
  
  #### fix
  
  Move st.area("tv_return") so it centres on the TV: loc (1.62, -1.55, 1.40), aim (1.62, -2.24, 1.25), size (1.1, 0.7), spread 120. Raise it until the wall within 20 cm of the bezel grades 45-55 and falls off to under 30 by the picture's right edge. Give tv_spill visible_glossy = True and data.specular_factor = 0.35 so the sideboard top (rough 0.3 lacquer) shows a soft cold streak under the screen, and the brass candlesticks pick up a cool edge on their TV side. Trim d_sky to 0.10 in the tv framing so the picture wall drops away from the TV. Kill or soften the source-less side-wall glow at the right edge (raw 117): find which of d_sky / d_sky_end / street_side lands there and light-link the -X/+X side wall out of it for this framing.
- **priority:** 3
  
  **camera:** tv
  
  #### problem
  
  The TV reads as a second blank picture. It is the same size as the framed print, hung at the same height beside it, half over bare wall, with no case shadow.
  
  #### fix
  
  In home_set, swap the two: hang the television centred over the sideboard at z 1.42 (TV = (sideboard centre x, D["y0"] + 0.055, 1.42)) and move the framed print to the right, off the sideboard end, at z 1.55. This also puts the dark TV (emission 0.004) at the top right of chair and chair_gene: Gene's empty chair facing the dark set ties ch09 to ch10. Add a 6 mm standoff shadow by giving the television cabinet a 0.02 m larger dark wall-contact plane behind it (a black box 1 cm thick, set 2 mm proud of the wall, inset 1.5 cm from the case edge), so the case's 44 mm depth reads in both TV cameras.
- **priority:** 4
  
  **camera:** tv_insert
  
  #### problem
  
  The glass pass reflects a flat, slatless trapezoid at up to 62/255 across the left-centre of the screen. Over NBC footage it will be a grey smear, and it contradicts the venetian blinds that define the room.
  
  #### fix
  
  Find the source with a glossy-only render. If it is one of the d_sky area lights, set its visible_glossy = False and let the real window backdrop and blind slats reflect instead, so the reflection carries thin horizontal bars. If it is the window backdrop itself, check that the blind slat objects are not ray-visibility-excluded from glossy. Cap the composite so the glass adds at most 25/255 over the footage. Repeat for the tv room view, where the same patch sits at the screen's lower-left corner.
- **priority:** 5
  
  **camera:** tv_insert
  
  #### problem
  
  Near-frontal (9% keystone) 16:9 card with nothing else in frame. With footage in it, it reads as a picture-in-picture graphic, not a TV in a room.
  
  #### fix
  
  Swing the camera about 15 degrees around the TV: loc (2.25, -0.75, 1.55) aiming at st.TV, lens 45, fstop 4. The near case side shows as a thin edge and the screen still covers at least 55% of the frame. Lower the aim 8 cm so the tops of a candle or the sideboard's back edge sit soft in the bottom-left corner, as a second plane for the push. Re-export the corners and matte.
- **priority:** 6
  
  **camera:** kitchen
  
  #### problem
  
  The laptop lid back is raw 0.0 (graded 5) over about 13% of the frame: no material and no edge, a cut-out. It does not match the 84-grey deck seen in kitchen_over.
  
  #### fix
  
  Give the lid-back material base colour about 0.025 and roughness 0.45 (dark anodised), and add a 3 mm bevel on the lid's top and left edges. Add a tiny area light (0.3 x 0.05 m, about 0.6 W, cool) behind and above the lid, aimed so only the lid's top bevel and upper left catch it: light-link it to the lid only. Target a raw 8-15 gradient across the lid back with a raw 40-60 top-edge line. Also curl Dawn's right index 12-18 degrees at each joint so it rests on the pad instead of pointing.
- **priority:** 7
  
  **camera:** kitchen_over
  
  #### problem
  
  The keycaps (graded about 116) are lighter than the deck (84) and the hand's shaded side (94), so the laptop reads grey with pale keys. Her left index is stretched straight to the top row.
  
  #### fix
  
  Set the keycap material's base colour below the deck's (keys about 0.02, roughness 0.55; deck about 0.035, roughness 0.4) so the keys read as the darkest shapes on the deck. In arms_on_table, set the left hand on the home row (row 3) with all four fingers curled 15-25 degrees, and lower its wrist target 5 mm. Then re-check both kitchen angles: the right hand must read on the trackpad here too, or move it to the keys in both angles and drop the trackpad.
- **priority:** 8
  
  **camera:** kitchen / kitchen_over / tv
  
  #### problem
  
  Under the 2.5D depth-parallax push, the near occluders (the lid, Dawn's shoulder, the tv foreground) open holes. The grade's vignette (35% at the screen corners) travels with the picture if the push is applied after grading.
  
  #### fix
  
  For each screen camera, render a second layer with the foreground object's visible_camera = False (lap_lid in kitchen, Dawn's holder and children in kitchen_over, the new table-edge foreground in tv) as a clean background plate, saved next to the matte as <cam>.bg.png. In the animatic, push the composited raw first, then apply grade A, so the vignette stays fixed to the lens.
- **priority:** 9
  
  **camera:** tv
  
  #### problem
  
  The picture frame's bars butt with visible offsets: the top bar overruns a notched right stile, and the bottom bar overruns the left one. It reads as four sticks, and a push will show it.
  
  #### fix
  
  Build the frame as one ring: bmesh create_grid the outer rectangle, inset the face by the moulding width, delete the inner face, extrude 25 mm toward the room, and bevel the outer and inner edges 3 mm with 2 segments. That gives mitred corners in one mesh. Keep the mat and print as they are.
- **priority:** 10
  
  **camera:** kitchen
  
  #### problem
  
  The under-cabinet strip (graded max 132, the frame's brightest line) runs about 30 px above Dawn's head, a near tangent that pulls the eye off her face.
  
  #### fix
  
  Dim the k_ucLens glow from 2.2 to about 1.0, and lower the kitchen camera's aim z from 1.04 to 1.00, so the strip sits higher and clear of her bun. Keep the strip's whole length inside the frame.
