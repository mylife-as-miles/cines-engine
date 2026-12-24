# fix:inspection_room#1

*Helper report, 2026-11-26 15:43 UTC*

## cameras

- **name:** wide
  
  #### beat
  
  Ch 00 'Are these your bags?': high establishing view from behind Dawn. Officer A holds an open, cupped right hand over the black extra bag, left of the charcoal suitcase. Officer B stands a step back with his hands behind him. The door light line is at left and the scanner stands to the right of the officers.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_wide_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_wide.png
- **name:** overhead
  
  #### beat
  
  Ch 05 the discovery: straight down on the bench. The open duffel, cognac tote, black satchel and burgundy shoulder bag are laid out; the suitcase is on the floor. Officer A's hand is on the tote, Officer B is at the back left and Dawn's whole figure is at the bottom.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_overhead_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_overhead.png
- **name:** tag
  
  #### beat
  
  Ch 00: close-up of the blank manila tag tied to the suitcase's carry handle, focused on the eyelet at f/1.8. The case's weave shows, the zip pulls are soft gunmetal bokeh at the bottom, and the officer is a dark mass beyond the trolley tubes.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_tag_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_tag.png
- **name:** two_shot
  
  #### beat
  
  Ch 00: low at the end of the bench. Dawn (arms down, hands loosely closed) faces Officer A across the tote and suitcase, with the door's vision panel glowing between them. Officer B waits at right, hands behind his back.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_two_shot_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_two_shot.png
- **name:** empty
  
  #### beat
  
  Ch 11 the return (no cast): the two bags alone on the bench in the empty room. The bare steel where the tote stood sits at the frame centre, as a faint cleaner patch.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_empty_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/inspection_room/final_empty.png

## changes

