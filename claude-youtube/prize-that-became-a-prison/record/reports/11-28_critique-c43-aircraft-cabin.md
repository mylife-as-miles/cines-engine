# critique:C43:aircraft_cabin

*Helper report, 2026-11-28 02:53 UTC*

## scores

**composition:** 5.5

**lighting:** 5

**materials:** 5.5

**set_dressing:** 6

**grounding_scale:** 6.5

**cast:** 5.5

**story_read:** 5.5

**technical:** 6

**pro_level:** False

## verdict

Better than r1 in places, but still not at the fern bar (mean about 5.7). Window is now a usable shot. Dawn reclines into a reclined backrest and her upper back touches it. Her profile, ear and bun are sculpted, and one hand lies on the other in her lap. But her face is the brightest thing in frame by only a hair. Measured L* means: face 39, the headrest linen right behind her 34, the window reveal ring 32. The light does not choose her. Aisle still reads as an empty cabin with a pale egg in it. Her head is about 80 px tall, seen from behind with no shoulders, and the bun lit from the side makes the back of the head read like a face. The two blank screens are hard-edged rectangles at about L* 33-35, and the near one, low and centre and 145x80 px, is in her own row. They pull the eye harder than she does, and the linen covers next to her head sit at the same value as her head (38.8 vs 38.1). The galley at the vanishing point is black (L* 4), not the glow the brief promises. Half the frame is under luma 20. The four passengers do not read at the graded level: in a brightened raw one head shows. Over is a clean night sky, but it lost Dawn entirely (her head is about 23 degrees off axis, outside a 100 mm frame), so it is now an insert with no point of view. The winglet is an unshaded dark cut-out with a squared top that reads as a tail fin. The strobe is a small bead sitting exactly on the horizon band, which is the brightest thing in the window (L* 50). The cloud deck is only 4 L* away from the sky above it, with no cell structure, and reads like flat water. No text, letters, logos or livery anywhere, and red is correctly gone from the wing. Renders are clean, with no fireflies or clipping, but there is no white point outside the strobe's 8 px core (aisle peaks at L* 74, window at 71).

## answers

WINDOW, Dawn's recline: it reads now. The trunk slopes back from the hips (shoulders about 120 px aft of the hips), the upper back lies on the reclined backrest, and the seat cushion takes her weight. Two weaknesses. (1) The head stays bolt upright on a long vertical neck, so the posture reads as sitting up alert rather than resting back. Let the head lean back a little toward the headrest (head down about -4, add 5-6 degrees of roll toward the window) so the bun or the back of the skull meets the cover with a contact shadow. (2) At the graded level the jacket is a near-black mass (L* 9) against a near-black seat (L* 8), so the recline is carried only by the neck and hand. WINDOW, gaze: correct. Head 34, neck 16 and chest 8 add up to about 58 degrees, which matches the roughly 60 degrees needed to look at the glass. Her eye line meets the upper-left of the pane. Because her nose is only about 25 px from the reveal ring in the frame, at a glance she can look as if she is studying the window frame. Turning the head 4-6 degrees further, or framing 30 px more air in front of her face, would make it read as looking through the glass. WINDOW, hand contact: the right hand rests on the back of the left with curled fingers, and the contact is believable in the raw. In the graded frame the lower hand nearly vanishes (hand region L* mean 22, lower hand about L* 10). Both hands sit right at the knee, 40 px above the bottom edge, which is cramped and a little far forward. Slide them 6-8 cm back along the thigh and let the key's pool actually land there. Its aim is already the lap, but the hands are a stop and a half under the face. AISLE, do the practical and the linen keep attention on her? No. Her head (L* 38.1 mean, 66 max) is only marginally the brightest object. The linen cover beside her head is 38.8. The two blank screens (row 5 and row 6 aisle seats of block 0) are crisp, cool, high-contrast rectangles in the centre and pull the eye first. Her reading light reads as a bright scallop on the bin and sidewall (max L* 74) above her rather than as a pool on her: the haze gives no visible cone. The pale covers repeat that value across every row, so she is one pale blob among many. The deepest point of the frame, the galley, is black. OVER, wing, strobe and cloud separation. The wing silhouette against the sky is strong (winglet L* 10 vs sky 25) and the wing's top skin separates from the clouds (34 vs 21). But the winglet has no thickness, edge light or blend curve, and with its squared top it reads as a tail fin. Only the last few metres of wing show, so it does not reach. The strobe sits 0.3 degrees under the horizon, on the bright airglow band. Its core reaches L* 88 over about 8 px, but the halo reads as a glossy bead, not a light. Clouds against the sky above are 20.7 vs 24.7 with no cells, breaks or moonlit tops, so the deck reads as fog or calm sea. The 55% of frame given to the blurred reveal reads as a keyhole, and with Dawn gone there is no point of view.

