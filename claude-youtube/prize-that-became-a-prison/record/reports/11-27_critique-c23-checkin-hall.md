# critique:C23:checkin_hall

*Helper report, 2026-11-27 12:01 UTC*

## scores

**composition:** 6

**lighting:** 6

**materials:** 6

**set_dressing:** 6

**grounding_scale:** 7

**cast:** 5

**story_read:** 6

**technical:** 6

**pro_level:** False

## verdict

A real step up on the round-6 notes that were taken. The scale close-up is a proper object shot now: no slivers of Dawn, the plate rim sits inside the frame, the duffel's top shows its folds (graded 61) and the display is the brightest thing in the frame (graded 191). The shoulder booklet is whole and well inside the frame, with real contact shadows under the pads. The wide's overhead sign is dimmed to about 54 and Dawn's calves to about 43, and the lower-left floor is dark enough to carry type. As the film's first nine seconds it still falls short of fern, for four reasons.

1. Shot 1's subject, the readout that will say OVERWEIGHT, is small (178 x 78 px, 9% of the frame width) and sits behind the focus plane (focus is on the duffel at 2.29 m, the display is at 2.77-2.92 m, f/2.8).
2. In shot 2 the hand still stands on its fingertips at the booklet's trailing edge. The knuckles are high, the fingers are gapped and the thumb is hidden. The hand is still hotter than the face (median 156 and p95 186 on the hand against 149 and 163 on the face; the frame's brightest pixel, 191, is a fingertip). The booklet is a mid-grey tile with no page edge, so it reads as a coaster or a phone rather than a passport. The beat it covers is 'she pays it', and a passport alone says check-in, not payment.
3. In shot 3 a queue stanchion (q1_1) comes straight down into the '14' of '2014', and its foot lands between the digits. A second post (q1_0) stands 50 px above the '20'.
4. The wide, which carries the title, exists only at 1280 px and is upscaled into the 1920 super, next to a 1920 master for shot 1.

The hair is still a faceted shell with stepped bands, and a pale knob sticks out of her frame-right jaw at mouth level in the reverse.

## answers

PINS (verified). The four pins in scale.corners.json match the visible face. I found each edge as the halfway point between the face and the bezel (raw 232 against 19). Rows y 180/212/245 glow over x 1170-1353, 1165-1348 and 1161-1344; the pins interpolate to 1172.6-1349.8, 1167.9-1345.3 and 1163.1-1340.7. Columns x 1180/1260/1340 glow over y 173/171/169 to 252; the pins give 175.3/173.3/171.3 to about 249. So the glow reaches 2.3-3.5 px past the pins on every side. That is the 1.5 mm disp_bleed hairline at x ±0.1215 and z ±0.0465 plus the defocus, which is what you would expect if the pins track the scale_display face itself. They are correct: keep the type inside the pins and blur it about 1.5-2 px in radius to match the 3.1-3.9 px blur. Two problems for the graphics. The face is already near white (raw 232, graded 191), so a light readout has no headroom; it has to be dark-on-light (LCD style), or the face emission has to come down. And 178 px of width gives each of OVERWEIGHT's ten letters about 15 px: readable on a desktop at 1080, not on a phone, for the film's first word.

1) Do the bags work as shot 1? As a picture of two bags on a weighing unit with a readout, yes, and the cleanest this camera has been. The duffel's top reads as fabric (graded 61, with folds and straps), the case shows its zips and pocket, and both sit with contact on the plate. They are still silhouettes, though: duffel front 25, its ends 17-20, case front 27. Near-black voids fill about 40% of the width: the counter-end slab at x 0-280 has a median of 16, the floor and wall at x 1450-1900 a median of 13. The display post's vertical specular streak (p95 171) is the second brightest form, and it leads the eye down to the floor, away from the readout. The bigger issue is that the shot's subject at 0:00 is the readout ('The bags are overweight'), and it sits in the soft zone. The focus is on focus_duffel at 2.29 m, with the display 0.5-0.6 m behind it at f/2.8.

2) Does the passport gesture work as shot 2? Only half. Fixed: the booklet is wholly in frame (its near edge about 60 px above the bottom of the frame), with three contact shadows under the pads and the steel nosing well inside the frame. Not fixed: the hand. The fingertips sit on the booklet's trailing (Dawn-side) edge, the knuckles stand high, there are visible gaps between the fingers and the thumb is hidden. At 3x zoom it still reads as fingertips pinning or tapping, not a flat hand sliding something across. The hand is still the hottest skin: median 156 and p95 186, against 149 and 163 on the face and neck. The frame's maximum, 191, is on a fingertip at (591, 607), so the eye goes to the hand before her face. The booklet itself reads as a grey tile. Its cover is graded 97 on a ledge of 70, but the pages are modelled 3 mm smaller than the covers (0.125 x 0.087 against 0.128 x 0.090), so the cream page block is recessed into shadow and never shows. The column profiles go straight from cover (92-99) to a shadow line (34-45). Nothing in the reverse says 'check-in counter' either: no monitor, no bag-tag printer, no belt. The waist-high ledge and the seated-looking framing read as a desk, which is close to the interrogation table coming up in the cold open. And the voice over this shot is 'she pays it without a second thought'. A passport says 'checks in'; a card or cash says 'pays'.

