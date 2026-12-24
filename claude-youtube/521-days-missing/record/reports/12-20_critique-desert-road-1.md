# critique:desert_road#1

*Helper report, 2026-12-20 19:06 UTC*

## scores

**composition:** 5

**lighting:** 4

**materials:** 3

**set_dressing:** 4

**grounding_scale:** 5

**cast:** 6

**story_read:** 5

**technical:** 5

## rule_violations

- Red accent: stop_bar shows a salmon-red front side-marker lamp at frame right (approx x 800-830, y 410-440 at 960x540; raw hue ~7 deg, sat 0.32; graded still reads pink, hue ~347, sat 0.16). The brief allows no red and no amber on anything but the signal.
- Red accent (minor but present): the tail/side lamps on the vehicles in day_response, day_side and stop render faintly pink in the graded frames (hue 337-347, sat ~0.15), visible as pink dots on the rear corners of the patrol cars and the dark vehicle.

**pro_level:** False

## verdict

Not at the fern bar yet (judged on 960x540 24-spp previews from 18 Dec; no finals exist, disk full at 9.5 MB free). day_response is the one frame that works: low on the road, cars right of centre heading for the horizon, real depth. The rest is let down by several things. The vehicles are toy-grade: matte grey boxes with flat dark glass and no reflections. The twiggy shrubs read as winter fruit trees, not sagebrush. day_side has a flat saw-tooth cut-out hill band. The sky in day_response and stop is stretched and streaky, like brushed metal. In night_away the only subject is a black car silhouette in front of a hard-edged lit haze box, not two small tail lamps going away; the road and verges read pale like snow and the centre line reads as a dark stripe. stop does not read as a roadside stop: no road or gravel shoulder is visible, and two tiny centred cars sit on a field under two thirds of sky, with a dark slab in the left foreground brush. In stop_bar the bar lights nothing around it, the windscreen is a dead flat plane, the antenna cuts the bar at centre, and a pink lamp breaks the colour rule. The daylight frames are lit by flat overcast fill with no shaping. No people, no text, no insignia and no amber: the absence is staged correctly. Critique saved to /home/user/cines-engine/claude-youtube/521-days-missing/scenes/agent_loop/reports/desert_road.critique1.json.

## fixes

- **priority:** 1
  
  **camera:** stop_bar, day_response, day_side, stop
  
  #### problem
  
  Warm/red lamp colours on the vehicles: a salmon front side marker in stop_bar and faintly pink tail lamps in the daylight frames break the no-red / amber-only-on-the-signal rule.
  
  #### fix
  
  In the vehicle builder, give every tail, brake and side-marker lens a non-emissive dark smoked material in daylight (Principled base (0.04,0.04,0.045), roughness 0.15, no emission, saturation < 0.05), and delete or darken the patrol car's front side marker. For night tail lamps use an emission colour with saturation <= 0.05 (cold near-white, e.g. (0.9,0.9,0.95)). Re-measure: no graded pixel with v > 0.25 should have hue 330-50 deg with sat > 0.08.
- **priority:** 1
  
  **camera:** night_away
  
  #### problem
  
  The beat is 'the tail lamps small in the dark', but the frame shows a black car silhouette in front of a hard-edged lit rectangle (beam_haze box). The lamps flare into one white blob, the asphalt and verges read pale like snow, and the centre line reads as a dark stripe.
  
  #### fix
  
  Delete the beam_haze box, or replace it with a scene-wide homogeneous volume (density 0.004-0.008, anisotropy 0.6). Push the car to 500-900 m with two separate emitters (0.12 x 0.06 m, 1.3 m apart), each tuned to a 2-4 px point with a soft halo, plus two weak 2-5 W point lights behind for a faint pool on the road. Light with a very low cold moon (sun strength 0.03-0.06, elevation 15-25 deg, colour (0.7,0.8,1.0)), no fill. Set verge soil albedo to 0.10-0.15 and asphalt to 0.05-0.07 so the road is darkest. Paint the centre dashes slightly brighter than the asphalt (value 0.35, roughness 0.7, 3 m dash / 9 m gap). Give the sky a faint gradient brighter at the horizon so the far hills cut a silhouette.
