# fix:desert_road#1

*Helper report, 2026-12-20 19:06 UTC*

## cameras

- **name:** night_away
  
  #### beat
  
  ch02 02.08 'The vehicle continued toward Oregon' (TIME=night): low on the centre line, two small near-white tail lamps going away at the vanishing point, the hills a silhouette against the horizon glow
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/desert_road/final_night_away_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/desert_road/final_night_away.png
  
  **variant:** TIME=night
- **name:** day_response
  
  #### beat
  
  ch01 01.05 flash-forward / ch08 08.09 'That afternoon, officers went to Huntington, Oregon' (TIME=afternoon): the patrol sedan and patrol utility from behind, heading for the horizon, bars lit cold white and blue
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/desert_road/final_day_response_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/desert_road/final_day_response.png
  
  **variant:** TIME=afternoon
- **name:** day_side
  
  #### beat
  
  ch08 08.09 / ch09 09.01 (TIME=afternoon): 85 mm at f/2.8 across the sagebrush; the sedan and the utility pass along the road behind the fence line, the near sage soft
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/desert_road/final_day_side_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/desert_road/final_day_side.png
  
  **variant:** TIME=afternoon
- **name:** stop
  
  #### beat
  
  ch09 09.03 the separate traffic stop (TIME=stop): the dark vehicle and the patrol car on the gravel shoulder seen from the opposite shoulder, lanes leading to them on the right third, nobody
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/desert_road/final_stop_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/desert_road/final_stop.png
  
  **variant:** TIME=stop
- **name:** stop_bar
  
  **beat:** ch09 09.03 (TIME=stop): close on the lit light bar (upper third) and the dusty windscreen, doors closed, nobody
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/desert_road/final_stop_bar_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/desert_road/final_stop_bar.png
  
  **variant:** TIME=stop

## changes

All five finals are rendered at 1280x720, 64 spp, --nocast, and I looked at every one. The reviewer's warm-pixel measure (graded, v > 0.25, hue 330-50, sat > 0.08) finds 0 pixels on every final. I used 14 of the 16 renders: preview batches of 5, 3 and 1, then 5 finals. The report is overwritten at scenes/agent_loop/reports/desert_road.json. The files changed are desert_road.py, desert_road_cars.py, desert_road_mats.py and desert_road_set.py.

P1 rule violations: every lamp lens is dark smoked, non-emissive glass by day (0.04,0.04,0.045), roughness 0.13-0.17. The front side marker is gone with the vehicle rebuild. Night tail emission is near-white (0.92,0.89,0.89), saturation about 0.03.

P1 night_away:
- beam_haze is deleted.
- The car is at 450 m with two separate small lamp emitters and two 4 W point lights behind them.
- The moon is cold, at 20 degrees elevation ahead-left, colour (0.7,0.8,1.0).
- A per-time albedo dial drops the night road and soil to 0.7x, so the asphalt is the darkest thing in frame.
- Centre dashes are near-neutral (value 0.36), 3 m on and 9 m off.
- The horizon gradient is raised so the hills cut a silhouette. Night exposure is -0.35.

P1 sagebrush, rebuilt:
- Each shrub is a gnarled base of 3-5 forked stems plus dead twigs, under 8-20 noise-displaced, per-vertex crumpled icosphere clumps, with a leaf-tuft fringe and a litter disc. Each clump has its own tone (+/-15%).
- The leaf shader splits the surface into 3 cm rosettes with dark gaps and shaded pockets, carries them as bump, and has low sheen. The 0.35 sheen was what made the clumps look like cotton.
- Density is 0.34/m2 near, on a jittered grid (Poisson-like spacing), densest near the cameras, thin inside the fence and on a 4 m bladed strip outside it. Bunchgrass tufts are kept.