3) Does the dark title position work in shot 3? The darkness is real. I measured the background of the 1920 super under the type at a median of 23, p90 27 and p99 32 (22 and 33 on a wider pad), so your numbers stand. With the type at 231, legibility is excellent, and title left against the action right balances the frame. But the position collides with the set. Projected with the wide camera, stanchion q1_1 at world (-2.6, -3.3) has its shaft at x 275-286 from y 639 down to its base at (286, 853). The post runs into the top of the '14', and its foot lands between the '1' and the '4' at the type's baseline. Stanchion q1_0 at (-4.6, -3.3) has its base at (195, 766), 50 px above the '20'. The date looks planted on queue posts. Separately, the wide is rendered at 1280x720 and upscaled to 1920 for the super (the plate matches the current wide.jpg within 0.45/255), so the title shot is softer than the 1920 scale master that opens the film.

4) Do they work as three successive cuts? The grammar works: object detail, then the person's hand and face, then the establishing shot with the date, which is the right reverse-order cold open. The axis holds: Dawn is screen-left and the agent screen-right in both the shoulder and the wide. The bags keep their arrangement from scale to wide (duffel in front, case behind, display at the plate's back corner), and the wide shows the display glowing, so the geography ties up. Exposure is steady (frame means 23, 33 and 32, medians 18, 24 and 26). What breaks it are the three faults above: the hook word is small and soft, the 'pays' beat shows a passport tapped by fingertips under a hand brighter than the face, and the date lands on a post. Fix those three and the sequence cuts cleanly.

PROFILE (not in this batch, for context): unchanged from round 6. The case's display-side face still reads lighter blue-grey than the duffel, and the monitor is still the largest bright surface between the two people.

## fixes

- **priority:** 1
  
  **camera:** shoulder
  
  #### problem
  
  The hand stands on its fingertips at the booklet's trailing edge: knuckles high, fingers gapped, thumb hidden. It reads as pinning or tapping, not sliding a booklet across.
  
  #### fix
  
  In pose_cast, move the booklet further under the hand: piece.location.y = hand['pad'].y + 0.012, not + 0.030 (re-check that 20-30 mm of ledge stays behind it), so the pads land 30-35 mm in from its trailing edge. In rest_hand's passing branch, flatten the fingers: cap bends at 3-10 deg (min(10.0, ...) in place of min(27.0, ...)), set the joints to (bend, 2, 2), and use palm_drop = +0.010 so the heel of the palm comes down to 8-12 mm above the ledge and the MCP knuckles sit no more than 15 mm above the cover. Close the gaps: on f_index/f_middle/f_ring/f_pinky.01_master set rotation_euler.z so neighbouring fingertips are 1-3 mm apart (try index +3, middle 0, ring -2, pinky -4 and check the signs on the posed mesh). Open the thumb out to lie along the booklet's frame-left (inner) edge, visible to the camera: thumb (10, 25, 5, -5). Check at 3x zoom: each finger's middle phalanx within 10 mm of the cover, and the fingers read as one flat blade.
- **priority:** 1
  
  **camera:** wide
  
  #### problem
  
  In the 1920 super, stanchion q1_1 (-2.6, -3.3) comes down into the '14' of '2014' (shaft x 275-286, base at 286,853), and q1_0's base (195,766) sits 50 px above the '20'. The title looks planted on queue posts.
  
  #### fix
  
  In queue(), change the front row from (-3.3, [-4.6, -2.6, -0.3]) to (-3.0, [-5.4, -1.4, -0.3]). Projected with the wide camera, the bases land at (221,733), (440,911) and (548,998) in 1920 px. That leaves 80 px of clear floor above the type and 73 px from the type's right edge to the nearest base edge; the belt between the first two runs above y 680. Move q0_0 to x -5.4 as well, and rebuild q_link0 from (-5.4, -2.1) to (-5.4, -3.0). The lane widens from 1.2 m to 0.9 m and the front belt is 4.0 m, both real-world values. Re-measure the type box (x 130-340, y 800-970): no post pixels in it, median 25 or less.
