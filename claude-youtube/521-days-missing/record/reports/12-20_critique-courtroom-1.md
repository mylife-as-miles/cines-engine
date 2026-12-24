# critique:courtroom#1

*Helper report, 2026-12-20 19:06 UTC*

## scores

**composition:** 5.5

**lighting:** 6

**materials:** 4.5

**set_dressing:** 5

**grounding_scale:** 7

**cast:** 6.5

**story_read:** 6.5

**technical:** 7

## rule_violations



**pro_level:** False

## verdict

No rule is broken: no people, no seal, flag or text, nothing amber, no red. It reads at once as an empty American courtroom, and the cold window light with the visible can cones is the right idea. It still looks like a clean CG blockout, not a fern frame. (1) All the millwork renders as one flat grey laminate. The bench fascia has fine vertical streaks like ribbed plastic, the table top at 50 mm f/1.8 has no grain, and the bench merges with the back boarding because both have the same value. (2) The sun is meant to be the light of the stage, but the 3-by-4 window grid hardly ever reads in the patches it throws. In the bench frame the docstring says the chair rises 'in a bar of sunlight', but the bar falls to its left. (3) The wide is close to square-on. Its bottom 40% is crushed pews (21% of raw pixels at 3/255 or below), the left 150 px is a black wall, and the subject (bench and chair) fills about a tenth of the frame. (4) The windows are flat, even lightboxes with nothing behind the glass. (5) In the table frame the pulled-out chair is a shapeless black blob over a quarter of the frame, and a bright, textureless floor strip at the bottom right pulls the eye off the table. The tumbler reads as smoked glass. Technically clean: no clipping, no fireflies, no aliasing. There is mild blotchy haze grain on the back wall in the wide. Saved to /home/user/cines-engine/claude-youtube/521-days-missing/scenes/agent_loop/reports/courtroom.critique1.json

## fixes

- **priority:** 1
  
  **camera:** all
  
  #### problem
  
  Millwork reads as grey laminate or clay. There is no visible grain on the table top at 50 mm, the bench fascia shows fine vertical streaking like ribbed plastic, and the bench, the bar and the back-wall boards all sit at the same value, so the bench does not separate from the wall.
  
  #### fix
  
  In courtroom_mats.py's wood shader, swap the 11 mm ring for a lower-frequency figure: noise stretched about 1:20 along each board's length, scale giving 2-5 cm figure across the board, contrast 0.6, plus per-board tone_var 0.15. This kills the streaks that alias on the bench fascia. Give TOP_ROUGH a grain-driven roughness variation of 0.30-0.50 and a faint scratch layer. Split the values: darken PANEL (back and side wall boarding) to about (0.045, 0.037, 0.03) and keep WALNUT at (0.07, 0.053, 0.04) or a touch warmer, so the bench, bar and tables stand about 1/3 stop off the wall after the grade. Check the table crop at 300%: the grain must be readable.
- **priority:** 1
  
  **camera:** bench
  
  #### problem
  
  The sun's window grid does not print. The patches are soft wedges with at most one bar, so the 'cold window light' could be any area light. In the bench frame the chair sits outside the sun bar the brief promises.
  
  #### fix
  
  In courtroom_set.py set SUN['angle'] 1.2 -> 0.4 for crisper shadows. Thicken the window's steel mullions and transoms to about 0.07 m so the 3x4 grid survives the 17-degree throw. Re-aim the beam (try azim 20 -> 26-30, elev 17 -> 20) until one lit pane rectangle with its cross-bar shadow lands on the back boarding behind the judge's chair and the chair back sits inside it. Verify with a 960x540 --nocast preview of bench and wide.
