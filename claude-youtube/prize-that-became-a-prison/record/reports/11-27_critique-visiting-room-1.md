# critique:visiting_room#1

*Helper report, 2026-11-27 00:41 UTC*

## scores

**composition:** 6

**lighting:** 5

**materials:** 4

**set_dressing:** 4

**grounding_scale:** 6

**cast:** 5

**story_read:** 6

**technical:** 6

**pro_level:** False

## verdict

Not at fern level yet (mean 5.25). The glass shot is the strongest frame and comes closest: a good over-the-shoulder, Tim's ghost reflection between the two of them carries the chapter, and the armoured cord loops properly to the steel box. The wide has sound camera grammar: from the back and a little high, with the baffles leading in. But its brightest large area is not the cast. The spotlight-shaped scallops on the block wall above the glass average 173/255 in the raw frame, against 126 for Dawn's face. At least three fitting lenses burn near white (254, 244, 255), although the brief says only one booth's fittings burn. A fifth fitting is cut by the top edge of the frame. Hard elliptical scallops come from downlights, not caged linear fluorescents, so the light also reads as the wrong kind of fitting. 27% of the graded wide is pure black, which swallows the left wall and floor. The empty shot is the weakest. Both phones are the Tripo prop, and each one's cord hangs from the handset and ends in mid-air without reaching the box. The security glass, the subject of the whole chapter, does not read at all: no smudges, no reflection, no edge, so the pane looks like an open hatch. About 60% of the frame is flat grey slab and dark void, and the brightest pixel in the graded frame is 164, so nothing pops. Materials across the stage are untextured painted-CG grey: baffles and counters with no orange peel, no edge wear, no scuffs, no fixings, no grime. Dawn's "prison grey" reads as a black body-paint T-shirt with no collar, hem or weave. She does not read as older or worn. Her fingers rest on her temple over the handset instead of gripping it. Tim's required hand flat on the counter is visible in no frame, and from behind his head is a featureless bald egg. The inmates' side behind Dawn is an empty dark wall, so the far room says nothing about prison.

## fixes

- **priority:** 1
  
  **camera:** empty
  
  #### problem
  
  Both phones in the empty booth (and the phones on hooks in the other booths in the wide) are the Tripo visiting-phone prop. Its armoured cord hangs from the bottom of the handset and ends in mid-air, about 15 cm below the box, without going into it. In the frame where the phone is the subject, this is a clear prop error.
  
  #### fix
  
  In visiting_room.py booths(), replace st.phone_prop on booth EMPTY (both sides) with the same build as the occupied booth: st.phone_box(name, x_face, y, facing), then st.handset() placed on the box's cradle hook (handset vertical, mouthpiece down, earpiece in the cradle), then st.cord(name, exit_point, handset_cord_world, b_dir=(0,0,-1), sag=0.12). The cord should leave the box's ferrule, drop 10-15 cm in a U and rise into the mouthpiece strain relief. Do the same for every phone visible in the wide (booths 1, 2, 4 and 5), or at least shorten the prop's dangling cord mesh by deleting the loose verts below the handset and adding a curve_tube from the handset bottom into the box underside.
- **priority:** 2
  
  **camera:** empty
  
  #### problem
  
  The security glass is invisible. There are no prints, no reflection, no edge and no thickness, so the pane reads as an open hatch, and the frame loses the chapter's subject (the glass between them).
  
  #### fix
  
  Make the glass catch light. (a) Add a grazing area light on the visitors' side at the top of the empty booth's pane: size (0.9, 0.04), about 3 cm in front of the glass, aimed down the pane at about 80 degrees from its normal, spread 40, 15-30 W, glossy on and camera off, so the palm and forehead marks in smudge_zone light up as milky film. (b) For this camera only, raise security_glass refl from 0.035 to about 0.07 and film_gain from 2.6 to 4-5. (c) Put one bright thing in the reflection path: lower the camera to z 1.3 and tilt it up 3-4 degrees so the lit visitors' fitting fitv2 (or a dim emissive strip on the back wall behind the camera at about 2.0 m) reflects as a soft streak in the upper third of the pane. (d) Show the pane's cut edge: inset a 1.5 mm glass_edge strip at the frame rebate on the visible left and bottom edges, so the 20 mm thickness reads as a green-grey line.
