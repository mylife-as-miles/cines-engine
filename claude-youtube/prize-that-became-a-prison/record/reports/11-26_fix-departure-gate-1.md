# fix:departure_gate#1

*Helper report, 2026-11-26 16:16 UTC*

## cameras

- **name:** wide
  
  #### beat
  
  Ch 02 end: the gate at night from the high back corner. The rows sit dark, Dawn sits small in the one pool of light at the front row, and the glass wall shows the waiting airliner and the ribbed jet bridge. The podium display and the door sign glow by the door.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/departure_gate/final_wide_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/departure_gate/final_wide.png
- **name:** seated
  
  #### beat
  
  Ch 03: a controlled medium from the window side. Dawn sits under the one overhead fitting in a blouse and dark trousers, knees together and feet parallel, hands in her lap, with her charcoal suitcase beside her and the empty perforated-steel rows soft behind her.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/departure_gate/final_seated_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/departure_gate/final_seated.png
- **name:** window
  
  #### beat
  
  Ch 03: from the aisle behind her, low. Dawn's back and the seat backs stand against the floodlit airliner (drooped ogive nose, six dark cockpit panes) and the jet bridge, with her suitcase standing in the aisle.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/departure_gate/final_window_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/departure_gate/final_window.png

## changes

All reviewer items are applied in my own files: scenes/stages/departure_gate.py, departure_gate_set.py, departure_gate_mats.py, and the new departure_gate_seats.py. The work took 12 renders (3 preview passes x 3 cameras, then the finals) plus build-only checks run under the render lock.

P1 Dawn: she now wears the blouse from female_elegantsuit01, tinted flat (no pinstripe) with its skirt deleted, over the trousers from female_casualsuit01, tinted flat dark. That suit's T-shirt (which has a printed logo) stays under the blouse, pulled in 4 mm and in the blouse colour, so the waist has no gap. Shoes are plain shoes01, flat dark. The skirt_under hack is gone. Stone now shows only at the head, neck and hands. In sit_legs the thighs now turn in about Z: knees 0.176 m apart, ankles 0.124 m, feet parallel. After the seat solve she slides back until her seat is 12 mm off the backrest (hip at unit-local y -0.148). Everything prints as GATE lines.

P1 aircraft: one lathed skin with UVs in metres: a 0.3 m spherical tip cap, a 6.25 m ogive nose from R 1.98 to a 0.25 m tip with 0.55 m droop, the body, and the upswept tail cone. There are 6 cockpit panes (windscreen, sliding and rear side on each side) patched onto the skin high on the crown, about 2.15-3.2 m behind the tip. The glass is near-black, roughness 0.05, emission 0.2, inside a dark frame 20 mm proud. Door outlines sit on the skin on both sides. The paint has roughness 0.45-0.55, specular 0.3, brick panel-line bump at 1.6 x 0.9 m (mortar 0.004, strength 0.05) and a darker belly by normal. The nose smudge does not appear in the new wide.

P1 lit island: all fittings are off except one key fitting over Dawn at level 1.0, plus a 1400 W spot (50 deg, blend 0.7, radius 0.3) that throws the pool. One fitting over the podium queue is at 0.55, one at (6.6, -1.2) at 0.2, and three out-of-frame fittings behind the wide camera at 0.4. Off lenses are mid grey, and housings are thin flush grey trims, so there are no dark slabs. The podium screen is cool-white emissive at 2.6 with a 0.4 x 0.25 m, 5 W area light in front of it. I added a passenger-facing blank display (4 W spill), because the agent's monitor faces away from every camera. The door sign is brighter and has a 3 W point light under it. The render hook sets clamp indirect to 4 and the OIDN denoiser.

P2 seats: the gate-seating prop is replaced by a four-seat beam unit built in Python and instanced: a perforated shell (rolled lip, pan, bend, back reclined 14 deg) with UVs in metres. The perforations are a staggered 8 mm grid with 2.5 mm holes (steel 0.32, holes 0.01, bump 0.08) with plain borders, on a spine and bracket, beam and splayed legs, with polished aluminium loop arms (roughness 0.33-0.4) and black pads. The pan is at 0.405 m and 0.45 m deep so her thighs can lie on it.

P2 seated camera: aim (-0.95, 2.95, 0.58), moved 0.35 m back along the view axis. The shoes have about 95 px of floor below them at 720p. The key is the fitting light, the pool spot is trimmed to 0.22 and the window spill to 0.2, and a cool rim light (36 W) comes from behind her left shoulder.

