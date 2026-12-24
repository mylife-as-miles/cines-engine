# build:void_stage

*Helper report, 2026-11-26 18:55 UTC*

## cameras

- **name:** dawn
  
  #### beat
  
  Ch 07 'The sentence' (death sentence): Dawn alone and centred in a tight, crisp pool of hard top light on the infinite black stage. She wears the prison greys from people.dawn_prison() (female_casualsuit01, flat charcoal, matt cloth finish), head slightly bowed, arms loose, fingers curled. Her contact shadow is at her feet, the hardboard seams show in the pool, and a faint beam comes down out of the black. 50 mm at chest height from 7.6 m.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/void_stage/final_dawn_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/void_stage/final_dawn.png
- **name:** dawn_high
  
  #### beat
  
  Ch 07, added camera: the same moment from high and to one side, looking down. A small figure on the oval of light, her bun and bowed head lit, her short shadow on the floor seams, the stage running off into the dark.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/void_stage/final_dawn_high_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/void_stage/final_dawn_high.png
- **name:** cell_close
  
  #### beat
  
  Ch 08 'What twelve years can take', the start of the pull-back: inside the lit cell box at standing height, 20 mm. The steel bunk (prop) runs into the back corner. A narrow high barred window slot glows cold in the back wall, and its light lays the barred slot across the floor beside the bunk. A stainless toilet-basin unit stands in the back corner. Painted block walls, two-tone dado, worn painted floor.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/void_stage/final_cell_close_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/void_stage/final_cell_close.png
- **name:** cell_far
  
  #### beat
  
  Ch 08, the end of the pull-back: from about 24 m back and a little above, the cell is a small open box (about 17 % of the frame width) in the black. The beam stands over it. The bunk, the glowing slot and the small barred patch are still readable inside, and a thin line of light catches the slab's front edge.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/void_stage/final_cell_far_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/void_stage/final_cell_far.png
- **name:** bags
  
  #### beat
  
  Ch 11 'The question without a date', the film's final symbolic image: the two bags alone in the spotlight on black. Dawn's charcoal case stands with its pocket turned three-quarters to the lens; the black duffel lies on its side beside it. Both read dark on the grey pool with lit tops and handles, and a faint beam rises behind them. Low camera, 50 mm.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/void_stage/final_bags_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/void_stage/final_bags.png

## changes

New stage, two files, nothing else edited.

**Files**
- /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/void_stage.py: cameras, Dawn, props, per-camera hook.
- /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/void_stage_set.py: materials and geometry.

**Layout**
- One shared black stage floor carries three islands 40 m apart: Dawn at x = 0, the cell at x = +40, the bags at x = -40.
- Each island has its own hard spot (small radius, defined edge) about 6-7.6 m up, angled a little toward the camera, and its own faint haze box (density 0.006-0.012).
- A hook on setkit.render shows only the island the camera's beat needs, so `--cam all` works. World is 0; EXPOSURE is -1.5.

**Floor**: 1.22 x 2.44 m hardboard sheets in worn matt black (albedo about 0.09, so the dark bags read on the pool). Fine seam grooves, scuffs, dust and roughness variation.

**Cell (Ch 08)**
- A 0.12 m concrete slab and three painted-block walls 2.75 m high, the fourth side open as on a set, with no ceiling.
- Wall material: one world-space block shader (400 x 200 mm running bond, mortar bump, grime and corner darkening, a satin grey-green dado below pale grey). Wall tops and the open-side wall ends are raw concrete, so the box edges draw in the far shot.
- Back wall: a narrow high window slot with a splayed sill, four square bars, a slot frame and an emissive frosted wired pane.
- Window light: a small flattened cool spot 3 m behind the slot lays the barred slot on the floor. The pane casts no shadow so the light passes.
- Built in Python: a stainless toilet-basin unit (cabinet with a sunk basin, tap and button, oval bowl on a pedestal).
- The bunk-bed prop stands along the left wall, its depth trimmed to 0.82 (the file is 1.2 m deep).

