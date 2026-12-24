# build:tim_desk

*Helper report, 2026-11-27 08:23 UTC*

## cameras

- **name:** desk
  
  #### beat
  
  Ch 09 'A family makes its case in public' (the private years; also covers Ch 01 'Tim remembers' and Ch 09 'Tim at the desk again'): medium from his right front. Tim on the left in profile, leaning in on his forearms and writing by hand on a ruled pad (pen in his right hand, reading glasses on the pad), the desk lamp on the right as the warm key, the blank glowing laptop and a mug between them, the framed photograph seen from its back, airmail envelopes soft in the foreground, the half-closed blinds at the right edge.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/tim_desk/final_desk_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/tim_desk/final_desk.png
- **name:** letters
  
  #### beat
  
  Ch 09 'The letters on the desk' and Ch 11 'The family's letters': straight down on the whole desk (window side at the top). The lamp's pool on the ruled pad with the pen and glasses, loose sheets, the laptop at the left, the phone face down, the photograph on its easel, and on the right the letters: an unfolded reply over two window envelopes, a banded bundle and a loose pile of airmail envelopes, with the blind's stripes across them. Tim's chair is empty in this camera (the pen lies on the pad).
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/tim_desk/final_letters_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/tim_desk/final_letters.png
- **name:** window
  
  #### beat
  
  Ch 09 'Tim's desk at night, Chicago' (also Ch 01 'Tim himself'): wide from behind and low. Tim small and dark at the desk against the half-closed blinds, the night and the lit windows across the street; the lamp head past his left shoulder, the laptop glowing beside it, the bookcase left of the window, file boxes, the radiator and a blank framed picture on the right wall under the street light's stripes.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/tim_desk/final_window_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/tim_desk/final_window.png

## changes

New stage, no earlier files existed. All three finals are delivered at 1280x720, 64 spp, in /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/tim_desk/.

Files written (all under scenes/stages/, nothing else edited, nothing committed by me):
- tim_desk.py: cameras, Tim, seating and hand solving, lights, per-camera hook.
- tim_desk_set.py: room, window and blinds, desk, lamp, laptop, small props, desk layout.
- tim_desk_mats.py: materials.
- tim_desk_paper.py: paper builders.
Code I reused is copied in, not imported: paper, wood and lamp/laptop finishing from evidence_table*, room, window and blind from home_set/home_mats, seating from home.py, hand solving and the raised hairline from hearing_room.py.

