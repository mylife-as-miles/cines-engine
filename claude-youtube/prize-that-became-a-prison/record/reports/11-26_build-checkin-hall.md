# build:checkin_hall

*Helper report, 2026-11-26 13:49 UTC*

## cameras

- **name:** wide
  
  #### beat
  
  Ch 04 'the gift inside the gift', establishing shot. The check-in hall at night, a row of six positions running back to a glazed end wall onto the apron. Only Dawn's counter is open and lit: Dawn at the desk, the agent behind it, her charcoal suitcase and the black extra bag on the scale. Also in frame: an empty trolley, serpentine queue posts with retractable belts on a polished stone floor, suspended fluorescent fittings, and blank lightbox signs on the bulkhead.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/checkin_hall/final_wide_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/checkin_hall/final_wide.png
- **name:** scale
  
  #### beat
  
  Ch 04, the excess-baggage moment, controlled close-up. The black extra bag lies across the steel weigh plate with the charcoal suitcase upright behind it. A large blank display glows on its post in the right third, facing the camera at about 10 degrees off-axis, ready for the OVERWEIGHT graphic. The two-tone desk is on the left, and Dawn's hand and skirt are soft at the left edge.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/checkin_hall/final_scale_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/checkin_hall/final_scale.png
- **name:** profile
  
  #### beat
  
  Ch 04, Dawn side-on at the counter with the agent. Dawn is on the left with her left hand resting on the dark ledge, looking at the agent. The agent is on the right, hands at the keyboard, lit by his monitor, eyes on the scale display. The bags on the scale and the display's back sit in the foreground, the trolley is behind Dawn, and the closed counters recede into the haze with apron lamps beyond the glass.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/checkin_hall/final_profile_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/checkin_hall/final_profile.png
- **name:** shoulder
  
  #### beat
  
  Extra camera: a reverse shot over the agent's shoulder. Dawn's face is sharp at left of centre, the agent's head is soft in the right foreground, and behind her are the night hall, one lit fluorescent fitting and the forecourt lamps as bokeh. Use it for the narration's beat on her standing at the counter while the weight is read.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/checkin_hall/final_shoulder_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/checkin_hall/final_shoulder.png

## changes

Created /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/checkin_hall.py (about 710 lines; no other files touched). It builds the whole stage in Python: no new assets and no generation tools; the only imports are the listed props.

The hall: 29 x 16.5 m, with a 5.5 m dark metal-slat ceiling. The floor is polished stone in 0.9 m tiles with terrazzo fleck, darker cloud patches and grout bump. Its roughness is 0.02-0.06, rising to 0.16 in worn lanes that run toward the counters, so the posts and counters reflect. The back wall is a run of 1.5 m panels with bevelled edges, a steel skirting, a reveal and return-air grilles over the belt. Past the row end there are a service door, an extinguisher cabinet and a cable tray. Three clad columns with steel corner guards and a litter bin stand in the hall. The left end wall is glazed onto the apron, with rows of distant lamps. The front facade has mullions, no glass pane, and rows of forecourt lamps.

The check-in row: six positions at a 3 m pitch. Dawn's position is the only open one, at the right end. Each desk has:
- a two-tone laminate front and sides (dark lower band, lighter upper band, steel reveal between);
- stainless corner guards and kick plates;
- a dark solid-surface transaction ledge with a bevelled overhang, and a lower work surface behind it;
- a monitor tilted to the agent with a blank glowing screen (dark on closed positions);
- a keyboard, a bag-tag printer, a boarding-pass printer and a cable grommet.

Each scale has a dark laminate skirt, a steel rim around a sunken brushed weigh plate with a rubber gap, and a blank weight display on a vertically brushed post at the front-right corner. The display is larger than real, sized so the OVERWEIGHT graphic has room. Behind the scale a ribbed rubber feed belt with guards and rollers runs into a collector belt along the back. The collector ends in a cabinet with rubber curtain flaps.

