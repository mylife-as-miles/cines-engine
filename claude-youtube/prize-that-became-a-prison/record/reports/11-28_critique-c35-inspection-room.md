# critique:C35:inspection_room

*Helper report, 2026-11-28 02:43 UTC*

## scores

**composition:** 6

**lighting:** 6

**materials:** 5.5

**set_dressing:** 5.5

**grounding_scale:** 6

**cast:** 4.5

**story_read:** 5

**technical:** 6

**pro_level:** False

## verdict

This doesn't reach a fern film yet. Scores average 5.56, with cast lowest at 4.5. The room still holds together: door in the -X wall, scanner at +X, duffel at the door end, case at the scanner end. match (2560) is the best frame here. It is a quiet, lit island with a charcoal case at 40 and a black duffel at 11, and it would sit in a fern film. wide_pre is still a solid establishing shot, and the clean handbags plate is a clean, well-lit lineup. Four problems hold the stage back.
1. The question gesture means "stop" in two_shot_pre. The hand is a flat vertical palm facing Dawn, with the wrist bent back and fingers up. From behind Dawn in wide_pre the same pose looks like an offer, so the cut flips its meaning. In enter, the low palm-up hand belongs to the other officer.
2. Dawn's close-up breaks the luggage match. Its case front panel measures a median of 56 graded and 80 raw, against 38-40 in every other cold-open frame.
3. The people still look like mannequins. Dawn's head from behind is a bald stone dome with a lump stuck to the side of it. Her blouse neckline has a jagged pale notch. Her grip on the strap is made with her upper arm lying level across the top of the case at shoulder height. The officer's fist in handbags_touch is a smooth mitten with no separate fingers.
4. The aftermath reads as a neat row of bags on a bench, not a searched room. The open duffel turns mid grey (63) in empty_ch05, so it stops being the black bag from the cold open. The tote is mustard (raw hue 36 degrees), not cognac.
The folder also still holds the 06:14 frames: wide, two_shot, overhead, empty and tag. All except the tag insert break the rule that the tag appears only in its insert, and wide and two_shot also put the tote on the Ch00 bench.

## answers

C35, answered point by point. I measured graded JPEG medians with my own boxes, so your masks may differ.

1. Does the officer's gesture read as one question across the reverse cut? No. The pose is the same in both frames: one geometry, two meanings. In two_shot_pre (seen side-on) the right hand is a flat, vertical palm facing Dawn, wrist bent back about 80 degrees, fingers up. That is a "stop" sign. In wide_pre, from high behind Dawn, the same hand shows its palm and curled fingers to the lens and reads as an offer. The cause is present_to_dawn in apply_pose. It aims hand_fk.R level toward Dawn and rolls it afterwards, which overrides the solved palm "up". The cold open also changes who asks. In enter, the low palm-up hand belongs to OfficerB, cheated to (-1.05, -0.82) on Dawn's side. OfficerA, the one who asks in both reverses, has his hands behind his back. That enter hand is the best "this one?" gesture on the stage, and it is on the wrong man.

2. Do the corrected reverses match? Yes. The case reads 38 in wide_pre and 39 in two_shot_pre. The duffel reads 20 and 20 (your figures: 37.2/37.2 and 19.8/19.4). The entry reads 31 and 13 (yours: 30.3/10.7); the far case being darker is fine. match reads 40 and 11, close to your 42.0/12.0.

3. Does the case in Dawn's answer measure 37.4? Not by my measurement. The front panel in dawn_close, box (180,520)-(400,680), has a median of 57 graded and 80 raw. Over the panel the values run 45-74, and only the shadowed lid strip at the top is about 30-36. On the cut from two_shot_pre to dawn_close the case jumps about half again in brightness and reads pale grey, not charcoal.

4. Does the tag appear only in its insert? Yes for the frames at this revision: enter, wide_pre, two_shot_pre, dawn_close, match, empty_ch05, handbags and handbags_touch. I also checked the floor case in empty_ch05 at 2x. No for the folder as a whole: the 06:14 wide, empty and overhead frames still show the white tag on the case, and wide and two_shot still carry the tote on the Ch00 bench.

5. Does Dawn close her hand around the carry strap in dawn_close? The fingers do wrap the strap between the trolley posts, and it reads as a grip. But the case top stands at about 1.52 m on the bench, so her upper arm lies level across the lid at shoulder height. She reads as hugging the case, not taking hold of it. Her blouse neckline has a jagged pale notch at the collar. The sculpted hair has the same value as the face, with a hard edge at the hairline, so it reads as a swim cap.

