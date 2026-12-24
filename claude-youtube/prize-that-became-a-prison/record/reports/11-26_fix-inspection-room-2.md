# fix:inspection_room#2

*Helper report, 2026-11-26 18:22 UTC*

## cameras

- **name:** wide
  
  #### beat
  
  Ch 00 establishing: Dawn from behind at the bench, the officer asking with an open palm-up hand over the black extra bag, the operator beyond. The door and corridor light are on the left and the turned scanner (tunnel, curtain, exit conveyor, trays, monitor) sits fully inside the frame on the right.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_wide_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_wide.png
- **name:** overhead
  
  #### beat
  
  Ch 05 the discovery: straight down on the bench with the open extra bag, tote, satchel and shoulder bag. Officer A leans in with his hand closing over the tote handles, Dawn and the operator look on, and the exit conveyor with its trays is at top right.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_overhead_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_overhead.png
- **name:** tag
  
  #### beat
  
  Ch 00 close-up: the blank manila tag tied with two turns of twine round the suitcase's carry handle, hanging toward the lens. Focus is on the eyelet and the operator is a dark out-of-focus mass beyond.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_tag_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_tag.png
- **name:** two_shot
  
  #### beat
  
  Ch 00 'Are these your bags?': from the bench end, Dawn and Officer A face each other with solved eyelines and his palm-up gesture over the bags. The troffer sits fully in frame above them and the door's vision panel glows in the gap between their heads.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_two_shot_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_two_shot.png
- **name:** empty
  
  #### beat
  
  Ch 11 the return (no cast): the charcoal case and the black duffel alone on the cleared bench, with the door, the light under it and the whole scanner and conveyor inside the frame.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_empty_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_empty.png

## changes

Files: scenes/stages/inspection_room.py (rewritten), inspection_room_set.py, inspection_room_mats.py, and a new inspection_room_xray.py. Renders: 12 completed (five r3 previews at 960x540, the wide from a final run I stopped after the wide finished and the overhead was part-rendered, five finals, and one two-shot re-render). I placed every framing first by projecting points in Python, without rendering.

P1, cast:
- The people now come from people.py, as the brief requires: people.dawn(), and people.officer() variants 0 and 1. Before this the module dressed Dawn itself, with shoes05 sneakers.
- Dawn's suit gets a matt override in this stage: dark taupe (0.14, 0.135, 0.128), roughness 0.92, sheen 0, specular 0.04, a Noise weave bump at scale 400, and a 6 mm Solidify so the hems show an edge.
- The open front of her suit gets a blouse (cast.blouse_v, 0.24).
- Her bun is moved 2.5 cm in and 2 cm down.
- The officers' suits get the same matt finish.
- Hands are darker stone (0.34), blended softly from the hand deform weights so there is no seam at the wrist.

P1, gazes and reaches are now solved, not guessed:
- Head aim is iterated onto targets: Dawn looks at Officer A's eyes and he looks at hers, with eyes computed from the head bone.
- Officer A's right palm is solved by grid search onto a point 5 cm over the duffel. The forearm is rolled to turn the palm up, fingers curled 34. His left hand is behind his back, which removes the stump.
- In Ch 05 he stands at (0.23, 0.535), leans 16 degrees and closes his hand over the tote handles (palm 26 mm from target, fingers 62). The tote moved to (0.06, 0.08) so it is in reach.

P1, two-shot (camera (2.75, 0.10, 1.25), 24 mm):
- Dawn now stands at (0.10, -0.80); the case is at (0.60, -0.20) on her side, the tote at (0.12, -0.05) and the duffel at (-0.56, 0.18).
- The case clears both heads by about 40 px.
- The vision panel sits in the gap between the heads, and the whole troffer is in frame.
- The ceiling is lowered to 2.55 m, which made this framing possible; the troffer light was cut to 360 W to compensate.

P1, overhead bench:
- New bench_steel material: base 0.30, metallic 0.9, roughness 0.35 to 0.5 from Noise stretched 60:1, anisotropy 0.6 along the bench, no smudge clouds.
- For the overhead only, the troffer's area light is hidden from reflections and the lens is reflected instead (glow 60), at exposure -3.9.
- Result: bench raw p99 187, max 215, 0% over 245 (it was p99 255, 14% over 245).

P1, scanner (inspection_room_xray.py):
- The prop is turned -90 so its tunnel faces the room, at (1.60, 1.41).
- The prop's own belt and console are cut away.
- Added a black void, a header bar and a nine-strip lead curtain at random plus or minus 3 degrees.
- Added an exit conveyor: rubber belt section, drum, seven rollers at 0.09 m, side frames, guide rails, legs, braces, feet and an end stop.
- Added two nested trays on the rollers.
- Added an operator monitor on a bracket with a dark bezel, a blank glow of 3 and a 5 W spill light.
- Covered the maker's plate with a blank plate.
- Wide and empty cameras were moved (front wall wild) so the whole machine is inside the frame.

