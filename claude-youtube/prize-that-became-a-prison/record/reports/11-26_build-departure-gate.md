# build:departure_gate

*Helper report, 2026-11-26 14:50 UTC*

## cameras

- **name:** wide
  
  #### beat
  
  Ch 02 end: the gate at night from the high back corner. Rows of empty linked seats in the foreground, Dawn small in a pool of light at the aisle end of the front row with her suitcase. Through the curtain wall, the floodlit apron, the airliner nose-in at the jet bridge, and the masts. The gate podium and the blank backlit door sign glow at right.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/departure_gate/final_wide_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/departure_gate/final_wide.png
- **name:** seated
  
  #### beat
  
  Ch 03: controlled medium (42 mm, f/2.8) from the window side. Dawn seated upright with her hands resting together on her lap. Her charcoal suitcase stands beside her in the aisle. The empty seats of her row fill the foreground and the empty rows behind her go soft. Top light from the one fitting left burning over the front row.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/departure_gate/final_seated_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/departure_gate/final_seated.png
- **name:** window
  
  #### beat
  
  Ch 03: from the aisle behind her, low. Dawn's back and the seat backs go dark against the glass, the floodlit airliner (lit cabin windows, fin, wing, engine), the jet bridge and the mast lights, with her suitcase beside the row: the calm before everything.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/departure_gate/final_window_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/departure_gate/final_window.png

## changes

I created three files and edited nothing shared.

1. /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/departure_gate.py (the stage)
- CAMERAS, EXPOSURE -1.5 and build().
- Dawn: cast.person plus female_elegantsuit01 tinted as in the inspection room. She is seated through Rigify: legs switched to FK, thighs and shins aimed, feet held at their rest angle. A small solve sets the thigh and shin angles so her buttocks sit 12 mm into the cushion (found by ray casts onto the instanced seats) and her soles land on the carpet; it converges to +2.7 mm. A second solve swings her forearms until her clasped hands rest on her thighs.
- Skirt fix: when she sits, the skirt's front panel splits between her thighs. I painted the skin faces under the rest-pose skirt line a matt skirt tone so the gap reads as cloth.
- The suitcase prop stands in the aisle beside her.
- A hook on setkit.render sets the camera clip end to 8 km and applies per-camera light trims. For the window shot the fitting over her row is turned down so she goes dark against the glass.

2. departure_gate_set.py (all geometry built in Python apart from the seats)
- Floor: quarter-turned carpet tiles, a honed terrazzo strip along the glass with a steel transition strip, and a floor convector grille.
- Ceiling: a metal pan ceiling with a window bulkhead and slot diffuser. 54 linear fittings in night mode: most dimmed or off, one strong fitting over Dawn's row and one over the podium. Sprinklers, smoke detectors and speakers.
- Curtain wall: bevelled mullions and transoms, thin transparent glass, an outside facade dropping a storey to the apron, and a roof canopy.
- Jet bridge door section: steel double door with lit vision panels, push bars and kick plates, a card reader with a green LED, and a blank backlit gate sign.
- Walls: laminate panels with a rubber base. On the back wall, a closed shop with its shutter down and a dim blank fascia, plus two blank departure screens. On the side walls, a drinking fountain, a blank wayfinding panel and a hose cabinet.
- Four painted columns with steel bases.
- The gate podium, built here: laminate body, solid-surface ledge with an LED strip under its lip, a work surface, a monitor with a blank screen facing the agent, a printer, a scanner and a phone.
- Seats: the gate-seating prop loaded once and instanced 16 times in 4 rows, with its lumpy Tripo normal map turned down to 0.12.
- Dressing: a bin and a charging post.
- Outside:
  - Apron concrete in slabs, worn paint markings (lead-in lines, stop bar, restraint line, service road).
  - Six floodlight masts with real spot lights.
  - The jet bridge: fixed link, rotunda on a column, two sloping tunnel sections with small lit windows, a cab with bellows against the aircraft door, a wheel bogie and a work lamp.
  - Three generic airliners with no livery, built from primitives with tapered wing, fin and stabiliser plates: ours nose-in at the bridge, one at the next stand, one taxiing far off. They have engines, gear, lit cabin windows, cockpit panes and navigation and beacon lights.
  - Ground vehicles: belt loader, tug, carts and a power unit, with amber beacons.
  - Distant runway and taxiway lights, a satellite concourse, a hangar and a generic control tower.
  - A procedural city-lights strip on the horizon and a night-sky dome with a horizon glow.

