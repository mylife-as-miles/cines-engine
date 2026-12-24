# critique:C52:leather_market

*Helper report, 2026-11-28 10:02 UTC*

## scores

**composition:** 5.5

**lighting:** 5.5

**materials:** 5

**set_dressing:** 6

**grounding_scale:** 5

**cast:** 5

**story_read:** 5

**technical:** 5.5

**pro_level:** False

## verdict

Not at the bar yet. Mean 5.3, lowest 5. The wide is still the only frame that would sit in a fern film. It has a lit stall island (graded column means 71 and 54 against 9 to 18 for the shutter walls), haze, a wet lane and a drain leading the eye, and the two men at the counter with the duffel between them. The other two angles still fail at their own beats.

The strongest remaining structural issue is the purchase close-up. Its camera and its hand solve put the handoff where nobody can see it. The bag is a dark mass (graded L about 17) filling the middle of the frame. The buyer's fist sits knuckles-up above it, because his wrist target is about 10 cm below the grip. The handle webbing ends inside his wrist instead of passing through his curled fingers. The duffel's own two carry handles hang slack, which says nothing is being lifted. The seller is a shapeless dark blob cut by the right frame edge, with a pale hand hanging next to it. The tilt is in the geometry: brightening the raw 2.2x shows the gap under the lifted end. But the grade crushes it to dark-on-dark, so on screen the bag is still resting.

In the stall angle the camera sits at counter-top height (z 0.90 against a top at 0.905). The bag's base therefore sits on a horizon line, directly over the brightest line in the lower frame: the counter's steel edge band, graded about 71 to 85 against the bag base at about 15. This floats the bag instead of settling it. That angle also drops the grab handle the other two angles show. The mustard tape roll beside the duffel is the most saturated object in that frame.

For animation, much of this stage is built from per-camera cheats that cannot survive a moving camera or a cut between angles:
- The wall bags drop to 0.52 value in the wide only.
- The ceiling battens are trimmed 0.6x to 3.1x per camera.
- The haze density is set per camera.
- The bag swaps between two meshes per beat, and its fittings appear and disappear with it.
- One rim light is linked to the bag alone.

## answers

1. Does the buyer visibly take the load as the seller withdraws? No.
- The near end is tilted 9 degrees, and brightening the raw 2.2x shows a gap over the counter. In the graded frame the bag is a dark block (L about 17) over a dark counter, so the gap does not read.
- The buyer's right hand reads as a raised fist. In pose_buy the wrist target is grip + (-0.032, -0.005, -0.099), about 10 cm below the grip. That points the hand up, knuckles to the sky, and the flat "duffel grab handle" webbing goes into the heel of the hand and the wrist (visible at 4x). It never passes between his fingers and palm.
- The duffel's own two carry handles hang in slack loops below the body, which tells the eye the bag is still resting.
- The 0.03 mm thumb-to-sleeve figure cannot be seen: the rubber "duffel grip sleeve" is buried inside the fist.
- The seller's withdrawing hand is a limp, palm-out hand hanging from a dark mass cut by the right edge of the frame (x 1150 to 1280, y 400 to 620). His forearm, cuff and body never read. A 43.92 mm gap in empty air reads as a hand hovering, not as a hand letting go.
- The frame is a medium shot of a bag, not a controlled close-up of two hands. The left quarter is dead shutter (graded column means 17 to 20).

2. Does the bag in the stall angle settle against the counter? No.
- The stall camera's z is 0.90 and the counter top is at 0.905. You see the top edge-on, so there is no top plane and no visible contact shadow.
- The bag's base (graded about 15) sits on the bevel and the counter_band line (graded 71 to 85), the brightest line in the lower half of the frame. That outlines the contact like a gap. This also misses the C49 ruling: the counter edge is neutral in hue (a and b near 0) but not dark.
- The rest mesh has no squash or belly: the duffel reads as a rigid pillow on a shelf.
- Continuity: in the "look" beat the bag swaps to the rest mesh and hides the grab handle and reinforcement tabs, so the duffel in the stall angle lacks the handle the other two angles show.

