# critique:C24:departure_gate

*Helper report, 2026-11-27 12:01 UTC*

## scores

**composition:** 6.5

**lighting:** 6

**materials:** 6

**set_dressing:** 6

**grounding_scale:** 7

**cast:** 5.5

**story_read:** 6

**technical:** 6

**pro_level:** False

## verdict

Not at fern level yet. Mean 6.1, about where round 6 left it (6.06). The two revised frames improved: seated's left hand now rests, the shoes are lower, and the tile grid carries the floor. But the beat this batch was for is not landed, and half the stage is stale.

1. **seated_called turns her to the lens.** It should turn her past it. Her face is now almost frontal and her blank eyes sit on the lens, so a still statue stares at the viewer. Nothing reads as hearing a call from off frame. The head does not lift either: the top of her head moves from y 54 to y 52 (2 px). The change is a turn, not a lift.

2. **On a straight cut, the case vanishing is what the eye reads first.** I measured the luminance change between seated and seated_called (pixels changed by more than 10 levels):
   - the case and the floor where it stood: 54% of the change
   - the head: 12%
   - the left hand: 10%

   The empty spot jumps from 21 to 80 graded, so the vanished suitcase reads before the reaction.

3. **In seated_called the raised left hand is the brightest skin in the frame**: p99 193 against 185 for the face. Its fingertips land exactly on the top edge of the far armrest pad, so it reads as touching the pad even if it is 5.6 cm in the air. That tangency is unresolved.

4. **In seated, the face still only ties the hands.** Face p99 is 189 and the left hand 188. Round 6's target was the face at least 10 levels above both hands.

5. **wide.jpg and window.jpg are still the 08:40 renders from 114caaa.** None of 1676b0d's changes are in them:
   - the hide lists for seats_r3_u1 and seats_r1_u2
   - RIM 2.4 and the wide shoulder edge
   - the mast trims and the mast emission at 0.6
   - the bun coil, the new shoes and the carpet values

   So the armrest stub at the bottom centre of the wide (x 720-810, y 665-720), the corner armrest in window and the old clip-like bun are all still on screen. The published set also no longer matches itself: seated has the new shoes and window has the old ones.

Grounding across the cut is good. In both frames the seat, skirt, knees, shins and shoes are identical, with real contact shadows. Nothing letter-like appears in any frame; the podium and signs are blank. The grade is clean: graded max 229, nothing above 250 in any channel.

## answers

**Your numbers.**
- **Pixels below 8.** I count BT.601 luma on the graded JPEGs. seated is 0.52%, which matches your 0.55%. seated_called is 0.40%, not 0.76%. Counting pixels where any one channel is below 8 gives 1.49% and 1.07%. Either way, called is the lower of the two, not the higher. Both are fine.
- **Nothing above 250.** Confirmed. Graded max is 229 in both frames, and no channel exceeds 250. The raw PNGs peak at 251 and 249.
- **The suitcase** is absent from seated_called and leaves no trace: no stray shadow, no handle remnant. The floor where it stood goes from 21 to 80 graded and becomes the brightest patch of floor.
- **The hand lift.** On screen her left hand rises about 15-20 px. It lands visually on the top edge of the far armrest pad (x 465-545, y 325-365).

**Q1. Does the head lift read before the hand moves (seated cut straight to seated_called)?**

No. Three things are wrong:

- **The suitcase reads first.** On the cut, 54% of the changed luminance is the case and its floor patch, 12% is the head and 10% the left hand. The eye goes to the vanished suitcase.
- **The head turns; it does not lift.** Its top moves 2 px (y 54 to 52) and its centre about 11 px toward frame left, so the change reads as a turn, not a rise. It does register as her responding to something: it is a 40-degree-class change of face angle, well above the threshold of a jump cut.
- **It lands on the lens.** In seated the face is three-quarter toward frame right with the eyes down. In called it is almost frontal, with the blank statue eyes on the lens. The tannoy and podium are to her right, beyond the lens, but the face stops at us. So it reads as "she looks at the viewer", not "she hears her name".
- **The hand competes.** The left hand now outshines the face (p99 193 against 185). Because it appears to touch the armrest pad, the read becomes "she grips the armrest to get up". As a reaction that is not wrong, but it arrives in the same instant as the head, at a higher value, so the head does not lead.

The script matters here. In script version 2, seated_called follows checkin_hall `wide` at 0:15, not seated, and seated is not cut in anywhere. So the called frame must read as a reaction entirely on its own. A frontal stare with nothing in frame to motivate it does not do that.

What it needs:
- an eyeline that clearly passes the lens toward frame left and up
- a visible chin lift
- the face as the brightest skin in the frame
- a hand action that is committed: either clearly on the armrest or clearly in the air
- if seated is ever cut directly before it, a pre-call frame without the case, so that the head is the only thing that changes

**Q2. Do the seat and clothing stay grounded across the cut?**