What is built:
- Room: a small Chicago study. Tim faces the window wall (-Y). A mulled pair of double-hung windows with casing, stool and apron; 2-inch blinds let down with the slats at 31 degrees (about 40 % open to a level eye); an emitting night backdrop with a roof line and blank lit windows across the street. Strip oak floor, rug, base and crown, a bookcase left of the window, a cast-iron radiator and a blank framed picture on the right wall, three file boxes (one open with folders).
- Desk: a worn oak double-pedestal desk built in Python, with a boarded top, six drawers with turned pulls (one ajar), a pencil drawer, a modesty panel and a plinth. The chair is the dining-chair prop refinished as satin hardwood.
- On the desk: the desk-lamp prop (enamelled, with a bulb and reflector) and the laptop prop with a blank glowing panel set into its measured bezel and an unlettered key deck. A ruled writing pad, loose sheets, two window envelopes under an unfolded reply, a rubber-banded bundle and a loose pile of airmail envelopes (the chevron border is a material, no text), a phone face down, wire reading glasses, a mug, a framed photograph on an easel strut (blank print), and a pen. Papers drop onto each other.
- Tim: people.man('Tim', age=0.58, weight=0.6) in male_casualsuit05. I kept the dark slate tone on the jacket and gave the shirt and trousers their own tones (times people.FABRIC_VALUE, then people.fabric), and gave him the hearing room's raised hairline. He is seated by solve, each elbow just off the desk edge, forearms 50 degrees in, both hands resting on the pad. The pen runs from the web of the thumb under the index fingertip to the paper, with the middle finger and thumb searched onto the barrel.
- Light: the lamp is the warm key (spot and bulb inside the shade, so the shade cuts it). Secondary sources are the laptop's cool spill, a weak night glow at the glass, and a far street spot that throws slat stripes across the back-right of the desk, the right wall and the radiator.
- Non-practical helpers: a Tim-only warm panel on the pad (the page's bounce), a frame-only cool kicker on the photograph's back, an up-and-back spill behind the lamp head, and a faint cool ceiling fill.
- Per camera: `desk` and `letters` run at exposure -1.5. `window` runs at -0.6 with the fill x5, laptop spill x2.5 and street light x1.6. `letters` hides Tim and the ceiling and shows the pen on the pad. Haze is 0.004 / 0 / 0.006.

Renders: exactly 12 used (1 + 3 + 3 + 2 tests, 3 finals). The r3_* test files are a re-render of the r2 state: an edit script aborted and the batch ran anyway, so those three were wasted. r1 to r4 test frames are still in the output folder. After the finals I removed unused copied functions and corrected docstrings; a dry build afterwards printed identical diagnostics, but the finals were not re-rendered.

Memory: the stored note about never putting on-screen labels in the author's videos matches the brief's no-text rule; nothing else from memory was used and nothing new needs saving.

## weaknesses

- The final-state `letters` frame was never test-rendered (budget): its last changes (photograph moved, phone moved, ruled lines, lamp spill re-aimed) went straight into the final. It came out as intended, but it has had one look, not a critique round.
- desk: at 1280 wide the writing hand reads slightly mitten-like and the pen is thin. The grip is solved numerically (bone ends 12-15 mm from the barrel axis) but was only seen from this one angle.
- desk: Tim's face gets the lamp directly from about 40 cm, so its lit side is nearly as bright as the page. The left third of the frame is plain dark wall, and a large blank reply sheet is cut by the bottom edge.
- desk and letters: the photograph's back is lit by a frame-only cool kicker (it stands in the window stool's shadow) and reads a little pale and grey. From straight above the frame is hard to recognise as a photograph.
- letters: the lamp head is a large black shape over the centre-left and the lamp's base shows as a pale disc (its own rim light, the same as on the evidence table). The laptop is cut by the left edge. The glassine windows of the two reply envelopes are hidden under the letter.
- letters shows the chair empty and the pen lying on the pad, while desk and window show Tim holding it: fine as a cutaway, but it is a continuity difference for the editor.
- window: the room only reads because this camera is exposed 0.9 stop over the others and uses a cool ceiling fill that is not a practical. The left wall is a grey strip at the frame edge, the floor and rug are near black at the bottom, and Tim's hair reads pale under the fill. The photograph is hidden behind him.
- Warmth: the raw frames are clearly warm (lamp colour 1.0, 0.69, 0.4) but the film grade takes almost all of it out. The graded frames are near neutral with only the wood slightly warm.
- Continuity of Tim: built at age 0.58 as this brief says (visiting_room uses the same), but hearing_room builds him at 0.78 and weight 0.7. Cut next to the hearing-room frames he reads noticeably younger. One constant (TIM_AGE, TIM_WEIGHT in tim_desk.py) changes it; that is the lead's call.
- Everything on paper is blank by rule: the 'letter' he is writing is a ruled pad with no marks, so the action reads from the pen and pose only.
- No fourth camera (for example a close shot of the hand and pen): the 12-render budget was used up, partly by the three wasted renders.

## helper_issues

- setkit.render resets the world and its own sampling on every call, so a stage cannot set denoiser inputs, bounces or clamps beforehand. I replaced it inside my module with my own _render through the hook, as home.py does.
- desk-lamp prop: the material is mostly bare metal (refinished as enamel, as evidence_table does), and light leaves the shade only between about 10 and 70 degrees below level. A seated face never gets direct light from the measured bulb position, so I moved the light 12 mm down the axis toward the shade's mouth. Its own rim light also lights its base into a pale disc from above.
- MakeHuman hands rest strongly curled (index fingertip about 5 cm to the palm side with no added curl). A flat resting hand needs negative finger angles of about -12 degrees, and rigged.pose_figure's single 'fingers' value cannot do this.
- bpy.context.view_layer.update() costs about 0.12 s with a dressed figure, because clothes, the hair's shrinkwrap and subdivision are all evaluated. Hiding the figure's other meshes from the viewport while solving cut my build from 186 s to 55 s. hearing_room's fast_body only switches off the body's own modifiers.
- people.man flat-tints the whole casual suit one tone, so jacket, shirt and jeans come out as one colour. I split shirt and trousers by the garment's loose parts in my module and did not touch people.py.
- people.py and the stages disagree on Tim's age (0.58 in this brief and visiting_room, 0.78 with weight 0.7 in hearing_room); see weaknesses.
- The film grade in shoot.py (saturation 0.55 plus blue curves) removes most of a warm interior's colour. If the warm interiors are meant to stay warm, the grade needs a per-stage option; this is not something a stage can fix.
- Mid-run, the orchestrator's commits ('Save the builders' latest stage module changes') picked up my half-finished tim_desk*.py files. The working tree holds the finished versions, uncommitted by me.
- The render lock worked: I waited 546 s once for a prop probe and 0 s for every render. I ran build-only dry runs (no render) under the same lock to check geometry without spending renders.