3. In the wide, are Dawn's hands and the transfer clear enough to establish the transaction?
- The transfer: mostly yes, and this is the stage's best read. The organiser's raised hand is on the bag, the stallholder's hands are on its far end, the near end is tilted, and Dawn's eyeline goes to the bag.
- Its weaknesses: the duffel's dark lower half merges with the stallholder's dark jacket and the dark counter front. A navy shoulder bag sits right behind the stallholder's head, the most chromatic thing in the island (raw b -5.4), and pulls the eye off the bag.
- Dawn's hands are not clear in the right way. Both forearms are out in front, palms up and fingers apart, as if she were miming a tray or presenting. The code's intent ("hands loosely gathered at her waist") does not read. With her back three-quarters to us, the two pale hands float.

4. The C49 checks (no gift colours, no cognac tote, stock chroma below the gifts', dark neutral counter edge, mustard away from the duffel):
- No cognac tote on display: holds. The counter tote is slate and the hung shoulder bag is chocolate.
- No gift colours: the stock dye table holds. Stock chroma in the stall stays at or below about 7.6 (raw Lab, 16 px block means), in line with your 7.85.
- Mustard away from the duffel: only in the letter. Dye 11 is kept to distant stalls, but counter_tape is a mustard/kraft roll at (0.46, 0.27, 0.095). In the stall angle it sits right at the duffel's end, and at about 12 raw chroma (16 px block mean) it is the most saturated object in the frame. The grade mutes it to near-neutral, but it is still the warmest accent next to the hero bag.
- Counter edge in dark neutrals: hue passes, value fails (see question 2).

5. What breaks once things move:
- display_tone (0.52 for the wide only) and the TRIMS (hero_ceil_a 3.1x in the wide against 0.6x in the stall; counter_face_reflection, hero_alley 0.8 to 2.8) would pop on any cut or camera move between angles.
- Per-camera haze (0.006 against 0.004).
- The two bag meshes swap per beat and the fittings toggle with hide_render.
- counter_bag_rim is linked to the bag only, so it will look sourceless when the camera orbits.
- rest_hand is a one-time IK solve, so hand contact will drift as soon as the bag moves.
- The 9-degree rigid pivot will read as a box hinging, not a soft bag lifting; the slack Tripo handle loops will not swing.

## fixes

- **priority:** 1
  
  **camera:** purchase
  
  #### problem
  
  The handoff is not framed: the bag fills the frame, the seller is a blob at the right edge, and the hands are on the periphery.
  
  #### fix
  
  Restage it as a profile two-shot of hands across the counter's short end. In CAMERAS['purchase'] set loc=(1.60, 3.80, 1.24), aim=(1.50, 4.95, 1.10), lens=50, fstop=2.8, and focus on an empty moved to _STATE['grip']. The organiser enters from frame left, the stallholder from frame right, the bag runs across the frame in profile, and the counter top is seen at a shallow angle so the gap under the lifted end reads against it. Check that both cuffs are in frame and no head is cut through the face. Raise the lift from 9 to 13 degrees about the existing pivot (BX+0.33), so the near end clears the counter by about 14 cm. Set counter_lift's base energy from 3 to about 10, so the lit counter top shows as a bright sliver under the lifted end.
- **priority:** 1
  
  **camera:** purchase
  
  #### problem
  
  The buyer's grip reads as a raised fist: the wrist target is 10 cm below the grip, so the webbing ends in the wrist, and the prop's own carry handles hang slack.
  
  #### fix
  
  In pose_buy, move the organiser's wrist target to grip + (-0.035, 0.0, +0.055), so the hand hangs from the handle with the knuckle line level and the fingers curled under it. Set contact to grip + (0, 0, -0.005) on the middle phalanges and palm_normal to about (-0.9, 0.0, -0.3), and keep curl around 85. Then use the duffel's own twin carry handles rather than the added tab. In hero_bag, find the prop-mesh vertices more than 0.02 m above bag_top(x, y) within 0.15 m of each handle apex, and pull them toward _STATE['grip'] with weight (1 - d/0.25)^2. The two straps then rise taut from the bag into his fist and appear below his fingers on both sides. Delete 'duffel grab handle', 'duffel grip sleeve' and the reinforcement tabs, or keep them hidden in every beat. Drop his right shoulder 3 to 4 degrees and add chest (7, -4), so his torso shows the weight.
- **priority:** 1
  
  **camera:** purchase
  
  **problem:** The seller's 'withdrawing' hand is a limp palm-out hand next to an unreadable blob.
  
  #### fix
  
  In pose_buy, solve the stallholder's left hand as an open, palm-down release. Put the wrist target 8 cm above bag_top at BX+0.30, palm_normal (0.2, 0, -0.98), and curl 10 (fingers extended), with no contact. Lean his chest back to (2, 2) so the arm is visibly drawing away. In the new framing, his cuff and forearm must be inside the frame and lit by hero_alley, so the hand belongs to a person. Give the hand at least 15 graded levels of separation from the bag behind it.
- **priority:** 2
  
  **camera:** stall
  
  #### problem
  
  The camera at counter-top height (z 0.90 against TOP 0.905) shows the counter edge-on. The bag sits on the brightest line in the lower frame (graded 71 to 85) and does not settle.
  
  #### fix
  
  Raise CAMERAS['stall'] loc z to 1.30 and aim z to 1.15 (re-check that Dawn's feet stay in frame), so the counter top plane and a contact shadow are visible. Change counter_band's material from M['steel_bare'] to a dark neutral (base about 0.05, metallic 0.3, roughness 0.6), and lower 'counter face reflection' (the graze light at (0.87, 4.75, 0.25)) so the top bevel no longer catches a pale line. For the settle, build the rest pose with the bottom 3 cm of the bag mesh flattened onto TOP and pushed out 1 to 1.5 cm (a belly over the contact), and a 0.94 Z squash about the base.
- **priority:** 2
  
  **camera:** all (animation)
  
  **problem:** Per-camera cheats will pop on cuts and break any moving camera.
  
  #### fix
  
  Replace TRIMS, display_tone and per-camera haze with one set state. Pick single energies, about hero_ceil_a 1.6x, hero_ceil_b 1.8x and hero_alley 1.2x of base. Fix display_tone at about 0.7 for all angles, and haze at 0.005. Then fix each frame with exposure only. Turn the bag swap into shape keys: the rest mesh as Basis and the lifted, pulled mesh as 'Lift'. Keyframe the pivot rotation from 0 to 13 degrees together with Lift from 0 to 1. Keep the fittings visible in every beat, parented to the bag. Drive the hands with IK plus Child Of constraints to empties parented to the bag's grip and release points, so contact holds while it moves. Give counter_bag_rim a visible source (a batten end or a bulb) or drop the light linking.
- **priority:** 3
  
  **camera:** stall
  
  #### problem
  
  The mustard tape roll beside the duffel is the most saturated object in the frame (about 12 raw chroma, 16 px block mean, against stock at or below 7.6), against the C49 ruling.
  
  #### fix
  
  Move counter_tape from (x0+0.55, y0+0.33) to the far end of the counter, about (x0+0.18, y1-0.18), away from the bag in both angles. Or recolour M['tape'] to a dull grey-brown (0.16, 0.13, 0.10) with roughness 0.5, and the kraft core to the same.
- **priority:** 3
  
  **camera:** wide
  
  #### problem
  
  Dawn's palm-up 'tray' hands, and a duffel that merges with the stallholder's dark jacket and has a navy bag behind his head.
  
  #### fix
  
  In pose_buy, give Dawn one clear action. For example, her left hand at her side (l_arm (4, 6, 15), fingers 30) and her right hand loosely holding her own forearm or her bag strap at the waist. No two open palms. Behind the transfer, re-dye the hero_back bags nearest (2.4 to 2.8, 5.4 to 5.6, 1.4 to 1.7) to bone or taupe (dyes 10 and 7) so the duffel silhouettes against lighter stock, and move the navy (dye 8) bag out of the slot behind the stallholder's head. Lift the duffel's top with counter_bag_rim at a fixed 1.3x once the per-camera trims are removed.
- **priority:** 4
  
  **camera:** purchase
  
  **problem:** In the close-up the duffel's Tripo mesh reads as crumpled foil: faceted lumps and pinched creases.
  
  #### fix
  
  Add a Corrective Smooth modifier (factor 0.5, 6 iterations) to the duffel body meshes, limited to a vertex group that excludes the strap loops. In mt.nylon, add a fine weave bump (noise or wave at about 900 scale, strength 0.04) and raise roughness to about 0.55, so the folds read as fabric, not plastic.
- **priority:** 5
  
  **camera:** stall
  
  #### problem
  
  The same three box-briefcase and hobo silhouettes repeat in a regular grid on the back wall, and a large dark counter slab fills the lower right.
  
  #### fix
  
  In hang_wall, jitter each copy's scale by plus or minus 12 percent and its Z rotation by plus or minus 8 degrees, and drop about 1 in 6 hooks so the gaps vary. Once the camera is raised, the counter top plane replaces part of the flat front slab. If it still dominates, pan the aim 0.3 m toward Dawn.