- **priority:** 1
  
  **camera:** day_side, stop, stop_bar
  
  **problem:** The sagebrush reads as bare twiggy fruit trees in winter; nothing says high desert.
  
  #### fix
  
  Rebuild the shrub generator. Each sagebrush is 0.4-1.1 m tall and 0.5-1.3 m wide: a short gnarled woody base (3-5 bent cylinders, r 0.015-0.03 m) topped by 8-20 overlapping clumps (icospheres subdiv 2, noise-displaced 0.3, scale 0.15-0.35 m). Colour silver grey-green (0.30,0.32,0.27), roughness 0.9, per-clump value jitter +/-15%. Scatter 0.25-0.4 per m2 with Poisson spacing, plus bunchgrass tufts (0.2-0.4 m cones, straw (0.42,0.38,0.30)) and bare pale soil patches. Within 15 m of camera use the densest clumps so silhouettes read as soft masses.
- **priority:** 2
  
  **camera:** day_response, day_side, stop, stop_bar
  
  #### problem
  
  Vehicles are toy boxes: flat matte panels, dark flat window planes, no panel gaps or reflections, and identical clones in day_side. stop_bar's windscreen is a dead plane.
  
  #### fix
  
  Rebuild the bodies from a subdivided cage, or bevel every panel edge 0.03-0.05 m with 3 segments. Add flared wheel arches, a sloped hood and boot, 5 mm panel-gap grooves, and tyres with bevelled sidewalls. Paint: Principled coat 0.7, coat roughness 0.05, base roughness 0.35; white at value 0.7; dark vehicle (0.03,0.035,0.04). Glass: base (0.01,0.01,0.012), roughness 0.02, IOR 1.52, so the sky and the bar reflect; the stop_bar windscreen must show a sky streak and the bar's reflection. Break the day_side clones: one sedan and one SUV, or yaw offset 3-5 deg, uneven spacing, and one bar off.
- **priority:** 2
  
  **camera:** stop
  
  #### problem
  
  The traffic stop does not read: no road or shoulder is visible, the vehicles are tiny and centred on a field under two thirds of streaky sky, and a dark flat slab sits in the left foreground brush (approx x 230-310, y 405-420 at 960x540).
  
  #### fix
  
  Move the camera to the opposite shoulder at 1.4-1.7 m height, 25-35 m from the vehicles, 35-50 mm lens. Yaw it so the lanes and dashes lead diagonally to the pair on the right third. Build the shoulder as a 2.5 m strip of pale crushed stone with a painted edge line. Horizon on the upper third, sky <= 40% of frame. Delete the dark slab object at left. Add a 20-40 W cold blue-white light at the bar so it spills on the roof, the gravel and the dark vehicle's rear.
- **priority:** 2
  
  **camera:** day_response, stop, day_side
  
  #### problem
  
  The overcast sky is stretched streaky noise that reads as brushed metal (the brief bans streaky noise). day_side's hills are one flat, hard saw-tooth cut-out filling half the frame.
  
  #### fix
  
  Replace the sky with an unstretched overcast: two noise layers (scale 1.5 and 6, detail 4, distortion 0.3) at low contrast (value 0.55-0.75) over a gradient darker at zenith, or a Nishita sky under a thin world volume. Build 2-3 displaced terrain strips (60-250 m relief, smooth shading) at 3, 8 and 18 km, receding through a world volume (density 0.00005-0.0001). In day_side re-aim so the hills take at most the top quarter.
- **priority:** 3
  
  **camera:** stop_bar
  
  #### problem
  
  The light bar lights nothing. Its LED faces sit at 247-251 (near clip) with no falloff and no spill on the roof or hood, and the antenna cuts the bar at dead centre.
  
  #### fix
  
  Lower the LED emission so the brightest face reads about 0.85 after grading, and darken the bezels between cells. Add a 15-25 W cold area light (0.9 x 0.1 m) just under and in front of the bar so the roof, windscreen top and hood catch spill. Move the antenna to a rear roof corner (about 0.5 m offset). Frame the bar on the upper third with its windscreen reflection as the second read.
- **priority:** 3
  
  **camera:** all
  
  #### problem
  
  The asphalt is a smooth grey plane with no aggregate, wheel-track wear or tar seams. Only 24-spp previews exist; there are no 1280x720 finals.
  
  #### fix
  
  Asphalt: voronoi aggregate (scale 400-800) as bump at 0.2, low-frequency noise for patching, darker and smoother wheel-track bands in each lane, and a few tar-snake strips (roughness 0.3). Once disk is freed (> 1 GB), render finals at --res 1280x720 --spp 64 and re-judge; check the night_away verges for noise.