## fixes

- **priority:** 1
  
  **camera:** aisle
  
  #### problem
  
  The two glowing seat-back screens in her own block outshine her and are the first thing the eye finds; the cabin around her is one pale value.
  
  #### fix
  
  In aircraft_cabin.py, remove (DAWN_ROW, 0, 2, 0.75) and (DAWN_ROW + 1, 0, 2, 0.65) from LIT, and add at most one far screen in the centre block, e.g. (DAWN_ROW + 7, 1, 1, 0.35). Drop M['screen_on'] strength in aircraft_cabin_mats.materials() from 0.9 to 0.4. Target: every screen under L* 25 in the graded frame and Dawn's head the only value above L* 45 outside the lamp.
- **priority:** 1
  
  **camera:** aisle
  
  #### problem
  
  Her reading lamp lights the bin and sidewall (a scallop at frame 435,60) and the neighbours' linen, not her. No visible cone and no pool.
  
  #### fix
  
  TRIMS['aisle']: spill 1.45 -> 0.5. Cut reading_spill's spread from 150 to 90 degrees so it stops painting the wall above the window. Raise the 'lamp haze' density in build() from 0.135 to about 0.3 (aisle only, as now), so a faint warm beam runs from the lens down onto her head and shoulder. Keep KEY_AIM['aisle'] on her head, but widen the key's spot_size from 48 to 60 at blend 0.6, so the pool falls on her shoulders and the top of her seat as one warm island.
- **priority:** 1
  
  **camera:** aisle
  
  #### problem
  
  Dawn is an 80 px pale egg seen from straight behind. With no shoulders and the bun lit from the side, the back of her head reads like a face or a mannequin head.
  
  #### fix
  
  Move AISLE_CAM to about (-1.25, 2.95, 1.72), one row closer, with lens 35, and keep the aim on HEAD. Then her head is at least 130 px tall and the camera sits a little more to the aisle side, so her cheek line, ear and jaw (lost profile, toward the window) catch the warm key. Make sure a shoulder and collar show above her seat back. If the seat back hides them, lower the camera z by 0.1 or tilt the cover strip on her seat back. Check that the bun is in shadow or rim-lit, not front-lit as a disc.
- **priority:** 2
  
  **camera:** aisle
  
  #### problem
  
  The linen headrest covers repeat her stone value across the whole cabin (the cover next to her measures L* 38.8, her head 38.1). They also look like rigid foam blocks, not cloth.
  
  #### fix
  
  In aircraft_cabin_mats.cover_cloth, darken the default rgb from (0.30, 0.31, 0.325) to about (0.15, 0.155, 0.165), and keep the bump/crumple. In aircraft_cabin_set.cover_cloth, add a sag along the front fold (lower the middle 1-1.5 cm) and a slightly uneven hem so it reads as draped cloth. Target: covers at least 1 stop under her skin in every camera.
- **priority:** 2
  
  **camera:** window
  
  #### problem
  
  Her face is barely brighter than the linen right behind her head and the window reveal ring (L* 39 / 34 / 32). The light does not pick her out.
  
  #### fix
  
  In TRIMS['window'], set spill 0.55 -> 0.25 (it lights the cover behind her and the reveal) and fill 0.4 -> 0.75 (face_fill is linked to Dawn only). Link window_fill to the 'dawn only' collection for this camera, or cut its spread from 100 to 60, so it stops lighting the reveal. Target graded L*: face mean 48 or more with a 75-80 highlight on the cheek or brow, headrest cover 28 or less, reveal ring 28 or less.
- **priority:** 2
  
  **camera:** over
  
  #### problem
  
  Dawn is out of frame, so the shot is an insert of a wing with no point of view. 55% of the frame is blurred grey reveal.
  
  #### fix
  
  Bring her head back as the soft foreground the brief asks for. Use lens 60 instead of 100 and pan so HEAD falls about 12-18% in from the left edge: shift the aim from (-3.0, DAWN_WINDOW_Y + 0.015, 1.27) toward the head by roughly 10 degrees, or move OVER_CAM 6-8 cm aft and inboard. Her dark, warm-rimmed silhouette (key on, 'over' key trim 1.6) supplies the frame's black and the human point of view. Re-check that the reveal blur no longer dominates.
