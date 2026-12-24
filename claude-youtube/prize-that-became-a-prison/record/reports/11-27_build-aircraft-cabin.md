# build:aircraft_cabin

*Helper report, 2026-11-27 06:12 UTC*

## cameras

- **name:** aisle
  
  #### beat
  
  Ch 02 end / Ch 03: the night flight. Standing in the port aisle two rows behind her: seat backs receding to the lit galley curtains, blue night coves, path-light dashes, and at the left Dawn's reading light as the one pool (visible cone from the lit lens, warm wall, her head and seat top).
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/aircraft_cabin/final_aisle_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/aircraft_cabin/final_aisle.png
- **name:** window
  
  #### beat
  
  Ch 03: from across the aisle and the two empty seats of her row: Dawn in profile against her oval window (horizon band and her faint reflection in the pane), awake, hands close in her lap, under her reading light.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/aircraft_cabin/final_window_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/aircraft_cabin/final_window.png
- **name:** over
  
  #### beat
  
  Ch 03: behind her right shoulder, over the top of her seat, out of the window: the wing and winglet, the red tip light with its glow, the horizon and the dark cloud deck below; her head soft in the foreground.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/aircraft_cabin/final_over_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/aircraft_cabin/final_over.png

## changes

Finished the interrupted stage: three final frames at 1280x720, 64 spp, all 12 renders used (two test rounds of three, a first set of finals, then the delivered finals). No independent critic has seen them. Nothing in this report comes from memory notes.

Files (all mine): /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/aircraft_cabin.py, aircraft_cabin_set.py and aircraft_cabin_mats.py in the same folder. The interrupted run had left these three with no renders; I kept its cabin shell, seat block, windows, sky and seating solver and reworked the rest.

What changed from the inherited version:
- Fit of Dawn to the seat: the old cameras assumed her head 13 cm lower than it built. She now sinks 45 mm into the cushion and leans back 11 degrees. The seat back is 1.20 m and the window centre 1.15 m. Her hands rest closer in her lap.
- Seats: rounded shell and headrest tops, one draped cloth headrest cover per seat, channel stitching in the upholstery, a blank card and magazine in each pocket, a coat hook, and lap belts crossed on empty seats.
- Cabin: sidewall panel joints every three windows, ceiling joints, an inner scratch pane in each window, a lit wash slot along each sidewall, LED dashes in a floor strip, and reading lenses moved over the lap.
- Exterior: winglet, a soft halo on the red tip light, a dimmer strobe, and the moon placed ahead so the wing carries a sheen.
- Light: her lamp (spot plus lens scatter), the window's cool glow, coves plus the ceiling's return light, sidewall wash, path lights, galley glow at both ends, and the moon. There is one non-practical light: a low fill on Dawn alone, used only in "window".
- Per-camera trims: in "aisle" the lamp is turned back onto her head and seat top and boosted (key x1.95, scatter x3), and the lamp haze is on only there. "over" and "window" reduce the scatter.
- Cameras: all three re-derived from her measured head position (-2.478, 3.993, 1.257). The corrected light-group save came too late for the test rounds, so the per-group levels behind the delivered energies come from the first set of finals.

Other output: the round-two test frames t2_*.png are still in out/stages/aircraft_cabin/ and show older cameras and lighting; I deleted the round-one frames.

Scratch tools that may be useful to other stages, in $WORK/cabin/:
- preview2.py: BVH ray-cast framing previews in about 5 s per camera, no render.
- relight.py and exrio.py: read the light-group EXR and rebalance offline.

## weaknesses

- aisle: Dawn is small and seen from behind; her stone hair goes pale under the lamp, so her head reads a little like a bald dome.
- aisle: the pool depends on a per-camera cheat (lamp turned back and boosted, haze on only in this shot), so her lamp is not lit identically across the three shots.
- aisle: no glowing screen is in frame; from standing height only the nearest rows' screens are visible and they are dark. The six lit screens further forward only spill light.
- aisle: the dim aft-galley glow that lifts the foreground seat backs is frontal, so they read slightly flat; the four passengers are only small dark heads.
- window: foreground seats take about 40 % of the frame on the left and 25 % on the right, soft and dark, so Dawn fills only the middle third.
- window: her legs are cut at the upper shin, just below the knee.
- window: the fill on her face is not a practical.
- window: her reflection in the pane is a soft pale blob that may not read as a reflection; the lit cloth top of the seat in front is a bright sliver at upper right.
- over: her head is cropped by the right frame edge (about three quarters visible) and soft; with the whole head in frame it was 1.7 times the window's width.
- over: the top of her own seat hides the lower third of the window, and the previous window's bezel is a dark cropped mass at the left edge.
- over: the wing sits about 3 m lower than a real one would, so the tip light shows under the horizon; the moon direction is tied to this camera. Only a thin strip of sky shows above the horizon.
- The window sits beside her face rather than ahead of it. That gives the profile-against-the-glass shot but forces the over-the-seat-top geometry in 'over'.
- Dawn wears no lap belt, and the cushion does not deform under her (the body simply sinks 45 mm into it).
- Her head turn measures 18 degrees to port, less than a full look out of the window; the blank statue eyes carry no gaze.
- The lap belts on empty seats are barely seen: one buckle shows at the bottom of 'window'.
- The sky is an emitting dome with a procedural cloud deck: no stars are visible at this exposure and there are no ground lights.
- Graded frames are dark: 14 to 26 % of pixels are below 16/255, though only 1 to 3 % are below 8/255 and nothing clips.

## helper_issues

- AGENT_BRIEF gives ~/bpyenv/bin/python, which does not exist in this container; I used the scratchpad bpyenv the brief names for the original session.
- Shared cast proportions: people.dawn() builds about 1.60 m sole to crown (body z 0.03 to 1.60), not the nominal 168 cm.
- Shared cast seating: a seated MakeHuman figure sits about 7 cm high because the buttocks do not squash. A stage that seats someone on a soft seat should sink the body in; stages placing eyelines or windows should measure the head, not assume it.
- rigged.pose_figure: chest, neck and head turns do not add up. Chest 5 + neck 10 + head 20 gave a measured head turn of 18 degrees; pose by measuring.
- noir-kit/cast.py hair: the carved-strand bump reads as corduroy when a head is large in frame from behind. I softened it with depth of field; a lower bump strength for close shots would help.
- The blank statue eye can catch the key light as a white bead in profile (seen in the first test, gone after re-aiming the lamp).
- Blender 5.3 multilayer EXR: image_settings.file_format = 'OPEN_EXR_MULTILAYER' is rejected unless media_type = 'MULTI_LAYER_IMAGE' is set first.
- Blender 5.3 save_render: bpy.data.images['Render Result'].save_render(path, scene=X) fails with 'does not have any image data' unless X is the scene that rendered. These two cost me the light groups in both test rounds.
- ffmpeg cannot read the passes of Blender's multi-part EXR (-part returns part 0 or zeros); I wrote a small reader (exrio.py in the scratchpad cabin folder).
- scene.ray_cast is about 1.5 ms per ray on a set with instanced collections; a BVHTree built from depsgraph.object_instances is roughly 300 times faster for framing previews.
- shoot.py reads CAMERAS after build() and has no per-camera hook, so per-camera trims need a wrapper on setkit.render that identifies the camera by its location, as this stage and departure_gate do. A hook argument in shoot.py would be cleaner.
