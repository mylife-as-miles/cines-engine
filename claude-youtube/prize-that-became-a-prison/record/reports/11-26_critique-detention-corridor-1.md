# critique:detention_corridor#1

*Helper report, 2026-11-26 20:11 UTC*

## scores

**composition:** 5

**lighting:** 4

**materials:** 4

**set_dressing:** 4

**grounding_scale:** 5

**cast:** 5

**story_read:** 5

**technical:** 6

**pro_level:** False

## verdict

Not yet at fern level. The corridor is the only frame that would survive a cut. The other three have the right ideas (an empty chair, a sealed envelope, one light) but not the light or the surface work to carry them.

CORRIDOR (best frame, about 6/10): the one-point perspective, the conduit run, the caged fittings, the hatch flap and the door ajar at the far end all read. But the brief's rhythm is not there. The fitting at y=2.2 floods the foreground walls, and the lit fittings at 2.2 and 7.0 overlap, so the dead ones do not create dark gaps. The result is evenly lit walls from front to back, not a dark foreground running through two pools. The warm leak is missing: the raw frame is neutral grey at the door (rgb mean 70/73/74) and the grade takes out what little colour there was. The floor reads as freshly mopped wet concrete everywhere, with a crinkled, bump-driven specular sparkle down its whole length, not a worn painted floor with one damp stain. The drain sits in that general wetness, so its stain does not read. The right wall is a large blank block surface with nothing on it.

DOOR (about 4/10): the frame is grey on grey. Raw p99 is 123, graded p99 is 92: there is no highlight anywhere, so nothing rakes across the leaf from the hinge side. The rivets get only weak shape and the scratch texture reads as trowelled plaster swirls. The 'bars' are one flat vertical and two flat horizontals, which reads as a window muntin grid, not cell bars, and the centre vertical has a visible kink. Behind the glass the bunk is not legible: there is a bright smear at the top and a reflection triangle at the bottom right, and nothing else. The camera is nearly square to the door, so the window reveal has no depth and the bars cast no shadow. The pale wall strip on the left is brighter than the subject.

CHAIR (about 4/10): the main failure of the stage. There is no pool of light: the table top is one even grey from edge to edge and the envelope is not in a visible pool. The table runs out of the bottom-left of the frame as a flat foreground slab (a listed lesson), and its legs and the floor disappear into black, so the table floats. The upper-left third is dead black. The clock with no numerals reads as an unexplained dark disc. The door on the right is a featureless panel whose only feature is a lit vent grille that pulls the eye. The shade's rim glow is good and the white chair back is a clear subject, but the beat ('the chair waits, the envelope lies in the light') only half reads.

ENVELOPE (about 5/10): the flap geometry and the depth of field are good. But the envelope is a perfectly flat card with no visible corner curl, no paper thickness, no fibre and almost no contact shading, so it looks pasted onto the table. The table carries white, parallel, brush-stroke-like streaks and outlined ring marks, which read as drawn lines, not wear. The light is flat across the whole top, with no pool falloff. The soft chair back is the brightest large shape in frame and competes with the envelope.

TECHNICAL: noise is low, with no fireflies or clipping. The defects are the floor's bump sparkle, a muddy midtone band in the door frame, and the grain sitting on near-black areas in the chair frame.

ABSENCE: the concept is right (an empty chair, a sealed envelope, an open hatch flap), but the corridor has no trace of anyone ever having been there.

## fixes

- **priority:** 1
  
  **camera:** chair
  
  #### problem
  
  There is no pool of light: the table top is lit evenly, the envelope is not 'in the light', and the table legs and floor are black, so the table floats.
  
  #### fix
  
  In detention_corridor_set.pendant(), replace the 220 W point light 'pendant_light' with a SPOT light at the same position aimed straight down (rotation (0,0,0)): spot_size about 95 deg, spot_blend 0.35, shadow_soft_size 0.03, energy about 300-400 W, colour WARM. Keep a weak 15-25 W point light inside the shade for the shade's inner glow and rim. Darken the 'laminate' material to base value about 0.06-0.08 with roughness 0.55, so the pool reads as a bright ellipse falling off about 0.35 m out from the envelope and the table's ends sit 2 to 3 stops darker. The cone must also reach the floor around the table so the legs and feet are lit and the table casts a hard-edged rectangular shadow; set the floor in the room to value 0.12-0.15, not near-black. Check that the envelope's luminance in the raw frame sits about 1.5 stops above the surrounding table top, not at the table's level.
