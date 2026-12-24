# build:hearing_room

*Helper report, 2026-11-26 20:45 UTC*

## cameras

- **name:** wide
  
  #### beat
  
  Ch 09 'A family makes its case in public': from behind the public seats, looking over the rows. Tim sits small and alone at the witness table in the one pool of light, facing the high curved two-tier dais with its two rows of empty high-backed chairs and microphones. Behind the dais is a washer-grazed blue-grey drape, and two broadcast lights hang from the ceiling bar. Two still statues sit in the dark front rows.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/hearing_room/final_wide_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/hearing_room/final_wide.png
- **name:** witness
  
  #### beat
  
  Ch 09: a controlled medium from the dais side, a little above his eyeline. Tim (charcoal suit, stone face) leans slightly toward the microphone, eyes up at the dais, hands folded on blank papers on the blue felt. In shot: a blank nameplate, a water glass and the empty second place's chair. The public rows and one seated statue fall dark behind him.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/hearing_room/final_witness_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/hearing_room/final_witness.png
- **name:** dais
  
  #### beat
  
  Ch 09: low angle from the left end of the witness table, up at the dais. The walnut frame-and-panel fascia curves away to the right, with two tiers of empty high-backed chairs and their gooseneck microphones against the pleated drape, top-lit by the ceiling cans.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/hearing_room/final_dais_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/hearing_room/final_dais.png
- **name:** hands
  
  #### beat
  
  Ch 09 (added camera): overhead insert on the table. Tim's folded hands rest on the blank papers on the blue felt, with his sleeves and the microphone base. NOTE: this frame was rendered before its light trims and is overexposed; see weaknesses.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/hearing_room/final_hands_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/hearing_room/final_hands.png

## changes

New files only (nothing shared was edited):
- /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/hearing_room.py
- /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/hearing_room_set.py
- /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages/hearing_room_mats.py

What was built:
- **Room.** 14 x 17.7 m, ceiling at 5.4 m. Walls: dark blue-grey cut-pile carpet with a faint woven lattice and walked paths; plaster over a 2.6 m walnut wainscot with raised panels, pilasters, cap and skirting. Ceiling: coffered, with a stepped cornice and recessed downlight cans; only the cans over the table, the dais tiers and a few public spots are lit. Back doors: a walnut pair whose frosted vision panels glow and spill, with a line of light under them. Also wall sconces with glowing shades and point spill, a plain wall clock (ticks and hands only), and two ceiling bars carrying four broadcast soft lights (housings with gridded glowing faces, each a real aimed light).
- **Dais.** Two concentric faceted tiers, 8 and 10 facets, about a centre behind the witness table. Each tier has: bevelled walnut posts, rails and raised fielded panels on a dark backing; a recessed toe-kick; a bevelled cap; a privacy riser; a desk; a carpeted platform; and end returns. Empty judge-chair props face the witness table, each with a slight turn and a little pulled back. Every chair has a gooseneck microphone prop on the desk aimed at it.
- **Drape.** A 10 m pleated velour drape (wandering folds, as a solid) under a walnut pelmet, grazed by a ceiling washer. No flags, seal, emblem or text anywhere.
- **Witness table.** A dark blue felt top with a rounded edge, and a pleated felt skirt to the floor on three sides. On it: two blank nameplates in walnut holders (cards dark, about 0.22); a timer box with one dim green lens lit; two microphones; two refractive tumblers with water; four blank matt warm papers; a dark folder.
- **Chairs.** A leather witness chair, built in Python and placed against Tim's measured seat. The empty second place has its own chair pushed in. 126 public chairs (woven-fabric seat and back on black tube frames) are built once and placed as collection instances, 7 rows either side of a centre aisle, each a hair out of line.
- **Tim.** people.man('Tim', age=0.55, suit='male_elegantsuit01', tone=(0.09,0.09,0.1)), unchanged. He is seated with the departure gate's thigh/shin solve: soles on the carpet within 2 mm. He is slid so his jacket front sits 6 cm from the table edge, chest leaning 12 degrees, head up toward the dais. Arms use an elbow-first solve: the upper arm hangs nearly plumb, the forearm runs over the table edge, the forearm twist that turns the palm down is picked automatically, and the wrist is lowered until each hand's underside (measured from the hand and finger vertex groups) rests: the right hand on the papers, the left on the right's fingers.
- **Public figures.** Two seated, still statues (people.man variants: 183 cm, age 0.3, casualsuit03; and 172 cm, age 0.68, casualsuit01; both in black shoes04), hands in their laps.
- **Per-camera hook.** As in the courtroom and departure gate: light trims and Cycles settings per camera. HEARING_CAMS env var lets `--cam all` render a subset in one build.

