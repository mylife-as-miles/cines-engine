# build:detention_corridor

*Helper report, 2026-11-26 16:08 UTC*

## cameras

- **name:** corridor
  
  #### beat
  
  Ch 06 'Three years without an answer': one-point perspective down the detention corridor at night. Every other caged fitting is dead, so the corridor goes from a dark foreground through two pools of cold light to the visitation-room door ajar at the far end, with warm light leaking across the floor. The floor drain and its damp stain sit in the first pool.
  
  #### graded_path
  
  /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/detention_corridor/final_corridor_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/detention_corridor/final_corridor.png
- **name:** door
  
  #### beat
  
  Ch 06: controlled close-up on a cell door's barred, glazed window, a little off its axis, with light raking across the riveted leaf from the hinge side. Beyond the bars, the cell's caged night light glows faintly over the dark silhouette of an empty bunk.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/detention_corridor/final_door_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/detention_corridor/final_door.png
- **name:** chair
  
  #### beat
  
  Ch 06: the visitation room from a visitor's eye height by the door. The empty visitor chair waits across a bare table, the sealed envelope lies in the pool of the one hanging enamel light (its rim glowing), and the closed steel door stands behind.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/detention_corridor/final_chair_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/detention_corridor/final_chair.png
- **name:** envelope
  
  #### beat
  
  Ch 06 (added camera): insert of the sealed envelope lying back up on the table, flap closed and one corner curled, in the pendant's pool of light, with the empty chair soft behind it.
  
  #### graded_path
  
  /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/detention_corridor/final_envelope_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/detention_corridor/final_envelope.png

## changes

I built the new stage in three files of my own:
- /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/detention_corridor.py (cameras, per-camera hook, build)
- /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/detention_corridor_set.py (geometry and lights)
- /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/detention_corridor_mats.py (materials)

I did not edit any shared file or any other stage. The build takes about 1 s.

**Corridor (2.5 x 17 m, ceiling 2.7 m)**
- Walls are painted concrete block, 400 x 200 mm in running bond, with the material in world space so the coursing runs unbroken across the wall pieces. Soft 10 mm tooled joints, a coarse pitted block face under the paint, a satin dark-blue dado below 1.2 m with a dark painted stripe, and a matt upper wall. Heel and trolley scuffs, chipped paint, grime at the floor and dirt in the corners. Rubber cove base along the walls. Test 1 read as tiles; test 2 changed the joints and face texture to fix that.
- Floor is painted epoxy concrete: satin, so the fittings reflect in it, worn to grey concrete down the walking line, with heel marks and saw-cut joints every 2.4 m. A cast-iron slotted floor drain has a damp, glossier stain with rust round it. I removed the painted guide lines from test 1 because they read as road markings.
- Soffit is painted concrete with a surface conduit and saddles, junction boxes, a water main on brackets high on the right wall, and a CCTV dome.
- Six surface fluorescent battens, each with an opal diffuser, blackened tube ends and a wire guard of hoops and runners. Pattern from the camera: dead, on, dead, on, dead, then a dying tube at 0.3 by the end wall. Each lit one has a downlight plus a weak uplight so the soffit glows around it.
- Six cell doors, three per side, staggered. The cell-door prop is loaded once and duplicated, set into wall openings so its front lies 4 cm behind the wall face, wrapped in a pressed-steel frame (reveal liners and face trims, bevelled), with a call plate on the latch side. The prop is changed in code:
  - The window recess floor and the block's back are cut away and the recess shortened to a door's thickness, then glazed with clean glass that shows reflections.
  - The open food hatch, which read as a letterbox flap down the corridor, is squashed closed.
- Behind every door is a real cell (floor, ceiling, walls) with a faint cool night light. The close-up cell has a caged night light on its far wall and the bunk-bed prop.

**Far end**
- The visitation room's hollow-metal door stands 50 degrees ajar, with a wired-glass vision panel, kick plate, levers and hinges. Warm light leaks onto the corridor floor from a hidden area light standing in for the lit room, and a faint cool spill falls back into the room.

**Visitation room (3.6 x 4.2 m)**
- Bare steel-framed table bolted to the floor, with a dark matt laminate top that has scratches and cup rings.
- The visitor-chair prop, empty and pulled out. Its front is found from its backrest at load time.
- A sealed envelope I built: a pillowed body (letter inside), a separate bottom flap and sealed top flap as thin sheets whose edges draw the seams, a gentle warp and one corner curled. Matt, warm paper with no writing.
- One RLM-style enamel pendant on a cord: dark outside, white inside, a warm bulb, and a point light. The bulb mesh does not cast shadows, so the light reaches the table.
- A closed steel door behind the chair with a faint cool vision panel, a wall clock with ticks and no numerals, a CCTV dome, vinyl tile floor and room haze.

**Cameras**
- corridor: level camera, 28 mm, centred one-point.
- door: 45 mm, f/2.8. This camera turns the fitting just short of the door down and the next one on, so the light rakes across the rivets.
- chair: 35 mm with lens shift so the whole shade sits inside the frame.
- envelope: added insert, 40 mm, f/2.8.

A hook on setkit.render applies lens shift, near clip, light trims and denoiser settings per camera. Exposure is -1.5.

**Render count:** 12 frames in all, the brief's limit: test 1 (3 cameras), test 2 (3), test 3 (chair and envelope), then the four finals at 1280x720, 64 spp, in one build.

**Not in the frames:** no people and no text anywhere. The no-labels rule matches the user's stored memory note (no on-screen labels) as well as the brief; nothing new needs saving to memory.

## weaknesses

- Chair and envelope frames: the dark laminate table top still reads as a flat warm-grey slab. At these low, grazing angles its Fresnel sheen picks up the pendant's bright interior, and the room haze (0.014) adds a veil. In the insert, the scratches read as chalky white streaks. Suggested fix, not rendered because the 12-frame limit was used: laminate roughness about 0.75 and specular about 0.15, scratch brightening x2.2 down to about x1.3, room haze about 0.006.
- Chair frame: the upper-left third is near-black wall with the clock barely visible; the back door's wired-glass panel reads as a bright framed rectangle; the envelope is small in this wide shot (the insert covers it).
- The haze light cone under the pendant is barely visible.
- Corridor: the room seen through the gap in the ajar far door is dim, and the leak on the floor comes from a hidden area light standing in for the lit room, not from the pendant. All six cell doors are the same prop, with hinges alternating sides by wall. The closed hatches still stand a few centimetres proud as boxes. From this angle the cells' night lights hardly show in the windows. The near-left door dominates the left edge.
- Door close-up: the prop's window frame, with large rivets and rounded corners, looks slightly porthole-like. The bottom of the lower hinge is clipped at the frame's bottom-left edge.
- Lighting continuity: the door close-up uses a different fitting state from the corridor shot (the fitting at y 7.0 turned down, the one at y 9.4 turned on) to get a raking light. Cut together, this is a relight for the close-up, not a match.
- Final frames were checked against the brief only by eye, not by an independent critic.

## helper_issues

- No shared helper broke, but one thing is missing: setkit.camera / shoot.py have no lens shift, so keeping verticals true with the pendant in frame needed a shift set in my render hook.
- Pitfall worth passing to other stages: an emissive bulb mesh around a point light blocks that light completely (emission surfaces are opaque to shadow rays). Set visible_shadow = False on the bulb, as this stage now does.
- Render queue waits were 2.5 to 20 minutes per shoot.py call (one final call waited 1,209 s). Running all cameras in one call (--cam all) saved several waits.