- **priority:** 3
  
  **camera:** wide
  
  #### problem
  
  The lit island is the wall, not the cast. The spotlight-shaped scallops on the block wall above the glass (raw mean 173) are brighter than Dawn's face (126). Three or four fitting lenses near clipping pull the eye to the ceiling, the brief asks that only one booth's fittings burn, and the fifth fitting (x 930-1030) is cut by the top edge of the frame.
  
  #### fix
  
  In visiting_room_set.py, set LEVEL_V = [0, 0, 0, 1.0, 0, 0] and LEVEL_I = [0, 0.03, 0, 1.0, 0, 0] (or apply a 'wide' TRIMS entry that multiplies the other fitv/fiti by 0). Check that the lens glow (mt.glow and the To Min/To Max range) really scales with level: lenses at level 0.06-0.2 currently render at 244-254. Kill the scallops: widen fitv*_down spread from 100 to 150-160 and make it longer and thinner like a linear tube (size (L-0.05, 0.04)); move the fittings 0.25-0.35 m further from the partition (FIT_Y), or add a 6 cm deep enamel side lip on the partition side of the fitting body so the wall above the glass is cut off at the top. Aim for the wall above the occupied booth at about 0.6 times Dawn's face value. Then tilt the wide camera aim down about 0.08 m in z, or pan it, so the fifth fitting falls fully out of frame or fully into it.
- **priority:** 4
  
  **camera:** glass
  
  #### problem
  
  Dawn's 'prison grey' reads as a black, seamless body-paint T-shirt next to bare stone arms, and nothing in her reads as twelve years inside. Her fingers rest on her temple above the handset, so the handset floats in front of the palm without being gripped, earpiece at the temple and mouthpiece at the jaw.
  
  #### fix
  
  Lift the uniform's tint in the stage (multiply the garment by FABRIC_VALUE as per the brief) so it lands near 0.16-0.2 linear before grading: a clear mid-dark grey that still sits below the 0.5 stone. Add matt_cloth with bump 0.35 and a fine weave texture, so the fabric shows a weave and folds. If dawn_prison allows a long-sleeve top or a jacket with a collar, use it; a short-sleeve T-shirt reads as gym wear. For age and weariness, pose the chest about 6 degrees down and the shoulders slightly forward, with the head 4-5 degrees down. Re-solve phone_hand: lower the handset 3-4 cm so the earpiece covers the ear canal and the mouthpiece sits at the corner of the mouth; wrap the four fingers around the handle with _curl 55-70 degrees and the thumb on the inner face, so the hand holds the handset instead of touching the head.
- **priority:** 5
  
  **camera:** glass
  
  #### problem
  
  Tim's required hand flat on the counter appears in no frame, and his head (the large foreground mass in the glass shot) is a smooth bald egg with no hair, ear detail or collar, which reads as a mannequin blank rather than a 58-year-old man.
  
  #### fix
  
  Pose Tim's free (left) hand with rest_hand on the counter about 22-25 cm to the left of his body centre and 10-15 cm from the counter edge, fingers curled 14 degrees. Check that it shows in the wide (about x 700-740, y 470) and enters the lower right of the glass frame. Give Tim a sculpted short hair cap through sculpt_hair (receding, about 8 mm proud, value about 0.35 of the skin), and let the suit collar and shirt collar show at the bottom of his head in the glass shot, so the dark mass has a readable edge.
