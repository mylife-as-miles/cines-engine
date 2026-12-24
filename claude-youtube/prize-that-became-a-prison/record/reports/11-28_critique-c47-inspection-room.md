# critique:C47:inspection_room

*Helper report, 2026-11-28 05:43 UTC*

## scores

**composition:** 6

**lighting:** 6

**materials:** 6

**set_dressing:** 6

**grounding_scale:** 6

**cast:** 4.5

**story_read:** 5.5

**technical:** 5

**pro_level:** False

## verdict

Stage mean 5.6. Not yet pro level. The two new plates are the strongest close work in the room. The lineup (handbags.jpg) is a clean, well-separated product row on a lit island. The touch plate (handbags_touch.jpg) registers with it pixel for pixel. match.jpg is still the best composed frame, and empty, empty_ch05 and enter hold the room's geography (door -X, scanner +X, duffel at the door end). The stage as a set is not one version of the room, though. Five frames (wide, two_shot, overhead, empty, tag) were rendered on 27 Nov at 06:14. That is before the cap fitting, the cloth matching and the 28 Nov tote tint fix. empty_ch05 (21:00) is also before the tint fix. The tote is the film's one recurring object, and it measures mustard in every one of those frames: graded a/b hue 72 (wide), 73 (two_shot), 81 (overhead), 74 (empty_ch05), against about 65 in the new plates. The overhead, the fern-style hero angle of the discovery, also shows the old flat lineup and a splayed palm-down hand on the tote. Both contradict the new touch plate. In the new close work, the fist grip reads as a stone mitten on a disembodied, ruler-straight arm. The arm's shadow takes the upper tote panel down about 1.9 stops, to a muddy brown. The 22 mm lift in the current code is not in the reviewed plate. The clean plate's front panel is not plain: a broad bright crescent over a dark lower half reads as the dent. In the cold-open questioning coverage, OfficerA still makes a vertical flat stop palm (two_shot_pre). The duffel he points at renders as a featureless black box in wide_pre and two_shot_pre. Dawn's hair reads as a bald swim cap in dawn_close, two_shot_pre, wide_pre and enter. No clipping anywhere (0 px above 250). Black floors are fine. No text or marks are found: the tag, wall panels, scanner plate and receipt are all blank.

## answers

1) Do the three bags register cleanly? Yes. I diffed the graded and raw handbags against handbags_touch in 160 px blocks. Every change (max-channel difference above 8) is at raw x 1580 or more. That covers the arm, the fist, the drawn-up near handle, the arm's shadow on the tote and its shadow on the bench's right edge (rows 960-1120, x 2240-2560). The shoulder bag, the satchel, the wall and the left bench are identical. The tote body has not moved: its left edge, lower body and feet match at zero shift (mean error 0.20 / 2.4 / 1.9 levels). Both corners.json files carry the same three seam paths (1677.97,504.4 → 2310.8,520.1, broken at the two tabs), so the chapter-4 seam trace lands identically on either plate. One caveat: commit 777d074 (05:20, after bb22259) adds tote_lift=0.022. At this camera (35 mm, focus 1.22 m, 2560 px) that is about 45 px of lift. Rendered, it would break this registration for the tote's base and contact shadow, so re-check it if you re-render.

2) Does the cognac read through the reaching arm's shadow? Only just, and not as cognac. Graded front panel, clean plate: overall hue 65.1, chroma 12.1, L 32. The lit left side is hue 69 / C 16.2, which leans tan. The upper mid panel is hue 62.6 / C 12.4 but pale (L 41). So the clean plate sits at the yellow edge of the 60-65 target and 1-2 below the 13-14 chroma target. It reads camel or tan, not mustard, but not a deep red-brown either. Under the arm's shadow on the touch plate (raw 1950-2150, 560-640), the hue holds at 64.2 but chroma falls to 8.7 at L 17 (RGB 52,40,31). That is a dull dark brown, not warm leather. The shadow is a soft, shapeless blob between the tabs, and on screen it reads as a smudge or dent, not as an arm's shadow. Along the panel's centre column, luminance drops from 96 to 26 over the top 120 px, so the seam trace would start in the dark there.

