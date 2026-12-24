# build:inspection_room

*Helper report, 2026-11-26 13:49 UTC*

## cameras

- **name:** wide
  
  #### beat
  
  Ch 00 'Are these your bags?': a high three-quarter shot from the corner behind Dawn. The lit steel bench holds her charcoal suitcase, the black extra bag and the cognac tote. The two capped officers face her across it, with the X-ray scanner, its belt and a tray behind them. The door's wired-glass vision panel and a line of corridor light under the door are on the left wall.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_wide_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_wide.png
- **name:** overhead
  
  #### beat
  
  Ch 05 the discovery: straight down on the bench, looking through the ceiling. The extra bag is open and the three handbags (tote, satchel, shoulder bag) are laid out in a row. The suitcase stands on the floor at the bench end with its tag. The two officers are at the top of the frame and Dawn at the bottom. It reads as a lit island on dark vinyl tile.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_overhead_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_overhead.png
- **name:** tag
  
  #### beat
  
  Ch 00 close-up from Dawn's side: the suitcase's top carry handle with a blank manila tag lying on the case top. The tag is tied to the handle with twine and has a reinforcing ring at the hole. The trolley tubes rise behind it, the questioning officer is out of focus beyond, and the zip pulls are soft in the foreground.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_tag_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_tag.png
- **name:** two_shot
  
  #### beat
  
  Ch 00, low at the end of the bench: Dawn in profile on the left faces the questioning officer on the right, who turns an open hand toward the suitcase. The second officer stands behind him. The tote and the upright suitcase sit between them, and the door's vision panel glows in the gap. The ceiling grid, the dim scanner troffer, the CCTV dome and the scanner monitor (glowing blank) are in the frame.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_two_shot_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_two_shot.png
- **name:** empty
  
  #### beat
  
  Ch 11 the return (rendered with --nocast): the same side of the room as the opening, lower down. The suitcase and the extra bag stand alone on the bench, in the same places as in Ch 00, with a gap where the tote was. Beyond them are the empty floor, the door with its light line, and the scanner and belt in the dark.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_empty_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_empty.png

## changes

Rebuilt the stage in three files:
- /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/inspection_room.py (stage, cameras, cast, per-beat layout)
- /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/inspection_room_set.py (set geometry, the tag)
- /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/inspection_room_mats.py (object-space procedural materials)

I did not use or edit sets.py.

Materials:
- Painted concrete block walls (400x200 mm running bond): mortar bump, a darker satin dado band below 1.07 m, grime rising from the floor, and ambient-occlusion dirt in the corners.
- Vinyl composition tile floor (305 mm): per-tile tone, chip speckle, heel scuffs, a duller traffic path round the bench, waxed roughness variation, dirty joints and AO.
- Brushed stainless: anisotropic along X, fine grain only, smudges that raise roughness. The first version's coarse streaks read as wood grain, so I removed them.
- Mineral-fibre ceiling tiles with a per-tile random tone and stains.
- Painted metal, plastic, rubber and manila paper.

Set:
- Room: 5.6 x 4.8 x 2.8 m. Rubber cove base and a bevelled bumper rail are broken at the door; stainless corner guards on the back corners.
- Ceiling:
  - A lay-in ceiling with a bevelled T-bar grid and a wall angle.
  - A recessed 2x4 troffer over the bench: steel frame and housing, with a prismatic lens whose emission shows the three tubes as soft bands. This is the key light.
  - A second troffer dimmed to 7.5% over the scanner, and a third one switched off.
  - A louvred square supply diffuser over a dark duct, and a CCTV dome.
- Door, in the left wall:
  - A hollow-metal door with frame, lever handle on a rose, kick plate, hinges and closer.
  - A wired-glass vision panel that glows with corridor light, with a small area light behind it.
  - A line of light under the door, with its own floor light.
- Left wall: a light switch with surface conduit, a blank two-tone sign plate, and a board with three blank pinned sheets.
- Back wall:
  - A wire-basket cable tray with cables and brackets.
  - Conduit down to a junction box, with flexible conduit into the scanner; a second conduit to an outlet.
  - A stainless glove rack with three glove boxes, nitrile gloves pulled out of two.
  - A nested stack of six grey screening trays.
