# build:visiting_room

*Helper report, 2026-11-26 20:45 UTC*

## cameras

- **name:** wide
  
  #### beat
  
  Ch 08 'What twelve years can take': the row of six visiting booths seen from the back of the visitors' room, a little high (20 mm). Only the fittings over one booth burn: Tim sits at its counter with the handset to his ear and Dawn faces him beyond the glass. The empty booths, chairs and phones on hooks fall off into the dark on either side.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/visiting_room/final_wide_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/visiting_room/final_wide.png
- **name:** glass
  
  #### beat
  
  Ch 08: over Tim's left shoulder (58 mm, f/2.8), through the security glass to Dawn in prison grey. She holds the handset to her ear, its armoured cord looping to the steel phone box on her baffle. Tim's faint reflection sits in the glass between her face and the soft back of his head. No tears, no hands on the glass.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/visiting_room/final_glass_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/visiting_room/final_glass.png
- **name:** empty
  
  #### beat
  
  Ch 08: an empty booth with the cast hidden. In focus on the right baffle, the visitors' phone with its handset hanging on the hook and its coiled cord. Across the glass, soft, the inmates' phone hangs on its own hook in the light of the far side. The counter and sill lead in from the bottom.
  
  **graded_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/visiting_room/final_empty_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/visiting_room/final_empty.png

## changes

New files, all my own; no shared helper was edited:
- scenes/stages/visiting_room.py (stage: cameras, cast, per-camera hook)
- scenes/stages/visiting_room_set.py (the set)
- scenes/stages/visiting_room_mats.py (materials)

SET, built in Python:
- Two rooms either side of a glazed partition, 7.2 m wide, ceiling 2.75 m. Visitors' side: vinyl tile floor. Inmates' side: painted concrete floor. Walls are painted block (pale emulsion over a satin blue-grey dado, mortar joints, scuffs, grime), with dark kick plates and a painted concrete soffit.
- Six booths at 1.0 m pitch. Each has:
  - a dark worn counter on each side, with a rounded nosing and a steel fascia, on a block knee wall;
  - 25 mm security glass in a painted steel frame: sill, head, a mullion at every division, glazing stops and tamper screws on both faces, green pane edges;
  - full-height dark blue-grey steel baffles with a rounded nosing, cap rail and kick;
  - fixed pedestal stools on the inmates' side and the visitor-chair prop on the visitors' side, set slightly askew.
- Phones: the visiting-phone prop (front is +X in the file) sits on each booth's right-hand baffle, on both sides. The occupied booth has phone boxes built to the prop's proportions, so the handsets can be in hand. Those have Python handsets and armoured cords with coil rings (a per-vertex 'along' attribute).
- A short caged fluorescent fitting over every counter on both sides: enamel body, glowing opal diffuser with darker ends, a wire cage that casts shadows, a down light and a faint up light, conduit and junction boxes. Only the occupied booth's fittings burn; the far left glows faintly.
- Practicals and dressing: steel doors with glowing wired-glass vision panels, light under the doors and a little spill, a caged numberless wall clock, louvred vents, CCTV domes, a bin.
- Light haze. Exposure: wide -1.85, glass -1.6, empty -1.75.

CAST (people.man('Tim', age=0.58, male_elegantsuit01, tone 0.09) and people.dawn_prison(), only finished, seated and posed):
- Seating, after departure_gate: legs to FK, thigh and shin solved so the seat meets the chair (found by ray cast) or the stool, and the soles meet the floor (+1 to +2 mm).
- Gazes are solved onto each other's eyes (0.5-0.6 deg error).
- Phone hand: the handset is placed against the ear found on the head mesh, angled down to the mouth. The hand closes on the handle diagonally, using a direct two-bone arm aim with the elbow pulled down and out. Which side of the hand bone is the palm was measured per hand.
- Counter hand: laid flat on the counter by measured iteration, after checkin_hall (fingers 16 deg curl).
- Each sits a little toward their own phone (Tim +8 cm, Dawn -12 cm). That puts his reflection beside her face in the glass shot instead of on it.
- Finishing, as inspection_room and checkin_hall do: garments made matt in their people.py colours, because the satin specular read as pale stone. Hair smoothed and darkened from 0.2 to 0.1, because the crown rendered brighter than the face and Tim read bald.
- A weak counter bounce light per face, not seen by the camera or in reflections.