- **priority:** 1
  
  **camera:** wide
  
  #### problem
  
  The wide reads nearly square-on and far back. The pews and the bar run almost parallel to the frame, the foreground pews are crushed black slabs (raw 21% of pixels <= 3/255), the left wall is an unreadable black band, and the bench is small in the middle of the frame.
  
  #### fix
  
  Move the camera one pew forward and lower: loc (-5.5,-8.1,1.4) -> about (-5.2,-6.9,1.15). Swing the aim to (1.8,4.6,1.5) so the pew ends and the bar recede on a strong diagonal to the right. Try lens 26 -> 30 so the bench fills more of the frame. Add a weak cool rim on the pew back-rail top edges and seat noses: an area light about 0.6x3 m above the right gallery aisle, roughly 40-60 W, aimed down the rows, or let one sun patch fall across the last two rows. Raise the left wall a stop with a dim sky bounce (a 1x3 m area light at about 15 W facing the left wall) so its panelling reads.
- **priority:** 2
  
  **camera:** table
  
  #### problem
  
  The pulled-out defence chair is a shapeless black blob over the left quarter of the frame. The bright, textureless floor band at the bottom right is the brightest large area in the frame and competes with the table. The table carries little that says 'defence table', and the tumbler reads as smoked dark glass.
  
  #### fix
  
  Move the camera about 0.35 m right and 0.3 m forward (loc to about (-0.1,-3.25,1.2)), keeping the aim, so only the chair's back edge enters frame. Give it a rim: a cool 0.3x1.0 m area light at about 15 W behind the chair, so its backrest outline reads. Change the floor to dark commercial loop carpet: albedo about 0.05 blue-grey, roughness 0.95, bump from 2 mm noise at strength 0.3. That drops the sun stripe about 1.5 stops and gives it texture. Put the closed blank folder from the tables() docstring (plus a pen) in the shot between the mic and the glass. Fix the tumbler material: clear glass, base colour 1.0, IOR 1.5, roughness 0.02; water IOR 1.33.
- **priority:** 2
  
  **camera:** bench
  
  #### problem
  
  The bench frame is a near-frontal wall: the chair is dead centre, about 55% of the frame is plain dark boarding above it, and the cap barely shows perspective, so it plays as a flat graphic rather than a low, imposing angle.
  
  #### fix
  
  Lower and swing the camera: loc (-2.5,0.75,1.25) -> about (-3.4,1.4,1.0), aim (0.4,5.9,1.85), lens 45 -> 40. The cap should run away to the right on a visible diagonal and the chair should sit on the right third, with the sun's pane on the boarding behind it (fix 2). Keep the microphone visible beside the chair.
- **priority:** 2
  
  **camera:** wide
  
  #### problem
  
  The windows are flat, uniform lightboxes (every pane the same grey, nothing outside), and the jury-chair backs under them read as near-white plastic.
  
  #### fix
  
  Replace the flat SKY emission with a vertical gradient: brighter low, about 3.5, to 2.0 at the head. Put a soft silhouette plane about 25 m outside: bare November tree branches or a neighbouring building's cornice, emission 0, so it reads dark against the sky. Add faint reflection on the glass (roughness 0.05, specular 0.5) so the panes vary. Give the jury chairs the judge chair's dark leather material, value about 0.05 and roughness 0.55, so their tops stop reading white.
- **priority:** 3
  
  **camera:** wide
  
  #### problem
  
  Set dressing is thin for a federal courtroom. Apart from microphones and one stack of folders, nothing tells a working room, and the floor is the same bare plane in the gallery and the well.
  
  #### fix
  
  Add restrained, generic, textless kit: one or two thin, dark, switched-off flat monitors on articulated arms at the clerk's desk and the bench end (about 0.5 m, bezel 0.012 m, black glass screen roughness 0.1); a document camera at the clerk's station; a water carafe and glass on the bench cap; cable grommets in the counsel tables; carpet in the well and gallery with a darker runner down the aisle. No text, no seal, nothing amber.
- **priority:** 3
  
  **camera:** wide
  
  #### problem
  
  Mild blotchy haze grain on the back wall and ceiling between the bench and the windows (visible at 400% in the raw, around x 680-980, y 230-400), and the shafts are weak for their cost.
  
  #### fix
  
  Render the wide at spp 96-128, or keep 64 and make sure the OpenImageDenoise prefilter uses albedo and normal. Alternatively drop HAZE to about 0.0022 above z 3.5 (a second, thinner volume box for the ceiling zone) and raise it to 0.0035 only in the volume the sun crosses, so the shafts read and the back wall stays clean.
