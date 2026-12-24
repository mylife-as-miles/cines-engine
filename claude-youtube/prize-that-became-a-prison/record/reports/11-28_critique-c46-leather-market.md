# critique:C46:leather_market

*Helper report, 2026-11-28 04:42 UTC*

## scores

**composition:** 5.5

**lighting:** 5.5

**materials:** 5

**set_dressing:** 4.5

**grounding_scale:** 6

**cast:** 5

**story_read:** 4.5

**technical:** 6

**pro_level:** False

## verdict

Not at the bar yet. The wide is still the one strong frame: a lit stall island near the right third (column means about 69 against 10 to 17 for the shutter walls), haze, a wet lane and a drain channel leading the eye, three figures at the counter. The other two angles let it down. In the purchase frame the buyer looks like he is resting a hand on the handle, not lifting the bag. The stallholder's hand is raised palm-up, about 25 to 30 cm above the nylon, which reads as "stop" or "hands up", not as letting go. The organiser's face is cut at the nose. The stall frame is flat (p99 L 40, nothing hot, Dawn not separated from the dark lower wall), a large flat counter-front slab fills the bottom right, and the duffel still holds its lift pose with nobody touching it. The biggest problem is in the story. Every stock bag is one of the three gift models, and the palette still gives them gift colours: a cognac stock tote using the hero tint (Codex's report is confirmed), black as the most heavily weighted colour, burgundy and oxblood satchels and hobos, raspberry or mauve bags (graded hue about 325 to 336) around the stallholder in the wide and behind the handover in the purchase frame, and a black tote hung on the counter front. As it stands, the market reads as the place the gifts came from. There is also a logo-like gold emblem pair on a bag at the right post. It is the most saturated thing in the stall frame (C 18) and shows again, out of focus, at the top edge of the purchase frame.

## answers

1) Do the supported duffel end and the handle grip make the lift read in the purchase frame? Only partly. The 9 degree tilt about the far bottom edge (hero_bag, pivot BX+0.33) does lift the near end about 9 cm, and an autocontrast crop shows a gap under it with the organiser's trousers visible through it. In the graded frame that gap sits in L below 8 and disappears, and the nylon body is undeformed (no sag, no folds pulled toward the handle), so it reads as a bag lying at an angle. The grip reads as resting. The back of the hand sits flat on top of the loop, the wrist is bent back about 80 degrees, the fingers droop over the far side, and the knuckles sit above the handle crown rather than wrapped around it. The forearm is near vertical with no line of pull, and the webbing arch is symmetric (mid_z +0.070) instead of drawn up into the fist. A lift needs the wrist straight in line with the forearm, the sleeve inside the curled fingers, the webbing taut toward the hand and a visibly larger, lit gap under the near end.

2) Does the seller's withdrawing hand read as release? No. The hand is vertical with an open palm and raised fingers, high at the top right of the frame (wrist about 25 to 30 cm above the bag; the code uses clearance=0.10 and contact z +0.08, and palm_normal (-0.55, 0.10, 0.45) turns the palm up toward the buyer). It reads as "stop", "wait" or a protest. In the wide the same raised open palm next to his face reads as hands up. Release needs the hand low and close to the nylon, palm down, fingers loose and trailing, with the wrist leading back toward his body.

3) Does the wide keep a clear counter transaction with the subdued stock? Mostly yes. The 0.52 display tone calms the wall, the bag sits between the two men, they face each other, and Dawn stands a step back in the lane. Three things still muddy it. The stallholder's raised palm reads as a gesture rather than a handover. Dawn's right hand hangs open and palm-up beside her hip (a hovering hand, which the brief rules out). Raspberry and burgundy stock bags (hue about 330) frame the stallholder's head and pull the eye off the bag. The black duffel also merges with the organiser's dark sleeve, so its silhouette is only clean against the mid-grey wall.

4) Apparent marks. There is no legible text. (a) A dark bag in the hero_post column at the right of the stall frame (about x1010-1050, y210-260) carries two gold emblem shapes that read like a monogram or logo. They are the most chromatic pixels in the frame (C 18, hue 111). (b) The same yellow appears out of focus at the top edge of the purchase frame (about x1130-1180, y0-25, C 15.5), cut by the frame. (c) In the wide, a bright skylight panel is cut by the top edge (x410-470, y0-50, mean 57). That breaks the rule against cutting a bright fitting at the frame edge. Gold clasps on the satchels are not letter-like, and the tags are blank.