HOOK on setkit.render, per camera:
- light trims: glass turns Tim's fitting down and his bounce up; empty lights its far side and dims the occupied booth;
- cast visibility;
- exposure;
- strength of the glass marks;
- denoiser settings.
- VISIT_ONLY=glass,empty limits `--cam all` to those cameras.

RENDERS: 12 used in all.
- Round 1: missing-looking clothes (they were rendering pale), a knit-beanie look on the hair, heavy crosshatch glass smudges.
- Round 2: fixed the cloth, hair and glass; darker baffles; reframed the empty camera.
- Final round 1, then final round 2: tighter light pools, darker hair, Tim's foreground head darkened in the glass shot, left end of the wide lifted.

No text, logos or labels anywhere, per the brief and a saved note in the user's memory (no on-screen labels).

## weaknesses

- empty: the glass barely reads. There is no visible reflection, and raising the marks for this camera (film gain 2.6) made no visible difference, so the pane looks like an open window. The inmates' stool sits below the sill line from any seated-to-standing eye height, so the far side shows only the counter, the phone and a dark wall. Large plain grey baffle faces make the frame quiet and a little flat.
- Tim's hand flat on the counter is posed (wrist fit 1 mm, fingertips +2 mm over the top), but the palm hovers about 9 mm above it. It is only visible small in the wide and is out of frame in the glass shot. Dawn's resting hand is out of frame in the glass shot.
- glass: Tim's foreground head is a large, soft dark-grey mass cut by the right edge (standard over-the-shoulder framing, but big). His reflection is faint and soft and could be missed on small screens.
- The handset grip was judged only at the glass shot's scale (fingers curled 62 deg on a diagonal handle); a close-up would need finger-by-finger work. Tim's chair and legs were not checked for intersection, but they are hidden behind the chair back in every camera.
- wide: the near-left corner, the far side wall above the left booths and the bottom-right corner fall nearly to black under the grade's vignette. The baffle lit beside Tim is a fairly plain pale panel. The visitors' door is just out of frame left.
- Only the occupied booth's fittings burn; the others are dark or a faint glow. This is a stylised lit island, not how a working visiting room would be lit.
- Dawn's statue eyes take uneven shading from the top light.

## helper_issues

- Building the cast (people.py -> cast/MPFB) purges unused data. Materials my set had created but not yet assigned (handset plastic, armoured cord) were deleted, and later use raised ReferenceError. Worked around with a hidden 'material_keeper' object that holds every set material.
- MakeHuman garments from people.py (male_elegantsuit01 at 0.09, female_casualsuit01 at 0.075) render as pale as the stone skin under a strong top light because of their satin or sheen specular. The courtroom and inspection_room stages hit the same problem. Fixed in-stage by making them matt. Cast-wide hair at HAIR 0.2 renders brighter than the face under top light, so Tim read bald; darkened in-stage to 0.1. people.py may want both fixes globally.
- rigged.pose_figure resets every bone, including legs switched to FK, so a seated pose must re-apply the legs after every call. Its arm model (forearm out = 0.6 x upper-arm out) could only reach a handset at the ear with 65-90 deg abduction or the elbow at shoulder height. I replaced it for the phone arms with a direct two-bone aim.
- The hand bone's X axis points out of the palm on the left hand and out of the back on the right hand (measured on both people). Any code that sets hand frames should check this per side.
- Blender 5.3 Curve has no use_uv_as_generated, so the cord's coil texture uses a computed mesh attribute.
- Render queue waits ran 6-23 minutes per round (shared lock).
