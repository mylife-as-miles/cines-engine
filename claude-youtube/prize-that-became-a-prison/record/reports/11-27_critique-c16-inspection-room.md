# critique:C16:inspection_room

*Helper report, 2026-11-27 08:42 UTC*

## scores

**composition:** 6

**lighting:** 5.5

**materials:** 6

**set_dressing:** 6

**grounding_scale:** 6.5

**cast:** 5

**story_read:** 6

**technical:** 6.5

**pro_level:** False

## verdict

The match is done properly. In handbags the three bags sit in purses' order and on its marks, and all three read whole and closed. The frame still is not pro level, and nothing else in the stage has moved: wide, overhead, tag, two_shot and empty are the round-5 renders (commit 1e693ae), so every round-5 fault still stands. The handbags frame has its own problems. (1) The figure behind the shoulder bag is Dawn. The top of the frame cuts her at the chin: a headless stone torso whose pale lapels (graded 60-66 against a jacket of 36) and pale blouse V (70-78) read as a man's dinner jacket. (2) Officer A's arm comes in from the top right and stops as a pale, palm-down claw about 20-25 px above the tote's handle. The hand reaches 141 graded, as bright as the satchel's clasp and well above the tote (90). It grips nothing. (3) The light is even product light, not a lit island. The near bench top is the brightest large area in the frame (graded 114-127, raw 158-168), a flat grey slab over the lower third. Its brushing reads as wood grain. The frame mean is 61, against 26 for purses. (4) The tote's oval maker's plate is back. It is a bright debossed stamp about 12x6 px just under the rim, 19-26 levels over its surroundings, where purses shows only noise (+5). (5) Colour has drifted from purses. The shoulder bag is lilac-grey nylon, not burgundy. The tote is dusty pink-brown, not cognac. The black satchel's flap reads slate (100-119).

## answers

Q1. Are the bags in the same order and in matching positions as in purses? Yes. Shoulder bag left, satchel centre, tote right. A 50/50 blend of the two graded frames shows no doubling. The bags match to within about 5 px: shoulder bag x about 140-445 against 145-445; satchel 492-775 against 495-770; tote 808-1165 in both, with its handle apex at about y 130 in both. The 180-degree turn of the LAYOUT["three bags"] marks and the camera about the bench centre worked.

Q2. Do all three read as intact? Yes, as objects. The shoulder bag is zipped, with its pull at the left and its strap whole. The satchel's flap is closed and the clasp is shut, and its crossbody strap loops down to the bench on the left. The tote is whole, with both handles and their tabs. All three seat with contact shadows. But three things in this frame do not match purses or the rules.
(a) The tote shows a stamp. At x 985-1000, y 266-273 there is a pale rectangular maker's plate, +19 graded (+26 raw) over a 5 px blur, about 12x6 px. In purses the same spot is +5, which is noise. props.remove_tote_plate() is called in load_props(), but it does not remove what this camera sees. Under DECISIONS that is a brand mark, and it has to go.
(b) The shoulder bag grades (74, 73, 81). That is a cool lilac-grey, and its crinkled surface reads as nylon. In purses it is (66, 57, 58), a burgundy leather. The cause is PROPS here: sat 0.55, against evidence_table's BAG_GRADE of 0.8. Cut between the two and it looks like a different bag.
(c) The tote grades (90, 68, 65), with blue at the level of green: dusty salmon-pink. Purses grades (67, 48, 31), cognac. The black satchel's flap grades 100-119 against a body of 46-57, so the black bag reads slate under the troffer's sheen.

Q3. Do the figures behind leave the bags clear? Nothing crosses a bag, so strictly yes. Four places still fail the bags.
(a) Dawn's chin touches the frame top (rows 0-8). The camera is at z TOP+0.48 = 1.34 m, about her chin height. Moving her back will not help: at any distance her chin projects to about y 15 at this tilt.
(b) The left leg of the shoulder bag's strap runs parallel to the edge of Dawn's upper arm from y 100 to 250. The whole strap loop sits inside her torso. It separates (strap 43-81 against jacket 20-40), but it is busy.
(c) The satchel's left side and its strap hardware sit on Dawn's hip and skirt at nearly the same value. At x 500-530, y 360-400 the bag is at 49-59 and the skirt at 54-58, so the satchel's left contour dissolves there.
(d) Officer A's hand hangs just above the tote's handle apex. It is a near-tangent, and it is the brightest thing above the bags. The cause is in _reach_point("tote_handle"): it puts the palm at hi.z + 0.052, so the hand hovers by design.
Two pale bits of set dressing also peek out round the tote: the edge of the glove box at x 1165-1172, y 270-330, and a corner of the clipboard sheet at x 790-815, y 343-352.

