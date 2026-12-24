# critique:C17:departure_gate

*Helper report, 2026-11-27 09:23 UTC*

## scores

**composition:** 6.5

**lighting:** 6

**materials:** 5.5

**set_dressing:** 6

**grounding_scale:** 6.5

**cast:** 5.5

**story_read:** 6

**technical:** 6.5

**pro_level:** False

## verdict

Not at fern level yet. Mean 6.06, up from 5.94 in round 5. Three round-5 must-fixes landed and I measured them:
- The wide no longer crushes. I measure 5.2% of graded pixels at 6 or below (the builder says 5.6%; round 5 was 24.5%). The raw bottom-corner eighths are 17.2 and 17.6, and the right wall is now 15 graded.
- The window camera clears the mullion and the flood mast off her head. The mullion ends at about x 830; her shoulder starts at 842 and her head at about 880.
- The aircraft's cabin windows are now an even dotted line, not a barcode.
The wide now works as an establishing shot: a lit island, empty rows that fall off into readable dark, the aircraft waiting.

What keeps every frame below a pro bar:
- The new seated_called beat does not read as a call. The head mostly tips up and turns slightly away from where a call would come from. Nothing else in the frame changes.
- In seated, the left hand grips the kneecap like a claw, and it is still the brightest skin in the frame (p99 187 against the face's 178).
- The black flats still read as clogs or house slippers.
- From behind (window and wide), the bun reads as a clip or barrette on a bald dome.
- The carpet is still smooth vinyl.
- The top 28% of the seated frame is an empty black wall.

## answers

Your figures check out. Graded pixels at 6 or below: 5.2% by my decode (your 5.6%). Raw bottom-corner eighths: 17.2 and 17.6. Graded bottom corners: 9.4 and 9.3. Right wall: mean 15, p95 31.

Q1. Do the seats recede naturally?
Mostly yes.
- **Wide:** The rows are parallel to the glass, evenly pitched, and converge correctly. Their values step down from the glass toward the lens: the front row by the window has seat-back tops at about 90-130; the near blocks are mean 13-15 (p95 24-28). So depth reads, and the near rows fall off without vanishing.
- **Seated:** The f/1.8 background rows recede cleanly at mean 51 (p95 78).
Problems:
- **Edge fragments in the wide:** A lone armrest stub enters at bottom centre (x 720-810, y 665-720). The bottom-right row is cut by both the right and bottom edges. The bottom-left block is cut by the left and bottom edges. The stub especially reads as an accident.
- **Clone rows:** Every unit is an identical clean clone, with no wear, no item left on a seat, and no variation in seat angle. At this size it reads slightly as an array.
- **Empty floor:** The open floor between the near blocks (x 500-900, y 480-700, mean 37) is one smooth, featureless field, so the carpet does nothing to carry perspective.

Q2. Do the seated fingers look relaxed at 4x?
- **Her right hand (image left, x 395-450, y 365-415):** Yes. Fingers together, curled and draped over the outer thigh. Credible.
- **Her left hand (image right, x 465-530, y 345-395):** Not yet. The spider splay is gone, but it now wraps over the kneecap like it is gripping or bracing. The index, middle and ring fingers are evenly hooked, with visible gaps between them; the fingers are long, with no knuckle break; and the thumb is lost. It reads as tension.
- **Brightness:** It is also still the brightest skin in the frame: graded p99 187, against 182 for the knees and 178 for the face. The round-5 target of the face at least 10 levels above both hands is not met, so the eye still drops to her lap.
- **seated_called:** The same hands appear here unchanged, as expected.

Q3. Does the head turn carry the luggage-free call?
No.
- **What the head actually does:** Against seated, the change is mostly about 20 degrees of chin-up and a small yaw toward her left (the glass, frame right). Her face turns slightly further from the lens. Nothing else moves: torso, shoulders, hands and feet are identical.
- **How it reads:** "She lifts her gaze and looks out of the window", not "someone said her name".
- **Where the call should come from:** The gate podium is at (6.55, 4.05), almost due right of her seat at (-0.7, 2.9), about 80 degrees right of her forward. In this framing it is off frame left, past the lens. A heard call turns the head toward its source, and the chest and a hand follow a beat later.
- **The missing case does register:** The pool still lands where the case stood (graded 83, against 62 around it). As a straight match cut from seated, with the same camera, the vacancy works; the identical framing is right for that cut. Shown alone, nothing in the frame says anything was there.
- **Wanted:** a decisive turn toward the podium, so her face comes round toward the lens. A small follow-through in the chest and her left hand lifting off the knee. Some sign in the light that the call came from that side.

Source note: one point here comes from the user's memory, not from these files. The author wants scenes joined by a straight match cut on a shared image, not a dissolve or a fade (memory note feedback_film_transitions_no_black.md). That is why I endorse keeping seated_called on exactly the seated camera.

Camera by camera, what still holds each beat back:
- **wide (ch02):** Edge fragments. The suitcase top (max 189) still equals Dawn's head (193). Her shoulders reach only p95 85 against the round-5 target of 140, though her dark back now separates against the apron behind her (84).
- **seated (ch03):** The gripping left hand; hands as bright as the face; clog shoes; the rigid, symmetric lower body (knees and feet together and parallel); an empty black top third; smooth carpet.
- **window (ch03):**
  - The flood-mast head (p95 198) and the fuselage (max 193) are brighter than she is (head max 145).
  - From behind, the bun is a flattened oval with a horizontal crease under it. It reads as a hair clip on a smooth dome with no combed hair.
  - A partial armrest is cut at the bottom-right corner.
- **seated_called (ch05):** See Q3.

## fixes

- **priority:** 1
  
  **camera:** seated_called
  
  #### problem
  
  The head turn reads as chin up and a look toward the window, not a response to a call. Torso and hands are frozen, and the turn goes away from the call's plausible source (the podium, to her right and off frame left past the lens). The face turns further from camera, so the viewer gets less of her, not more.
  
  #### fix
  
  In departure_gate.apply_camera(), replace rigged._turn(rig, 'head', -22, 9).
  (1) Turn her toward world +X (the podium at st.PODIUM (6.55, 4.05)) by about 55 degrees in all: chest 12, neck 15, head 28. Use rigged._turn on 'chest', 'neck' and 'head' in that order, with down values of 0, 0 and +2 so the eyeline is level, not raised. The holder is rotated 180 degrees, so check the sign: compute the head bone's world forward (rig.matrix_world.to_3x3() @ pb['head'].matrix.to_3x3() @ Vector((0, -1, 0))) and assert that its x component is positive and above 0.6 after the turn.
  (2) Lift her left hand off the knee as the follow-through. After the turn, rigged._turn(rig, 'forearm_fk.L', -10, 0), and set the L finger masters' rotation_euler.x to about 12 degrees, so the hand rises 2-4 cm and the fingers loosen.
  (3) Give the call a side. Add TRIMS['seated_called'] = dict(TRIMS['seated']), and in apply_camera use it instead of light_setup = 'seated'. Raise the podium-queue fitting fx_+6.6_+3.1_light to about 1.5x. Add a small cool area light (0.4 x 0.4 m, about 8 W, visible_glossy False, specular_factor 0) at about (SEAT[0] + 1.6, ROW_Y + 0.3, 1.5), aimed at fx_face, used only for this camera. The side of her face turned toward the call then catches it.
  Target: in the graded frame her face is in 3/4 to near-profile toward frame left, eyeline past the lens on the left, and face p99 at least 10 above both hands. Keep the camera identical to seated so the match cut holds.
- **priority:** 1
  
  **camera:** seated
  
  #### problem
  
  At 4x her left hand (image x 465-530, y 345-395) hooks over the kneecap like a grip: evenly curled fingers with gaps, no knuckle break, the thumb lost. It is also the brightest skin in the frame (graded p99 187; knees 182; face 178), so the eye still lands on her lap.
  
  #### fix
  
  In lap_hands(), for k == 'L' only:
  - Move the hand back up the thigh: reduce the forward vector's first angle from 81 to about 72, so the palm sits on top of the thigh 5-7 cm behind the knee, not wrapped over it. Re-run the clearance solve to 2-5 mm.
  - Close the fingers: spread (2, 0, -2, -4) instead of (5, 0, -4, -8), and curl rotation_euler.x = 16 + i*3, so the pinky curls most and the index least.
  - Set the thumb master's rotation_euler.z to -side*6, so the thumb lies along the index and shows.
  Lighting, so the face beats the hands:
  - Narrow the 'seated face key' (spread 40 to about 25) and raise it from 10 to about 16 W.
  - Lower POOL in TRIMS['seated'] from 0.20 to about 0.15.
  Target, measured on the graded frame: face p99 at least 188, both hands and the knees at or below 178. Check at 4x on x 370-560, y 320-420.
- **priority:** 2
  
  **camera:** window, wide, seated_called
  
  #### problem
  
  From behind, the bun is a flattened horizontal oval with a crease under it (window x 880-925, y 320-345). It reads as a barrette or clip on a smooth, bald-looking dome. In seated, the coarse wave rings (scale 16) on the cap still read as knit ribs. In seated_called the bun shows as a small ball under the ear.
  
  #### fix
  
  In dawn(), stop rescaling the MPFB bun and replace it with a coil built in Python:
  - A bmesh torus (major radius 0.026 m, minor 0.013 m, 32x12 segments) at the old bun's centroid plus (0, -0.02, -0.04). Its axis is tilted 25 degrees down from the head's -Y, so it presses into the nape and stands no more than 2.5 cm off the skull.
  - Scale it (1.0, 0.65, 0.85).
  - Give it the hair material with a Wave BANDS texture mapped along the torus's own coordinates (Texture Coordinate Object, the torus itself), scale about 60, bump 0.25, so the grooves wrap around the coil.
  - Hide or delete the old bun.
  On the hair cap:
  - Switch the wave from RINGS/X scale 16 to BANDS at scale about 70, through a Mapping node rotated so the bands run from the hairline back to the nape.
  - Raise bump strength from 0.16 to about 0.3 and distance to 0.001.
  Check window and the wide at 4x: no horizontal clip edge, no ball, visible combed lines converging on the coil.
- **priority:** 2
  
  **camera:** seated, seated_called
  
  #### problem
  
  The black flats still read as clogs or house slippers (image x 455-590, y 630-690). The toe box is deep and round, the sole lip is thick, and the vamp covers the whole instep.
  
  #### fix
  
  In dawn(), on f'{h.name}_shoes04':
  - Flatten harder. For z above 0.03, z = 0.03 + (z - 0.03) * 0.30 in front of the ankle (y < -0.01) and * 0.45 behind it.
  - Cut the vamp back: delete the shoe faces whose centres have z above 0.032 and lie more than 6 cm behind the toe tip. The foot's top then shows above a low, curved topline.
  - Pull the sole-lip vertices (z under 0.012) toward the centreline by 0.15 instead of 0.055.
  - In body Delete.shoes04, lower the removal threshold from z 0.035 to about 0.025, so the stone instep fills the opening.
  Check at 4x: a thin sole, a low topline across the instep, the toe shape following the foot.
- **priority:** 2
  
  **camera:** wide
  
  #### problem
  
  Fragments at the frame edges. A lone armrest stub enters at bottom centre (x 720-810, y 665-720), the bottom-right row is cut by two edges, and the bottom-left block by two. The suitcase's top handle (graded max 189) still equals Dawn's head (193), and her shoulders only reach p95 85 (round-5 target 140).
  
  #### fix
  
  Identify the stub's seat unit by projecting each unit's bounds with bpy_extras.object_utils.world_to_camera_view for the wide camera. The likely candidates are the LAYOUT row at y -2.7 or -1.9 nearest x -3.8 / 2.6. Hide it for the wide only: add it to a per-camera hide list toggled in apply_camera, like FLAGS. Alternatively, pull the wide aim 0.3 m toward +Y so the bottom edge clears it.
  For the case, hang a camera-invisible 0.35 x 0.35 m flag 0.45 m above the case top, wide only (add it to FLAGS['wide']), so the handle drops about half a stop under her head.
  For her edge, raise RIM in TRIMS['wide'] from 1.6 to about 2.4. If her shoulders still sit under p95 120, move dawn_rim 0.5 m further toward +X, so it rakes across her shoulder line toward the camera.
- **priority:** 3
  
  **camera:** all
  
  #### problem
  
  The carpet still reads as smooth vinyl. Around her feet in seated, and across the open floor in the wide (mean 37, flat), there is no tile, seam or pile structure at frame scale. A carpeted gate should read as carpet, and the floor is a large share of every frame.
  
  #### fix
  
  In departure_gate_mats.carpet() (the round-5 fix, still not done):
  - Per-tile tone from plus or minus 3% to plus or minus 6%; quarter-turn parity contrast to about 12%; seam darkening from 0.14 to about 0.35.
  - Add a mid-scale noise (scale 60-90, plus or minus 5% value).
  - Bump from 0.15 / 0.0012 to about 0.35 / 0.003.
  Target: the 0.5 m tiles and their pile direction visible in seated around her shoes, and in the wide's open floor.
- **priority:** 3
  
  **camera:** window
  
  #### problem
  
  Her silhouette is not the brightest thing near her. The flood-mast head is the brightest thing in the frame (graded p95 198, at the top edge, x 750-815, y 35-60), and the forward fuselage peaks at 193, against her head at 145. The eye goes to the mast and the jet first. A partial armrest is also cut by the bottom-right corner (x 1140-1250, y 650-720).
  
  #### fix
  
  TRIMS['window']: mast_light_0 and mast_light_1 from 0.60 to about 0.35. In departure_gate_aircraft, scale the visible mast-head lens emission by about 0.6 for this camera, through a trim hook like the lights.
  Raise 'face return' only if her head falls below 120.
  Pan the aim about 0.1 m toward -X, or hide that seat unit for the window camera, so the corner armrest leaves the frame. Keep the mullion clearance (currently about 12 px off her shoulder; do not let it shrink).
- **priority:** 3
  
  **camera:** seated, seated_called
  
  #### problem
  
  The body is still stiff. Knees together, feet parallel and side by side, the torso upright: composed, but it reads as a mannequin set down, not a traveller waiting at ease. Nothing physically connects her to the suitcase, which the beat is about, and the later absence pays off less as a result.
  
  #### fix
  
  In sit_legs(), break the symmetry: put her right foot about 8 cm forward of the left (shin 'R' angle about +6 degrees, re-solving the soles to the floor), or cross the ankles.
  Optionally, for seated only, rest her left hand on the suitcase's extended handle instead of the knee:
  - Move SUITCASE 0.15 m toward her (x + 0.15) and aim forearm_fk.L / hand_fk.L at the handle grip's world position.
  - Fingers curled 30-40 degrees around it.
  In seated_called the same hand is then empty, resting on the knee, and the case is gone. The match cut then lands on the hand as well as the floor.
- **priority:** 4
  
  **camera:** seated
  
  #### problem
  
  The top 28% of the frame (y 0-200) is a featureless near-black wall. The only events in it are a tiny green dot (x 1065, y 180) and a faint panel. The gate behind her has no depth beyond the seat rows.
  
  #### fix
  
  Bring one far practical into the soft background:
  - Either raise one BACK_FX fitting, or a dim fitting in the row behind her, to about 0.25 for seated only, so it makes an out-of-focus cool shape at frame upper right.
  - Or light the column behind the rows with a weak washer (0.2 x 2.0 m area, about 6 W, cool, visible_glossy False).
  Target: the upper third has one soft mid-value shape around 40-60 graded, still well under her face.