- **priority:** 6
  
  **camera:** all
  
  #### problem
  
  Materials read as untextured CG grey. The painted-steel baffles, counters, sills and frames are uniform, with no orange peel, no edge wear, no fixings and no grime. The counter is a clean flat slab, unlike a real visiting booth after years of elbows and keys.
  
  #### fix
  
  In visiting_room_mats.py, give the baffle and frame paint: an orange-peel bump (noise scale about 400, strength 0.04); edge wear driven by Pointiness or AO (bevel width about 3 mm) toward lighter bare steel at a mask of 0.1-0.15; a grime gradient over the bottom 25 cm (value times 0.8); and roughness varying 0.45-0.6. Add 6 mm pan-head screws along each baffle's frame flange every 0.3 m, and a 20 mm vertical seam where the baffle meets the counter. Give the counter top a laminate with fine scratches (wave or noise streaks along x), a worn darker patch 30x20 cm in front of each phone, a chipped bullnose edge and a steel nosing strip at the front, 2 mm proud.
- **priority:** 7
  
  **camera:** glass
  
  #### problem
  
  Tim's reflection in the glass is blotchy and mottled (denoiser speckle in the low-light reflection), and the inmates' side behind Dawn is an empty dark wall with one horizontal band, so the shot has no depth and says nothing about the prison.
  
  #### fix
  
  Render the glass camera at spp 128 or more, or reduce haze density on the inmates' side (the haze volume spans the whole room: split it, or set density 0 for this camera), so the reflection comes out clean. Raise bounce_Tim slightly and keep refl as it is, so the ghost is smooth rather than grainy. Dress the inmates' back wall about 2.5-3 m behind Dawn: a steel door with a small wired-glass vision panel glowing dim cool (glow_s about 2), a blank rules panel 0.6x0.8 m, and a CCTV dome high on the left. Keep everything soft at f/2.8 so it reads as an institution without competing with her face.
- **priority:** 8
  
  **camera:** empty
  
  #### problem
  
  The composition is about 60% flat grey slab and dark void. The far phone sits in shadow, though the brief has it in the light of the far side. Max graded value is 164, so there is no highlight anywhere and nothing draws the eye to the subject phone.
  
  #### fix
  
  Move the camera closer and lower: loc about (BX[EMPTY]-0.15, -1.0, 1.28), lens 40, aimed so the near phone fills the right third and the glass frame runs as a diagonal toward the left. Put a pool on the far phone: in TRIMS['empty'], add a narrow area light (0.3x0.1, 40-60 W, spread 70) over the inmates' counter 0.4 m above the far phone, so the far phone and the inmates' sill read at about 2x the visitors' side. Let fitv2 rake the near phone box from above (a small area light 0.2x0.05, 8-12 W, 0.4 m above it) so the steel box's top edge and the handset crown reach about 200/255 in the raw frame.
- **priority:** 9
  
  **camera:** wide
  
  #### problem
  
  27% of the graded wide frame is at or below 5/255. The left wall's block coursing, the bin at the left edge and the bottom-left floor are crushed to black, although the brief asks that the walls carrying the place stay readable in shadow.
  
  #### fix
  
  Give the left of the room a faint motivated source: turn fitback0 (at x -1.8) on at level 0.03-0.05 with its down spread 150, or raise vdoor_spill from 5 to 10 W, so the left wall's mortar lines sit around 12-18/255 after the grade. Alternatively, lift the shadow floor in the wide grade by about 0.01.
- **priority:** 10
  
  **camera:** wide
  
  #### problem
  
  Set dressing is sparse for an institution: only six booths, chairs and phones. Nothing on the visitors' side tells you it is a prison visiting room beyond the booths themselves (no rules panel, no seating number plates, no floor markings), and the far right booth's glass shows only a dark smear.
  
  #### fix
  
  Add restrained, text-free dressing. A blank laminated rules panel (0.5x0.7 m, matt off-white, 4 screws) on the block wall between booths 2 and 3, above the glass line at z 2.2. Yellow-grey floor tape lines (50 mm wide, matt, slightly worn) 0.3 m behind the chairs, marking a waiting line. A blank pictogram plate (no-phone symbol only, as a simple geometric icon, or leave it blank) above each phone box. A steel wall clock (no numerals, just tick marks) high on the left wall. Keep everything dark and out of the lit island.