P2 window: the jet bridge has ribbed cladding (0.30 m pitch) and a dark ridged bellows from the cab onto the forward door. Its windows are small and warm-dim (0.9). Two service lamps sit under the cab. Mast shafts are dark, non-metallic grey (0.18, roughness 0.55-0.68), and only the lamp heads glow. The column roughness is now 0.72-0.85.

P3 room and exterior: the floor is now back-to-back row pairs with one unit left out of each pair, plus an extra unit on the right. Five bins, a second charging post, a 1.8 m floor sign (backlit blank panel with a dark arrow pictogram), dark-yellow floor tape from the podium to the door, a paper cup on an arm pad and a blank folded newspaper on a seat. The carpet has quarter-turned tiles at +/-8 % with pile-direction ribs and a soiled lane in front of the podium. Outside: a yellow lead-in line and stop bar under the nose, six masts throwing 36 deg pools aimed at stands (blend 0.8), wet patches on the concrete (roughness 0.15 in a noise mask), and a pushback tug with tow bar and a forward belt loader, both with amber beacons.

Judgement calls where I departed from the reviewer, and why:
- Seat metallic is 0.55, not 0.85: at 0.85 the rows rendered black in the wide.
- Wide window_spill trim is 0.4, not 0.25, plus a wide-only x4 trim on three fittings behind the camera: the foreground was at about 1 % of the pool.
- Trousers are tinted 0.045, not 0.10, and the blouse 0.33: under top light the thigh tops read pale.
- The key fitting sits about 0.2 m in front of her face rather than exactly over the seat: directly overhead it only grazed the face.
- I read "rotate alternate units 180 deg" as back-to-back row pairs.

## weaknesses

- Window frame: a straight-edged bright wedge stays on the lower right of the aircraft nose. It survived moving the jet-bridge lamps and re-aiming mast 1, and its strength follows the key fitting's pool spot from r1 onward. That points to the spot's light cone in the room haze crossing the view. Next step: set the pool trim (fx_-0.6_+3.1_pool) to 0 for the window camera, then check mast 0's shadow edge. I had no render left to verify that fix, so the code still matches the final frame.
- Seated: the solver reports the thigh skin up to 55 mm below the pan top near its front. Most likely the thighs sink into it (the measurement may also catch the calves), which is hidden at this angle but is not the asked-for 0 mm. The cause is the MakeHuman hip joint sitting 0.15 m above the seat: on a 0.405 m seat her feet only reach the floor with the thighs sloping about 15 deg down. Her upper back stands about 8 cm off the reclined backrest (an upright sitter).
- Seated top light: the brow and nose shadows are short, but the eye sockets darken only a little and the face still reads fairly even. The thigh tops catch the fitting and read lighter than the charcoal shins.
- Wide: the foreground rows are now readable but sit at about 3-4 % of the pool (display-linear), short of the 15-20 % target. Lifting them more with light from behind the camera would flatten the frame again.
- The aircraft windscreen panes read as separate dark slanted squares rather than one continuous black windscreen surround, and the airliner is still simple (no flap tracks, antennas or wing detail).
- Continuity: the check-in hall still dresses Dawn in female_elegantsuit01 with its skirt and shoes04, while the gate now has the same blouse over dark trousers and shoes01. The orchestrator should align her wardrobe across stages.
- Preview frames r1_*, r2_* and r3_* are left in out/stages/departure_gate/ next to the finals (the earlier p1-p3 files were already there).

## helper_issues

- noir-kit/cast.py dress(): there is no MakeHuman outfit with trousers and long sleeves. female_casualsuit01 is a T-shirt with a printed logo plus jeans. I combined the elegantsuit01 blouse (skirt deleted by loose part) with the casualsuit01 jeans (T-shirt kept under the blouse, pulled in and recoloured), all inside departure_gate.py.
- Adding a MASK modifier to the MPFB body moves the statue eyes: one eye went 0.25 m below the floor, because the eyes follow body vertex indices and a mask reindexes them. I reverted my extra mask. Other stages should not add body masks.
- noir-kit/rigged.py _dir(): the 'out' angle rotates about Y, which barely moves a near-horizontal (seated) thigh. To close the knees I yaw the thighs about Z inside departure_gate.sit_legs.
- The brief's prop table lists gate-seating, but I replaced it with Python-built seating (departure_gate_seats.py) because its panels are lumpy Tripo geometry. The prop file is untouched.
- setkit.render does not set a sample clamp or a denoiser choice. My camera hook sets clamp indirect to 4 and OIDN before each render.
- Memory: the only note read was the one against on-screen labels; it agrees with the no-text rule, and the floor sign carries only an arrow pictogram. Nothing new to save from this run.
