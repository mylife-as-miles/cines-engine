# critique:C22:void_stage

*Helper report, 2026-11-27 10:52 UTC*

## scores

**composition:** 7

**lighting:** 6

**materials:** 5

**set_dressing:** 5

**grounding_scale:** 7

**cast:** 4

**story_read:** 6

**technical:** 6

**pro_level:** False

## verdict

bags is now a clean final image, and it is the strongest frame on the stage. The scribble-like streaks in the front of the pool, which were plain to see in the 4c5ff43 frame, are gone. The two silhouettes register with inspection_room match. The type field above the bags is quiet: median 25 graded, p90 29.

The stage still fails, for three reasons:
- **The other four frames are stale.** dawn, dawn_high, cell_close and cell_far are the same JPEGs as at 4c5ff43 (07:30). Every r3 failure stands in them. Dawn's hands read as black gloves, the cuffs flare into bell sleeves, and the trousers read as stiff tubes. From the front the hair reads as a flat cap, so the figure reads as a man. The shirt bump reads as corrugated stripes. In cell_close the back edge of the pool is a hard arc, the shaft dies above its patch, and the barred patch reads as paper cards on a black shadow. The code commits since then (9559a54, 742a943, 8ea6b03) cannot be judged until the frames are re-rendered.
- **The bags plate is only 1280x720.** The lead's 1920 composite is therefore a 1.5x upscale, and a 4 % push makes it 1.56x.
- **On the cut, the hero object loses its face.** Dawn's case goes from front-pocket median 75 graded in match to 28 in the void, against a haze of about 25 behind it. Above the pool the case is held mostly by the rim and edges. Also, the blank luggage tag on the case top in match vanishes on the cut, right under the YES.

The YES sits 36 px (at 1080) above the case handle. A centred 4 % push closes that gap to about 27 px, so the type crowds the bags.

bags alone is close to the bar, but the stage as published is not.

## answers

Measured on frames/graded/void_stage/bags.jpg and frames/raw/void_stage/bags.png (1280x720), on the 4c5ff43 bags.jpg for comparison, and on out/gfx/cut/bags_yes.png, match_yes.png and match_to_void.mp4 (1920x1080, 24 fps, 96 frames).

1. **The two bag silhouettes against the new inspection_room match: they register.** I overlaid the gradient edges of the two graded frames at 1280. The outlines coincide all the way round the case body, the trolley handle, the wheels, the duffel's ends, its straps and the base line. The only edge differences are inside the faces (the light changes), at the table edge against the floor, and at the case top.

   Two things change across the cut, though:
   - **Value.** Case front pocket p50 is 75 graded in match and 28 in void (p90 100 against 51). The case's left side is 37 against 17, and the handle 45 against 23. The background beside the bags is 30-46 in match and 14-25 in void. The duffel hardly moves (13 against 15). Mean frame luminance falls from 31.2 to 21.1. So on the cut the room vanishes and the case drops about 1.4 stops, from the brightest object in the frame to near black. Its upper half (28) sits only about 3 levels over the haze behind it (25). The silhouette still holds, but only through the rim and the pool below, and Dawn's case loses its face in the film's last image.
   - **The tag.** In match a pale, blank luggage tag lies across the case top under the grip. In void it is absent and only the dark zip pulls show. It is a small bright object right under the YES, and on a straight match cut its disappearance reads as a continuity jump unless it is meant.

2. **42 local dark outliers over eight levels: I measure fewer.** I compared each pixel with a 15 px median.
   - In the centre of the front pool band (y 545-595, x 300-1000), the raw frame has 0 pixels more than 5 levels below their local median, and so does the graded one. The deepest is -2 raw and -3 graded.
   - Over the whole lit front of the pool (y 535-600, x 150-1150, pixels above 40), the raw frame has 15 pixels beyond 8 levels and 22 beyond 5. These sit on the pool's falloff and bag edges, not in the open floor. The high-pass standard deviation of the floor is 0.91 levels.
   - The old frame's handwriting-like squiggles at y 575-590 are gone. The bags wear mask in void_stage_set.stage_floor works.

   What remains are two straight hardboard butt joints. One is horizontal across the pool behind the duffel's foot, at y 503-506, about 5 levels below the floor. The other runs diagonally on the right, from about (1065, 505) to (1130, 550), up to 23 raw levels below the local floor. They are straight, so they read as boards rather than letters. But the diagonal one is the single most visible mark in the brightest part of the frame, and at first glance it reads as a scratch.

