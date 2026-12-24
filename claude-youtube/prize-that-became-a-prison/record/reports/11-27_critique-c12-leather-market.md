# critique:C12:leather_market

*Helper report, 2026-11-27 07:59 UTC*

## scores

**composition:** 6

**lighting:** 6

**materials:** 5

**set_dressing:** 5

**grounding_scale:** 7

**cast:** 5

**story_read:** 6

**technical:** 7

**pro_level:** False

## verdict

Better than round 3. Five things improved. The corner post no longer splits the handover. The lane floor now has a long sheet of water that reflects Dawn's legs and a batten, so the floor reads as wet. The two hooked bags under the counter break up its face. The stallholder's warm sleeve is told apart from the organiser's suit. The purchase frame no longer has a face sliver or a claw hand. The wide is now a strong frame: a lit island at a third, haze, a vanishing lane, feet planted with reflections. The other two frames do not match it yet.

The purchase shot still shows a hand on a handle and a hand hovering over a bag that sits flat on the counter. The 3.8 deg tilt, which lifts the organiser's end about 4 cm, cannot be seen from a camera 1 m above the counter. The stall shot is lit evenly and softly, with no light hierarchy. Its bags hang like a catalogue in candy colours (mint, baby blue, pink, mustard), each with the same white tag. Apart from the bags, the shop has almost no dressing.

Measured on the graded frames:
- Purchase: p99 is 132 and the bag body averages about 40/255, so the whole frame is low-contrast grey.
- Stall: two light fittings are cut by the top edge at x 439-516 (graded 165) and x 991-998. The right fifth of the frame (x 1080-1280) averages 13.6.
- Wide: 23% of pixels are below 8. The two shutter flanks cover 56% of the width (means 14 and 10).

It would still read as amateur next to a fern reconstruction, mainly because of the close-up. That shot is the beat, and it does not show the action.

## answers

1) Can you tell the organiser lifting the handle from the seller letting go?
Only who takes the bag; not lifting or letting go.
- **Who takes it:** the organiser's closed fist on the grab handle reads as taking hold, and the stallholder's open hand reads as the giver. A viewer gets that the bag goes from right to left.
- **Nothing shows a lift:**
  - The bag lies flat on the counter, with an unbroken soft contact shadow along its whole bottom. I checked this on an autocontrast crop of the raw frame.
  - The 3.8 deg tilt (about 4 cm at his end) is hidden: the camera is at z 1.92 looking down about 35 deg, and that end is the far-left corner of the bag.
  - The nylon around the tabs does not visibly tent. The 2.2 cm vertex lift is lost under the top light.
  - The handle reads as two straight round posts with the fist on top. That is because the rubber sleeve covers 19 of its 33 points (i 7-25), so the flat webbing legs barely show. One leg also ends in a curled flap that looks like peeled tape.
  - The arm shows no strain: the elbow is soft and the shoulder level.
- **The seller's hand does not read as letting go:**
  - It is flat and palm down, with straight, parallel fingers, 1-3 cm above the zip pulls.
  - From above, that gap is invisible and the hand casts no shadow of its own on the nylon. It reads as patting, presenting ("this one") or about to press down.
  - A hand that has just let go would be withdrawing: palm turning up or toward the receiver, fingers opening, wrist pulled back.
- **In the wide:** you cannot tell them apart at all. Two hands meet on a dark bag, which reads only as "a handover".
- **If this shot will move:** the clearest fix is to animate it, the organiser's end rising 0 to 10 cm while the palm lifts and turns away over about 1.5 s. Fixes 1-2 make the still read on its own.

2) How legible are the figures in the wide?
Dawn is the best-read figure in the stage. The other two are legible but compromised.
- **Dawn:** her black dress against the lit floor and the grey shutter, her stone skin and her bun give a clean silhouette, and her feet are grounded by their reflection. Her hands are still the weak point: both are forward at the belly, with the right hand open and fingers pointing at the stall. It still reads as a small reach or a "wait" gesture, not standing back.
- **The organiser:**
  - His mid-grey casual suit sits on a grey tile wall full of pale bags. His head overlaps a white hobo bag (screen x ~660-690, y ~290-340), so his head barely separates from it.
  - Worse, the white structured tote on counter hook 1 (y1-0.20 = 5.15) hangs exactly at his left hip (x ~690-715, y ~420-470). In the wide it reads as a white handbag he is carrying, which muddles a story about one specific black bag.