P2 vehicles, rebuilt:
- Lofted bodies with tumble-home sides, boolean wheel arches with liners and flare lips, a lofted greenhouse with black pillars and seals, bevelled lathed tyres, and ray-cast lamps, handles, grille and blank plates.
- Paint: coat 0.7, coat roughness 0.05, base roughness 0.3-0.4, 5 mm panel gaps in the shader, a dark livery band, dust.
- Glass: base (0.01,0.01,0.012), roughness 0.02-0.06, IOR 1.52, with grey windscreen dust outside two wiper arcs.
- The cast is a patrol sedan plus a patrol utility (no more clones), slightly yawed and unevenly spaced.

P2 stop: the camera is on the opposite shoulder at 1.55 m, about 26 m from the pair, 40 mm. The lanes lead to the pair on the right third and the horizon is on the upper third. The slab is gone. The bar has 30 W of point lights plus a 20 W cold area spill.

P2 sky and hills: the overcast is two noise layers with no stretch at the horizon. Hill bands use a smooth profile with fbm relief. I switched off the hard mesa, so in day_side the hills are a thin band, about 12% of frame height.

P3 stop_bar: LED faces sit on dark bezels and do not clip. The spill light and the bar's point lights are hidden from glossy rays, which removed the big round hood blobs. The antenna is off the bar centre and the bar is on the upper third.

P3 asphalt: aggregate chips, seal patches, darker and smoother wheel tracks, tar snakes, and rumble strips on the shoulders only.

Judgement calls, where a fix conflicted with the brief or the look:
- The car is at 450 m, not 500-900 m. Past about 600 m the two lamps merge into one dot at 1280 width; at 450 m they are two points about 7 px apart.
- The centre line is neutral, not Oregon yellow, because of the stage's no-amber rule.
- The night tail lamps are near-white because of the no-red rule.
- Sage averages about 0.2 albedo after the rosette shading. At a flat 0.30 the near clumps graded as white puffs.
- The day sun moved ahead-left, so the day frames are softly back-lit.
- No world volume: aerial perspective stays the per-time distance mix.
- day_side was recomposed: the camera is 54 m out (was 77 m), at f/2.8, and the cars are 11.5 m apart so both fit at 85 mm.

## weaknesses

- night_away is very dark (graded mean about 22/255): only the horizon glow, the hill silhouette, the poles and the two lamps read. The lower half is near-black asphalt by design and may go fully black on a phone.
- night_away: two near-white lamps at the vanishing point could be read as an oncoming car's headlights, because no red is allowed and the car's own beam pool is too far off to tell you which way it faces.
- day_side: the fence posts read only faintly (one or two thin posts cross the lower edge of the cars), because the sage between the camera and the fence hides them. The beat 'passing behind fence posts' is weak; a camera a few metres from the wire, or below post-top height, would fix it.
- day_side and stop: the pole-line wires cross the top of the frame. They are real, but they can draw the eye; the edit can crop them.
- stop_bar: under the new wiper-arc dust the windscreen is still mostly a dark plane, because the overcast zenith reflects dimly. No wiper blades are modelled although the dust implies them. The hood shows a row of small LED reflections at the bottom edge.
- stop: the near verge (bare soil with sparse grass tufts) is smooth and a little plain.
- Sage albedo is below the reviewer's 0.30 target (mean about 0.2 after the rosette shading); this was a deliberate trade against the cotton-ball look.
- The finals are 1280x720 as the task said. The shot plan asks for 2560x1440 plates for the inserts (day_response, night_away, stop); no final_res was added.
- The vehicles are generic procedural lofts. Close up (stop_bar), the hood and front have little fine detail beyond panel gaps, the push bar, the mirror and the spotlight.

## helper_issues

- The machine-wide render lock queue was long: preview batches waited 2313 s and 3711 s, and the finals waited 4621 s, so each fix-and-check cycle cost about an hour.
- shoot.py imports the stage only after it gets the lock, so any edit made while a render waits goes into that render. That is handy, but an edit made after queueing can silently change a preview that was meant to check the earlier code.