3) Does the hand start handling the tote? Partly. The near handle's two legs are pulled straight up into the fist, which is a clear 'about to lift'. But the bag gives no response: no lift, no tilt, the contact shadow and feet are unchanged (the lift code came after this plate). The hand is a fully closed fist with merged fingers and no thumb, knuckles to camera, so it reads as a grey mitten. The navy sleeve enters dead straight and level from the right edge, with no shoulder or body anywhere. It reads as a mechanical arm, not an officer leaning in. The overhead frame of the same beat shows a flat, open palm-down hand laid on a tote lying flat, so the two angles disagree on the action.

4) Stage score: mean 5.6 (composition 6, lighting 6, materials 6, set_dressing 6, grounding_scale 6, cast 4.5, story_read 5.5, technical 5).

5) The most important structural issue across the other angles is that the stage is not one version of the room. Six of the 13 frames come from older code: wide, two_shot, overhead, empty and tag (27 Nov 06:14) and empty_ch05 (27 Nov 21:00). In them the recurring tote is mustard (graded hue 72-81 against about 65 now). The overhead, the discovery's hero angle, shows the old bag lineup (turns 84-97 rather than the 'three bags' 325-342) and a different hand action from the touch plate. Ch 00 also exists in two contradictory layouts: wide and two_shot have the tote on the bench, while wide_pre, two_shot_pre, enter and dawn_close have no tote. Cut together, the tote changes colour, position and presence between shots. Decide one Ch 00 layout, then re-render overhead, wide, two_shot, empty, empty_ch05 and tag against the current code before any more close-up refinement.

6) The low duffel gesture in private testing addresses the second-worst problem. The current two_shot_pre hand is a vertical, flat, fingers-straight palm facing Dawn. That reads as 'stop', not 'are these your bags?'. The present_to_dawn branch in apply_pose causes it: it aims hand_fk.R along the floor vector to Dawn and rolls the palm toward her. In wide_pre and two_shot_pre the duffel itself is a black void, because BAG_RETURNS gives both cameras 0 W on the duffel's top band. Fix the bag, not only the hand.

Facts here come from the brief files and frames named in the task; nothing came from memory notes.

## fixes

- **priority:** 1
  
  **camera:** overhead, wide, two_shot, empty, empty_ch05, tag
  
  #### problem
  
  Six frames predate the current code (27 Nov 06:14 and 21:00). The tote measures mustard in all four that show it (graded hue 72-81, against target 60-65). The overhead shows the old ch05 lineup and a splayed palm on the tote that contradicts handbags_touch. Ch 00 exists both with the tote (wide, two_shot) and without it (the *_pre frames, enter, dawn_close).
  
  #### fix
  
  Pick one Ch 00 layout. Either drop 'handbag-tote' from LAYOUT['ch00'] so it matches the *_pre coverage, or put it back into LAYOUT['ch11']-based cameras. Then re-render all six through shoot.py at 1280x720 / 64 spp. For overhead, set pose='bag_touch' so the hand matches the touch plate (LAYOUT['ch05'] already carries the 'three bags' turns 325/333/342). Then measure the graded tote front panel in every frame and reject any frame outside hue 60-65 / chroma 12-15.
- **priority:** 2
  
  **camera:** handbags_touch
  
  #### problem
  
  The arm's shadow drops the upper tote panel to L 17 / C 8.7, a muddy smudge, and darkens the start of the chapter-4 seam (column luminance 96 → 26).
  
  #### fix
  
  For handbags_touch only, add a small area light linked to the tote (like the BAG_RETURNS lights): 0.25 x 0.15 m at about (0.55, 0.85, TOP+0.30), aimed at the tote front (0.065, 0.155, TOP+0.20), 8-12 W, colour (1.0, 0.93, 0.85). Set visible_camera and visible_glossy False and light_linking.receiver_collection = a collection holding only the handbag-tote meshes. Aim for the shadowed upper panel at graded L ≥ 24 and chroma ≥ 11 while the shadow edge stays visible. Alternatively, move the reach target up and back (+0.03 z, -0.02 y in _reach_point('tote_handle')) so the forearm's shadow falls inside the bag mouth rather than across the front panel.
