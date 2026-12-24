# fix:detention_corridor#1

*Helper report, 2026-11-26 20:22 UTC*

## cameras

- **name:** corridor
  
  #### beat
  
  Ch 06 'Three years without an answer': one-point down the night corridor. Dark foreground under two dead fittings, a pool at 4.6 m, a dead gap, a pool at 9.4 m, a dying tube, and the visitation room's door ajar at the vanishing point glowing amber. A meal tray sits on the open hatch of the near cell door.
  
  #### graded_path
  
  /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/detention_corridor/final_corridor_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/detention_corridor/final_corridor.png
- **name:** door
  
  #### beat
  
  Ch 06: a close-up on a cell door's barred window, 40 deg off axis from the hinge side under a raking key. It shows the riveted frame, four round bars and the reveal's depth, with the empty bunk faint beyond.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/detention_corridor/final_door_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/detention_corridor/final_door.png
- **name:** chair
  
  #### beat
  
  Ch 06: the visitation room as a lit island, seen from the doorway at a seated visitor's eye height. The table is in the pendant's pool, with its hard rectangular shadow on the floor. The empty chair sits dead centre behind the sealed envelope, the visitor's own chair stands at the near corner, and the clock, back door and vent are in the dark.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/detention_corridor/final_chair_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/detention_corridor/final_chair.png
- **name:** envelope
  
  #### beat
  
  Ch 06 insert: the sealed envelope in the pool of light, its far corner curled, with the empty chair soft and subdued behind it.
  
  #### graded_path
  
  /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/detention_corridor/final_envelope_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/detention_corridor/final_envelope.png

## changes

I applied all nine fixes, P1 first. Files changed: scenes/stages/detention_corridor.py, detention_corridor_set.py and detention_corridor_mats.py. I used 12 renders: 8 previews (r1_*, r2_*, r3_corridor in out/stages/detention_corridor/) and 4 finals at 1280x720, 64 spp.

Where I departed from the reviewer, and why:

P1 (pool of light): `pendant_light` is now a spot pointing down: 95 deg, blend 0.35, soft size 0.03, 180 W, warm. I added a second, narrower spot from the same bulb (`pendant_pool`: 56 deg, blend 0.65, 300 W). A single 95 deg spot leaves the whole table inside its full-strength cone (the table ends are only 34 deg off axis), so it lights the top evenly. There is also an 18 W point inside the shade for its glow. I darkened the laminate to 0.036 instead of 0.06-0.08, with roughness 0.6-0.8 and specular 0.22: at 0.55 the low camera's grazing view turned the top into a grey lightbox. The room floor tiles are now 0.12-0.15. Measured on the raw chair frame: table centre 115, ends 53 and 80, envelope 190, plus the hard rectangular shadow.

P2 (corridor rhythm): I changed the base FITTINGS pattern to dead, dead, 4.6 on, 7.0 dead, 9.4 on, 11.8 at 0.2, instead of adding a corridor TRIMS entry. The tube glow is a material, so a per-camera energy trim cannot switch it off, and the door camera's old trim already matched this state. Down-light spread is now 118 deg and the up-lights 8 W. Raw upper wall at 1.45 m: nearest 3 m 0-26, pools 131-146, gap 31-46.

P3 (warm leak): the leak is now a 0.12 x 1.8 m strip in the door gap, tipped 22 deg down, spread 50, 90 W, and kept out of reflections. I did not triple the energy. Cycles keeps a light's total power as its spread narrows, so a 40-50 deg spread already concentrates it many times on axis. The first preview at 170 W flooded the whole corridor floor through glossy reflection. The colour (1.0, 0.70, 0.42) came out neutral after AgX and the grade, so the source is now (1.0, 0.40, 0.08). For the corridor camera only, a 600 W amber wash lights the room seen through the gap and the cool spill is off. I set the 11.8 m tube to 0.2 rather than 0.3 so its cool light does not cancel the warmth, and the corridor exposure to -1.0. The graded gap now reads amber (rgb 117/108/100).

P4 (floor): as specified. Roughness 0.6 overall, a single noise-edged damp blob about 0.76 m across at the drain (roughness 0.12-0.2, albedo down 25%, with a tide line). Only broad, weak relief at 0.38 m features. A worn centre band, darker and glossier paint along each wall, and grime in the corners.

