# critique:desert_road#2

*Helper report, 2026-12-20 19:06 UTC*

## scores

**composition:** 6

**lighting:** 5

**materials:** 5

**set_dressing:** 4

**grounding_scale:** 6

**cast:** 7

**story_read:** 6

**technical:** 7

## rule_violations



**pro_level:** False

## verdict

This is a clear step up from round 1, and all the rules now hold. There are 0 red or amber pixels in all ten files, the plates are blank, the livery is generic and nobody is in frame. stop is now the best frame: the lanes lead to the pair on the right third, the pole line and haze give real depth, and the horizon is on the upper third. stop_bar reads as a light bar with spill on the roof, and day_response carries its beat.

It still would not sit in a fern film:
1. The sagebrush breaks the place. In day_side the near shrubs are round crowns on bare trunks in near-regular rows, so it reads as an orchard, not high desert. In night_away the stems are paler than the crowns and the verges read as snow.
2. night_away is a dead frame on a phone (graded mean 29). The lower 42% is featureless near-black asphalt and the sky is an empty gradient. The two white points read as headlights coming toward us as easily as tail lamps going away, which is the opposite of the beat.
3. The daylight is flat overcast with no shaping. The white cars are evenly lit chalk shapes with no reflections or gradient down the sides, the contact shadows are weak, and the tail lamps are dark slots that read as holes.
4. day_side's beat is the cars passing behind the fence line, but only one post shows and no wire does. A power line cuts across the top of the frame.
5. In stop, the patrol car's nose almost touches the dark vehicle's rear. The tar snakes read as pale chalk cracks, and the near verge is a flat sand plane with sparse tufts that look like cards.
6. stop_bar's windscreen is still a dead black plane inside a thick black border, with no sky and no bar reflected in it.

Critique saved to /home/user/cines-engine/claude-youtube/521-days-missing/scenes/agent_loop/reports/desert_road.critique2.json; crops are in $WORK/dr_c2/.

## fixes

- **priority:** 1
  
  **camera:** day_side, night_away, stop, day_response
  
  #### problem
  
  The sagebrush reads as an orchard. Each near shrub is a round crown on a bare trunk 0.4-0.6 m tall, and the shrubs stand in near-regular rows (day_side, lower two thirds). At night the stems are paler than the crowns and the verges read as snow (night_away, y 440-500).
  
  #### fix
  
  In the sage generator, start the foliage clumps at z 0.05-0.15 m so no trunk shows. Make each shrub wider than tall (width 1.2-1.6 x height, height 0.45-1.0 m) with a ragged outline: 2-4 sub-masses offset sideways by 0.15-0.3 m, not one dome. Break the rows: rotate the jitter grid 17-23 deg against the road, jitter each point by 0.5 cell, add 15-25% bare-soil gaps (noise mask, scale 6-10 m, threshold 0.6) and scatter 0.2-0.4 m juveniles between them. Make the stems darker than the leaves: albedo 0.06-0.08, with no brightening at night. In day_side keep shrubs out of the first 6 m from the camera, or scale them to 0.5 m there, so they read as low brush at 85 mm.
- **priority:** 1
  
  **camera:** night_away
  
  #### problem
  
  The frame is dead on a phone (graded mean 29). The lower 42% is black asphalt with one visible dash, and the two white 2 px points could be oncoming headlights.
  
  #### fix
  
  Give the far car two forward spot lights (40-80 W each, cone 20-25 deg, cold white (0.85,0.9,1.0)) aimed down the road away from the camera, so a pool of lit road and verge falls beyond the car with its dark silhouette cut against it. Dim the tail lamps to about 1/3 so the pool, not the lamps, is the brightest thing. Put the moon nearly in line with the road ahead (5-10 deg off the axis, elevation 8-12 deg, strength 0.05-0.08) and give the asphalt roughness 0.3-0.4 in the wheel tracks, so a faint sheen runs down the road toward the camera and the dashes and edge lines lead in. Lower the camera to 0.7-0.9 m and pitch it so the horizon sits near y 470 of 720. Add 2-3 reflector posts with blank, non-emissive near-white faces (roughness 0.2) on the right verge at 30-60 m.