Files changed: scenes/stages/inspection_room.py, inspection_room_set.py and inspection_room_mats.py. I used 12 renders: previews r1_* (all five cameras) and r2_tag / r2_two_shot, then the five finals at 1280x720, 64 spp. Before rendering I checked framing and occlusion with ray-cast and projection scripts that build the scene but do not render (in the scratchpad's ir/ folder).

P1, bag values. I did not follow the reviewer's numbers here. I measured the textures over the bags' surfaces: the suitcase and the duffel already have a linear albedo of about 0.03. What made them read light grey was the generated 0.5 dielectric specular sheen under the troffer. Setting val to 0.16 would only make a 0.005 void. Instead, a new mats.tune_prop() lowers the specular level (suitcase 0.2, duffels 0.22, tote 0.4, shoulder bag 0.35). The suitcase is set to sat 0.6, val 0.9, rough_add 0.15; the extra bags to val 0.55. The tote is turned toward orange (hue 0.545, sat 1.0, val 1.1). Result in the graded frames: the suitcase reads charcoal (front panel 21-22% in the wide), the duffel reads black, and the tote reads tan/cognac (graded hue 41) as the only warm hue.

P1, overhead. Exposure is -3.6. The bench steel is now rgb 0.48, roughness 0.26, smudge 0.2, aniso 0.8, with fingerprint clusters and wipe arcs. A 0.05 m AO contact darkening seats the bags. The bench top has its own material with the Ch 11 "ghost" patch. Camera: (0.05, -0.15, 5.3), lens 35, with no X offset. An X offset moves the reflection only about 8 cm and brings the right wall into frame. Raw clipping went from 4.9% to 0.9%; graded max is 251.

P2, cast. The two officers now differ:
- Officer A: 179 cm, lean. Moved to (-0.30, 0.62). He gestures with his right arm (52, -6, 32), fingers 42. The ray casts showed his left hand would be hidden behind the suitcase.
- Officer B: 171 cm, age 0.7, heavier, suit (0.24, 0.28, 0.36). Moved to (-0.10, 1.32), with a new behind() pose (hands behind the back).
- Dawn: moved to (0.15, -0.80) so she stays clear of the tote. Her arms are down with fingers at 40. In preview, clasp() gave an open, spread hand, so I dropped it.
- Poses now live in a POSES table, and each camera can override it.

P2, scanner. Its housing is 1.4 m tall, the officers' shoulder height. Anywhere behind them its top edge cuts their necks in the wide, so I moved it to (1.65, 1.99), right of the officers, at val 0.45. The scanner troffer moved over it to (1.2, 1.8) at k 0.04. The tray stack, gloves, junction box and floor line moved with it.

P2, wide. The reviewer's camera position (y = -2.3) is inside the front wall. I kept it and made the front wall, cove and rail a "wild wall": hidden from the camera only, per camera. Lens is 24, not 20: at 20 the cast sat in the middle fifth of a mostly empty frame. Dawn's feet clear the bottom by 57 px. The door gap light is 4. I added an 18 W cool fill panel under the ceiling that lights only diffuse surfaces. The lower-left floor reads at 11% graded.

P2, tag:
- Manila tag (0.34, 0.24, 0.12), roughness 0.85, with a fibre bump; tag ring (0.40, 0.30, 0.16).
- The twine is darker jute with a three-ply twist ridge driven by the curve's UVs and fuzz.
- The suitcase has a plain-weave bump at a 2 mm period. At 1.2 mm it did not show at 1280.
- The suitcase's pale texels are capped at gunmetal, so the Tripo zip pulls go dark.
- f/1.8, focused on a new tag_hole_focus empty at the eyelet. The camera is nudged forward and down, with the aim raised slightly.
- A 400 W raking light, 0.3 x 0.05 m, comes from the scanner troffer's side at 27 degrees. It is invisible to the haze and switched on for this camera only.
- Camera exposure is -3.9. At -2 and -3.2 the tag sat in AgX's highlight shoulder and went white.
- Officer A is cheated to (0.38, 0.58) with a head-down pose for this angle only.

P3:
- Two-shot: aim z is 1.24 and the scanner troffer is now out of frame. Screen glow is 5 with colour (0.6, 0.78, 0.95). All four bench edges are rolled (4 mm, 3 segments) and catch a line.
- Walls: grime noise halved, 9 mm joints a quarter darker, bump 0.4. The block coursing now reads in the two-shot and the empty frame.
- Haze: 0.004 down to 0.002. The render hook sets indirect clamp 8, filter glossy 0.6 and OIDN accurate/high.
- Floor: each tile varies by about 12% (cell snap plus white noise). There are a few wheel streaks (roughness +0.15, value -8%) and a grime band round the bench footprint.

P4, empty: aim (-0.05, 0, 0.92) puts the tote spot at the frame centre. The ghost patch, a cleaner and glossier rectangle where the tote stood, is switched on only for Ch 11.

Finals are at 64 spp as the task says, not the reviewer's 128.

## weaknesses

- Tag: the twine still reads pale grey, not brown jute. After the film grade the manila goes to neutral cream (raw hue 38, sat 0.11; graded sat about 0).
- Tag: the officer beyond is only a dark, unreadable mass at the top between the trolley tubes; no pale hand is visible. The zip pulls fill about the bottom 25% of the frame, not 15%. Officer A is cheated 0.7 m between the wide and the tag (a continuity cheat).
- Overhead: about 0.9% of raw pixels still clip to 255 in the troffer-reflection hot spot. The bench top mean is about 66%, brighter than the reviewer's 220/255 peak target.
- Wide: the suitcase front sits at about 22% graded, a little under the 25-35% target. The scanner housing reads as a plain grey cabinet; its detailed tunnel side faces the right wall. Officer B's outline touches A's shoulder.
- Empty: the scanner housing, cut by the right edge, is a pale block. The ghost patch where the tote stood is very subtle.
- Hands are still simple finger curls with no thumb control. The figures remain MakeHuman statues, and the two faces differ only through the macros (age, weight, muscle, proportions).
- There is some residual low-frequency mottling in the darkest wall areas at 64 spp. The two-shot's scanner monitor is now outside that frame; its glow shows only in the wide.
- The overhead and wide changes after round 1 (exposure -3.6, darker scanner) and the tag changes after round 2 (exposure -3.9, zip-pull colour cap) went straight to the finals without a preview, because the 12-render budget was used up.

## helper_issues

- noir-kit/props.py load() has no specular control. Generated dark fabrics (albedo about 0.03) read light grey because of the default 0.5 dielectric specular, not their colour, so lowering val cannot fix them. Worked around with tune_prop() in inspection_room_mats.py.
- noir-kit/cast.py person() exposes only the macros (gender, age, weight, muscle, proportions), so faces cannot be varied beyond those.
- noir-kit/rigged.py pose_figure curls only the four .01_master finger bones. Low values give a flat, spread hand and higher values a claw. Thumbs are not posed.
- The brief's xray-scanner row gives only its 1.45 m height. The prop is 2.23 m long with belt and console, and its housing is 1.4 m tall at shoulder height, which matters for blocking.
- The reviewer's wide camera position (y = -2.3) is inside the front wall box (y -2.32..-2.2). It is handled with a per-camera wild wall (visible_camera off) inside the module.
- setkit.render sets the adaptive threshold, denoiser on and bounces but not clamping or glossy filtering. These are set in the stage's render hook.