- **priority:** 2
  
  **camera:** corridor
  
  **problem:** The dead/lit rhythm and the dark foreground do not read: the walls are lit evenly all the way down.
  
  #### fix
  
  Add a TRIMS entry for 'corridor' that sets the fitting at y=2.2 dead (fit*_down and fit*_up at 0, its tube emission at 0) and lights the fittings at y=4.6 and y=9.4 (about 300 W down each), with 7.0 dead and 11.8 left at 0.3. Narrow each fitting's down area light: spread 110-120 deg instead of 180, so pools end on the walls instead of merging. Cut the up-lights to 5-10 W so the ceiling between pools goes dark. Then the nearest 3 m of wall should sit 2.5 to 3 stops under the pools (check the raw frame: near-wall luminance about 20-30/255, pool walls about 120-150). Dead fittings keep their cage and diffuser visible, lit only by their neighbours.
- **priority:** 3
  
  **camera:** corridor
  
  #### problem
  
  The warm leak from the visitation-room door is neutral grey in the raw frame and gone after the grade; the far door does not pull the eye.
  
  #### fix
  
  Push the leak light's colour to about (1.0, 0.70, 0.42) in raw, because the film grade removes roughly half the saturation. Shape it as an area light 0.12 m x 1.9 m in the door gap, aimed down the corridor at a grazing angle (rotate so it throws along -Y onto the floor), spread 35-45 deg, energy about 3x its current value. That should give a warm wedge of light reaching about 3-4 m up the floor toward camera. Light the room interior seen through the gap warmer and brighter than the corridor walls (the pendant room seen through the gap should be the brightest, warmest thing at the vanishing point). Verify on the graded frame that the wedge still reads as amber.
- **priority:** 4
  
  **camera:** corridor
  
  #### problem
  
  The floor reads as a flooded, freshly mopped floor, with crinkled bump sparkle along its whole length, instead of worn paint with one damp stain at the drain.
  
  #### fix
  
  In the floor material, set base roughness to 0.55-0.65 everywhere. Restrict the low-roughness (0.12-0.2) damp zone to a soft noise-edged blob about 0.6-0.9 m across, centred on DRAIN (0.3, 2.35), darkened 25% in albedo. Cut the bump strength on the floor noise by 4-5x (or raise its scale to 0.3-0.5 m features) so reflections of the fittings are soft streaks, not glitter. Add a wear mask along the centreline: a 0.8-1.0 m band, lighter and rougher (paint worn to concrete), fading to darker, glossier paint along the 0.3 m next to each wall, plus grime in the wall-floor corner.
- **priority:** 5
  
  **camera:** door
  
  **problem:** The door frame is flat and grey: no raking light, a muntin-like grid instead of bars, and an illegible cell interior.
  
  #### fix
  
  (a) Add a dedicated, camera-hidden rake key for this camera only: an area light about 0.08 x 0.8 m placed 0.15 m out from the wall on the hinge side, aimed across the leaf at 75-80 deg from its normal, cool colour, energy set so the raw highlights on the rivets and the window frame reach about 200/255 while the far side of the leaf falls to about 40/255. Drop the TRIMS fit4_down to about 150 so it does not fill. (b) Replace the prop's flat 1 x 2 grid in the window with 4 round vertical bars, radius 0.009 m at about 0.075 m spacing, plus one flat horizontal tie 0.04 x 0.008 m at mid-height, with a 1 mm bevel; remove the kinked centre bar. (c) Turn the camera about 20-25 deg further off axis (move loc x toward the hinge side about 0.35 m and re-aim) so the window reveal's depth and the bars' shadows on the glass show. (d) Raise cell_close_night to about 40-60 W with spread 120 deg, and place the empty bunk (bunk-bed prop, or the built one) with its top rail and mattress edge in that light, about 1.5 m behind the glass, so its edge reads as a rim-lit silhouette; add a faint smudge/roughness map on the glass (roughness 0.05-0.2 noise) so it reads as glass, not a gap. (e) Darken the pale wall strip on the left by about 1 stop in this camera, or crop it to under 8% of frame width.