P5 (door):
- A rake key for this camera only: 0.08 x 0.8 m, 0.15 m out from the wall, on the hinge side, 77 deg from the leaf's normal, 14 W. The beyond-door fitting (fit4) is trimmed to 150 W.
- I deleted the prop's muntin bars and their stubs. Four round 18 mm bars at 75 mm centres and a flat tie now sit 2 cm in front of the glass.
- The camera now looks from the hinge side, 40 deg off axis. The old camera was on the latch side, so moving it 0.35 m toward the hinge would have squared it up. The hinge side is also where the rake-lit reveal faces the lens.
- I added two things the reviewer did not ask for. The prop's window surround is lumpy generated geometry and looked melted under the rake, so I pressed it flat and built a crisp rounded frame with 24 domed rivets. I also lined the reveal, which hides cut-through jaggies behind the glass.
- The cell night light is 60 W, spread 120, on the latch-side wall over the bunk. The bunk was narrowed to 0.8 m and placed where the window looks.
- The glass has smudged roughness (0.05-0.2).
- The pale wall strip is now out of frame.

P6 (chair framing): the camera stands in the doorway at 1.16 m with a 25 mm lens and vertical shift -0.1. The end wall is cut away with a 1.0 m near clip, and the visitation door leaf swings back for this camera only; otherwise it covers the left half of the frame. The visitor's chair is at the near-left corner, not pushed in under the table: from 1.16 m its back top would sit exactly on the table's near edge line. Other changes: a grazing kicker on the clock, the back door's vision panel dimmed, and a lock plate, rose and lever with 2 mm bevels (it catches a glint).

P7 (envelope):
- Body 0.4 mm and flaps 0.3 mm thick. The far-left corner curls 10 mm over 4.5 cm on a 46 x 32 grid.
- Paper is (0.80, 0.76, 0.68), roughness 0.85, with a fibre bump at scale 400. The flap tip lifts slightly and the edges carry some handling grime.
- The table's white streaks are gone. Wear is now micro-scratches in four directions, in roughness only, and the rings are faint filled stains with darker rims.
- The far chair is about 38% darker for this camera (value x0.62), and this camera's exposure is -1.7.

P8 (dressing):
- Corridor: a recessed fire-hose cabinet in a real wall opening, with a glazed front and a reel behind it. A CCTV dome at y = 6.5 m. The near-left door's hatch is open, with a moulded meal tray and cup and a faint cell glow through the slot. A 0.15 m satin kick plate runs along both walls.
- Visitation room: a blank vent and a skirting.

P9 (door texture): a procedural painted-steel material replaces the prop's texture. It has bevel and pointiness edge chips showing dark bare metal, vertical drips and scuffs stretched 10:1 low on the leaf and around the hatch and window, clean flat areas, and 3 mm dents. There is no text anywhere.

## weaknesses

- Envelope insert: the table top still reads mid grey at this grazing angle. Raw values are about 125-131 next to the envelope and 229 on the envelope, roughly 0.9 stops apart in raw values, short of the 1.5 stops asked. The envelope is near white after the grade and its corner curl is subtle. This camera went straight from preview round 1 to the final, because the render budget ran out.
- Corridor: the walls have the dark/lit rhythm, but the floor reads fairly evenly lit from about 3 m to the end, because the two pools still overlap on the floor. The warm wedge is clearly warm in raw (141/119/104) but only faintly warm after the grade; the door gap itself reads amber.
- Door: the bunk behind the bars is only faintly legible (raw interior about 22). Behind the round bars, the flat tie reads as separate blocks. The new riveted frame looks clean and new. Rivet highlights peak around 170-190 raw against the 200 asked.
- Chair: at 1.16 m the table top is a thin sliver and the envelope is small, though it is the brightest thing in the pool. The visitor's chair at the left is a large shape and its seat catches light. The upper-left wall is still very dark (raw about 12) apart from the lit clock.
- Continuity cheat: for the chair camera only, the visitation door leaf is swung back and the end wall is cut away by the near clip. Neither is visible in that frame.

## helper_issues

- Not a bug, but it affects lighting other stages: Cycles keeps an area light's total power as its spread narrows (scene/light.cpp normalises it). On axis, a 40 deg spread is about 24x a 180 deg light of the same wattage, and 115-118 deg is about 2.7x. Wattages cannot be carried over when a spread changes.
- The cell-door prop's leaf face sits at local x 0.301, 4 cm behind the FRONT value (0.34) the stage uses as the wall plane. Its window surround is lumpy generated geometry and its colour and normal textures read as plaster under raking light. I worked around both inside detention_corridor_set.py.
- The bunk-bed prop comes out 1.07 m wide at size 1.95; I scaled its width to 0.8 m.
- No shared helper misbehaved. I edited nothing outside my three stage files.