- **The stallholder:**
  - His face reads, frontal and lit.
  - He is jammed against the near stall's front corner at (1.25, 2.55), which ends at screen x 843. His back and shoulder are cut, and his head sits 25 px from that edge, as if he were in a window.
  - By projection from the current camera (-0.70, -1.75), the line past that corner reaches x 2.44 at y 5.18, and he stands at x 2.29.
- **As a group:** all three sit in a 270 px band (x 570-840). That is acceptable for a wide only if each one separates in tone, and right now two of them don't.

3) What about the mix of bags and shop dressing?
Bags dominate and the dressing is thin.
- **Improvements:**
  - yaw jitter on the side walls
  - a stacked clump on the overhead rail
  - the two counter-hook bags
  - a lower shelf
  - a stool and one cable down the left wall
  - tape, folded carriers and blank tags on the counter
- **What the bag mix still gets wrong:**
  - **Palette:** mint, powder blue, candy pink, mustard, teal and white read as a pastel boutique or toy shop, not a night-time counterfeit-leather wholesale stall. That stall would be mostly cognac, tan, brown, black, burgundy and taupe, with rare accents.
  - **Repetition:** the hobo/shoulder silhouette repeats 8+ times in the stall frame, and the structured tote at least 4 times (grey, pink, white, beige).
  - **Spacing:** the back wall still shows grid mesh between almost every bag. Real stalls pack them edge to edge and overlap them.
  - **Tags:** every bag carries the same bright white rectangle in the same place, which makes a dotted pattern across the wall.
- **Non-bag dressing:** almost none. No cartons of stock, no clear poly dust-bag bundles, no reach-pole for the high hooks, no fan or clip lamp, no grime on the floor tiles. The stall frame's right fifth (x 1080-1280, mean 13.6/255) is an unlit void where the stock pile behind a stall would be.
- **The lane in the wide:** the crates, drain and cables carry it fine. But the half-up shutter on the near right shows only a black slot under its bottom bar (x 870-1280, y 410-720).

## fixes

- **priority:** 1
  
  **camera:** purchase
  
  #### problem
  
  The lift cannot be seen. The bag's full bottom rests on the counter with an unbroken contact shadow. The 3.8 deg tilt (about 4 cm at the organiser's end) is hidden from a lens 1 m above the counter. The nylon does not tent under the handle. The rubber sleeve covers 19 of the handle's 33 points, so the handle reads as two straight round posts under the fist.
  
  #### fix
  
  1. In hero_bag(), raise the tilt from math.radians(3.8) to math.radians(9.0), keeping the same pivot (BX+0.33, BY, TOP). The organiser's end then rises about 10 cm.
  2. Raise the tent: vertical = inv @ (0, 0, 0.040), with radius 0.15 in place of 0.115, so the top visibly peaks under the tabs.
  3. Shorten the sleeve to the crown: crown points 12 <= i <= 20, sleeve r 0.012.
  4. Raise mid_z to tab.z + 0.07 and use arch = sin(pi*t)**0.7. The flat 32 mm webbing legs then show and leave the tabs at about 35-40 deg.
  5. Drop the purchase camera so the gap shows. Try CAMERAS['purchase'] loc (2.20, 3.70, 1.38) with the aim kept at (1.458, 4.942, 1.105), then lens 50. The line of sight then grazes the counter top (0.905), and a lit counter sliver with a dark wedge of shadow opens under the lifted end.
  6. Check from the camera that this gap is at least 15 px tall and that the bag's own long handles hang free from the lifted end.
  7. Re-solve bag_top() and the grip after the tilt.
- **priority:** 1
  
  **camera:** purchase
  
  #### problem
  
  The seller's hand reads as hovering, presenting or patting the bag, not letting go. It is flat and palm down, with straight parallel fingers (curl 11), only 3 cm above the nylon (contact push + (0.018, 0, 0.03)), and it casts no separate shadow.
  
  #### fix
  
  In pose_buy, re-pose the stallholder's left hand as a withdrawing release:
  - Wrist target push + (0.10, 0, 0.12), i.e. 10 cm back toward him and 12 cm up.
  - contact = push + (0.06, 0, 0.08).
  - palm_normal (-0.55, 0.10, 0.45), so the palm half turns up and toward the organiser.
  - curl 22, with 8-10 deg finger spread and the thumb abducted 25 deg.
  - Raise his chest lean from 18 to 10 so the arm is coming back, not pressing.
  
  Check from the camera:
  - The heel and fingertips sit 8-12 cm clear of the bag.
  - The palm's underside is visible as a lighter plane.
  - The hand's shadow falls on the nylon apart from the hand (keep hero_alley raking from his side; trim 2.1 to 2.6 if the shadow is soft).
