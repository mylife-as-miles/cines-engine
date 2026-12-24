# build:courtroom

*Helper report, 2026-11-26 17:42 UTC*

## cameras

- **name:** wide
  
  #### beat
  
  Ch 07 'The sentence': the room from the back of the gallery, still and nearly symmetrical. The camera is 0.3 m left of the centre line, at standing eye height. Empty public benches in the dark foreground, the bar's gates standing open so the aisle leads to the dock, and Dawn alone in the dock in the one pool of light. Beyond her are the empty judges' bench with three empty chairs, the counsel desks either side, and the blank panel high on the dark oak wall.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/courtroom/final_wide_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/courtroom/final_wide.png
- **name:** dock
  
  #### beat
  
  Ch 07: Dawn in the dock from behind three-quarter, at 32 mm f/2.8. Her palms rest on the dock's front ledge, her head is bowed, and the short dock microphone stands between her hands. Her back falls toward silhouette against the lit pale-ash bench. The three empty chairs are beyond, with the blank panel directly above the presiding judge's chair.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/courtroom/final_dock_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/courtroom/final_dock.png
- **name:** bench
  
  #### beat
  
  Ch 07: low in the well, 0.9 m high, from the left, looking up at the judges' bench as it runs away to the right. The bevelled cap's edge, the three empty high-backed chairs with their gooseneck microphones, and the blank panel above them on the smoked-oak boarding. The fascia is lit from the light row above it and falls off toward the floor.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/courtroom/final_bench_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/courtroom/final_bench.png

## changes

I created three files of my own and edited nothing shared:
- /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/courtroom.py
- /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/courtroom_set.py
- /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/courtroom_mats.py

**Room:** an 11.2 x 15.2 m courtroom with a 5.6 m ceiling.
- Honed stone floor tiles, each tile a slightly different tone, with the polish dulled along the aisle and the path to the dock.
- Painted plaster walls with a pale-ash wainscot: boards with reveals, a cap rail and a dark skirting.
- A perimeter bulkhead with a bevelled edge, and a ceiling of 0.6 x 1.2 m opal light panels in trim frames. Only the panels over the well and the bench are lit, and those along the centre line most strongly; the gallery's panels are off but still visible. This makes the lit island.
- High frosted windows on both side walls with dark frames, a mullion, a transom and stone sills. They let in dim overcast daylight, stronger from the left.
- A slot wall-washer grazes the boarding behind the bench.

**Judges' end:**
- Dark smoked-oak boarding behind the bench, and a taller central section with pale ash borders.
- In that section, the blank panel where an emblem would hang: a matt slab in a thin bronze frame, softly lit from above. No emblem and no text.
- A judges' door, and a carpeted dais with a pale riser and two steps at each end.
- The bench itself: pale-ash vertical boards over a dark recessed plinth, a thick bevelled cap with a bronze shadow line under it, a centre section that steps 12 cm forward, end returns, and a work surface one step below the cap.
- Three judge-chair props, empty, each turned a few degrees differently; the presiding chair is 6 % taller. Microphone props stand in front of them.

**Well:**
- Counsel desks on both sides, facing each other: boarded fronts, empty chairs scaled down from the judges', and two microphones each.
- The dock, built in Python: a low platform, six bevelled posts with caps, frame-and-panel sides (kick, bottom rail, recessed panel, top rail, cap rail), and a deep front ledge carrying a short microphone. In the back is a small closed gate on bronze hinges, with a latch.
- The bar: posts and frame-and-panel runs from the walls to the aisle, with its two gates standing open into the well.
- 16 gallery-bench props in four rows either side of a centre aisle. They are linked copies of one prop, each a degree or so out of true.
- Dressing: a side door and three ceiling security cameras.

**Materials:**
- The veneer is procedural: fine straight grain, broad growth bands, gently wavering grain lines, pores as a faint bump, and a satin lacquer coat. Each board gets its own tone and grain offset from its object's random number, and the wood darkens into corners where dust collects.
- Plaster, stone, carpet, dark bronze hardware, frosted glass and opal diffusers all vary in tone and roughness.

**Dawn:** `people.dawn_prison()` (female_casualsuit01 in flat grey), standing in the dock 0.4 m right of its centre line. Her head is bowed and her chest leans in slightly.
- Her arms are posed by a two-bone solve on the FK chain. The forearm twist is chosen so the palm faces down, and the wrist is lowered until the underside of the hand meets the ledge; the solve reports a gap of -0.9 mm.
- The hand is angled up at the wrist with fingers curled 8°, so the heel of the palm, the palm and the fingertips all rest within 1 to 3 mm of the wood.
- She is grounded on the dock floor.

**Rendering:** per-camera light trims are applied through a hook on `setkit.render`, the same pattern the other stages use.
- Dock camera: the panels behind her are turned down.
- Bench camera: the well panels behind the camera are turned down, and its exposure is -1.45.
- Stage exposure is -1.6. The raw frames have no clipping and no crushed blacks; the third previews measured 0 % at both ends.

**Iterations (12 renders):** after the first previews, I:
- cut the fill light by about 75 %;
- thinned the haze from 0.0035 to 0.002;
- fixed a zebra pattern in the wood figure and darkened the oak;
- moved Dawn and shifted the wide camera 0.3 m, because on the centre line her head covered the presiding chair except for two slivers;
- removed two switched-off wall screens that read as black holes at the frame edges;
- opened the bar gates, which had been a flat slab in the middle of the wide;
- shortened the dock microphone, whose head sat beside her jaw;
- shortened the washer slot so it no longer ran out of the frame edge;
- made the chairs taller.

## weaknesses

- Wide: the nearest high window on each side is cut by the top of the frame. They are dim, not clipped, but they are cut. The camera is 0.3 m off the centre line (so Dawn's head clears the presiding chair), so the symmetry is very slightly off.
- Wide: Dawn's head sits about 20 px from the presiding chair at 1280 wide. It reads, but the gap is small.
- Bench: the pale fascia boards still fill most of the lower half as a large pale area. The lighting falloff helps, but this is the weakest of the three frames. Only the upper third of the chairs shows above the cap from this low angle.
- The fine vertical grain on the pale-ash boards can read slightly like pinstripe in the bench close-up.
- The judges' bench and counsel desks are bare: no papers, folders or nameplates. This is deliberate restraint, but up close it is a little sterile.
- Dawn's left hand is hidden by her body in the dock shot, and her bowed head reads only moderately from behind. Her face is never seen in any of the three cameras.
- Generated prop textures (the chair leather and the bench wood) are only regraded with sat, val and rough_add; the gallery benches' patchy Tripo wood texture is visible on the near benches in the wide, though dark.
- No fourth camera (for example an overhead): the 12-render budget went on three preview rounds and the finals.

## helper_issues

- Not a problem in the shared helpers, but worth knowing: `rigged._aim` adds to a bone's current rotation. Calling it repeatedly on the same arm builds up forearm twist, so a solver must reset `matrix_basis` before each solve. My module does this.
- props.load imports a fresh copy of the GLB and its 2K textures on every call, so I wrote my own `instance()` in courtroom_set.py, which makes linked copies of the holder hierarchy, for the 16 benches, 7 chairs and 9 microphones.
- The judge-chair GLB faces +X in its file (turn -90 faces -Y). In gallery-bench, loaded with axis 'long', the back is at -Y, so seats face +Y at turn 0. In microphone, the base is at -Y and the head curves toward +Y. Worth adding to the brief's props table.
- shoot.py imports the stage module only after it gets the render lock, so edits made while a render waits in the queue go into that render. I timed my edits around this.