- **priority:** 2
  
  **camera:** over
  
  #### problem
  
  The strobe sits exactly on the horizon airglow, the brightest band in the window, and reads as a glossy bead. The horizon outshines both the strobe and the wing.
  
  #### fix
  
  Lower WING_TIP z from -1.03 to about -2.1, so the tip is about 2 degrees under the 3.4-degree horizon dip and the strobe sits on the darker cloud deck. Aim must follow. In aircraft_cabin_mats.sky, darken the airglow band colour (0.128, 0.143, 0.18) to about (0.08, 0.09, 0.115) and the horizon haze (0.05, 0.056, 0.07) to about (0.032, 0.036, 0.046). Raise M['nav_white'] strength from 12 to about 60, so the core clips to white over 3-5 px. Enlarge the navlight_halo radius from 0.16 to 0.35 and lower the halo power from 5 to 3 (strength 0.65 -> 1.0), so it blooms instead of reading as a sphere.
- **priority:** 3
  
  **camera:** over
  
  #### problem
  
  The winglet is a flat dark cut-out with a squared top and a sharp corner at the wing, so it reads as a tail fin. Only the tip of the wing shows.
  
  #### fix
  
  In aircraft_cabin_set.exterior, taper the last winglet ring's chord from 0.8 to about 0.45 and rake it back from 1.6 to 1.9. Add an extra blend ring at t=0.15 (up 0.06, out -0.12, back 0.08, ch 2.4) so the root curves. Swing the moon toward the camera side of the winglet (moon_dir about (-0.55, 0.25, 0.45) instead of tip_dir) so the winglet's inboard face and leading edge catch a thin sheen of L* 20-30. With the 60 mm lens from fix 6, frame the wing's leading edge as a diagonal from lower right to the tip at the left third, so it reaches.
- **priority:** 3
  
  **camera:** over
  
  #### problem
  
  The cloud deck is a uniform grey gradient only 4 L* away from the sky (20.7 vs 24.7), with no cell structure; it reads like water or fog.
  
  #### fix
  
  In aircraft_cabin_mats.sky, change the deck mix from gaps (0.006, 0.007, 0.010) / tops (0.024, 0.028, 0.036) to about (0.003, 0.0035, 0.005) / (0.042, 0.048, 0.060). Raise the cloud noise scale from 0.9 to about 2.2 and tighten cells from maprange(0.4, 0.72) to (0.48, 0.62) for defined cell edges and dark gaps. Brighten the tops toward the moon's azimuth with a dot(dir, moon_dir) term, so the deck has one lit side. Target: cloud tops L* 25-30, gaps L* 6-10, sky above L* 15-20.
- **priority:** 3
  
  **camera:** aisle
  
  #### problem
  
  The galley at the vanishing point is black (L* 4), so the depth of the cabin dies where the eye goes. The passengers are invisible, so the 'occupied' night flight reads as an empty aircraft.
  
  #### fix
  
  TRIMS['aisle'] galley 0.45 -> 1.6, and M['galley'] strength 0.58 -> 1.0, so the curtain gap reads as a soft cool glow (L* 22-30) below the blank sign. For PAX, put two sleepers in aisle seats near the camera's line, e.g. (DAWN_ROW+2, 1, 0) and (DAWN_ROW+4, 0, 2), with heads rolled 15-20 degrees into the aisle and lean 8 instead of 12-13. Their heads should rise above the cover line and catch the cove light at L* 15-25: present, but well under Dawn.
- **priority:** 4
  
  **camera:** window
  
  #### problem
  
  Upright head on a reclined trunk; hands perched at the knee 40 px from the frame bottom, with the lower hand lost in shadow.
  
  #### fix
  
  In build(), upper head (10, 34) -> about (6, 38) with a slight roll toward the window, so the back of the head settles against the cover. In settle_dawn_lap, place the stacked hands 6-8 cm further back along the thighs. Check that KEY_AIM['window'] (0.01, 0.10, 1.035) lands its pool on them: the lower hand's knuckles should read at L* 25 or more and the upper hand at about 40-45.