- **priority:** 1
  
  **camera:** wide
  
  #### problem
  
  Two problems with the figures:
  - The stallholder is pinched by the near stall's front corner at (1.25, 2.55), which ends at screen x 843. His back is cut and his head sits 25 px from the edge, like a mannequin in a window.
  - The white tote on counter hook 1 (y 5.15) hangs at the organiser's hip and reads as a bag he is holding.
  
  #### fix
  
  1. Move CAMERAS['wide'] loc from (-0.70, -1.75, 1.54) to (-0.85, -1.20, 1.54), keeping aim (0.80, 5.35, 1.30) and lens 27.
  2. By my projection, the line past the corner then reaches x 2.72 at y 5.18, instead of 2.44, which clears the stallholder (x 2.29) by about 0.3 m. The figures also grow by about 10%.
  3. Verify with world_to_camera_view that every bone of the stallholder lies left of the corner's projected x, and that Dawn's toes stay at least 30 px above the bottom edge (my estimate is about y 590).
  4. In counter(), move hook 1 from y1-0.20 to y0+0.47 (4.62), so both hooked bags hang near the camera end, clear of the organiser.
  5. Give that bag a dark leather (espresso, about (0.09, 0.05, 0.03)).
- **priority:** 2
  
  **camera:** stall
  
  #### problem
  
  The bag palette and tags read as a pastel boutique: mint, powder blue, candy pink, mustard, teal and white. Every bag has an identical bright white tag in the same place. The hobo silhouette repeats 8+ times and the tote 4+ times, with grid mesh visible between almost every bag. The wide also shows a pale bag directly behind the organiser's head.
  
  #### fix
  
  1. Replace the recolour table used by hang_wall and shelf_bags with a weighted market palette:
  - 25% black or espresso: (0.02, 0.02, 0.02), (0.09, 0.05, 0.03)
  - 30% cognac, tan or brown: (0.36, 0.17, 0.07), (0.45, 0.30, 0.17), (0.20, 0.11, 0.06)
  - 30% neutrals: burgundy (0.22, 0.04, 0.06), taupe (0.32, 0.28, 0.24), navy (0.05, 0.07, 0.14), stone (0.35, 0.35, 0.34)
  - 15% accents, at most one per row: oxblood, dusty green
  2. Remove mint, baby blue, candy pink and mustard.
  3. Bag spacing: set it to 0.80-0.90 of bag width, so neighbours overlap 2-6 cm, with alternating 1 cm offsets along the wall normal so the overlaps don't intersect.
  4. Do not put the same model on two neighbouring hooks.
  5. Tags:
  - Probability tags=0.4.
  - Size scaled 0.75-1.25.
  - Yaw +/-35 deg, and half of them hidden behind the strap.
  - Albedo 0.55-0.65, warm off-white, not 0.9 white.
  6. For the wide, give dark leathers to the bags whose projected centres fall within 50 px of the organiser's or stallholder's head (check with world_to_camera_view).
- **priority:** 2
  
  **camera:** stall
  
  #### problem
  
  Apart from the bags, the shop has almost no dressing. The right fifth of the frame (x 1080-1280) is a dead void averaging 13.6/255. The floor tiles are spotless.
  
  #### fix
  
  In hero_stall():
  1. Put a carton stack at the open alley corner around (2.0, 3.80, 0): three bevelled boxes (0.50 x 0.40 x 0.34, 0.45 x 0.35 x 0.30, 0.40 x 0.32 x 0.28) in kraft (0.33, 0.23, 0.13), roughness 0.85, blank with no print, the top box turned 12 deg and its flap open 30 deg.
  2. Set TRIMS['stall']['hero_alley'] = 1.6 so the boxes read at 25-35/255 graded.
  3. On shelf_bags 'hero_shelf_lo', add four bundles of folded bags in clear poly: a box 0.34 x 0.26 x 0.08 with transmission 0.6, roughness 0.25 and a crinkle bump (noise scale 40, strength 0.15).
  4. Lean a 1.8 m steel reach-pole with a hook tip against the side wall left of Dawn.
  5. Grime the floor tiles: a grout darkening of -0.08 and a noise-masked traffic path toward the counter (value -0.06, roughness +0.12).