- **priority:** 2
  
  **camera:** day_response, day_side, stop
  
  #### problem
  
  Flat overcast with no shaping. The white bodies are evenly lit chalk with no sky/ground split in the paint, the glass is black, contact shadows are weak, and every frame sits in one mid-grey band.
  
  #### fix
  
  Give the overcast a direction: a sun behind the clouds at 20-30 deg elevation, from behind-left in day_response and stop, strength 0.6-1.2, angle 10-15 deg, so the cars get a brighter top and back edge and a soft shadow on the road toward the camera. Darken the zenith by 30-40% against the horizon band. Check that the paint coat really reflects the world: sky on the upper flanks, dark road and sage on the lower 30 cm. Add a road-dust gradient (multiply 0.85) on the lower 25 cm of each body, and a soft dark contact patch (alpha about 0.5) under each car.
- **priority:** 2
  
  **camera:** day_side
  
  #### problem
  
  The beat is the cars passing behind the fence line, but only one post reads (x 388) and no wire does. A power line cuts the top edge, and a pole cut by the frame (x 1188) draws the eye.
  
  #### fix
  
  Clear a 3 m bladed strip (pale soil 0.28) on the camera side of the fence, and place the fence 6-10 m in front of the road edge: steel T-posts 1.2 m tall and 0.04 m wide every 4-5 m, with 4 strands of 3 mm wire sagging 2-4 cm (roughness 0.4). Either focus on the fence and let the cars go slightly soft, or keep the focus on the cars and let 4-6 soft posts cross the frame. Hide the pole-line poles and wires from this camera (visible_camera False), or pan 3-4 deg so no pole is cut by the edge.
- **priority:** 2
  
  **camera:** stop
  
  #### problem
  
  The patrol car's nose almost touches the dark vehicle (gap about 0.5 m), which reads as a crash or a queue, not a stop. The tar snakes read as pale chalk cracks. The near verge is a flat sand plane with sparse grass that looks like cards.
  
  #### fix
  
  Move the patrol car back to leave 4-6 m between the two bumpers, and 0.6-0.9 m toward the lane, still on the gravel. Make the tar snakes base 0.015-0.02 and roughness 0.2-0.3, 2-4 cm wide: never lighter than the asphalt. Displace the near verge with noise (scale 0.4-0.8 m, 3-6 cm high). Within 12 m of the camera, scatter stones of 2-8 cm at 20-40 per m2. Put 3-5 low sage (0.3-0.6 m) and denser bunchgrass with curved blades in the left third, and one blank reflector post 6-10 m out on the near shoulder.
- **priority:** 2
  
  **camera:** day_response, stop, day_side
  
  #### problem
  
  The vehicles still read as procedural blocks: the sedan's boot looks like a separate box, the tail lamps are flat dark slots that read as holes, the rear valance is a heavy black slab, and the chrome hubcaps look toy-like.
  
  #### fix
  
  Put a chrome reflector cup (metallic 1, roughness 0.15) and a 2-3 cell inner pattern behind each smoked tail lens, still not emissive by day. Blend the boot into the C-pillar with a 0.08-0.12 m loft fillet and rake the rear glass to about 60 deg. Paint the rear bumper in body colour with only a 6-8 cm dark lower lip. Replace the hubcaps with plain dark steel wheels (0.12, metallic 0.6, roughness 0.45) with 5 lug bolts.
- **priority:** 3
  
  **camera:** stop_bar
  
  #### problem
  
  The windscreen is a dead black plane inside a black border about 40 px thick. It reflects no sky and no bar, and there are no wiper blades.
  
  #### fix
  
  Add a 12 x 5 m emissive card (strength 0.4-0.7, cold grey) above and behind the camera, visible to glossy rays only (visible_camera False, visible_diffuse False), so the windscreen carries a sky gradient brighter at its top. Let the bar's LED row reflect in the windscreen only (its lights in glossy rays again, or a thin emissive strip visible only to glossy). Cut the black border to 8-12 cm with a dotted fade on the inner edge. Model two parked wipers (0.55 and 0.48 m, 0.015 m section, black, roughness 0.5) along the cowl.
- **priority:** 3
  
  **camera:** day_response
  
  #### problem
  
  The lower 30% is a flat, empty asphalt slab and the sky takes about 55%, so the cars sit in a thin band. The road has no near detail.
  
  #### fix
  
  Lower the camera to 0.9-1.0 m and move it 1.5 m toward the right shoulder, so the edge line and rumble strip lead in from the bottom-right corner. Pitch down 1.5-2 deg so the horizon sits near y 400 of 720. Make the aggregate visible in the first 10 m (voronoi scale 300-500, bump 0.25, albedo jitter +/-8%) with a darker worn wheel track. Add one blank reflector post in focus on the right verge at 12-18 m.