- **priority:** 3
  
  **camera:** handbags_touch
  
  #### problem
  
  The fist reads as a stone mitten (closed, no thumb, knuckles to camera), and the dead-level, ruler-straight sleeve from the frame edge reads as a mechanical arm with no body.
  
  #### fix
  
  In POSES['bag_touch'], open the grip so the fingers wrap the handles rather than vanish into the palm: f_index (30, 40, 28, 11), f_middle (34, 46, 30, 3), f_ring (38, 50, 32, -4), f_pinky (42, 54, 34, -8). Set thumb_splay to about +10 so the thumb crosses over the handles toward the lens, and add roll_r about -25 so the back of the hand turns up and the finger tips show under the handles. Raise chest to (20, 0) and cheat OfficerA about 0.10 m toward the camera along +X, so the elbow bends (target 140-155 deg rather than straight) and the sleeve enters on a downward diagonal. Ideally a soft, out-of-focus shoulder edge also enters frame right, inside the split-frame crop (native x ≤ 2494).
- **priority:** 4
  
  **camera:** handbags_touch
  
  #### problem
  
  tote_lift=0.022 (777d074) is not in the reviewed plate. Rendered, it is about 45 px at this camera: a visible float that breaks registration with the clean plate's base and contact shadow.
  
  #### fix
  
  Reduce tote_lift to 0.006-0.008, enough for the feet to just leave the bench and the contact shadow to tighten, and the handles still read taut. Re-render and confirm the left-edge and feet patches shift by 12-16 px or less, and that seam_paths_px is re-exported from that render, not reused.
- **priority:** 5
  
  **camera:** handbags
  
  #### problem
  
  The clean plate's front panel is not plain. A bright crescent (column luminance 115-123) over a dark lower half (44) reads as the dent across the panel that the split frame shows. Graded hue 65.1 / chroma 12.1 sits at the yellow edge of the target, and the lit left side reaches hue 69.
  
  #### fix
  
  In LAYOUT['three bags'] try 'handbag-tote' turn 342 (the 162 'clean face' mirrored for this +Y camera) in place of 325, and compare the centre-column profile: aim for a monotone falloff with no dip above 15 levels. In PROPS['handbag-tote'] set hue 0.509 → 0.502 (about -2.5 deg) and sat 1.005 → 1.10, so the graded panel lands at hue 61-63 / chroma 13-14 with val unchanged. Re-check that the stitch line along the top seam stays continuous between the tabs.
- **priority:** 6
  
  **camera:** two_shot_pre, wide_pre
  
  #### problem
  
  OfficerA's question gesture is a vertical 'stop' palm aimed at Dawn. The duffel it points to is a featureless black box because its top-band return is 0 W.
  
  #### fix
  
  Remove present_to_dawn from POSES['ch00']['OfficerA'] (the _aim of hand_fk.R along the floor vector to Dawn is what stands the palm up). Use the low duffel gesture: reach_r onto the duffel's top strap (hi.z - 0.01 in _reach_point('duffel_hover')) with palm 'down', fingers 25, index slightly extended. Set BAG_RETURNS['wide_pre'] and ['two_shot_pre'] third value (duffel top band) to 25-30 W, as 'enter' uses, so the straps, zip and panels separate from the dark.
- **priority:** 7
  
  **camera:** dawn_close, two_shot_pre, wide_pre, enter
  
  #### problem
  
  Dawn's sculpted hair reads as a bald swim cap with a hairline seam. In the older two_shot the grooves and bun read. In dawn_close the front light flattens it completely.
  
  #### fix
  
  Within this stage, add a small hair kicker for these cameras: a 0.15 x 0.15 m area light 0.35 m above and 0.25 m behind Dawn's eye_centre, 3-5 W, linked only to her hair mesh, so the sculpted grooves and bun throw specular and shadow. If the groove geometry is gone from people.py's hair (compare two_shot 06:14 against two_shot_pre 23:13), report that to the lead as a shared-kit regression rather than patching the hair here.