P2:
- The troffer is visible in the two-shot, with a light-linked ceiling glow giving falloff on the tiles.
- Extra bags: val 0.25, specular 0.06, rough_add 0.35. Val 0.35 was tried in the preview and still read grey.
- Tag rebuilt: lark's-head twine with two turns round the grip at its peak, bevel 0.0012, warm jute colour. The card leans up from the lid to the grip and its free end bends over the front edge. Warmer manila paper, rake light 150 W, f/2.0 on the eyelet.
- Light-linked fills that touch only the room, never the cast or bags: four wall washes (left, back, right, front) and a room fill on the floor, walls, door and scanner. The corridor light is 30 W at a 150-degree spread. Indirect clamp 3, OIDN set to ACCURATE with albedo and normal passes.

P3:
- Ghost patch: a rounded tote-footprint mask blurred over 3 cm, roughness -0.06 and reflectance +25%. It is switched on only for Ch 11.
- Dressing: nitrile glove box and a clipboard with a blank sheet at the far end of the bench (hidden for Ch 11), a pedal bin by the door, a card reader with a dark blank face, a suitcase pictogram on the sign plate, four stacked trays by the scanner, and a keep-clear line beside the conveyor.
- Grounding now measures only the body and shoes.

Judgement calls:
- I darkened Dawn's suit in this stage only. That breaks colour continuity with people.py's 0.36 taupe, which other stages use; the darker tint and the matt finish belong in people.py.
- The tag can only lean about 20 degrees, not 35 to 55, because the grip is just 2 cm above the lid.
- The zip pulls are moulded into the case mesh and cannot be removed cleanly, so I framed them mostly out instead of replacing them.

## weaknesses

- Two-shot: from the front, Dawn's jacket still renders at the stone value (raw chest about 131, face about 131). From behind in the wide it separates well (jacket 15 against legs 45). Her front faces the troffer at about 1 m while her face is side-lit. The blouse fix had no effect in the re-render: her chest raw stayed 131, so the visible front is the lit jacket, not the open V. The fix is an albedo near 0.05 or a flag shading her front.
- Officers' navy suits read light blue-grey under the troffer (Officer A chest raw 126 to 168 in the wide). The material is confirmed navy (0.055, 0.07, 0.115), matt, with no sheen. The light is simply that strong, so the officers do not read as dark uniforms.
- Crushed blacks are below 10% only in the two-shot (8.9%, from 30%). The others are overhead 30%, wide 23%, empty 19% and tag 18.5%. Most of it is the vignette in shoot.py's grade at the frame edges, where raw values under about 25 fall under 8. The new fills are deliberately linked to the room only and are still too weak at the right side and floor corners. World strength does nothing inside the closed room.
- Overhead: no clipping now, but the bench top is mid grey (about 90 to 190, below the 170 to 200 target) and the brushed streaks are faint. Officer A's hand on the tote is still near white (raw about 210).
- Officer A's 'this one?' hand is about 5 cm from its target point and the forearm roll hit its 120-degree limit, so the palm is not fully up.
- Tag: the paper still reads near white in the grade rather than manila, the card shows a slight crease from where its lean meets the lid, the two twine turns read as upright loops on the grip, and one moulded zip pull remains at the bottom left.
- Empty: the duffel's lit top is still raw about 62 to 70 (its side is 25 to 29), above the 25 to 45 target. The cleaner patch is not visible (182 to 190 against 189 to 196 around it).
- The two-shot gives about 45% of the frame to the lowered ceiling and troffer, so the heads are smaller than before (about 70 px). The operator's back hand comes close to the right edge.

## helper_issues

- people.py: people.dawn()'s female_elegantsuit01 at taupe 0.36, with default specular, reads as the stone under any strong top light, and the jacket is open down the front so the stone chest shows. I worked around both in this stage with a 0.14 matt tint, specular 0.04, Solidify and cast.blouse_v. For continuity the shared people.py should carry these. The same grazing specular brightens any dark MakeHuman cloth: officer navy renders light.
- Reading the matrix_world of bone-parented statue-eye objects from Python sometimes returned stale or wrong positions mid-session. One full run sent gazes about 25 degrees up at the ceiling. I compute eyes from the head pose bone instead, which is reliable. Any stage that aims heads at eye objects (for example checkin_hall's head aiming) may be affected.
- Grounding that measures every child mesh, garments included, gave different results run to run (+0.5, +6.8 and +64.6 mm for Dawn). I measure only the body and shoes.
- setkit.render's world strength has no effect inside a closed room. Lifting dark set areas needs light-linked fills (Cycles light linking works in this Blender).
- xray-scanner prop: its belt and console beyond the tunnel face are lumpy and its maker's plate is legible-looking. I cut them away above prop x 0.19 and rebuilt them. Probed: face plane x 0.16, opening y -0.425 to 0.225 and z 0.60 to 1.24, tunnel floor 0.58.
- dawn-suitcase prop: the zip pulls are part of a 242-island Tripo mesh. Deleting them would leave holes, so they can only be framed out or covered.
- Render budget: the shared queue waited up to 29 minutes; I used all 12 renders.