Stage: the other five frames have not changed since round 5. These still stand: the caps not seated at the back, Officer A's white splayed hand in the overhead, the open duffel's light interior, the grey-box scanner with its dead-black side, and the white-plastic tag on a wire string. Continuity: the overhead's ch05 layout and handbags' "three bags" layout put the bags in different places and orders. Do not cut those two together.

## fixes

- **priority:** 1
  
  **camera:** handbags
  
  #### problem
  
  Dawn is cut at the chin by the top edge of the frame: a headless torso in the top-left third. Her pale lapels and blouse V (graded 60-78 against a 36 jacket) read as a man's dinner jacket. With the camera at z 1.34 m, about her chin height, no move back or sideways keeps her chin off the frame edge.
  
  #### fix
  
  Take her out of this camera. In CAMERAS["handbags"]["cheat"], add "Dawn": (1.75, -1.10). That is about 1.3 x the half-field off the left edge, beyond the bench's +X end. Confirm in the render that no shadow of hers lands on the bench. Alternatively hide her: in apply_camera(), when name == "handbags", set hide_render=True on Dawn's holder and all its children_recursive, and restore them for the other cameras. The background behind the shoulder bag is then the block wall, which should hold at 18-30 graded (it is 19-25 now on the left). Do not keep her by raising the camera to crop at the chest (it would need z of about TOP+0.72 looking 27 degrees down), because that breaks the purses match. If she must stay for another reason, cut the lapel tint from about 1.3x to 1.1x the jacket and drop the blouse to about 0.06, so the torso stops reading as a tuxedo.
- **priority:** 1
  
  **camera:** handbags
  
  #### problem
  
  Officer A's arm comes in from the top right and ends in a pale, palm-down claw about 20-25 px above the tote's handle apex. It grips nothing, it sits near-tangent to the handle, and at up to 141 graded it is brighter than the tote (90). The cause is in _reach_point("tote_handle"): it puts the palm at hi.z + 0.052, so with the cheat to (-0.52, 0.55) the hand hovers by design.
  
  #### fix
  
  Make it a real grip or take it out. Grip: add a reach kind "tote_grip" in _reach_point(). Take the tote's mesh vertices in world space with z > hi.z - 0.012, and use their mean XY as the handle apex. Target the palm at (apex.x, apex.y, hi.z + 0.016). In a pose override for this camera (CAMERAS["handbags"]["pose"] = "ch05 grip" and POSES["ch05 grip"] = dict(POSES["ch05"], OfficerA={..., "reach_r": "tote_grip", "fingers": 72, "close_thumb": True})), curl the fingers so they pass under and round both handle rods. Accept the solve only if the report prints a palm error under 10 mm. Then confirm in the render that the fingertips hide behind the far handle and the knuckles sit on top. Hand value: the hand renders at raw 100-135 despite hands_stone(value=0.14), so print the resolved Base Color on the 'stone at hands' mix for OfficerA, and fix the link if it does not land. Aim for 60-80 graded. Remove (the fallback, and the cleaner match to purses, which has no hands): give this camera a pose with OfficerA {"behind": True, "look": "handbag-tote"} and no reach_r, so no arm enters the frame.
- **priority:** 2
  
  **camera:** handbags
  
  #### problem
  
  This is product light, not a lit island. The near bench top (graded 114-127, raw 158-168) is the brightest large area in the frame: a flat grey slab over the lower third, brighter than every bag. Its brushing reads as wood grain at this grazing angle. The frame mean is 61, against 26 for purses, so the plate has none of the noir falloff.
  
  #### fix
  
  Add a shadow-only flag for this camera. Make a plane 'handbags_flag', 1.4 x 0.42 m, at z = TOP + 1.05 over the strip of bench between the lens and the bags: centre about (0.45, 0.27), long side along X, covering roughly y 0.10-0.40. Set visible_camera, visible_glossy and visible_transmission to False, and show it only when name == 'handbags', toggled in apply_camera() the way tag_rake and floor_return are. Move it until the near bench grades 45-65 at (100-700, 560-700) while the bags' fronts keep their current values, and the tote reads as the strongest mass in the frame. For this camera also halve the bench_steel streak strength, or cut aniso from 0.34 to about 0.15 (set the node input in apply_camera and restore it after), so the top reads as brushed steel, not wood.