5) The largest remaining structural issue across the three angles is story, not craft. The stock is built only from the gift models (handbag-tote, satchel, shoulder), and leather_market_set.LEATHER plus Palette.pick still give them gift colours. Index 0 is cognac, and place_bag forces the stock tote to the hero tint (0.395, 0.120, 0.010). I confirmed that tote behind Dawn's head in the graded stall frame at hue 63-68 and C 12.5-13.3, which is the gift target. Black (index 5) carries the heaviest weight, 15. Burgundy and oxblood satchels and hobos and dusty-rose or raspberry bags appear in all three angles. The counter has a black tote hung on its front (colour 5). The second structural issue is continuity: the stall frame keeps the purchase deformation. The bag stays tilted 9 degrees, the grab handle stands up on its own, and the duffel, seen end-on, reads as a backpack with a mustard shelf tote merging into its base.

## fixes

- **priority:** 1
  
  **camera:** all (stall most)
  
  #### problem
  
  The stock repeats the gifts. The models are the gift models, and the colours include cognac (the stock tote is forced to the hero tint), black (the heaviest weight), burgundy, oxblood and dusty rose. In the graded stall frame a stock tote sits at hue 63-68, C 12.5-13.3, matching the gift tote. A black tote hangs on the counter front, and raspberry bags (hue 325-336) appear in the wide and the purchase frames.
  
  #### fix
  
  In leather_market_set.py: delete the hero-tint override on line 455 (always use LEATHER[colour]). In Palette.pick, set the weights for indices 0 cognac, 3 oxblood, 4 burgundy, 5 black and 13 dusty rose to 0, and draw only from tan-to-taupe greiges, chocolate, charcoal, navy, olive, bone, mustard, bottle green and slate. Also change tan (0.38, 0.24, 0.13) to a cooler taupe, because after the grade it sits close to cognac. In the stack line, (col + randrange) % len(LEATHER) bypasses the weights, so redraw that colour from the allowed list. In counter(), change the hung tote from colour 5 to 14 (slate) and keep the shoulder bag at 2. Break the gift silhouettes: give every stock handbag-tote a non-uniform scale (for example Matrix.Diagonal((1.25, 1, 0.8, 1)) inside M4), and add 15-20 simple procedural non-gift pieces (box briefcases, belt coils on a hook rail, small zip pouches, backpacks built from setkit.box with bevel 0.01) on hero_post, hero_front and the back wall visible behind the counter. Then re-measure the graded stall: no stock bag between hue 50-75 with C above 10, and none at hue 300-345.
- **priority:** 1
  
  **camera:** purchase
  
  #### problem
  
  The stallholder's raised open palm (about 25-30 cm above the nylon, palm up toward the buyer) reads as stop or hands up, not release.
  
  #### fix
  
  In pose_buy, change the stallholder's rest_hand call. Set clearance 0.10 to 0.03. Set contact to push + Vector((0.09, 0.01, 0.03)) so the hand sits behind the push point, back toward his body. Set wrist_target to push + Vector((0.18, 0.0, 0.07)). Set palm_normal to (0.15, 0.0, -0.99) so the palm faces the bag, fwd_dir to (-0.85, 0.05, -0.25) and curl to 18. Drop the chest lean from (10, 2) to (6, 2) so the arm reads as drawing back. Check the purchase frame: the fingertips should be 2-4 cm above the nylon, in the lower half of the frame, not near the top edge.
- **priority:** 2
  
  **camera:** purchase
  
  #### problem
  
  The buyer's hand rests on top of the loop with the wrist bent back about 80 degrees, and the webbing arch is symmetric and slack, so there is no lift. The near-end gap is crushed below L 8 in the grade.
  
  #### fix
  
  In hero_bag, raise the tilt from 9 to 15 degrees about the same pivot, and pull the handle crown toward the hand: mid_z offset 0.070 to 0.10, the arch peaked toward the wrist (use arch = sin(pi*t)**0.7), and twist set to 0 so the strap reads taut. In pose_buy, set the organiser's wrist_target to grip + Vector((0.0, -0.01, 0.075)) (directly above the sleeve), fwd_dir to (0.95, 0.0, -0.3), palm_normal to (0.0, 0.3, -0.95) and curl to 85, with contact at grip + (0, 0, 0.012) so the sleeve sits inside the curled fingers. Raise the shoulder by adding 'r_arm' elevation (+8 forward) so the forearm angles up from the elbow. Light the gap: add an area light 0.3 x 0.1 at (BX-0.40, BY+0.35, TOP+0.04), energy about 3, aimed through under the near end and light-linked to the counter_top only, so a thin lit counter strip shows beneath the lifted bag.