Yes. This is the strongest part of the batch.
- Pelvis, thighs, skirt hem, knees, shins and shoes are pixel-identical between the two frames, apart from the floor light where the case was.
- The seat sits on the pan, and both soles have the same dark contact shadow on the tiles.
- The jacket shifts only at its outline from the 5-degree chest turn. At 4x I see no interpenetration at the lapels or the armpit.
- The left cuff follows the raised forearm with no gap at the wrist.
- The right hand stays on the thigh; forearm_fk.R at 0.55 holds it.

One caveat: wide and window were not re-rendered, so they still show the old shoes and bun against the new seated frames.

**What each camera still lacks.**
- **seated (Ch 03):**
  - The left hand finally rests rather than grips, but it ties the face (188 against 189).
  - The near shoe's sole lip still catches light as a thick rim, though it no longer reads as a clog.
  - The upper third is still near-empty wall: mean 24, p95 47.
  - The floor reads as large stone or vinyl tiles rather than carpet tiles.
- **seated_called (cold open 0:15, Ch 04):** the gaze overshoots onto the lens, there is no chin lift, the hand is brighter than the face, and the armrest tangency is unresolved.
  - Seen from the front, the sculpted hair is a hard-edged swim cap with no combed direction.
- **wide (Ch 02):** a stale frame. Still to be shown: the stub, the two blocks cut at the edges, the floor streak behind the case (peak about 189), and her edge light.
- **window:** a stale frame. Still to be shown: the corner armrest, the mast heads brighter than her, and the bun reading as a clip.

## fixes

- **priority:** 1
  
  **camera:** seated_called
  
  #### problem
  
  The head turn stops with the face frontal and the blank eyes on the lens, so the statue stares at the viewer instead of reacting to the tannoy off frame. The chin does not lift: the head top moves only from y 54 to y 52.
  
  #### fix
  
  In apply_camera(), replace the called head block with a turn that goes past the lens and lifts:
  - rigged._turn(rig, 'chest', 0, -6)
  - rigged._turn(rig, 'neck', -6, -22)
  - rigged._turn(rig, 'head', -30, -50)
  
  Then verify against the camera rather than by eye:
  - fwd = face forward from the head bone (the R @ Vector((0, -1, 0)) recipe in departure_gate_r6.json).
  - to_cam = (Vector(CAMERAS['seated']['loc']) - head world position).normalized().
  - Require the horizontal angle between fwd and to_cam to be 18-30 degrees, with fwd turned further toward +X than to_cam (her right, frame left).
  - Require fwd.z between 0.12 and 0.25.
  - If the assert fails, move degrees between neck and head, not onto the chest.
  
  Target in the graded frame:
  - The face is three-quarter toward frame left, with the nose silhouette breaking the left cheek line.
  - The head top rises at least 8 px against seated (y 54 now, so 46 or less).
  - The far cheek is still visible, so the face does not go to full profile.
- **priority:** 1
  
  **camera:** wide, window
  
  #### problem
  
  The published wide.jpg and window.jpg are the 08:40 renders from 114caaa. None of 1676b0d's changes are in them:
  - the seats_r3_u1 and seats_r1_u2 hide lists
  - RIM 2.4 and the wide shoulder edge
  - mast_light 0.35 and the mast emission at 0.6
  - the bun coil, the reshaped shoes and the new carpet values
  
  The stub (x 720-810, y 665-720), the corner armrest and the clip-like bun are still on screen. Seated now wears different shoes from window.
  
  #### fix
  
  Re-render both at f4be36d through scenes/shoot.py (1280x720, spp 64) and regrade with scenes/regrade_frames.sh.
  
  Then check:
  - No seat fragment at the bottom centre of the wide or in the bottom-right corner of window.
  - At 4x, the bun reads as a coil from behind.
  - Dawn's head and shoulders in window are brighter than the mast heads; mast p95 under her head max.
  - The floor streak at the foot of the glass sits at least 30 levels under her head in both frames. It was untouched in round 6; render it once with carpet_edge and terrazzo roughness raised to find its source.
  - The wide's share of graded pixels under 8 (BT.601 Y) comes down from about 6% to under 3%.
- **priority:** 1
  
  **camera:** seated_called
  
  #### problem
  
  The raised left hand is the brightest skin in the frame (p99 193 against 185 for the face). Its fingertips sit exactly on the top edge of the far armrest pad, so it reads as touching the pad even though it floats 5.6 cm above the thigh. It competes with the head and leaves the contact ambiguous.
  
  #### fix
  
  Commit to the armrest; it is the stronger reaction (she braces to rise):
  - Aim upper_arm_fk.L, forearm_fk.L and hand_fk.L so the palm rests on the front third of the left armrest pad.
  - Measure the gap by ray-casting down from the finger vertices (the finger_gap() method) against the armrest mesh of the unit at st.UNITS[2]. Target 2-5 mm.
  - Curl the L finger masters 30-38 degrees over the pad's front edge, with the thumb on the inside face of the pad.
  
  Alternative, if you prefer the float: lift the hand at least 10 cm and bring it toward her chest, so it clears the pad by at least 25 px on screen.
  
  Light, so the face wins:
  - Add TRIMS['seated_called'] = dict(TRIMS['seated'], **{POOL: 0.10}). Pick trims by camera name, but keep light_setup = 'seated' for the FLAGS loop.
  - Raise 'called face return' from 8 to about 14 W and narrow its spread from 45 to 28.
  
  Target: face p99 at least 195, left hand p99 at most 183.
