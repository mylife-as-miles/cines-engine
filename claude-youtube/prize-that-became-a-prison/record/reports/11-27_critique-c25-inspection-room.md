# critique:C25:inspection_room

*Helper report, 2026-11-27 13:51 UTC*

## scores

**composition:** 5.5

**lighting:** 5

**materials:** 5.5

**set_dressing:** 6

**grounding_scale:** 6

**cast:** 4.5

**story_read:** 5.5

**technical:** 6

**pro_level:** False

## verdict

The room's geography now holds across the cut. The door is in the -X wall in every frame, the scanner sits at the +X end, the duffel is at the door end and the case at the scanner end. empty_ch05 keeps that map, with the case moved to the floor by the scanner. wide_pre is the strongest frame in the batch: a lit island, the door's corridor light, three readable figures and grounded feet.

Cut straight from 0:20 to 0:33, the sequence still fails on four things a viewer will see.

1. The two bags change value at every cut. Graded medians on the case face: enter 80 (p90 106), wide_pre 14, two_shot_pre 14, dawn_close 47, match 41. Duffel: enter 9, wide_pre 49, two_shot_pre 44, match 12. So the "light grey case, black duffel" of enter flips to "black case, grey duffel" in wide_pre and two_shot_pre, then flips back for dawn_close and match. The cause is geometric. The bench troffer sits at (0,0), 2.54 m up. The enter and dawn_close cameras (from -X/+Y) see the case face that looks at the troffer, while wide and two_shot (from +X) see its shadow face. The duffel, at (-0.56,0.18), does the reverse. The voice is saying "her two bags", so the bags must look like the same two bags in every shot.

2. Hands. In dawn_close, Dawn's right hand hovers flat, palm down, between the two handle posts and under the grip bar, with no forearm visible: a floating, severed-looking hand right before "Yes." In wide_pre and two_shot_pre, OfficerA's "open hand" sits about 25 cm above the duffel, fingers up and splayed. From the two_shot side it reads as "stop" or a wave, not "this one?".

3. The pale luggage tag is the brightest pixel in wide_pre (228 graded; the frame maximum is 228), so it pulls the eye off the people. It is present in wide_pre and dawn_close, and match hides it, so it blinks off on the cut into YES.

4. The officers' caps read as two stacked tiers. The crown's own band and the fitted band from fit_cap_band() show a step and a seam between them. It is visible in enter, two_shot_pre and wide_pre, and the escort's cap in enter looks about 1.5x head width.

Smaller problems:
- enter: the bench top is the brightest large plane (median 163, p90 196) and its 60:1 streak noise reads as pale wood laminate, not stainless. Dawn's out-of-focus head from behind reads as a bald egg, the bun only a lump at the nape.
- dawn_close: the face is flat-lit from the camera side (face 187 against jacket 75, no shadow side). The top-right corner holds a hard black blob (min 3) and a translucent dark haze, which are OfficerA's cap and shoulder at f/2.8. Together they read as a lens smudge, not an over-the-shoulder.
- empty_ch05 reads as a boutique display, not an aftermath. Three pristine handbags stand upright in a row, the duffel's opened zip cannot be seen from this angle, and nothing shows that people searched and left. The tote grades (149,119,110), pinkish salmon rather than cognac. The "black" satchel reads mid blue-grey (75,81,91). The floor case's tag is again the hot spot (149).

There is no clipping and no crush: below 8/255 is 0-6.4% and above 245 is 0% on all five frames. The craft is clean, but these continuity and hand faults would look amateur in a fern-level cut.

## answers

Q: Do the open hand, eye lines, the geography of the bench and the final absence of the people read in that order?

1. The open hand: partly. In enter the escort's palm-up right hand is the first gesture the eye finds, and with his eyes down on Dawn it reads as "in there". But the fingertips point at empty steel right of the bench edge and below the case (hand at x 830-945, y 440-500; case at x 700-800, y 195-430), not at the bags.

The same gesture then repeats in wide_pre and two_shot_pre, by a different man (OfficerA). The hand sits far higher than the 8 cm duffel_hover intends: about 25 cm above the duffel's top, at shoulder height. In two_shot_pre, seen side-on, the fingers point up and the palm faces Dawn, which reads as "stop" or an oath.

