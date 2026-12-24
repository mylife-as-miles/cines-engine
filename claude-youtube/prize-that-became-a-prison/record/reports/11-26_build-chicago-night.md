# build:chicago_night

*Helper report, 2026-11-26 23:42 UTC*

## cameras

- **name:** wide
  
  #### beat
  
  Ch 01 'A woman who loved to travel': the life before. A high-floor Chicago apartment at night from its far corner. On the left is a warm lamp-lit walnut console desk with an abstract print above it, and the panelled entry door with the corridor light under it. The packed suitcase stands by the door, handle up, in the entry downlight's pool. The glass wall and the night skyline run across the frame, and Dawn stands small on the right third, her back to us, a dark figure against the lit city.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/chicago_night/final_wide_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/chicago_night/final_wide.png
- **name:** window
  
  #### beat
  
  Ch 01: Dawn in silhouette at the glass, seen from behind and a little to her left. She is on the right third, head turned slightly toward the downtown towers on the left third. A converging avenue of street lights (the 'river') runs between her and the towers. Window mullions frame the shot. Calm and looking out.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/chicago_night/final_window_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/chicago_night/final_window.png
- **name:** suitcase
  
  #### beat
  
  Ch 01: a low, controlled close-up of Dawn's packed charcoal soft case by the door, telescopic handle drawn up. The entry downlight lights it from above and gives a contact pool. The corridor light shows under the panelled door on the left, and the night city is soft beyond the glass on the right (f/2), with the lamp faintly reflected in the glass.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/chicago_night/final_suitcase_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/chicago_night/final_suitcase.png

## changes

I wrote three new modules under /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/. No shared file was edited. The orchestrator committed earlier drafts of these files in its WIP commits, so git now shows them as modified.

1. chicago_night_city.py: the procedural night city, with no real building and no text.
- Sky: an emissive dome with a horizon glow and soft cloud streaks lit from below.
- Ground: a plane 60 m below the floor (about the 19th floor).
- Streets: a Chicago-like grid (north-south every 200 m, cross streets every 100 m, arterials every 800 m, one diagonal avenue). About 43,000 street-light points, faint road glow strips and about 5,000 head and tail lights on the arterials.
- Buildings: about 15,000 in one mesh, with per-vertex attributes feeding a window-grid shader. It lights cells per building, lights whole office floors, varies warm and cool window colour, floodlights a few crowns, and lights fewer windows close to the camera.
- Towers: a downtown cluster to the left of straight out, a lower second cluster to the right, setbacks, rooftop penthouses and red aviation lights on the tallest.
- Distance haze: everything fades with view distance (Camera Data), and the facade haze colour is darker than the sky so towers stay silhouettes.
- Two narrow sky wedges are kept free of towers so Dawn's head reads against the horizon glow from both camera positions.
- City objects are hidden from diffuse and shadow rays.

2. chicago_night_set.py: the apartment.
- Room: 6 x 5 x 2.85 m, oak plank floor (per-plank tone, grain, seams, varying roughness), painted plaster walls, bevelled enamel baseboards, ceiling cans.
- Window wall: floor-to-ceiling glazing in four bays, with bevelled dark-bronze mullions, rails and transom, and thin Fresnel glass that reflects the lit interior.
- Door: a panelled flush door in a cased opening, with lever, rose, deadbolt and viewer, and a corridor box behind it. The corridor light shows as an emissive strip under the door plus a thin area light fanning across the floor.
- Console desk: walnut, with drawers, brass pulls and tapered splayed legs, holding a ceramic table lamp with a translucent linen drum shade (the warm practical). Also a stoneware bowl, a closed sketchbook and pencil, and a framed mid-century abstract print drawn in numpy.
- Other furniture: a dark wool rug, a walnut coffee table with books and a vase of dry stems, a mid-century lounge chair and a side table.
- Suitcase: the dawn-suitcase prop with its telescopic grip lifted 0.36 m and steel tubes added, so it reads as ready to go.
- Light, practicals first: the lamp bulb, a warm entry downlight (its lens glowing in the can), the under-door light, and one soft cool area light just inside the glass for the city glow, hidden from camera and reflections. No fill light.