6. Do the bags stay recognizable? In the 2560 pair, yes. I cross-correlated patches on the tote edge, both handle tabs and the satchel, and the best offset is (0,0) every time, so there is no whole-pixel displacement. But the tote is not unchanged in the touch plate. The arm's shadow darkens the upper front panel by about 10 levels on average, and the top-seam strip differs by 29 on average (195 at most). The split frame and the red-seam match cut must take the clean aec9820 plate, never 03b8bb7.

7. The split-frame half. I simulated the crop: native (1974, 600) at 0.92 on 958x1080, which is native x 1453-2494. The tote's front panel and top seam are plain and continuous. Two things sit on the half's edges:
   - a sliver of the satchel with its brass fittings on the left edge, right where the halves meet;
   - the white glove box with its blue nitrile tuft on the right edge, which is brighter than the tote.

8. Do the bags hold their identity across chapters? Not fully. The tote reads mustard or khaki rather than cognac: raw RGB 136/90/21 (hue 36 degrees), graded 89/74/50. In empty_ch05 the open duffel reads 63, mid grey, against 11-20 everywhere else, so it no longer reads as the black duffel. In wide_pre the duffel is a featureless black block behind the officer's hand, with no straps catching light.

9. Do the handling and the aftermath read as different beats? Only weakly. handbags_touch is a fist with no visible body closing on the handles, and the tote is not lifted, so it reads as gripping, not handling. The fist is a smooth mitten with no separate fingers or knuckles. empty_ch05 differs mainly in that the tote lies on its side, the case stands on the floor and the room is empty. Its bags stay in the same tidy row and the glove box stays neat, so at 1280 it reads as another wide of bags on a bench, not as a search. Nothing points toward the linings, though the whole chapter turns on what was in them.

## fixes

- **priority:** 1
  
  **camera:** two_shot_pre
  
  #### problem
  
  OfficerA's 'question' hand is a vertical, bent-back palm facing Dawn. Side-on it reads as 'stop', and from behind Dawn in wide_pre as an offer: one pose, two meanings across the cut.
  
  #### fix
  
  In POSES['ch00']['OfficerA'] drop 'present_to_dawn' (or rewrite its block in apply_pose) so the solved palm 'up' roll from solve_pose survives. In _reach_point('duffel_hover') bring the target down and toward Dawn: z = hi.z + 0.02 and y = centre - 0.22, so the hand sits low over the near edge of the duffel. Cap the hand_fk.R bend relative to the forearm at 15 degrees or less (aim the hand along the forearm direction lerped 0.15 toward +Z). Set fingers to 28 with an open thumb. Then check in both two_shot_pre and wide_pre that the palm normal has world z > 0.7 and the fingertips point toward -Y (Dawn).