- Floor: a worn painted line in front of the scanner.
- Bench: a stainless inspection bench with a turned-down top edge, a stiffener, round legs with gussets, bullet feet and pads, and an undershelf holding a tray and boxes.
- Scanner: mirrored so its control monitor stands on the room side. The maker's plate is covered by a blank plate, the monitor glows blank, and a tray waits on the belt; I found the belt height by ray-casting.
- The tag: a manila tag with clipped corners, a reinforcing ring and a hole. It is draped onto the suitcase top by ray-casting against the prop, with a smoothed drape and a curled free end. A twine loop runs through the hole and round the top carry handle. Tag, ring and twine are parented to the suitcase, so they travel with it.

Light and look: haze reduced from 0.009 to 0.004, so the room stays deep while the troffer still glows.

Cast:
- Dawn stands still with her arms down, head a little bowed. Officer A (questioning) faces her and turns an open hand toward the suitcase. Officer B, the scanner operator, stands beside him.
- Finger curl added. I tried a clasped-hands pose, but it looked like palms offered up, so I dropped it.
- Every figure is grounded by its evaluated mesh: they stood 13 to 18 mm below the floor.
- Cap material changed to matt with almost no specular. From above, the old cap reflected the troffer and read as a bald head.

Beats per camera: each camera carries a beat, and before each render the stage sets the bench for that beat.
- Ch 00: suitcase, closed extra bag and tote.
- Ch 05: extra bag open, three handbags in a row, suitcase on the floor at the bench end.
- Ch 11: the two bags alone.

It also hides the cast for 'empty' and makes the ceiling invisible to camera rays for 'overhead' only. It does this by wrapping setkit.render inside this process, so `--cam all` works too.

Checks: I wrote a no-render check script that builds the set and tests BVH overlaps (people against bench and props, props against each other, tag against suitcase, tray against scanner) and the hand positions. It caught Dawn's hands passing through the bench edge, the tag sinking into the case, the belt tray clipping the rails, and the figures sitting below the floor. All are fixed.

Render use: 12 of 12. That was 5 previews in one `--cam all`, 1 two_shot preview, 5 finals, and 1 overhead re-render after the cap fix.

From memory: the stored note "never put on-screen labels or tags in the author's videos" agrees with the brief's no-text rule. All signs, sheets, the tag and the screen are blank.

## weaknesses

- Overhead: the stainless top reflects the troffer straight up into the camera and reads as a near-white light table. The brushing is lost even at exposure -2.6. Officer A's cap top is still a little lighter than Officer B's.
- In Ch 05 the suitcase has moved to the floor at the bench end: the open extra bag plus three handbags fill the 2.0 x 0.8 m bench. This is a continuity choice the cut should accept or reject.
- From above, the open extra bag still reads as a closed duffel: the open zip is hard to see. Ch 05 has only the overhead; with no renders left I did not add an eye-level discovery camera.
- The twine loop stands a few millimetres high over the carry handle and touches it (the check found small intersections with the handle). It is invisible at frame scale, but the loop could sit tighter.
- The positions of the scanner's blank plate and monitor glow were estimated from vertex and texture sampling. The screen panel may sit a few millimetres proud of the bezel. From most angles the scanner is a plain white box.
- Under the top light the black extra bag reads mid-grey in the wide and empty frames (prop value 0.35). The suitcase top also reads light grey in the tag close-up rather than charcoal.
- Statue faces and hands come from the kit. The two officers look alike, and Dawn's hands are slightly claw-like in the two_shot.
- The overhead looks through a ceiling hidden from camera rays only. Lighting is unchanged and the room walls stay out of frame, but it is a camera cheat.
- In the wide, the back-right wall is mostly dark and empty apart from the glove rack and the tray stack.

## helper_issues

- Blender 5.3 renamed node outputs 'Fac' to 'Factor'. Lookup by the 'Fac' identifier still works, as setkit does, but filtering sockets by name fails. I handle both in my materials module.
- noir-kit/props.py docstring says sat, val and hue are neutral at 0.5. Only hue is: sat and val are multipliers with 1.0 unchanged.
- cast.hat makes the cap at roughness 0.55 with default specular. Under a troffer, seen from above, it reflects the light and reads as a bald head. I override it in my stage (roughness 0.9, specular 0.12); this is worth fixing in the kit.
- cast.person figures stand 13 to 18 mm below z = 0 (the shoe soles). I lift each figure in my module by the minimum z of its evaluated mesh.
- shoot.py has no per-camera hook and passes nothing but cast to build(). To set a beat per camera I wrap setkit.render in my own process, matching each camera by its location. This edits no files, but the orchestrator should know.
- The machine-wide render lock queued one final for 730 s behind other agents.