Iteration (12 frames, within the cap): r1 (3 cameras), r2 (4 cameras), finals (4), and one witness re-render.
- **r1:** overlit. The fascia read tan, the drape and well floor were too bright, and the dais view was a flat slab.
- **r2:** dais caps lowered so the chairs show; walnut darkened; drape washer at 0.4x; lights cut.
- **Finals:** the dais camera moved off the arcs' centre so the curve reads; the public cans were adjusted. The witness final still had the suit reading mid-grey next to a near-white face (display 0.54 vs 0.81). Cause: AgX highlight compression from a key that was about 2 stops too hot.
- **Witness re-render:** per-camera trims (broadcast key and fill x0.3, table downlight x0.4). Now face 0.65, suit 0.19, paper 0.57 (display values).

## weaknesses

- final_hands.png (the added camera) was rendered before its light trims: papers and hands sit at display about 0.8, and the charcoal sleeves read mid-grey. TRIMS['hands'] in hearing_room.py now holds the witness fix (key and fill x0.3, table downlight x0.4). It needs one re-render: `<bpy python> -I scenes/shoot.py -- hearing_room hands out/stages/hearing_room/final_hands.png --res 1280x720 --spp 64`. Or drop this camera.
- Wide: the foreground public rows and both side walls are near black (raw display about 0.01), so the seats that carry the place barely read, and the two seated statues are only faint heads. A likely fix, untested: a TRIMS['wide'] entry raising the dl_pub_* spots about x3 and the sconce lights about x2, or exposure about -1.3 for this camera.
- Tim's forearms do not lie flat on the table. The elbows hang about 9 cm behind the edge, and the forearms cross 3-4 cm above it down to hands that do rest on the papers. The fingers of the two hands interpenetrate a little where they overlap; in the frames this reads as clasped hands.
- Tim's shoes are people.man's default shoes01, tinted dark brown rather than plain black. This is unchanged from the requested call; only the wide sees them, small and from behind.
- The water glasses read as dark cups (they refract the dark room). No water line is visible.
- Witness: the blank nameplate and the timer box are cut by the bottom frame edge. The empty place's chair back sits at frame left.
- Dais: the lower fascia fills the bottom third as a dark panelled mass, and the right third of the frame is dark void beyond the dais end. The washer's ceiling slot shows as thin bright strips between the coffer beams. All dais chairs are instances of one prop: jittered in turn and position, but identical.
- The public statues are two men. A woman (people.staff(name, 1)) could not be seated; see helper issues.

## helper_issues

- people.staff('…', 1) (the 165 cm woman) would not seat with the departure gate's seat solve (copied into my module) on a 0.455 m seat. Her soles stayed 15-130 mm above the carpet while the thigh angle fell to 47 degrees, and her lap hands stalled 108 mm above the thighs. The same code seats men of 172-183 cm within 4 mm. Cause not found (perhaps her proportions, or the seat or sole sampling). I used two men instead.
- people.man() defaults to shoes01, tinted brown (0.09, 0.07, 0.055), which conflicts with the brief's 'plain black shoes'. I kept the requested call for Tim and passed shoes='shoes04' for the extras.
- Inferred from the renders, not checked in the docs: in this Blender, an area light's spread appears to concentrate its power. A 30-degree gridded soft light from sk.area_light was roughly 2 stops hotter on axis than the same wattage would suggest. That is why the close cameras needed trims; other stages using narrow spreads may hit the same thing.
- shoot.py cannot render a subset of cameras in one build. I filter CAMERAS with a HEARING_CAMS env var inside my module.
- Render-lock waits ran 5-20 minutes per round behind other agents' long `all` renders.