- **priority:** 2
  
  **camera:** enter
  
  #### problem
  
  The low palm-up gesture belongs to OfficerB (cheated onto Dawn's side) while OfficerA, the one who asks in both reverses, keeps his hands behind his back. The question changes speaker across the cold open.
  
  #### fix
  
  In POSES['enter'] give OfficerB 'behind': True (drop his r_arm (-10,24,88) and roll_r 111). Give OfficerA the same ch00 spec once fixed: reach_r 'duffel_hover', palm 'up', no present_to_dawn. Alternatively, keep the OfficerB gesture only if it clearly points at the case on the bench (fingers toward CASE[:2]) and is plainly a different action.
- **priority:** 3
  
  **camera:** dawn_close
  
  #### problem
  
  The case front panel reads a median of 57 graded and 80 raw, against 38-40 in wide_pre, two_shot_pre and match. The luggage jumps brighter on the cut into Dawn's answer.
  
  #### fix
  
  Lower BAG_RETURNS['dawn_close'] lid watts from 90 to about 40. Add dawn-suitcase to the exclusions of the close-face return built at close_return (the 0.41 lerp light), so the face light stops washing the case front. Re-measure the front-panel box (180,520)-(400,680) on the graded frame and aim for 38 +/- 2.
- **priority:** 4
  
  **camera:** dawn_close
  
  #### problem
  
  Her upper arm lies level across the case lid at shoulder height to reach the carry strap, so she reads as hugging the case. Her blouse neckline shows a jagged pale notch.
  
  #### fix
  
  In hold_carry_strap change the pole to arm_from_case.to_3x3() @ Vector((0.3, -0.6, -1.0)). Approach the strap from the front-near corner with hand = (-0.6, -0.3, -0.6) normalised in case space, so the elbow drops at least 0.15 m below the shoulder and the upper arm stays within 35 degrees of vertical. Cheat Dawn 6-8 cm closer to the case so the reach is short. In blouse(), smooth the cut boundary loop (two relax passes on the boundary vertices plus a 3 mm solidify) so the neckline edge is a clean curve.
- **priority:** 5
  
  **camera:** empty_ch05
  
  #### problem
  
  The aftermath does not read as a searched room: a neat row of bags, a tidy glove box, and the open duffel at mid grey (63) instead of black.
  
  #### fix
  
  In LAYOUT['aftermath'], lay the tote on its side with its mouth toward the camera. Pull a separate lining panel (a plane of about 0.18 x 0.10 m, cloth-coloured dark brown, 2 mm solidify) out over the lip, with a straight slit along its seam; keep it unlit by any accent, since red belongs to the motion graphics. Drop the bench_gloves pair crumpled beside the tote. Put one stack_tray on the bench holding the satchel, flap open. Spread the open_zip lips 2-3 cm wider. Set extra-bag-open val 0.25 -> 0.15 and darken its inset lining so the bag body reads 25 or below graded. Add a small linked return (about 8 W) on the floor case so it lifts from 9 to about 18 graded.
- **priority:** 6
  
  **camera:** handbags_touch
  
  #### problem
  
  The fist is a smooth stone mitten with no separate fingers, and the tote does not move, so the shot reads as a grip, not as lifting the bag.
  
  #### fix
  
  Raise the index_grip curls for the middle, ring and little fingers (e.g. (70, 75, 60, 50)). Wrap the thumb over the handles on the near side so four knuckle ridges and a thumbnail edge show at 2560. Lift the tote 2-3 cm in z (as aftermath_tote_rise does) with both handles taut. Keep handbags at aec9820 as the only plate the split frame and the red-seam cut-away use, because the arm's shadow changes the top seam here.
- **priority:** 7
  
  **camera:** handbags
  
  #### problem
  
  The tote reads mustard or khaki (raw hue 36 degrees). The split-frame half catches a sliver of the satchel's brass fittings on its left edge and the bright white glove box on its right edge.
  
  #### fix
  
  Set PROPS['handbag-tote'] to hue 0.525 -> 0.50, sat 1.70 -> 1.35, val 0.65 -> 0.55, and aim for a raw front-panel hue of 22-27 degrees. Move the bench_gloves dressing out of native x > 2330 for this camera, or darken its lid to at or below the tote's value. Shift the satchel 3-4 cm toward -X so native x 1453-1550 is clear of it. Rerender at aec9820's camera with the stitch track checked again.
- **priority:** 8
  
  **camera:** enter
  
  #### problem
  
  Dawn's foreground head, seen from behind, is the largest bright shape: a bald stone dome with an off-centre disc for a bun. The officers' caps read as pillboxes because the visor is lost.
  
  #### fix
  
  Darken Dawn's sculpted hair to about 0.65 of skin value, add combed groove relief, and centre a smaller bun at the nape. Exclude her head from the bench key through light linking, or pull the camera 0.3 m back so her head fills less than a fifth of the frame. Give the cap visors a 0.004 m bevelled lip with a 5% higher specular so the peak catches a line of light.
- **priority:** 9
  
  **camera:** wide_pre
  
  **problem:** The duffel reads as a featureless black block behind the officer's hand; its straps and shape are lost.
  
  #### fix
  
  Raise BAG_RETURNS['wide_pre'] third value (the duffel top band) from 0 to about 15-20 W so its straps and zip line catch light at 25-30 graded. Keep the body at about 20 so it still matches two_shot_pre.
- **priority:** 10
  
  **camera:** wide
  
  #### problem
  
  The 06:14 frames wide, two_shot, overhead and empty, still in frames/graded/inspection_room, show the tag outside its insert and, in wide and two_shot, the tote on the Ch00 bench, against the C25 continuity.
  
  #### fix
  
  Rerender wide, two_shot, overhead and empty at the current revision, with the tag, ring and twine hidden and the ch11 layout for the cold open. Or remove them from the graded folder so nothing outdated can be cut in.