3. departure_gate_mats.py
- Object-space procedural materials with tone and roughness variation: carpet tiles, terrazzo, grilles, the pan ceiling, wall panels, roller shutter, brushed steel, thin glass.
- Exterior: apron concrete, line paint, the sky dome and the city strip.
- Emitters: blank screens and signs with edge falloff, and fixture lenses.

No legible text, logos or livery anywhere.

I used all 12 renders: three preview passes of all cameras (p1/p2/p3), then the finals at 1280x720, 64 spp, in one build. The p* previews are in the same out folder. Probe scripts (no renders) are in the scratchpad.

The memory note that rules out on-screen labels and tags (from the user's memory) agrees with the brief. There was nothing new to save.

## weaknesses

- Seat prop: the Tripo texture has no frame/pad split (one material, uniform tone and metallic), so I could only calm its normal map. Up close (seated foreground, window shot seat backs) the backs read as a lumpy woven mesh rather than clean perforated steel.
- Window shot: the seat backs and Dawn's back go dark, but her stone head stays mid-grey against the fuselage. It is a partial silhouette, not a full one. The airliner's ellipsoid nose shows smooth specular blobs and its cockpit panes are flat plates. It reads as a generic airliner but is simplified up close.
- The lap fix is a paint trick. The skirt mesh still stretches between her raised thighs, and skin under the skirt line is coloured as cloth. It holds from the seated angle; a low front close-up could show the odd drape.
- Per-camera light trims are a continuity cheat: the fitting over her row is at 62% for the seated shot and 10% for the window shot.
- Wide: the lower half (foreground seat rows) is a dark mass, the podium is small in frame, and the ceiling fittings read as floating dashes. The pool around Dawn is visible but modest.
- Hands are clasped by aiming bones only (no finger IK); they hold up at this distance but would not survive a hand close-up. Dawn's sculpted bun reads like a cap from behind (kit look).
- The exterior beyond about 100 m is simple boxes plus dot lights; the city strip's dots are near pixel size at 24 mm. The haze is subtle.
- From behind (window shot) the suitcase reads slightly apart from her because of perspective, although it stands right at the row end.

## helper_issues

- setkit.camera leaves Blender's default 100 m clip end, so the sky dome, horizon and runway lights were clipped. Worked around in my render hook (clip_end 8000).
- setkit.render makes a new black world on every render, so the sky cannot be a world shader; I built it as an emitting dome.
- rigged.pose_figure has no leg or seated support (legs stay IK and standing). I added FK leg aiming (IK_FK on thigh_parent.L/R, aim thigh_fk, shin_fk and foot_fk) plus a seat/floor contact solve in my module.
- MPFB's MASK modifiers delete the skin under clothes, so measuring seat contact on the clothed figure found the skirt's sagging web and floated Dawn about 10 cm. My body_points switches the masks off while measuring.
- MakeHuman female_elegantsuit01 splits its skirt front between the thighs when seated, exposing stone skin. Worked around by painting the skin under the rest-pose skirt line a skirt tone (like cast.blouse_v). A seated-aware fix in cast.py would help every seated scene.
- gate-seating prop: one material, no frame/pad separation in its textures, and a lumpy normal map. I turned its normal map down to 0.12; a clean regenerate or a part-built seat would be better for close-ups.
- props.load prints holder['dims'] as an IDProperty array, not a list (cosmetic).