- **priority:** 2
  
  **camera:** wide
  
  #### problem
  
  Dawn's hands are still forward at belly height, with the right hand open and fingers pointing at the stall, which reads as a small reach or a 'wait' gesture. The same pose_buy result reads the same way from this lens.
  
  #### fix
  
  In pose_buy, set Dawn's l_arm (4, 6, 14), r_arm (6, -12, 62) and fingers 42.
  
  The pose to get: the left arm hangs and the right hand comes across low to hold the left wrist, about 5 cm in front of the skirt.
  
  Check from the wide:
  - Both elbows sit at her sides.
  - No fingertip points toward the counter.
  - Neither hand intersects the dress.
  
  If the wrist hold is fiddly, hang both arms (4, 5, 15) with curl 40.
- **priority:** 3
  
  **camera:** purchase
  
  #### problem
  
  The frame is flat and low-contrast: graded p99 132, bag body about 40/255. The nylon looks like lumpy rubber (Tripo high-frequency dents) with no fold highlights. The bag barely separates from the shaded counter, and the grey tile wall at right competes.
  
  #### fix
  
  1. Add a Corrective Smooth modifier (factor 0.6, 8 iterations, only_smooth) to the duffel meshes to remove the dents but keep the big folds.
  2. Add a nylon weave bump: a Wave or Brick texture at scale 900-1200, strength 0.03.
  3. Set the bag's specular to 0.45 with roughness 0.38, so the rakes draw streaks along the folds.
  4. Raise TRIMS['purchase']['hero_alley'] to 2.8 for a harder raking key from the stallholder's side.
  5. Cut stall_spill from 0.38 to 0.25.
  6. Gate the tile wall at right with a 0.4 m blocker or a light-linking exclusion, so it falls to about 20/255.
  7. Aim for the bag's lit fold edges at 110-140 graded, with its body at 20-30.
- **priority:** 3
  
  **camera:** wide
  
  #### problem
  
  The right flank is dead. The half-up near-right shutter (stall (1, -0.15)) shows a pure black slot under its bottom bar (x 870-1280, y 410-720). Together with the left shutter, 56% of the frame width carries nothing.
  
  #### fix
  
  Behind the half shutter, place a dim stock interior:
  - Two carton stacks and a crate of bags in poly, at about (1.9, 1.2, 0) and (2.3, 0.6, 0).
  - A weak cool area light inside (0.6 x 0.4 m at z 0.9, 6-10 W, visible_camera False).
  
  The slot should then read at 12-20/255 graded, a hint of a closed stall full of stock, without competing with the hero stall.
- **priority:** 3
  
  **camera:** stall
  
  #### problem
  
  Two problems:
  - Dawn's bun sits at the edge of her skull's silhouette as a second ball, like an earmuff, and the bald stone crown dominates.
  - Two light fittings are cut by the top edge, at x 439-516 (graded 165) and x 991-998 (137). The round-3 1 deg tilt did not clear them.
  
  #### fix
  
  1. Turn Dawn's 'look' holder about 18-20 deg anticlockwise (toward the camera), re-solving aim_head_iter to the same target, so the bun lies inside the skull's outline from this camera.
  2. Tilt the camera: aim z from 1.15 to 1.02, about 1.6 deg, or about 26 px.
  3. Check that her shoes stay at least 20 px above the bottom edge.
  4. If they do not, keep the aim and instead set visible_camera False on the hero_ceil_a/b tube emitter meshes for this camera only, in apply_camera.
- **priority:** 4
  
  **camera:** purchase
  
  #### problem
  
  A dark rectangle (the folded carrier-bag stack, graded about 60) is cut by the bottom frame edge at x 320-500 and reads as an unexplained slab.
  
  #### fix
  
  Move the folded_carrier stack 0.15 m further along +Y on the counter (out of frame), or move it fully into frame with its edge 40 px above the bottom, turned 20 deg so its bevelled corner shows.