3. **Does the foreground stay plain through a slow editorial push? Yes, as a surface.** A 4 % push magnifies by 1.04 and reveals no structure, because the floor has none at this scale. In a centred push the pool keeps inside the frame: left edge 110 -> 89, right edge 1160 -> 1181, bottom about 600 -> 605 at 720. So nothing new enters and no edge is cut.

   Three caveats:
   - **The push has not been demonstrated.** match_to_void.mp4 is two static plates of 48 frames each, with no push in it.
   - **The plate is too small.** It is 1280x720, already upscaled 1.5x in the 1920 composite, and 1.56x by the end of the push. The bag edges and the rim will soften visibly.
   - **The grain would scale with the image.** The graded JPEG has the grade's grain baked in. Pushing that still would scale a frozen grain pattern, which reads as dirt on the lens, not film grain. Push the raw plate, then grade and grain each frame.

4. **The type job: title, YES and the final WHEN?, about 4 % over 6-10 s, type above the bags.**
   - **The field is good.** YES spans y 67-286 and x 676-1223 at 1080, in off-white (236/232/225). Behind it the haze reads 22-30 graded, with no beam edge, seam or haze structure to fight the letterforms.
   - **The spacing is not good.** The case handle's top is at about y 322 at 1080, so the gap is 36 px, about 3 % of the frame height. A centred 4 % push moves the handle up to about 313, leaving about 27 px. The type is 220 px tall, 20 % of the frame height, and by the end of the push it sits on the handle like a lid.
   - **WHEN? has the same problem.** It will be wider than YES, and its question mark's dot will sit on the same line above the handle.

   You need roughly 90-100 px of air at 1080. Either lower the bags in the frame (fix 2) or make the type smaller and higher. That is the lead's call in gfx/type.html, but the plate should give it room.

5. **The rest of the stage (not revised in this batch).** dawn, dawn_high, cell_close and cell_far are still the 4c5ff43 renders. dawn still shows the flat cap, the bell cuffs, the tube trousers and the corrugated shirt, and the figure reads as a man. cell_close still shows the hard arc behind the shaft, the shaft dying above the patch, and the patch reading as cards on black. These keep cast at 4 and materials and set_dressing at 5 for the stage. The code fixes since then need new frames before they can count.

## fixes

- **priority:** 1
  
  **camera:** dawn, dawn_high, cell_close, cell_far
  
  #### problem
  
  These four published frames are the 4c5ff43 renders (07:30). Every r3 failure is still in them: black-glove hands, bell cuffs, tube trousers, Dawn reading as a man in a cap, the striped shirt bump, the cell pool's back-edge arc, the shaft dying above its patch, and the card-like patch. The fixes Codex has committed since (9559a54 cuffs, hands and shaft; 742a943 bunk hem and envelopes; 8ea6b03) cannot be scored until the frames exist.
  
  #### fix
  
  Re-render the four finals through scenes/shoot.py at 1280x720 and 64 spp from the current void_stage.py. Publish them under frames/graded/void_stage/ and frames/raw/void_stage/ in one commit with bags, so the stage is judged as one batch. Before publishing, check these targets in dbg_dawn and dbg_dawn_high: hand median about 50-60 graded with no hand pixel above 1.6x that median; the cuff no brighter than the upper arm; the bun at least 6 px off the skull outline. In cell_close, check that the shaft reaches the barred patch over lit floor.
- **priority:** 1
  
  **camera:** bags
  
  #### problem
  
  This is the film's final title and WHEN? plate, but it is rendered at 1280x720. The 1920 composite is a 1.5x upscale, and a 4 % push makes it 1.56x, which softens the rim line on the case handle and the duffel straps that carry the silhouette. The graded JPEG also has frozen grain, which would scale during a push.
  
  #### fix
  
  Add final_res=(2560, 1440) to CAMERAS['bags'], as the 'pool' camera already has. Render it at 64 spp or more, because the rim and haze are low-level and noisy. Publish the raw PNG as the push source, so the editor scales the raw plate per frame and applies shoot.py's grade and fresh grain after scaling, never to the graded still. Render inspection_room match at the same final_res so the cut still registers.