- **priority:** 6
  
  **camera:** chair
  
  #### problem
  
  Composition: the top-left third is dead, the table is a cut-off foreground slab, the clock reads as a dark disc, the door is a blank panel with a lit vent.
  
  #### fix
  
  Lower the camera to about 1.15 m and pull it back 0.4-0.6 m (or go to a 40 mm lens) so the whole table, its four legs and its floor shadow sit inside the frame with clear floor in front. Place the shade in the upper third with its cord running to the top edge, and the chair dead centre behind the envelope. Give the clock its own grazing light (a 0.1 m area light 0.3 m below it, 3-5 W) so it reads as a clock face with hands, or move it out of frame. Bring the closed door's vent grille down to the value of the door, and give the door a handle/lock plate with a 2 mm bevel that catches one glint from the pendant. Add a second plastic chair on the near side, pushed in (the visitor's own), as a quiet foreground silhouette at frame left.
- **priority:** 7
  
  **camera:** envelope
  
  #### problem
  
  The envelope looks like a pasted card: no curl, no thickness, too clean. The table carries fake white streaks and outlined rings. The chair back competes for attention.
  
  #### fix
  
  Envelope: give it a 0.4 mm solidify edge; lift one far corner with a curl of 6-10 mm over about 4 cm (a lattice or simple-deform bend on a subdivided plane with 20-30 cuts); paper base (0.80, 0.76, 0.68), roughness 0.85, plus a faint fibre noise bump (scale about 400, strength 0.02); the flap 0.3 mm proud, with a slight lift at its tip so it casts a hairline shadow. Table: remove the albedo-white scratch streaks; put the wear into roughness only (variation 0.45-0.7) with fine random-direction micro-scratches, and turn the ring marks into filled, faint stains with a slightly darker edge (albedo -8%), not bright outlines. Chair: drop the visitor-chair prop's val by about 30% for this camera, or pull the chair 0.25 m further back out of the pool, so the brightest shape in frame is the envelope.
- **priority:** 8
  
  **camera:** corridor
  
  #### problem
  
  The set dressing is thin: the right wall is a bare block surface, nothing records occupation, and the visitation room has only table, chair and lamp.
  
  #### fix
  
  Corridor: add one recessed steel fire-hose cabinet (0.7 x 0.8 x 0.18 m, bevelled, blank glazed front) on the right wall between the doors at about y=5.0; one ceiling CCTV dome (the existing cctv() helper) at about y=6.5 near the right wall-ceiling junction; a plastic food tray resting on the open hatch flap of the near-left door; a skirting/kick plate (0.15 m, darker satin) along both walls. Visitation room: a blank wall vent and a skirting; keep it otherwise bare. No text or numbers on anything.
- **priority:** 9
  
  **camera:** door
  
  **problem:** The leaf's scratch texture reads as swirled plaster, not chipped painted steel.
  
  #### fix
  
  Replace the swirl scratches with: linear vertical drips and scuffs concentrated in the lower 0.6 m and around the hatch and window frame (noise-masked wave texture stretched 10:1 on Z); paint chips at edges and rivet heads, where an edge-wear mask (AO or pointiness, threshold 0.55-0.6) reveals darker metal (value 0.15, metallic 1.0, roughness 0.35) under paint of roughness 0.6. Keep the large flat areas cleaner, so the raking light shows the slight dents of the panel (low-frequency bump of about 3 mm).