As cut, the open hand appears three times in three shots and changes meaning in the third. Either keep it only in enter and pass it once to OfficerA as a low, palm-up hand right over the duffel, or make the second and third shots carry the same low gesture.

2. Eye lines: mostly yes.
- enter: the escort looks down-left at Dawn and OfficerA looks toward her. Dawn's head is turned to the case, which reads from the back.
- wide_pre: both officers look at Dawn.
- two_shot_pre: Dawn and OfficerA meet level (eyes at about y 300 and 285). OfficerB looks past her, which is fine.
- dawn_close: she looks frame-right, so screen direction is consistent with two_shot_pre. All four cameras are on the same side of the Dawn/OfficerA line (I checked the cross products from the camera and cheat positions). But her blank eyes under flat front light read as vacant, not as answering. The black blob and haze at top right (OfficerA at f/2.8) do not read as the man she is looking at.

3. Bench geography: positions yes, values no.
- Positions: the duffel at the door end and the case at the scanner end hold in every frame, as do the door in the -X wall, the scanner on the right and the corridor light under the door. empty_ch05 keeps that map, with the case moved to the floor by the scanner, and it relates cleanly to wide_pre.
- Values: the bags swap at every cut (graded medians):

  | Frame | Case | Duffel |
  | --- | --- | --- |
  | enter | 80 | 9 |
  | wide_pre | 14 | 49 |
  | two_shot_pre | 14 | 44 |
  | dawn_close | 47 | (not in frame) |
  | match | 41 | 12 |

  So the audience sees the "same two bags" change identity twice in 13 s. This matters more than anything else in the request, because the voice names the bags and match then registers them.
- The tag is the brightest pixel in wide_pre (228), present in dawn_close and absent in match, so it pops off on the YES cut.

4. The final absence: the room reads as empty, but not as the aftermath of these people. The three handbags stand pristine and upright in a showroom row. The open duffel's zip is not visible from this camera. Nothing on the bench or floor shows that a search happened or that three people stood there: no gloves, no tray in use, no case lying where it was put down.

The tote grades salmon (149,119,110) and the satchel mid blue-grey (75,81,91), so the "discovered handbags" read as merchandise. After the split frame with the reopened seam, the empty room should show that seam opened and the bags handled.

So the order reads: hand, then looks, then a room, then an empty display. The two middle beats are undermined by the value flip and by the dawn_close hand.

## fixes

- **priority:** 1
  
  **camera:** enter, wide_pre, two_shot_pre, dawn_close (against match)
  
  #### problem
  
  The case and duffel swap values at every cut. Case face, graded median: enter 80 (p90 106), wide_pre 14, two_shot_pre 14, dawn_close 47, match 41. Duffel: enter 9, wide_pre 49, two_shot_pre 44, match 12. troffer_bench_light at (0,0,2.54) faces the case's -X side, which enter and dawn_close see, and the duffel's top and +X side, which wide and two_shot see.
  
  #### fix
  
  Make match the reference: case 30-45 graded median with a soft top rim, duffel 10-20 on its faces with a lit top band no brighter than p90 70.
  
  1. enter and dawn_close: in apply_camera(), set key.light_linking.receiver_collection = _STATE["outside_case"] for these two names as well as match. That excludes the bench troffer from the case. Then add a case-only rim built like "match case rim": st.linked_light("pre case rim", (CASE[0]-0.04, CASE[1], TOP+1.55), (0.55,0.22), ~60, (0.91,0.94,1.0), list(_STATE["outside_case"].objects), spread_deg=80), aimed at (CASE[0], CASE[1], TOP+0.47) and hidden except on these cameras. Step its energy until the case face is 35-45.
  
  2. wide_pre and two_shot_pre: show the same pre case rim, plus a second case-only linked soft panel about 1.2 m off the case's +X/-Y face (for example (1.6,-1.1,1.6), 0.4x0.4 m, aimed at the case centre). Raise it until the shadow face reads 30-40.
  
  3. The duffel in wide_pre and two_shot_pre: add a hidden-to-camera black flag (visible_camera, glossy and transmission off) 0.6x0.4 m at about (-0.56, 0.18, TOP+1.0), between the troffer and the duffel top, until the lit band is p90 ≤ 70. Do not change the duffel's albedo.
  
  4. Re-measure all five frames with the same boxes: case (enter x710-790 y260-410, wide_pre x595-670 y300-395, two_shot_pre x500-610 y380-620, dawn_close x60-280 y440-700) and duffel (enter x440-600 y430-600, wide_pre x470-560 y285-340, two_shot_pre x710-830 y440-540). Across the four pre frames and match, the case should sit within ±8 levels and the duffel within ±8 levels.