- **priority:** 2
  
  **camera:** shoulder
  
  #### problem
  
  The hand is still brighter than the face (median 156, p95 186, against 149 and 163; the frame's brightest pixel, 191, is a fingertip). The eye lands on the hand before Dawn.
  
  #### fix
  
  The hand flag at z 1.55 is not enough. Add a second unseen card, 'hand flag2', 0.14 x 0.10 m at about 0.35 m above the ledge, centred over her hand (x DAWN[0]-0.20, y 0.06), with all visibility flags off except shadow, the same way the existing flags are set up. Alternatively, light-link island and down_front to exclude the hand: split Dawn's left-hand vertices into their own object, or give the hand a 0.8x albedo in its own material slot. Target: hand median 125-135 graded and p95 at most 150, face unchanged at about 150.
- **priority:** 2
  
  **camera:** scale
  
  #### problem
  
  The hook readout, the shot's subject at 0:00, is soft (focus on the duffel at 2.29 m, display at 2.77-2.92 m, f/2.8, 3.1-3.9 px blur) and small (178 x 78 px). Its face is near white (raw 232), so OVERWEIGHT has no headroom.
  
  #### fix
  
  Put a focus empty at 2.55 m along the camera axis (between the duffel and the display) and set fstop to 5.6. Both then land at about 0.9 px of blur at 46 mm, and the dark background still falls off. Or keep f/2.8 and move the focus to scale_display, so the duffel goes soft instead. Cut the scale display's screen_mat strength from 21 to about 12, so the face grades at about 150-160 and the graphics can write dark LCD letters with room to spare (keep disp_light at 38 W so the bags still get their glow). Give the 4 s shot one motivated move: animate the lens from 46 to 56 mm and blend the aim toward the display centre over the shot, so the display ends at about 220 px wide. Export scale.corners.json for the first and last frames, or per frame.
- **priority:** 2
  
  **camera:** wide
  
  #### problem
  
  The title shot is rendered at 1280x720 and upscaled to 1920 for the super, so it is softer than the 1920 scale master it follows by two cuts.
  
  #### fix
  
  Add final_res=(1920, 1080) to CAMERAS['wide'], as on scale, re-render, and rebuild out/gfx/cut/wide_2014.png from the native plate.
- **priority:** 3
  
  **camera:** shoulder
  
  #### problem
  
  The booklet reads as a grey tile or coaster: the page block is inset 1.5 mm into shadow and never shows. Nothing in the frame says 'pays', the beat this shot covers.
  
  #### fix
  
  In desk(), make the pages 0.127 x 0.089 (flush with the covers less 0.5 mm) and hinge the 'front' cover open 3-4 deg about its spine edge (frame-left from the agent), so a 1-2 px cream wedge of pages shows along the near and right edges. Then add a plain payment card on top of the passport under her index and middle fingers: 0.0856 x 0.054 x 0.0008, corner bevel 0.003, a matte dark-grey cover material (0.05), nothing printed, about 15 mm proud of the booklet's agent-side edge. The gesture then reads 'hands over passport and card: pays'.
- **priority:** 3
  
  **camera:** scale
  
  #### problem
  
  About 40% of the width is near-black dead space (left counter slab median 16, right floor and wall median 13). The display post's vertical specular streak (p95 171) is the second brightest form and drags the eye down to the floor. The bags are still silhouettes (duffel front 25, ends 17-20, case front 27).
  
  #### fix
  
  Change steel_v (brushed steel vertical) roughness from (0.2, 0.34) to (0.45, 0.55), or swap the post to m['satin'], so the streak stays under 90 graded. Add an unseen cool card, 0.4 x 0.3 m, about 0.6 m frame-right of the duffel's right end at plate height. Light-link it to the duffel and case only (scale0_* bag objects), at 8-12 W, so the duffel's right end and the case's right edge reach raw 40-50, above their shadow sides, with the display still the brightest. With the push-in above, the right-hand void shrinks; if not, pan the aim 0.1 m left.
- **priority:** 4
  
  **camera:** shoulder
  
  #### problem
  
  The hair is still a faceted shell with hard stepped bands above the near ear. A pale knob (x 478-495, y 195-228) sticks out of the frame-right jaw at mouth level and reads as a growth or a pearl earring.
  
  #### fix
  
  In sculpt_hair, call shade_smooth on the hair mesh and raise the Subdivision modifier to levels 2 / render_levels 2. Find the knob by projecting the head's vertices into the shoulder camera (project() at 1280x720) and listing the objects that land in that box. If it is the far ear, reduce the head turn by 3-5 deg in aim_head_iter's target, or hide it under the hair shell. If it is part of the bun, sink the bun 30% into the skull.
- **priority:** 5
  
  **camera:** profile
  
  #### problem
  
  Not in this batch: the case's display-side face still reads lighter blue-grey than the duffel, and the monitor is still the largest bright surface between the two people.
  
  #### fix
  
  Load dawn-suitcase at val 0.5 and sat 0.35, and cut the monitor screen emission from 3.0 to about 1.8, as round 6 asked. Re-render the profile alongside the next batch so all four cameras match.