- **priority:** 2
  
  **camera:** handbags
  
  #### problem
  
  The tote's maker's plate is visible: a pale debossed stamp at about x 985-1000, y 266-273, +19 graded (+26 raw) over its surroundings. In purses the same spot is +5. props.remove_tote_plate() runs in load_props() but misses the spot this camera sees. This is a brand mark under DECISIONS.
  
  #### fix
  
  Find the stamp on the model. Build a BVHTree from the tote mesh in world space. Cast rays from the handbags camera through pixels (987-1000, 266-273) using camera.data.view_frame and the render resolution. Print the local hit points and the UVs at the hits (face loops plus barycentric weights). Then, inside your own module (props.py is shared), call props._retouch_tote_textures(h, box, dx) with a box of about 100x90 texels around that UV, and props._smooth_tote_plate(h, local_hit, 0.02). If the stamp is a different oval from the one already removed, run both. Check: the high-pass peak in that box (L minus a 5 px Gaussian blur) is at or below 6 graded.
- **priority:** 3
  
  **camera:** handbags
  
  #### problem
  
  The bag colours have drifted from purses. The shoulder bag grades (74, 73, 81), a lilac-grey nylon, against burgundy (66, 57, 58). The tote grades (90, 68, 65), a dusty salmon-pink, against cognac (67, 48, 31). The satchel's flap grades 100-119, so the black bag reads slate.
  
  #### fix
  
  Use evidence_table's BAG_GRADE for the bags: shoulder sat 0.8, val 0.55; tote sat 1.0, val 0.84, hue 0.50. Both modules then share one grade. The tote's raw blue of 56 is cool troffer sheen, so cut FINISH['handbag-tote'] spec from 0.4 to about 0.22 and raise rough_add from 0.2 to 0.32. Raise the satchel's rough_add from 0.12 to about 0.28. Targets in the graded handbags frame: tote body about (100-115, 72-80, 45-55), shoulder bag with R at least G+8 and R at least B+6, satchel flap at or below 75. Re-check the overhead's tote afterwards: round 5 found it mustard.
- **priority:** 3
  
  **camera:** handbags
  
  #### problem
  
  There are edge merges and slivers round the bags. The satchel's left side and its strap hardware sit on Dawn's skirt at the same value (bag 49-59, skirt 54-58 at x 500-530, y 360-400). The pale edge of the glove box shows to the right of the tote (x 1165-1172, y 270-330), and a corner of the clipboard sheet between the satchel and the tote (x 790-815, y 343-352).
  
  #### fix
  
  The satchel merge goes once Dawn is out (fix 1). In apply_camera(), when cfg.get('layout') == 'three bags', hide the objects whose names start with 'bench_gloves' or 'bench_clipboard' (they are in _STATE['dressing']), or slide the clipboard holder to (-0.80, -0.30) and the glove box to x -0.95. Then check that no pale shape touches a bag's silhouette.
- **priority:** 4
  
  **camera:** overhead (also wide, two_shot)
  
  #### problem
  
  Not re-rendered since round 5. Officer A's white, splayed hand is still the brightest thing on the tote. The duffel's interior is lighter than its outside. The caps are seated at the front only, with pale skull showing under the crown in profile. In the overhead's ch05 layout the bags sit in a different order and place from handbags' 'three bags' layout, so cutting from one to the other makes them jump.
  
  #### fix
  
  Apply round 5's fixes 1-3: fit the caps' bands to the head, give the ch05 hand a grip at a hand value of about 0.14, and give the open_zip() lining an albedo of about 0.012 with lips and zip tape. Then either set LAYOUT['ch05']'s three handbags in the same left-to-right order and spacing as 'three bags' (relative to the overhead's view), or note in the edit plan that overhead and handbags are never cut back to back.
- **priority:** 5
  
  **camera:** wide, empty, tag
  
  #### problem
  
  Unchanged since round 5. The scanner is a grey box with a flat-panel curtain, its right side grades to 0-1/255, and its monitor is a pale card with no spill. The tag still reads as cool white plastic on a wire-like string with no knot.
  
  #### fix
  
  Apply round 5's scanner fix in inspection_room_xray.py: 2 cm housing bevels, 9-10 lead-rubber curtain strips, a bezelled monitor with an 8-12 W area light 15 cm in front of it, and a 10-15 W area light at the exit end. Apply the tag fix: a card albedo of (0.50, 0.40, 0.26) that actually lands (check raw near (175, 145, 100)), twisted jute twine, and a lark's-head knot at the eyelet.
