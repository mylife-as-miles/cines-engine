# critique:departure_gate#3

*Helper report, 2026-11-26 19:59 UTC*

## scores

**composition:** 5.5

**lighting:** 5

**materials:** 5

**set_dressing:** 5

**grounding_scale:** 6

**cast:** 4.5

**story_read:** 5.5

**technical:** 6

**pro_level:** False

## verdict

This is not at fern level yet (mean about 5.3). Seated is the strongest frame: the pose is readable, the suitcase reads charcoal, the perforated steel seats are believable and nothing clips. Window has the best idea, Dawn's back against the floodlit nose, and is close to working. Wide fails its brief. There is no single downlight pool. The floor is lit evenly to mid grey from the foreground rows to the glass, so the eye goes straight to the glossy airliner and the bright podium screen, not to Dawn. She is tiny, and an untextured grey post stands right in front of her and her suitcase. Problems that run through all three frames:
- From behind, Dawn's sculpted bun reads as a backwards baseball cap (wide and window).
- Her shoes are slipper-like clogs with an embossed brand-like stamp on each toe, which breaks the no-logos rule. With bare stone legs and dark ankle socks, the wardrobe reads odd.
- The carpet tiles are a large, smooth vinyl checkerboard with no fibre.
- The airliner is toy-like: oversized bubble cockpit windows, a short run of about 10 cabin windows, a plastic gloss, and no clear jet bridge-to-door connection.
- The window glass carries scattered white dashes (reflected linear lights) that float in the sky like artefacts.
- Seated does not deliver the f/1.8 the brief asks for: the background rows are nearly sharp, and the bottom third is an empty grey floor slab.
- Graded frames crush 17-19% of pixels to black in wide and window, mostly on the window frame and the wall that should carry the place.
Technically the frames are clean: no fireflies, mild grain, some denoiser smear on the aircraft.

## fixes

- **priority:** 1
  
  **camera:** wide
  
  #### problem
  
  No lit island. The whole floor is evenly mid grey, Dawn is not the brightest thing near her, and the plane and podium screen pull the eye.
  
  #### fix
  
  Bring the general ceiling and area lights over the seating to 10-15% of their current power, or switch off the rows nearer the camera. Light Dawn with one spot downlight about 3.2 m above her seat (point at her lap, spot_size about 40 deg, blend 0.35, radius 0.05, about 400-800 W, slightly warm 4000 K). Aim for a visible circle of about 1.5 m on the carpet, with the area around her at least 1.5 stops brighter than the empty rows. Keep 2-3 weak downlights deeper in the room at about 15% so the rows stay readable, not black. Cut the apron floodlight on the aircraft by about 1 stop so the glass is no longer the brightest area.
- **priority:** 1
  
  **camera:** wide
  
  #### problem
  
  An untextured grey rectangular post (about image x 490-530, y 400-580) stands in front of Dawn and her suitcase and blocks the subject. A second plain slab post stands at right (about x 1150-1175).
  
  #### fix
  
  Delete the post or move it at least 2 m away, out of the line between the camera and Dawn. If it is meant as a charging pillar, bevel it (0.01 m), give it a dark brushed-metal material and set it against a column, not in the aisle. Do the same for the right-hand slab or remove it.
- **priority:** 1
  
  **camera:** seated
  
  #### problem
  
  Each shoe toe carries an embossed brand-like stamp, which breaks the no-logos rule. The clog and dark ankle-sock look, with bare grey stone legs, reads odd.
  
  #### fix
  
  In people.dawn() usage (pose and place only, so do it in the stage module after the build), find the shoe object's material and disconnect or zero its normal/bump map (Normal Map strength 0). Or report the problem to the orchestrator so dawn() switches to plain shoes01/shoes02. If the wardrobe allows, give the legs a dark tights tint (value about 0.08) so legs and socks read as one garment.
- **priority:** 2
  
  **camera:** window
  
  **problem:** From behind and at 3/4 back, Dawn's bun reads as a backwards cap with a brim (also in wide).
  
  #### fix
  
  Move the bun lower, to the nape (about 4-5 cm down), and scale it to about 0.7, or flatten it so no brim-like edge sticks out. Check it from the window and wide cameras. If the bun mesh is fixed in people.py, flag it for the orchestrator.
