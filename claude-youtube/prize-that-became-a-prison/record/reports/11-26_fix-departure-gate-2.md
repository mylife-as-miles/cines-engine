# fix:departure_gate#2

*Helper report, 2026-11-26 18:27 UTC*

## cameras

- **name:** wide
  
  #### beat
  
  Ch 02 end: the gate at night from the back corner. Empty rows in the dark, Dawn in the one downlight pool in the front row with her charcoal suitcase, the aircraft and jet bridge beyond the glass, the podium and the blank gate sign by the door.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/departure_gate/final_wide_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/departure_gate/final_wide.png
- **name:** seated
  
  #### beat
  
  Ch 03: a controlled medium from the window side. Dawn seated alone under the downlight, hands folded in her lap, the suitcase beside her, the empty rows soft behind her (f/1.8). The ordinary calm before everything.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/departure_gate/final_seated_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/departure_gate/final_seated.png
- **name:** window
  
  #### beat
  
  Ch 03: from the aisle behind her. Dawn's back and the seat row against the glass, the floodlit airliner nose-in at the jet bridge, the turnaround and the taxiway lights beyond.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/departure_gate/final_window_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/departure_gate/final_window.png

## changes

I applied P1 to P5. I used 9 of the 12 renders: two 3-camera previews and the finals. The finals are at 1280x720 and 64 spp, and they overwrite final_<cam>.png.

P1, aircraft. It is now in a new helper, scenes/stages/departure_gate_aircraft.py. The fuselage is a loft, not a lathe:
- The barrel is 3.9 m.
- The nose is 6 m and drooped. Crown, belly and half-width each follow their own monotone curve, so the tip sits at 38% of the body height, the belly stays full and the crown sweeps down.
- The flight deck has six panes on one straight sill line, 0.42 m above the axis. Two near-rectangular windscreens (about 0.75 x 0.55 m) are ray-cast from the front onto the skin. Each side has two trapezoid side panes, raked back with their tops descending. The glass is near-black and glossy (roughness 0.08) in a proud dark seal. There are no rotated diamonds.
- The paint is base 0.55, roughness about 0.35, clear coat 0.3, with a darker belly.
- On the skin UVs the paint carries: the radome seam ring 1.6 m back, with the radome a shade apart; door outlines as grooves (L1, R1, L2, R2, cargo doors and over-wing exits); and faint panel lines (bump 0.05).
- Nose gear: about 1.9 m oleo with a chrome piston, torque links, two 0.75 m wheels and open bay doors. The belly is 2.3 m up at the nose.
- The lathed engines hang on pylons, with the lowest point 0.8 m above the apron.

P1, floods. The hard nose spot is gone. Six masts, 16 to 20 m high and 25 to 40 m away, use soft wide spots (72 to 82 deg, blend 0.95). Each has a modelled head of six lamps, a yoke and a platform. Two lamp heads are now visible in the window frame.

P2, jet bridge:
- Fixed link, a 2 m cylindrical rotunda on its column, and two telescoping box tunnels (2.8 and 3.05 m).
- Real 40 mm bevelled rib frames at 0.3 m pitch, built with an array modifier.
- One 0.5 m warm glazing strip each side (emission 0.32), with sill and head trims.
- A drive column with lift legs, a beam and a two-wheel bogie.
- A cab and a 10-fold bevelled bellows closing on the L1 door. Values are darker than the fuselage.

P2, apron:
- Belt loaders at both holds, a tug with three loaded covered carts behind the starboard engine, the existing lead-in and stop bar (moved to the new nose gear).
- Blue edge lights every 30 m receding along a taxilane, with green centre lights.
- A warmer and wider sodium band at the horizon in the sky dome. The glass reflection is raised to 0.075 plus Fresnel.

P2, wide and room:
- The pool is a 36 deg soft spot (2100 W, x1.5 in the wide) over her seat. In the wide's raw frame the floor in the pool is about 140/255 against about 60 around it.
- The ceiling is now acoustic tiles: 0.6 m grid, grooved reveals, fissured face.
- Every other fitting is on a night setting (7%, about 30 W down, faint lens).
- The lens went from 22 to 30 mm, the camera moved about 3 m closer and tilts about 3 deg further down. Dawn is now about 12% of the frame height.
- The window_spill and back fills were cut back.

P3, cast:
- Dawn is now people.dawn(): the dark umber blouse and skirt suit, black flats. This matches the check-in hall and replaces the stage's own blouse-and-trousers outfit. In that outfit the light top read as body paint, and the stone legs poked through the dark trousers.
- Stage-side touches only: a gentle Laplacian smooth on the jacket's chest (rest shape, before the armature) so it no longer moulds the bust, a lower and flatter bun, and fingers curled to 52 deg with the hands clasped.