- **priority:** 2
  
  **camera:** stall
  
  #### problem
  
  The duffel keeps the lift pose: tilted 9 degrees, with the grab handle and sleeve standing up and nobody holding them. Seen end-on it reads as a backpack, and a mustard shelf tote merges into its base.
  
  #### fix
  
  Store the bag's matrix_world before the tilt in _STATE['bag_rest']. In apply_camera for beat 'look', restore it, hide_render 'duffel grab handle', 'duffel grip sleeve' and the 'grab tab *' and 'grab seam *' objects (or build a flat variant), and turn the bag about 70 degrees about Z so its long side faces the camera at loc (-0.92, 4.95). Change the mustard bag on hero_shelf_hi directly behind the duffel to charcoal (index 6), or shift seed 41, so the duffel has a clean silhouette.
- **priority:** 3
  
  **camera:** stall
  
  #### problem
  
  Flat light: p99 L 40, median 9.7, no hot area. Dawn's black top merges with the dark lower wall, and the counter front is a big flat grey slab across the bottom right.
  
  #### fix
  
  Set TRIMS['stall'] to {'counter_bag_rim': 0.0, 'hero_alley': 0.8, 'hero_ceil_b': 1.6, 'hero_ceil_a': 0.6} so the back wall is the hot area and the counter foreground falls off. Add a narrow cool area light (0.6 x 0.1, energy about 6) above and behind Dawn at (2.4, 6.3, 2.5), aimed at her head and shoulders and light-linked to the cast, for a rim. Reframe to cut the slab: loc (-0.92, 4.95, 0.9) to (-0.80, 5.25, 1.05) and lens 24 to 28, aim (3.6, 5.7, 1.15), so the counter takes no more than a quarter of the frame and the wall rises behind Dawn's upturned head.
- **priority:** 3
  
  **camera:** purchase
  
  **problem:** The organiser's face is cut at the nose line. The handover has no eyeline, and the frame top runs through his face.
  
  #### fix
  
  Either include his eyes, looking at the stallholder (loc z 1.38 to 1.48, aim z 1.145 to 1.22, lens 42 to 38, so the eyes sit at about 15 percent from the top), or crop clean at the chin (aim z to 1.05). The first is preferred because the eyeline carries the transaction. Check that the stallholder's lowered hand stays in frame afterwards.
- **priority:** 3
  
  **camera:** stall, purchase
  
  #### problem
  
  Logo-like gold emblem pair on a dark bag in the hero_post column. It is the most saturated element in the stall frame (C 18) and appears out of focus at the purchase frame's top edge.
  
  #### fix
  
  In hang_wall for 'hero_post' (seed 81), force flip = math.pi for every bag so the emblem face turns to the post, or restrict that column to handbag-tote. Better still, in leather_market_mats.recolour, clamp the hardware: mix the texture with its own saturation multiplied by 0.35 wherever the texture's HSV saturation is above 0.5, so gold hardware reads as dull metal everywhere.
- **priority:** 4
  
  **camera:** wide
  
  #### problem
  
  Dawn's right hand hangs open and palm-up beside her hip (a hovering hand). The skylight panel is cut by the top frame edge (x410-470).
  
  #### fix
  
  In pose_buy, set Dawn's r_arm (6, -12, 62) to about (14, 4, 70) and l_arm to (14, -4, 70) with fingers 30, so her hands meet loosely in front at the waist, then check it from the wide and the purchase frames. Turn off emission on the roof-light panel for the wide (add it to TRIMS['wide'] at 0, or hide_render it), or lower the camera aim from 1.30 to 1.22 so the panel leaves the frame without cutting the battens.
- **priority:** 4
  
  **camera:** purchase
  
  #### problem
  
  The duffel surface shows faceted, crumpled polygons and a plastic sheen (it reads as a bin bag). The tab displacement adds hard creases near the grip.
  
  #### fix
  
  After the tab displacement in hero_bag, add a SUBSURF modifier (levels 1, render_levels 2) and set use_smooth on every polygon of the bag meshes. Widen the falloff radius from 0.15 to 0.22 so the pulled folds stay soft. In mt.nylon, add a fine weave bump (about 900 per metre, strength 0.04) and raise roughness by about 0.1 so the sheen breaks into fabric.