Above the row a bulkhead carries two linear downlights, two vent slots and a blank lightbox sign for each position. Only Dawn's sign is lit, plus a dim pool at position 3. Queue posts are built in Python (cast base, chrome dome and post, belt head and cap) and form three serpentine lanes with 5 cm navy belts and end clips.

Props: the extra bag lies on the plate and the suitcase stands upright behind it with its front pocket toward the passenger; the empty trolley stands behind Dawn.

Cast: Dawn uses the same build and outfit as in inspection_room. The agent is a male MakeHuman figure in male_elegantsuit01 tinted slate grey-teal, with no cap and no insignia, so he stays distinct from the navy officers.

Poses were checked against probed bone positions, so Dawn's hand sits on the ledge and the agent's hands are on the keyboard. The agent stands 0.2 m clear of the desk.

Lighting is practical-first:
- Dawn's position: 600 W front downlight and 240 W downlight over the agent.
- Hall: nine of 32 suspended fluorescent fittings are on at 75 W (night). The one over Dawn's queue is at 650 W.
- Practicals: the monitor's light on the agent's face, the display's own glow, and the lit sign.
- A 20 W soft bounce, and haze at density 0.0035.
- Exposure -1.6.

Process: eight shoot.py runs (six all-camera previews, one single-camera preview, one final), within the 12 allowed.

The main fixes, preview by preview:
- The hall was evenly lit; it was re-lit as an island.
- The desks were white blocks; they were darkened and made two-tone.
- The display was out of frame; it was moved and enlarged.
- Dawn's hand appeared to touch the display; the display post went to the other corner and her pose was redone.
- The agent's hands were clipping the back of the work surface; he and the keyboard were moved.
- The over-the-shoulder was re-solved numerically.
- The forecourt glass reflected the fittings as streaks that looked like blurred writing; the pane was removed.

Final grade: deep blacks, mid-grey statues, highlights on the signs, display and fittings. Nothing in 3D carries text, logos or numbers.

## weaknesses

- Shoulder: the agent's soft foreground head is a large smooth stone shape with sculpted short hair. It reads as a head from behind, but a little like a ball. His suit shoulder is not in frame. Use this shot briefly, or not at all.
- Scale: Dawn's arm and skirt are cut at the left edge. This gives human context but is slightly untidy. Moving the camera about 0.1 m along +X would remove her.
- The display is a little larger than a real weigh-scale display (0.30 x 0.14 m head), to leave room for the OVERWEIGHT graphic. After the grade it reads pale grey-cyan, not strongly glowing; the motion-graphics pass may want a bloom on it.
- Wide: the closed positions and the back wall on the left stay fairly visible. The lit-island contrast could be pushed further. The service door and extinguisher cabinet sit just outside every frame.
- Profile: the open desk's side panel is still a large plain mid-grey surface at frame centre. The foreground duffel is partly cropped at the bottom edge.
- Dawn's statue eyes look slightly uneven in the shoulder close-up (shared cast look, not touched).
- The trolley prop is the generic Tripo model, readable as an airport trolley.
- No glass in the forecourt facade, so there are no interior reflections on that side.
- Preview files p1-p7 are left in out/stages/checkin_hall/ beside the finals.

## helper_issues

- setkit.box with bevel uses 4 segments with no limit method. checkin_hall.box wraps it to set an ANGLE limit and 3 segments; the shared helper itself is unchanged.
- In Blender 5.3 the Brick and Noise textures name their output 'Factor', not 'Fac', and ShaderNodeMix has several sockets per name (A/B for float, vector and colour). setkit.tiles and cast.dress look these up by name. I worked around it in my own node helpers by picking sockets by name and type, or by index. I saw no failure from the shared helpers; this is a note only.
- setkit.render always replaces the world with strength 0, so a stage cannot set a fill world. I used a dim 20 W area light as hall bounce instead.
- The render lock queue held my final render for 223 s behind another agent's render. That is expected, not a fault.