P3, seated:
- Lens 45, f/1.8, focus between her face and her knees.
- Rotated about 4 deg right. Two camera-invisible black flags, used only for this camera, darken the near empty seats.
- Back-wall screens dimmed to 0.16.
- Carpet tiles re-done: value about 0.09, seams nearly gone, pile bump (noise 420 plus fine), quarter-turn variation.

P4, window: the key mast's soft edge spills through the left glass onto the floor and the front row. The camera is raised to 1.5 m, so the starboard nacelle now shows apron beneath it, and tilted down about 5 deg, so the glass reflection of the key fitting at the top edge is out of frame. The left third's graded mean rose from 12.7 to 24.9.

P5:
- Bevels on the podium (body, fascia, sides) and the column base and caps.
- A taller stainless kick plate and a worn laminate fascia (grime and roughness map).
- A retractable-belt stanchion pair at the lane (1 m posts, 0.32 m base discs, plain belt).
- A third power post between the back-to-back rows. The gate sign, transition strip and bins were already there.

Graded crush (pixels at or under 2/255):
| Camera | Before | After |
| --- | --- | --- |
| Wide | 12.4% | 6.3% |
| Window | 24.4% | 6.5% |
| Seated | 4.5% | 3.6% |

Raw p99 is 167 to 173. The raw frames have no clipping, and the only raw 255s are small practicals.

Files changed:
- scenes/stages/departure_gate.py
- scenes/stages/departure_gate_set.py (the old aircraft, bridge and mast code is removed)
- scenes/stages/departure_gate_mats.py
- scenes/stages/departure_gate_aircraft.py (new)

## weaknesses

- Graded p1 is still 0 in all three frames, not the 3-5/255 the critic asked for. The shared grade's vignette in shoot.py crushes the frame edges whatever the raw values. I measured it on flat test images: a raw 20 goes to 1.6 at mid-left edge, and a raw 40 goes to 2.5 in the corners. Every other stage's finals also have graded p1 0. I reduced the crush through the light but could not lift the black point per camera without editing shoot.py, which the brief forbids.
- The nose gear, the L1 door groove and the place where the cab and bellows meet the door are all built, but no camera can see them clearly. Seen from the gate floor, 4.6 m above the apron, the nose gear is below the sill line. The bridge cab is behind the nose. Door grooves (14 mm) and panel lines are below pixel size at 16 to 20 m.
- I did not apply the requested value split (blouse at 0.5-0.55, trousers at 0.10-0.15). It conflicts with the shared cast's rule that garments sit well below the stone skin's 0.5 (taupe 0.33 already failed), and with Dawn's continuity in people.dawn(). She now wears the uniform dark umber suit, so there is no ankle hem. Her bare stone shins show between the skirt and the boot-like shoes04.
- From behind (window), the head is better but the smooth sculpted hair shell with the round low bun can still read slightly cap-like. The hair has no strand texture.
- The glass reflections of the night-setting fittings show as rows of thin horizontal dashes across the upper glass in the window and wide frames. That reads as reflection, but it is a little busy.
- The seated frame's near-left empty seat is still a fairly light grey slab, even with the flags. It sits in Dawn's own pool, so a harder flag would also darken her.
- The middle ground of the wide is still a fairly even mid grey around the pool. The pool out-reads it by about 2 stops, but the island is gentler than in the seated shot.
- The people.dawn() skirt sags about 13 cm below the seat pan's top surface when she is seated. The seat shell hides it from all three cameras, but it would show from below or through a real perforated seat.

## helper_issues

- shoot.py GRADE: ffmpeg's vignette (angle=PI/4.4) crushes dark frame edges far more than a cos^4 falloff would, probably because it multiplies limited-range luma. Measured on flat images: raw 20 gives 1.6 at mid-left edge and about 0 in the corners; raw 40 gives 8.5 at the edge and 2.5 in the corners. Graded p1 is therefore 0 on every stage, and the critic's 'graded p1 > 4' cannot be met by stage lighting alone. The orchestrator may want to soften the vignette or apply it in full-range RGB.
- people.dawn() (female_elegantsuit01 skirt), when seated through Rigify: the skirt's back panel drops about 13 cm below the seat-pan surface. It is hidden here, but other seated stages should check for it.
- departure_gate.place_seated prints 'lowest point -256 mm' during the build, but after the build Dawn's evaluated meshes have their minimum at 0.003 m (the shoes). The print looks like a transient depsgraph evaluation, not real geometry.
- The render queue is long: lock waits of 400-1440 s this run. Per-command timeouts under about 1 hour risk killing a job that is still waiting. I restarted my finals as one '--cam all' job with a 2-hour timeout.