- **priority:** 1
  
  **camera:** dawn_close
  
  #### problem
  
  Dawn's right hand floats palm down, flat, between the two handle posts and under the grip bar. There are no curled fingers and no visible forearm, so it reads as a severed hand in the shot just before "Yes." (POSES["case handle"]: reach_r "case_handle" = _case_frame() @ (-0.045,0.032,0.566), palm down, fingers 36.)
  
  #### fix
  
  Put the hand on the grip, not under it.
  
  1. Set the case_handle reach point to the grip bar's top centre plus the palm thickness: find the grip's highest vertices as tote_handle does, and add (0,0,+0.012).
  2. Solve with palm "down" and articulate the four fingers to wrap the bar: articulate_hand(holder, "R", f_index (50,65,40), f_middle (55,68,42), f_ring (58,70,44), f_pinky (60,70,46), thumb (20,25,15)). Check that no finger passes behind a post.
  3. Make sure the forearm reads in frame. Either move the camera about 0.15 m toward +X (loc (-0.62,0.66,1.57)) or cheat Dawn 5 cm closer to the case, so the wrist and forearm cross the case top into the hand.
  4. Re-render and confirm in a crop (x60-460, y260-480) that the hand closes over the bar with the thumb on the near side.
- **priority:** 1
  
  **camera:** wide_pre, two_shot_pre (and enter)
  
  #### problem
  
  OfficerA's 'this one?' hand floats about 25 cm over the duffel at shoulder height, fingers up and splayed (fingers 24). From two_shot_pre it reads as 'stop' or a wave. In enter the escort's open hand points at empty steel past the bench edge (x 830-945, y 440-500), not at the bags. The open hand appears three times, by two men, with two meanings.
  
  #### fix
  
  1. OfficerA (POSES["ch00"]): set the duffel_hover target to hi.z + 0.05 and move it toward Dawn, to (lo.y+hi.y)/2 - 0.10, so the forearm comes forward low over the bag. Raise fingers from 24 to 42. After the palm-up roll, add a hand pitch so the fingers point at Dawn, not up: aim hand_fk.R so its Y axis lies within 20 degrees of horizontal, toward Dawn's eyes projected to z = TOP + 0.25.
  2. In two_shot_pre, the fingertips should sit below the officer's chin line (y > 430 in the 1280 frame) and over the duffel.
  3. Escort in enter: drop the hand-set r_arm (-10,24,88) / roll_r 111. Give OfficerB reach_r with a point 15 cm in front of the case's near face at TOP+0.15 and palm "up", so the open hand presents toward the case and the fingertips' line meets it. Fingers 35.