- **priority:** 2
  
  **camera:** seated, seated_called
  
  #### problem
  
  On a straight cut from seated, the case and its floor patch carry 54% of the changed luminance (the floor where it stood goes from 21 to 80). The head carries 12%. Any edit that cuts seated directly to called leads with the vanished case, not her reaction.
  
  #### fix
  
  Add a pre-call frame for reaction cuts:
  - CAMERAS['seated_wait'] = dict(CAMERAS['seated'], beat='ch00').
  - In apply_camera(), treat 'seated_wait' like 'seated_called' for the case (hide all of _STATE['case parts']) and for the light setup.
  - Keep the seated pose (no head or hand turn).
  
  seated_wait cut to seated_called then changes only head, chest and hand.
  
  To keep the flare on the floor that the case's absence leaves:
  - Lower the pool where the case stood in both no-case frames, for example the POOL trim at 0.10 (fix above), so the empty patch is at most about 55.
  - The face should be the brightest thing in the frame, not the empty floor.
- **priority:** 2
  
  **camera:** seated
  
  #### problem
  
  The face still only ties the hands: face p99 189, left hand 188, right hand 178, knees 182. Round 6's target was the face at least 10 levels above both hands. The 16 W and spread 25 face key and the POOL at 0.15 were not enough.
  
  #### fix
  
  In TRIMS['seated']:
  - Take POOL from 0.15 to 0.10.
  - Add a small camera-invisible black flag (0.25 x 0.25 m, the flag material, visible_camera, visible_glossy and visible_transmission False) at about (SEAT[0] - 0.05, ROW_Y - 0.25, 1.75). It sits under the KEY fitting and over her lap, so it shades the hands and knees but not the face.
  - List the flag in FLAGS['seated'].
  - Raise 'seated face key' from 16 to about 20 W.
  
  Target in the graded frame: face p99 at least 195, hands and knees at most 183. Measure on x 320-420, y 45-160 (face) and x 380-545, y 315-470 (hands and knees).
- **priority:** 3
  
  **camera:** seated_called, seated
  
  #### problem
  
  Seen from the front in seated_called, the sculpted hair reads as a hard-edged swim cap. The hairline is a sharp value step across the forehead, with no direction or combing, and that look is what makes the frontal face read as a mannequin head.
  
  #### fix
  
  Stage-side, on a copy of the cap's hair material (as was done for the bun):
  - Add a Wave texture of type BANDS. Direction: front to back along the head, through a Mapping node on Object coordinates of the cap. Scale about 35, distortion 2, bump 0.08.
  - Darken the cap's base colour about 12% so the hair reads as its own mass against the stone face.
  - Soften the hairline by blending the cap's bump to 0 over the front 1 cm, using a gradient on the cap's local -Y.
  - Check at 4x that it does not turn into the knit-beanie look the shared kit avoided.
- **priority:** 3
  
  **camera:** seated, seated_called
  
  #### problem
  
  The shoes no longer read as clogs, but the near shoe's sole lip still catches the key as a pale rim (image x 455-590, y 640-690) that is thicker than a flat's sole.
  
  #### fix
  
  In dawn(), on shoes04:
  - Raise the sole-lip pull for z < 0.012 from 0.15 to 0.25 toward the centreline.
  - Lower those vertices' z by 0.003.
  - Give the sole faces (centre z < 0.012) their own material at the upper's value times 0.6 and roughness 0.9, so the rim stops reading as a pale band.
  
  Check at 4x: a sole edge no thicker than about 3 px on the near shoe.
- **priority:** 4
  
  **camera:** seated, seated_called
  
  #### problem
  
  The top third is still mostly empty near-black wall (outside Dawn: mean 24, p95 47). The floor reads as large stone or vinyl tiles with a faint sheen, not carpet tiles.
  
  #### fix
  
  Raise fx_-10.2_-1.2_light in TRIMS['seated'] from 3.0 to about 6, so the column face behind her reaches about 45-60 graded as one soft shape.
  
  For the carpet in departure_gate_mats.carpet():
  - Set Specular IOR Level to about 0.05 and roughness to 1.0, so the tiles lose their sheen.
  - Add a 400-scale noise to the bump at about 0.15 for pile.
  
  Target: the tiles read as textile next to her shoes at 4x.