- **priority:** 2
  
  **camera:** wide, window
  
  #### problem
  
  The airliner looks like a toy: bubble cockpit windows that are too large, about 10 cabin windows bunched at the front, a plastic sheen, no nose gear, and the jet bridge does not clearly reach the L1 door.
  
  #### fix
  
  Base colour value about 0.35, roughness 0.45, coat 0. Make the cockpit glazing 4-6 flat slanted panes of about 0.55x0.45 m, set into the nose curve. Run cabin windows along the full fuselage at 0.53 m pitch (0.25x0.35 m, dim warm emission 0.3). Add the nose gear (strut plus two wheels on the ground, with a contact shadow). Extend the jet bridge cab to meet the fuselage just behind the cockpit on the port side, with a bellows box. Add 2-3 apron items: a tug, a belt loader at the forward hold and 3-4 cones.
- **priority:** 2
  
  **camera:** all
  
  **problem:** The carpet tiles read as a smooth vinyl checkerboard. Large tiles alternate tone, with no fibre and no seams.
  
  #### fix
  
  Use 0.5 m tiles with alternating quarter-turn grain. Keep value variation between tiles to about ±3%. Make seams 2 mm and slightly darker. Add fibre with a Noise texture (scale about 600-900) into Bump at strength 0.12, plus a directional wave texture for pile direction. Roughness 0.95, specular about 0.2. Base value low (about 0.12-0.15) so the floor sits under Dawn, not at her value.
- **priority:** 3
  
  **camera:** seated
  
  **problem:** The f/1.8 isn't there: the second and third rows are nearly sharp. The bottom third is an empty grey floor slab.
  
  #### fix
  
  Set the camera to 75-85 mm, DOF on, fstop 1.8, focus_object an empty at Dawn's chest. Lower the camera to about 1.05 m and push in, so the frame bottom lands about 25 cm below her shoes while keeping the feet whole. Let her downlight make a falloff pool on the floor around her feet and the suitcase so the floor is not flat.
- **priority:** 3
  
  **camera:** window, wide
  
  **problem:** White dashes scattered in the sky and across the upper glass read as artefacts, not reflections.
  
  #### fix
  
  Either build a real ceiling grid with linear fixtures, so the reflections line up as a coherent perspective of the interior, or lower the glass's reflectivity (IOR about 1.15, or mix the glass with Transparent at about 0.85) and remove or hide the floating linear emitters the glass catches. Keep a faint reflection of Dawn's downlight and seat row in the glass for realism.
- **priority:** 3
  
  **camera:** window
  
  #### problem
  
  The vertical mullion and the jet bridge edge near image x 770 run tangent to Dawn's head. The plane nose is the brightest value, right beside her, and her head merges with it.
  
  #### fix
  
  Move the camera about 0.25 m left (or Dawn one seat right) so her head sits clear inside one glass pane, against the darker jet bridge. Add a narrow rim light (area light 0.3x0.3 m, about 30 W, above and behind her) so her shoulders and head edge separate. Drop the nose floodlight by about 0.7 stop.
- **priority:** 4
  
  **camera:** wide
  
  #### problem
  
  The podium screen is a flat white patch with no spill or bezel contrast, and the podium reads as a thin table frame. The far wall and ceiling crush to black, so the room loses its shape.
  
  #### fix
  
  Set the screen emission to about 1.5 with a cool tint. Add a 15-20 mm bezel at value 0.04, plus a weak area light (0.4x0.3 m, about 5 W) in front of the screen so it spills onto the desk top and the agent side. Close the podium front with a beveled panel (value 0.2, roughness 0.6). Add a dark ceiling plane at about 3.4 m with 4-6 recessed downlight cans (rim emission only). Give the back wall low grazing light (a wall-washer area light, about 20 W) so it holds at about 8-12% grey after the grade instead of 0.
- **priority:** 5
  
  **camera:** seated
  
  **problem:** A small white ladder-stripe patch on the suitcase side reads as a logo or label.
  
  #### fix
  
  Find the material slot or UV region of that patch on dawn-suitcase and darken it to match the shell (about value 0.06), or turn the case about 15 deg so the patch faces away from the camera.