3. chicago_night.py:
- CAMERAS with exposure per camera (wide -1.0, window -0.9, suitcase -1.1).
- Dawn is people.dawn() with plain matt cloth (the pinstripe normal map is dropped), 6 mm hems, a blouse in the open V, and hands a shade darker stone. She stands at the glass, grounded, facing a little left. A mug is in her right hand (arm solved onto it, 5 mm error), the forearm is rolled so the palm faces the mug, fingers are curled, the left arm hangs loose, and her head is solved toward the towers.
- A render hook sets indirect clamp, glossy filter and denoiser quality.

Why the desk is not a reception desk: the script's Ch 01 note says "Do not invent an image of Dawn at work", so she is at home and the reception desk became a console desk.

Iterations: the first pass had a near tower blocking the left bay, big blocky lit windows close by and a bright rug. The second pass had the towers too close and dark behind Dawn, and the entry light was too weak. The third and final passes fixed both: the city pushed back, a brighter sky, smaller residential windows, the clear-sky wedges, the entry light moved and strengthened, and the exposures lifted.

Renders used: 4 shoot.py runs (3 tests plus the finals at 1280x720 and 64 spp, 3 cameras each), so 12 images. That is the full budget, so the weaknesses below are not re-rendered.

## weaknesses

- Window camera is the darkest frame (graded mean 0.035, 75% of pixels under 0.04). The top 40% is near-black sky after the grade, and the upper parts of the towers disappear into it. Fix, not rendered: about 2x brighter sky ramp or exposure about -0.6 for this camera, and/or tilt the camera down a little more.
- Window camera: the glass reflects Dawn's front, so a faint blurred ghost of her face sits just left of her head. It is physically correct but may read as a floating face. Fix: lower the glass Fresnel, or hide Dawn from glossy rays, for this camera only.
- Wide is darker overall than the other sets (graded p95 0.20 against 0.3 to 0.4 elsewhere). The right third (lounge chair, right-hand floor) falls nearly to black, and the sky above the towers is black.
- City close-ups: buildings near the window show a regular grid of rectangular lit windows that looks procedural. At distance the skyline reads well. There is no lake or river channel; the 'river of light' is the avenue only.
- Dawn's mug is hidden by her body in both cameras she appears in, so her right arm reads simply as 'arm in front'. In the window shot her left hand is near the bottom edge of the frame.
- The lamp is warm in the raw frames, but the film grade (saturation 0.55, cool curves) turns that warmth into a muted amber-grey. The 'warmest set' reads mostly through the raw.
- Suitcase shot: the lamp's reflection in the glass at upper right is prominent (physically correct, may distract), and the door panel on the left is brighter than the charcoal case. The case reads dark, as the brief asks, with its top lit by the entry light.
- The lounge chair and coffee table are simple bevelled-box and tapered-leg builds. They mostly read as silhouettes.

## helper_issues

- setkit.render always creates a new world with background strength 0, so a stage needing a sky has to build it as geometry. I used an emissive dome hidden from diffuse and shadow rays.
- shoot.py imports the stage module only after it gets the render lock. Edits made while a render is queued are therefore picked up by that render; agents should not edit their stage between queuing and 'SHOOT build'.
- The 12-render cap is ambiguous with --cam all (one run renders three images). I counted images, which left no room for a fix pass after the finals.
- cast.blouse_v's docstring says to call it before fitting garments, but people.dawn() returns an already-dressed figure. Calling it afterwards, as inspection_room does, worked.
- No helper misbehaved otherwise. The pose helpers (solve_arm, eye_centre, palm_normal, ground, cloth, hands_stone) were copied from inspection_room into chicago_night.py, as the brief allows.