**Bags (Ch 11)**: dawn-suitcase and extra-bag-closed with the inspection room's grade and finish (sheen cut, coat off, the case's pale pulls capped to gunmetal).

**Dawn (Ch 07)**: people.dawn_prison(), not re-dressed. Finished as matt cloth (normal map swapped for a weave bump) and hands a shade darker stone. Posed with the head bowed 20 + 8 degrees, chest 6, arms loose; turned 18 degrees; grounded on the floor.

**Cameras**: the four requested plus one added (`dawn_high`). A `VOID_CAMS` environment variable lets a preview run render only some cameras; by default all five render.

**Renders: 12 of 12 used.**
- Round 1, all five cameras: the haze at 0.02-0.03 was a grey wall, the cell was lit flat by a forward spot, and the window light landed out of frame.
- Round 2, dawn and cell_close: the floor pool under Dawn rendered pure black (pixel values 0-7), and the window patch was missing.
- Fixes: haze cut about 3x; haze boxes start 0.2 m below the floor (a bottom face lying on the floor blacked out the floor for any camera outside the box); the emissive pane no longer blocks the window light; a splayed sill so the steep light gets through; the cell spot centred with a soft edge; a rounder bowl; the close reframed at 20 mm.
- The window light was checked by ray casting (about 700 of 4,000 sample rays reach the floor, in frame) and framing by projecting points into each camera, so no renders were spent on those.
- Finals: dawn alone, then the other four in one run.

**Board**: /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/void_stage/final_board.jpg

**Memory**: the only note used was the author's rule against on-screen labels (no text anywhere in frame), from memory; nothing new to save.

## weaknesses

- dawn: the lamp is only about 8 degrees off vertical. As a result the nose tip catches a small bright dot, the face is mostly dark, and the shadowed skin in the V-neck reads darker than the lit shoulders of the charcoal shirt (a value inversion on the torso). Suggested fix, not rendered (no budget left): SPOTS['dawn']['fwd'] about 2.2 (about 16 degrees off vertical) and the head bow about 24 + 9.
- cell_far: two soft slivers of light lie on the stage floor either side of the box. Rays clearing the side wall tops land beyond 2.36 m, but the cone reaches 2.6 m on the floor. Suggested fix, not rendered: SPOTS['cell']['pool'] about 2.3, then check that the wall-top line and the front spill survive. There is also a small hard highlight on the right wall's front top corner.
- cell_close: the interior is lit fairly evenly because the floor bounce fills the walls. It reads as a lit room more than a pool falling off. At haze 0.006 the window's blade of light is barely visible in the air; the barred patch on the floor carries it.
- The bunk-bed is a generated prop. Its tube frame is a little lumpy up close, and it is scaled to 0.82 in depth only, so the rails are slightly oval.
- The toilet-basin unit is a simplified build (box cabinet, oval bowl). It holds at these distances, not for a close-up.
- Dawn's black shoes read mid grey on top under the hard top light. Her bun is not visible from the front camera, only from dawn_high.
- The beam is deliberately faint ('faint haze'). In the graded dawn and bags frames it is a ghost; raise HAZE if the edit wants it stronger.
- The cell has a second, cool light source (the window), motivated by the beat's window slot. The Dawn and bags islands each have the single top spot only.

## helper_issues

- setkit.haze builds an ordinary box. Any haze box whose bottom face lies exactly on a floor at z = 0 blacked out that floor for cameras outside the box: the pool under Dawn rendered 0-7 / 255, and the floor in front of the cell was black. Worked around by starting my haze boxes at z = -0.2. Other stages that pass a haze box with its bottom on the floor plane may hit the same thing.
- Emission-only surfaces (setkit.emission style, or my frosted pane) are opaque to light, so a glowing window pane silently blocks a light placed behind it. Worked around with visible_shadow = False on the pane.
- shoot.py's `all` always renders every camera and there is no option for a subset, which makes the 12-render cap hard to manage. Worked around with a VOID_CAMS environment filter inside my own module.
- The bunk-bed prop file is 1.2 m deep (wider than a cell bunk) and sizes with axis='long'; I trimmed its depth by holder scale.