- **priority:** 2
  
  **camera:** wide_pre, two_shot_pre, dawn_close, enter, empty_ch05
  
  #### problem
  
  The manila luggage tag (mt.paper 'manila tag' (0.50,0.40,0.26)) grades near white. It is the brightest pixel in wide_pre (228; the frame maximum is 228), a pale card in dawn_close (135) and the hot spot on the floor case in empty_ch05 (149). match hides it, so it vanishes on the cut into YES.
  
  #### fix
  
  1. In the cold-open sequence, the tag only earns its place in its own close-up (the 'tag' camera, not used in SCRIPT_V2's cold open). In apply_camera(), extend the luggage_tag hide loop from match to every camera whose layout is ch11 or ch05, and to enter.
  2. If the tag must stay anywhere, multiply its base colour to (0.22,0.17,0.10) and roughness to 0.95, so it grades ≤ 90 under the troffer.
- **priority:** 2
  
  **camera:** dawn_close
  
  #### problem
  
  The face is flat-lit from the camera side: median 187 with no shadow side. The troffer sits between the camera at (-0.77,0.66) and Dawn at (0.53,-0.59). Top right holds a hard black blob (min 3, OfficerA's cap) and a translucent dark haze (his shoulder at f/2.8), which together read as a lens smudge. This is the shot the 'Yes' hangs on.
  
  #### fix
  
  1. Give her face a shadow side with an invisible black flag, as with 'match wall cutter': sk.box 0.5x0.6x0.01 m at about (-0.05, 0.05, 2.0), visible_camera, glossy and transmission off. Step it toward the camera-side half of the troffer until the frame-left cheek grades 1 to 1.3 stops under the frame-right cheek (cheek boxes about 25x40 px each side of the nose).
  2. Either cheat OfficerA fully out of frame, to (-0.95, 0.75), or commit to a readable over-the-shoulder: move him so his cap edge and shoulder fill the right 12-15% as a solid soft silhouette (graded 10-25, not a gradient), with no isolated blob at the top edge.
- **priority:** 2
  
  **camera:** empty_ch05
  
  #### problem
  
  The empty room reads as a shop display, not the aftermath of a search. The three handbags stand pristine and upright in a row, and the extra-bag-open zip cannot be seen from loc (2.5,-2.5,1.5). The tote grades salmon (149,119,110) and the satchel mid blue-grey (75,81,91). Nothing shows that people were there and left.
  
  #### fix
  
  1. For beat ch05 with this camera, add an 'aftermath' layout. Turn extra-bag-open to about 60 degrees so its opened zip and lining face the lens. Lay the tote on its side (rotation_euler x 90 degrees) with its cut seam toward the camera, matching the split frame's reopened seam. Put the satchel and the shoulder bag in a grey evidence tray on the bench (reuse st.tray), not standing in a row.
  2. Leave one human trace: a pair of discarded nitrile gloves built in Python from the back-wall glove box, a dark blue-grey crumpled shape on the bench, or the case laid flat on the floor instead of standing.
  3. Tote colour: shift its hue toward orange and drop the blue (for example hue 0.47 with sat 1.0), and lower val until graded RGB is about (150,100,65) with G-B ≥ 30.
  4. Satchel: val 0.45 or lower, so it grades ≤ 45 median, a black bag as the prop table says.
- **priority:** 3
  
  **camera:** enter, wide_pre, two_shot_pre
  
  #### problem
  
  The peaked caps read as two stacked tiers. The reshaped crown band and the separate 'fitted cap band' from fit_cap_band() leave a visible step and seam. The escort's cap in enter reads about 1.5x head width.
  
  #### fix
  
  1. In officer(), after reshaping, measure the crown's lowest non-peak ring (the faces at or above band_z). Translate the crown so that ring sits at brow_z + 0.038, the fitted band's top row.
  2. Set the fitted band's top-row ease so its radius equals that ring's radius, so the two meet flush. Use the same material and no solidify gap.
  3. Scale the crown's XY by 0.9 about its centre.
  4. Check enter's crop (x780-1280, y30-520): one continuous band from the visor to the crown, with no light line between them.
- **priority:** 3
  
  **camera:** enter
  
  #### problem
  
  The bench top is the brightest large plane (median 163, p90 196) and its 60:1 streak noise with streak-driven colour reads as pale wood laminate at this grazing angle. Dawn's out-of-focus head from behind is a large bald egg (about 220x300 px), the bun only a lump.
  
  #### fix
  
  1. In inspection_room_mats.bench_steel, cut the streak's colour mix factor from 0.5 to 0.1 and raise the streak noise scale from 1.0 to 6.0, keeping the 60:1 stretch, so the brushing becomes millimetre lines that change roughness, not colour.
  2. For enter only, use a camera-invisible flag over the near half of the bench, or exposure -2.3, so the top sits at about a 130 median and the faces and bags lead.
  3. Turn Dawn 25-30 degrees toward the case: facing point (CASE[0], CASE[1]-0.3). Her ear and jaw then read and the sculpted hair shows its back-swept grooves and the bun's silhouette, not a smooth skull.
