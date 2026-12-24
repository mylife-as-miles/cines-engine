# build:canyon_river

*Helper report, 2026-12-18 01:19 UTC*

## cameras

- **name:** road
  
  **beat:** ch02 02.06 (02-24 wide; the 02-25 insert crops it)
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/canyon_river/final_road_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/canyon_river/final_road.png
  
  **variant:** still
- **name:** rail
  
  **beat:** ch02 02.06
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/canyon_river/final_rail_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/canyon_river/final_rail.png
  
  **variant:** still
- **name:** water
  
  **beat:** ch02 02.06 (02-27, hero: rings and the amber glow at P)
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/canyon_river/final_water_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/canyon_river/final_water.png
  
  #### variant
  
  still (u = 0.4); amber matte final_water_matte.png beside it for compositing after the grade; corners in final_water.corners.json
- **name:** water_gone
  
  **beat:** ch02 02.07 (02-28), 08.02 (08-05): match frame for a straight cut from water
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/canyon_river/final_water_gone_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/canyon_river/final_water_gone.png
  
  **variant:** still, same framing as water; corners file holds the plate optics and P
- **name:** away
  
  **beat:** ch02 02.06 (02-26)
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/canyon_river/final_away_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/canyon_river/final_away.png
  
  **variant:** still
- **name:** water_close
  
  **beat:** ch02 02.07 (02-29), 05.02 (05-05)
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/canyon_river/final_water_close_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/canyon_river/final_water_close.png
  
  **variant:** still; refraction-corrected screen corners in final_water_close.corners.json
- **name:** water_seq
  
  **beat:** ch02 02.06 (02-27 sequence, camera locked)
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/canyon_river/final_water_seq_graded.png
  
  #### raw_path
  
  /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/canyon_river/water_seq/0001.png .. 0024.png (matte/0001.png .. 0024.png, track.json)
  
  #### variant
  
  24-frame sequence, 1280x720, 32 samples: rings spread, the glow sinks and dies along the line of sight through P = (640, 403.2); raw frames, amber mattes per frame, per-frame phone centre in track.json; final_water_seq.png is frame 1

## changes

Continued the 4 December module rather than restarting. canyon_river.py is now built around per-camera state (vehicle, rings, phone, glow, sky card, air), set from setkit.render.

(1) Water. The river is a closed slab 3 m deep with volume absorption, so it reads black. This needed a fix in _grid, whose reversed faces had pushed the slab upward. The water cameras leave the land out of the render. An emissive card, seen only by glossy and transmission rays, sits on the mirror ray as the sky strip between the rims, broken by the tree line; that card is what makes the rings readable on black water. The glow and phone are placed at P = (0.50, 0.56) through a flat surface with refraction correction (n 1.333). The halo volume falls off spherically and is cut off at the waterline.

(2) New camera water_close, with a modelled generic slab phone: rounded body, 1.6 mm bevel, dark glass, and a display quad for the corner pins. Its distance is solved so the phone is 22% of the frame width. The slack water is calm. Fine faint rings (wavelength 7.5 cm) show only in the sheen. The glass is black with one sheen across its upper-left end. There is no river bed and there are no stones.

(3) A sequence mode: SEQ=1 adds camera water_seq. It renders:
- 24 locked frames: the rings spread while the glow sinks along the line of sight through P and dies;
- a matte of the amber alone on black for every frame;
- track.json, with the phone centre in pixels, depth, ring front and light per frame.

SEQ_RANGE, SEQ_DEADLINE/CANYON_DEADLINE, and skipping frames already on disk let the sequence and finals survive the long render queue. The final water still also writes final_water_matte.png. frame_metadata writes refraction-corrected screen corners for water and water_close.

(4) Land. Tree clearing now accounts for radius, so no tree overhangs the road wide. Rip-rap boulders are angular convex hulls with bevels, bedded into the near bank. The forest floor under the conifers is shaded darker. Rock is darker, the asphalt damp, and the far ridges sit in haze. Tail lamps are dull and desaturated (graded peak saturation 0.07 or less, no red pixels in road or away). The road, rail and away framings were refined over three preview rounds.

Renders: 8 of the 16 allowed.
- 5 preview calls (p1-p5).
- 2 finals calls that completed: water/water_gone/water_close, then road/rail/away/water_seq.
- 1 road/rail call killed by its time limit seconds after it got the lock.
- 2 more calls ended while still waiting and rendered nothing.

All 7 finals are at 1280x720: the stills at 64 samples, the sequence at 32. The report is saved at /home/user/cines-engine/claude-youtube/521-days-missing/scenes/agent_loop/reports/canyon_river.json.

## weaknesses

- water: the rings read bold where they cross the reflected sky strip and faint on the black side, so the hero frame is stylised rather than photographic. At full resolution the reflected rim's tree line looks streaky, brush-like.
- water_close is very dark (graded mean about 0.055). The phone reads as a black slab with one soft sheen and a thin lit edge. The rings show only as soft out-of-focus bands in the upper-left sheen. The edit may want a small lift.
- Corner pins assume a flat water surface. The rings' refraction wobble, visible on the close phone's top edge, is not in final_water_close.corners.json, so a screen registered to it can slip a few pixels at the edges.
- The water frames show a stand-in sky card, not a true reflection of the modelled canyon (the land is hidden in those renders). That is fine for straight cuts, but a move from water up to the road would not match.
- Conifers are low-poly cone stacks: good as silhouettes in road and away, faceted where they come close (right edge of away, left of rail).
- road: the near-bank slope at the left is a large plain dark area. The rip-rap stones are similar in size and evenly scattered, which reads slightly like pebbles. The 02-25 insert crop from this 1280x720 plate will be soft: no final_res insert plate was rendered, because the task fixed finals at 1280x720.
- rail: the river reads straight and canal-like, the far bank is a smooth slope with scattered rocks, and the guardrail is a simplified rounded beam rather than a true W-profile.
- The vehicle is a simple generic box silhouette (no make, no plate text). It holds at the distances used (road about 25 px, away about 50 px wide) and would not hold closer.
- The amber core clips toward white even in the raw frames (peak hue 34, saturation 0.34); the halo carries the amber. The edit should composite the amber from the matte after the grade, as planned.
- water_seq: the 32-sample frames show faint denoiser mottling in the flat sky reflection (top centre). Rings are too small to read around the glow in the first 2-3 frames. Per-frame position data is only the phone centre in track.json; there are no full screen corners per frame.

## helper_issues

- scenes/shoot.py makes each camera, including its depth-of-field focus object looked up by name, before the stage's render hook runs. Focus targets must therefore already exist after build(); a stage that places focus targets per camera needs empties made in build() (done here: focus_water, focus_close).
- The render lock behaves like a FIFO queue, and on 20 December it held 9-10 agents: waits of 18.5, 45 and 30+ minutes. The brief's 1,800,000 ms Bash limit counts that wait, so one call was killed seconds after it got the lock, wasting the slot, and another died still waiting. I switched to the brief's alternative (run in the background with a longer wait) and added a deadline guard in the stage, so it never starts a frame it cannot finish. A note in the brief that background calls should allow for the queue, or a timeout counted from lock acquisition, would save slots for everyone.
- Free space on / swung from 12 GB to 16 MB at about 19:12 on 20 December because of other agents' output; I paused rendering until it recovered. 9.7 GB was free at the end.
- Other agents ran heavy bpy work (assemble.py) outside the render lock during my sequence, which roughly doubled my per-frame times (61 s to about 100-130 s).