- **priority:** 2
  
  **camera:** bags
  
  #### problem
  
  There is no air between the type and the bags. YES ends at y 286 and the case handle starts at about y 322 (at 1080), a 36 px gap that shrinks to about 27 px at the end of a centred 4 % push. The type sits on the handle like a lid.
  
  #### fix
  
  Lower the subject in frame with lens shift, not tilt, so the verticals stay straight: set CAMERAS['bags']['shift'] = (0.0, 0.03). apply_camera already reads 'shift'. This moves the bags down about 38 px at 720 (about 58 at 1080). The pool's front edge goes from y about 600 to about 638 at 720, and to about 650 after a 4 % push, still inside the frame. Apply the identical shift_y to inspection_room's match camera so the 0.003 px registration holds, and re-measure the shared vertices. If the match camera cannot take the shift, leave both plates alone and ask the lead to shrink the type cap height by about 20 % in gfx/type.html instead.
- **priority:** 2
  
  **camera:** bags
  
  #### problem
  
  Across the cut, Dawn's case drops from front-pocket median 75 graded (match) to 28 (void), against haze of 25 behind it, so its upper half nearly merges with the dark. The duffel barely changes (13 -> 15). The protagonist's own case reads as a hole, held only by rim edges.
  
  #### fix
  
  In build_bags_island add a soft frontal kicker linked to the case only:
  
  kick = st.area('kick_case', (cx - 0.9, cy - 2.6, 0.7), (G[0] + CASE[0], G[1] + CASE[1], 0.33), (0.5, 0.5), 12.0, (0.88, 0.92, 1.0))
  st.link_lights([kick], receivers=_meshes(pair[0]), tag='case_kick')
  
  Adjust its watts so the front pocket lands at a median of about 40-45 graded (p90 about 65). That is still about a stop under match, so the cut keeps its drop, but the case reads above the haze. Leave the duffel unlinked, keep rim_bags as it is, and check that the zip pulls do not rise above about 110 graded.
- **priority:** 2
  
  **camera:** bags
  
  #### problem
  
  The blank luggage tag lying across the case top in inspection_room match is missing from void bags. On a straight match cut, a small bright object vanishes directly under the YES and the WHEN?.
  
  #### fix
  
  Carry the tag into the void. In bags(), after loading the case, import inspection_room_set as irs. Call irs.luggage_tag(case, frame, hole=(-0.008, -0.005), grip=(-0.045, 0.542), grip_r=(0.0125, 0.0115)), which are the values inspection_room.py line 932 uses. Build `frame` for the void case the same way inspection_room._case_frame does, from the case's location and its -58 degree turn. Then overlay the edges of the two graded frames and check that the tag's outline registers. If the tag is deliberately gone at the end, say so in the request, because the cut currently reads as an error.
- **priority:** 3
  
  **camera:** bags
  
  #### problem
  
  Two straight hardboard butt joints cross the lit pool. One is horizontal behind the duffel's foot (y 503-506, about 5 levels below the floor). The other is a diagonal on the right, from about (1065, 505) to (1130, 550), up to 23 raw levels below the local floor, which reads as a scratch in the brightest part of the final image.
  
  #### fix
  
  In void_stage_set.stage_floor, when bags is given, mute the joints with the same wear mask as the streaks. Use `seam_w = _math(nt, 'MULTIPLY', seam, wear)` in the height term h and the roughness add, and mix the brick Color output toward (1, 1, 1) by (1 - wear) before it multiplies the base. Alternatively, keep the joints and move the brick mapping so no joint falls inside 1.3 m of the bags' centroid: add a constant offset to `o` for the brick node only, for example (0.0, 0.45, 0.0), then re-check that dawn_high's joints still read as boards. Target: no straight line inside the pool more than 4 levels below its local floor.
- **priority:** 3
  
  **camera:** cell_close
  
  #### problem
  
  In the published frame, the barred patch's left panes sit on the bunk's black shadow (about 21-25 graded) with uniform razor-sharp edges, so they read as paper cards laid on the floor. The back edge of the top spot's pool is still a hard arc under the shaft.
  
  #### fix
  
  After the priority-1 re-render, if the panes still cut hard: soften the window lamp by raising its shadow_soft_size (or its area-light size) about 2x, so the bar shadows spread about 1-2 cm at the floor. Raise lower_bunk_lip, or add a weak floor fill under the bunk at about 8 W linked to the cell floor only, so the shadow the panes land in reads at about 35-40 graded rather than black. Confirm that SPOTS['cell'] blend 0.50 has turned the arc into a roll-off of about 40 cm in the frame.
