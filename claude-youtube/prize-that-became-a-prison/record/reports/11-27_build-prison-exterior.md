# build:prison_exterior

*Helper report, 2026-11-27 07:06 UTC*

## cameras

- **name:** wall
  
  #### beat
  
  Ch 08 establishing, COVERAGE row 'The prison wall, 2014-2026' (5 s). Low (0.45 m) over the wet perimeter road, level with lens shift, looking along the wall: the wall and wire run from the upper right to the vanishing point, one floodlight mast and its cone with rain in the centre-left, the watchtower rising from the wall on the right, puddles mirroring the lamps in the foreground, an outer fence and a few far sodium lamps on the left. The upper-left sky is left empty for the year line.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/prison_exterior/final_wall_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/prison_exterior/final_wall.png
- **name:** gate
  
  #### beat
  
  Ch 08, COVERAGE row 'The gate a visitor comes to' (4 s). Frontal, level, standing eye height on the approach road's centre line: the closed double-leaf steel gate (ribs, rails, hinges, lock box, drop bolts, wicket door) in an arch of light from the floodlight on the outreach arm above, cone and rain between lamp and gate, piers, coping and razor wire, the gate mirrored in a puddle in the foreground, a call post on the left, block A with three lit barred windows upper left.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/prison_exterior/final_gate_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/prison_exterior/final_gate.png
- **name:** tower
  
  #### beat
  
  Ch 08 establishing, extra angle (no COVERAGE row yet). Low angle from the road up at the watchtower: the razor-wire coil runs along the wall top from the upper left to the tower, the cabin with its railing and dark glazing stands against the night sky, two downlights under the deck, rain in their cones and in the off-frame mast's cone on the right.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/prison_exterior/final_tower_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/prison_exterior/final_tower.png

## changes

New stage, built from nothing (no earlier prison_exterior files existed). Three files, all mine: /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/prison_exterior.py (cameras, rain, cast, render hook), prison_exterior_set.py (geometry and lamps) and prison_exterior_mats.py (materials). No shared file was edited, nothing was committed, no generation tool or download was used.

What is in the set (1,152 objects, 42 lamps, builds in about 18 s with the cast):
- Ground: perimeter road, approach road with filleted junction kerbs, apron, verges, yard. One numpy height map (gutters, wheel ruts, 19 hand-placed dips) decides where water stands on the asphalt and paving.
- Wall: 53 bevelled 6 m concrete panels (lift lines, tie holes, rain streaks, damp patches), plinth, coping, wire posts and line wires. The razor wire is two counter-wound helices with flat four-point barbs, built as three 6 m variants and instanced.
- Gate: piers with caps, lintel, two framed and ribbed leaves, bolt heads, hinges, lock box, drop bolts, wicket door with hatch, threshold track.
- Watchtower: shaft, corbel, deck with railing, canted dark-glazed cabin, roof, unlit searchlight, aerial, rainwater pipe, two downlights.
- Lighting: ten floodlight masts (one lamp dead), the gate's lamp on a stayed outreach arm from a column inside the wall, low sodium yard lights hidden by the wall. Every lamp head has an emissive lens for the camera and the wet road; the light comes from spot lamps.
- Beyond the wall: two cell blocks as dark slabs with window grids, a few lit windows with bars.
- Dressing: bollards, a call post with a small lit button, a camera on a pier, gully grates, a manhole, an outer post-and-wire fence, eight far sodium lamps on the horizon.
- Atmosphere: an emissive overcast sky dome and a homogeneous mist that also glows faintly, so distance fades to night mist, not black.
- Rain: geometry made per camera, thin streaks placed only inside the floodlight cones and lit by the lamps.
- Cast: one people.officer standing still behind the tower glass. No one outside, no flag, emblem, sign or text.

How it got here: two no-render build checks that projected key points into each camera (this caught a tower cut by the frame top and a gate lamp at the frame edge before any render), then 12 rendered frames, which is the cap: two preview rounds of all three cameras, one gate test, three finals, then the wall and gate finals again with a finer rain. Exposure is -1.3 (wall), -1.25 (gate) and -1.2 (tower). In the graded finals 0.1 % of pixels or fewer are below 8/255 and none are above 247. Finals took 190 to 280 s each.

Memory: only the index was consulted; its no-on-screen-labels and no-paid-generation notes agree with the brief, and nothing in this report comes from memory.

## weaknesses

- The rain is not the same in all three finals. Wall and gate use the fine, faint rain (gain 0.14, under 0.55 px wide); the tower frame still has the earlier sparser, brighter dashes because the 12-frame cap was reached. The code keeps the per-camera settings that match each delivered frame (RAIN in prison_exterior.py); giving the tower the wall's settings and re-rendering would unify them.
- Wall frame: unlit streaks in front of the brightly lit wall draw fine dark hairlines, because that frame's rain is opaque. Setting clear=0.6 on the wall's rain, as the gate has, removes them on a re-render.
- Gate frame: the streaks right under the lamp are dense and bright, a little like spray.
- The tower officer is not readable in any frame. From the tower camera the deck hides him; from the wall camera he is a few dark pixels behind dark glass.
- Lit barred windows read only in the gate frame (three on block A). In the wall frame block B's facade is seen at a grazing angle and its lit windows are slivers at best.
- The wire is exaggerated: the core is 16 mm across and the barbs about 8 cm, so it holds at 720p. The nearest stretch in the wall frame still softens into a band under the denoiser.
- The left third of the wall frame is nearly empty (fence, verge, far lamps, sky). That is deliberate, to leave room for the year line, but it is weak without the graphic.
- The sky is plain; its cloud structure barely survives the grade.
- Per-camera cheats: the mast beside the wall camera is trimmed to 0.7 and kept out of the mist for that frame, and mist density differs by camera (0.0045, 0.005, 0.0045).
- The gate's paint reads as a fairly clean blue-grey: rust and grime are subtle, the ribs soften under the denoiser, and the worn stop line on the approach is barely visible.
- Rain rings on the puddles are too fine to read at 720p; the puddles read as calm mirrors.
- In the wall frame the tower shaft is almost a pure silhouette, because the face toward the camera gets only grazing light.
- No independent critique yet, only self-critique against the brief.
- Preview and first-pass files (p1_*, p2_*, p3_*, f1_*) are still in out/stages/prison_exterior/ beside the finals; rm is guarded in this environment and out/ is git-ignored.

## helper_issues

- setkit.render takes the world only as a flat strength and sets Cycles' adaptive threshold (0.03) and volume bounces itself after any hook has run. Worked around in my module: an emissive sky dome mesh, a hook on sk.render, and a render_pre handler that lowers the threshold to 0.012. I did not separately confirm that Cycles picked up the lower threshold.
- setkit.camera has no clip-end or lens-shift arguments. The hook sets clip end to 4 km (the sky dome is 1.1 km away) and shift_y per camera.
- The lamp heads are sampled emissive meshes with diffuse and volume-scatter visibility turned off, so that the spot lamps do the lighting. This relies on Cycles honouring object ray visibility for mesh lights; it rendered without visible double lighting.
- The render lock: most runs started at once, one waited 1,004 s and one build check 635 s. With --cam all, shoot.py writes <out>_<cam>.png, so 'final.png' gives final_wall.png and so on; that worked as intended.
- scenes/people.py: officer('TowerOfficer', 2) and rigged.pose_figure worked without changes.
- The orchestrator committed the prison_exterior modules twice while I was working (commits 1a2f179 and c25ba13). My last edits are uncommitted: docstrings in prison_exterior.py and prison_exterior_set.py.
