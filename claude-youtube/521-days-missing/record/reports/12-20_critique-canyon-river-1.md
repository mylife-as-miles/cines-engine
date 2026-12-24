# critique:canyon_river#1

*Helper report, 2026-12-20 19:06 UTC*

## scores

**composition:** 5

**lighting:** 4

**materials:** 4

**set_dressing:** 4

**grounding_scale:** 4

**cast:** 6

**story_read:** 5

**technical:** 5

## rule_violations



**pro_level:** False

## verdict

No hard-rule breaches: no person, hand or figure; no text (the away car's plate is a blank pale rectangle); amber appears only on the sinking phone glow; tail lights are white, not red. The water_seq sequence is the strongest piece and works as designed. The 24 frames hold the glow at P while the rings spread and the glow sinks and fades, and the mattes are clean. Everything around it is below a fern film. (1) Water frames: the reflection of the canyon edge is torn into jagged, vertically smeared brush strokes. They cut diagonally across the hero frame and look like a broken displacement texture, not like water. The rings only read on the bright half. (2) The vehicle story does not read as 'leaving'. In road it is a white glow with a big halo that reads as headlights coming toward camera. In away its 'tail lights' are two white bars and the box-shaped body is half buried in the cliff mesh. (3) Grounding: in rail the posts stand on a dark surface flush with the river. There is no drop or embankment between road and water, and two loose blocks hang beyond the rail at bottom right. The rail is a round tube on square posts, not a guardrail profile. (4) Materials and set: the canyon walls are smooth grey plastic with no strata. The trees are stacked cones. Boulders are sprinkled evenly like confetti. The road shot never shows the road, only the rail. (5) Lighting is flat ambient murk. away measures p1 11 / p99 46 on the graded frame (no contrast at all). Nothing rims the ridges or the rail, and only road has a sky strip. (6) water_close is a soft dark slab floating in black (mean luma 14). Without surface, particles or light it reads as a tile in space, not a phone under water. Phone size at about 21 % of frame width is right. Note: on the graded still the glow is cream-white as expected. Confirm that the edit composites the amber from the matte after the grade. Critique saved to /home/user/cines-engine/claude-youtube/521-days-missing/scenes/agent_loop/reports/canyon_river.critique1.json.

## fixes

- **priority:** 1
  
  **camera:** water, water_gone, water_seq
  
  #### problem
  
  The water surface reflection is torn into jagged, vertically stretched streaks along the reflected canyon edge. It reads as a broken texture and dominates the hero frame. The rings show only where they cross the bright reflected half.
  
  #### fix
  
  In the river surface material, remove the high-frequency noise feeding the normal/bump. Use a low-frequency Noise or Wave bump (scale 2-4 per metre, detail 1-2, bump strength 0.05-0.1) plus the ring displacement. Raise surface roughness to 0.06-0.1. Replace the hard-edged mass the camera sees in reflection with a large soft gradient emitter plane (the sky strip, 0.3-0.6 strength) placed so its reflection sweeps across the rings. The left half should get 15-25 % of the right half's sheen so the ring crests read all round P.
- **priority:** 1
  
  **camera:** away
  
  #### problem
  
  The vehicle is half inside the cliff mesh. Its 'tail lights' are two white bars, so it reads as an ambiguous box and not as a car driving away.
  
  #### fix
  
  Move the vehicle 6-10 m back along the lane centreline so its whole bounding box is on asphalt, clear of the rock (check with a BVH overlap test against the cliff). Yaw it so the rear faces the camera at a 20-30 degree three-quarter. Replace the bars with two small lamp lenses (about 0.25 x 0.08 m each, 1.3 m apart) in a dull desaturated warm-grey (rgb about 0.35, 0.24, 0.22; emission 2-4) with a weak 3-5 W point light behind each, so they spill onto a wet road streak (local roughness 0.25). Keep the plate blank and darker than the lamps.
- **priority:** 1
  
  **camera:** road
  
  **problem:** The car reads as headlights approaching (white glow, big halo), and the road itself is never visible behind the rail.
  
  #### fix
  
  Turn the vehicle so its rear faces the camera and use the same dull tail lamps as away. Cut the large white glow source and the local haze around it by 80 %. Raise the camera 2-3 m or move the road deck so a 30-60 px strip of asphalt with the edge line is visible above the rail, running toward the car.
- **priority:** 1
  
  **camera:** rail
  
  #### problem
  
  Road and river sit at the same level with no bank. Two blocks hang loose beyond the rail at bottom right. The rail is a round tube, not a guardrail.
  
  #### fix
  
  Lift the road deck 3-5 m above the water. Build a riprap slope or a bevelled concrete retaining wall (roughness 0.8, a dark wet band at the waterline) between shoulder and river. Give the shoulder a 0.6-1 m gravel strip under the posts. Attach the loose boxes as spacer blocks (0.15 x 0.20 x 0.36 m) between post and rail, or delete them. Replace the tube with a bevelled W-beam section (0.31 m tall, two waves, 3 mm). Use galvanised metal at roughness 0.4-0.5 with a streaky dirt and rust-run mask.
- **priority:** 2
  
  **camera:** road, rail, away
  
  **problem:** Lighting is flat ambient murk: no rim, no falloff, and away has almost no contrast (graded p99 46).
  
  #### fix
  
  Light from the canyon opening: a large cool area light (or a world gradient with a bright band) aligned with the sky strip, 3-5x the current strength, so ridge tops, tree tips and the top of the rail get a cool rim while wall bases fall off. Cut haze density by 30-40 % in away so the far wall separates. Target graded p99 of 120-150 on away, with shadows near p1 6-10.
- **priority:** 2
  
  **camera:** road, rail, away
  
  #### problem
  
  The rock walls are smooth grey plastic, the trees are uniform cones, the boulders are evenly sprinkled and the asphalt has no aggregate.
  
  #### fix
  
  Rock walls: add displacement from Voronoi plus Noise (scale 0.5-2 m) with horizontal strata from a stretched Wave texture, albedo varied 0.07-0.15, and roughness 0.85-0.95. Trees: vary height 0.6-1.4x and lean up to 5 degrees, and add a few bare trunks. Boulders: gather them into talus fans at gully bases and the waterline, 0.2-1.5 m, partly sunk into the slope. Asphalt: aggregate bump (scale 400-800), a darker worn wheel track, and cracks.
- **priority:** 2
  
  **camera:** water_close
  
  **problem:** The phone reads as a dark tile floating in black (mean luma 14): no water, depth or light cues.
  
  #### fix
  
  Keep the water surface in the top third of frame, out of focus, with a faint cool sheen and faint ring crests. Add a volume absorption cube (cool blue-grey, density 0.3-0.5) for depth falloff. Add 300-600 suspended particles (0.5-1.5 mm matte spheres) between the camera and the phone. Add a weak caustic pattern on the phone from a cool spot with a Voronoi gobo. Give the phone a soft edge highlight from above, screen glass darker and glossier than the frame, and a side button, at 7.5 x 15.5 x 0.8 cm. Raise exposure by about 0.7 stop. Keep the screen dark and no river bed.
- **priority:** 3
  
  **camera:** water, water_gone, water_close
  
  #### problem
  
  Noise reads as blotchy dither in the flat reflected areas. In water_gone the rings grow stronger and more numerous than in water, so the river looks more agitated, not settling.
  
  #### fix
  
  Render the stills at 128 samples, or enable OIDN with albedo and normal guiding, before the grade adds its grain. For water_gone, lower the ring amplitude by 40-60 % and fade the outer rings. Keep the camera, lens and seed identical to water for the straight cut.
