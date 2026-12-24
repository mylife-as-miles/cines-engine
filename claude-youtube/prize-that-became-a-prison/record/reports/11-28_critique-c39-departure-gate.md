# critique:C39:departure_gate

*Helper report, 2026-11-28 02:53 UTC*

## scores

**composition:** 6.5

**lighting:** 6.5

**materials:** 6

**set_dressing:** 6

**grounding_scale:** 6.5

**cast:** 5.5

**story_read:** 6

**technical:** 7

**pro_level:** False

## verdict

Not at fern level yet. Mean 6.25, a small step up from round 7 (6.12). The gain is all in seated_called. Dawn no longer stares into the lens. Her face now turns about 30 degrees off axis to screen left, and her left hand has moved from her lap to the front of the aisle armrest. The case holds its place across the cut: from seated to seated_called its centre moves from about (695,490) to (686,468), which is just the 52 to 44 mm zoom about the frame centre. The beat still reads as a statue looking up at the ceiling, not a woman hearing her flight called. The head pitches up toward a speaker that sits on the ceiling 10 m away. The torso stays upright against the backrest, the feet do not move, and the left arm hangs nearly straight with the hand resting on the pad, not pushing on it. Wide and window are almost unchanged from the last round (803 and 1,269 pixels changed by more than 25 levels). They are sound in layout, and their graded peaks are 213 and 225, so nothing goes above 250. Their remaining faults: the blank gate panels look like grey cards, not lit screens. The curtain wall shows no reflection, so it does not read as glass. The aircraft is a matte toy. Dawn's bun is a flat spiral that reads from behind as a snail, an ear or a glyph. The empty seat beside her in seated and seated_called is a lit grey slab brighter than the rows behind (56-62 against 37). And in seated_called Dawn's head starts at x 375 on the 1280 frame, 2 px from the edge of the Chapter 4 title area (x 373; 560 on the 1920 frame), so the title would touch her face.

## answers

1) Do Dawn's eyeline and armrest brace make the boarding call read? Partly. The eyeline is fixed in one way: it now goes past the lens, about 29 degrees off axis to screen left, as round 7 asked. But brace_for_call aims the head at GATE_SPEAKER (9.6, 5.94, 3.894), a disc on the ceiling, so her chin lifts and her neck lengthens (the visible neck is clearly longer than in seated). The face is nearly 3/4 and tipped up toward the ceiling, and it reads as rapture, not alertness. People hearing a gate call look at the gate: the podium, the door and its sign. They do not look at the speaker. The brace does not read as one. The left arm hangs almost straight to the front end of the pad. The fingers drape over the end of the pad, the shoulder does not rise, the torso does not lean forward and the feet do not draw back, so nothing shows her weight moving toward standing. Her right hand still lies limp on her thigh. Without the PA sound the frame says "she looked up". With the sound it says "she heard something". It does not yet say "that is my flight".
2) Does the case stay in place across the cut? Yes. Seated and seated_called share the camera position, and the case's centre moves from about (695,490) to (686,468) on the 1280 frame. That is what the 52 to 44 mm zoom about (640,360) predicts (it gives 686,470). Its wheels, its contact shadow and its gap to her shoe are the same in both. In wide and window the case stands in the aisle at her left, which matches. Continuity holds.
3) Graded medians and peaks. Rec.601 luma gives 23.0 for wide and 25.0 for window (Rec.709 gives 22.7 and 24.9), about a level below your 24.0 and 25.2. Graded maxima are 213 and 225, so nothing is above 250. The raw PNGs do clip (36 pixels in wide, 518 in window, at the masts and taxi lights), but those are light sources, so that is acceptable. Wide has 8.9 % of pixels below 8, near the limit. The crush sits in the left column, 27-30 % in the top-left (sky above the aircraft) and the bottom-left (foreground seats), and 24 % in the bottom-right corner. The brief says not to crush window areas that carry the place.
4) The apron through the glass. It reads: the airliner nose-in, the engine, the wing, the baggage carts, the blue and green taxi lights in bokeh, the masts, the jet bridge. The window shot has the best composition in the stage. But the fuselage is one flat matte grey (about 56 graded, peak 188). No panel lines or door outlines read at this distance, and the floods give no specular sheen, so it reads as a model. The wing is a thick flat plank. The ground carts are untextured boxes. Above all, the glass itself does not exist on screen: no reflection of the lit pool, of Dawn or of the ceiling fittings. At night, with a lit interior, that reflection is how glass reads, and in the window shot it is a free storytelling image (her faint double over the aircraft).
5) The blank gate panels. They are blank, so there is nothing letter-like, which is good. But they do not glow. In wide the gate sign face measures 102 (peak 116), the podium screen 100, the floor-standing sign 78. That is the same value as the apron behind the glass (110) and the floor band (82). So they read as grey cards or whiteboards, not backlit panels. There is no visible pool on the podium top or the carpet in front of them. Two tiny specks to the right of the door sign (raw around x 1083-1132, y 93) read as stray dots.
6) The floor reflections. The carpet is correctly matte; the tile grid and the quarter-turned rib carry it, and there should be no mirror reflections on carpet. The stone strip along the glass shows a soft sheen in wide (82, peak 213), which is plausible. In window, the floor gets brighter toward the camera (55 near the case against 21 at the glass), the opposite of what a contre-jour silhouette needs. The eye drops to the bottom-centre floor instead of staying on her against the apron.

## fixes

- **priority:** 1
  
  **camera:** seated_called
  
  #### problem
  
  The head lifts toward the ceiling speaker 10 m away, so the beat reads as a skyward gaze, not hearing the boarding call.
  
  #### fix
  
  In departure_gate.py brace_for_call, aim the head at the gate door instead of GATE_SPEAKER: look = Vector((st.DOOR_X, st.WIN - 0.1, 1.9)) - (world @ head.head). That is about 4 degrees up and about 70 degrees to her right. Keep the neck turn (-6, -22) but add pitch 0 so the chin stays level, and cap head pitch at 8 degrees above level. Check from the seated camera that the face is a 3/4 with the near cheek toward the lens and the eye socket leading screen left, not tipped up.
- **priority:** 1
  
  **camera:** seated_called
  
  #### problem
  
  The brace is passive: straight arm, hand draped over the pad, upright torso, feet unchanged. Nothing says she is about to stand.
  
  #### fix
  
  In brace_for_call: rigged._turn(rig, 'chest', 9, -6) and pitch the spine forward about 5 degrees so the shoulders come 6-8 cm off the backrest. Move the hand target 4 cm back and 1 cm down (Vector((pad_x + 0.001, ROW_Y - 0.006, 0.667))) so the elbow bends 20-30 degrees with the elbow out to the side. Flatten the fingers onto the pad (f_* curls about 10, 6, 4) and extend the wrist 25-30 degrees so the heel of the hand presses. Draw both feet back 6-8 cm (shin_fk +10 degrees from the solved value, re-solved so the soles stay on the carpet). Lift her right hand off the thigh toward the case handle or the seat edge (forearm_fk.R forward +20). Make sure the 'called hand flag' still covers the new hand position.
- **priority:** 2
  
  **camera:** seated_called
  
  #### problem
  
  Dawn's head starts at x 375 on the 1280 frame, 2 px from the Chapter 4 title area (x 93-373, which is 140-560 on the 1920 frame).
  
  #### fix
  
  Pan the seated_called aim about 1.5 degrees to screen left so her head sits about 45-50 px further right (at least 60 px clear of x 373): CAMERAS['seated_called'] = dict(CAMERAS['seated'], lens=44, aim=(-1.14, 2.99, 0.62), beat='ch05'). Re-check that the case stays fully in frame and does not jump against the seated frame by more than about 40 px. Then confirm that the title area x 93-373, y 67-173 still measures plain (std under 6). Also tilt or crop out the dim ceiling soffit cut at the top edge (x 270-470, y 0-14).
- **priority:** 2
  
  **camera:** wide
  
  #### problem
  
  The gate sign, podium screens and floor sign measure 78-116 graded, the same as the apron, and look like grey cards with no spill.
  
  #### fix
  
  In departure_gate_mats.py raise the emitters: sign glow 1.6 to about 4.0, sign_mid 0.9 to about 2.6, screen_front 1.1 to about 2.6 (keep the falloff so the edges stay dimmer). Raise gate_sign_light 26 to about 60 W and fsign_glow 1.5 to about 6 W, and add a 0.5x0.3 m area light about 0.25 m in front of each podium screen at 5 W. That gives a visible cool pool on the podium top and the carpet. Target graded faces about 150-180 with bezels (sign_case) under 40, still under 250. Remove or dim the two specks to the right of the door sign (around x 1083-1132, y 93 on the 1280 frame).
- **priority:** 3
  
  **camera:** window
  
  #### problem
  
  Dawn's bun is a flat spiral coil that reads from behind as a snail shell, an ear or a glyph (letter-like), and with the hair at skin value the head reads bald.
  
  #### fix
  
  In dawn(), replace the 1.56-turn flat coil with a volumetric low bun: an ellipsoid about 0.075 x 0.05 x 0.055 m sitting 3.5-4 cm proud of the nape, plus a torus wrap (major radius 0.03, minor radius 0.012) twisted 20 degrees around it, with the existing ring-wave bump. Multiply the hair material's base colour by about 0.6 so the hairline separates from the stone skin. Check it in the window and wide frames at 1280: the back of the head must read as hair, with no spiral.
- **priority:** 3
  
  **camera:** window
  
  #### problem
  
  The curtain wall does not read as glass (no interior reflections at night), and the floor brightens toward the lens, against the silhouette.
  
  #### fix
  
  For the window camera only, raise the glass reflection (departure_gate_mats.glass refl 0.06 to about 0.11, or a per-camera Mix factor driver), so the lit pool and Dawn's back ghost faintly over the dark apron at about 10-15 % of the apron's value. Keep the rim and face-return lights' visible_glossy off so no rectangles appear. Darken the near floor by trimming the DIMS fittings to 0.4 in TRIMS['window'], or add a camera-invisible flag between them and the near carpet. Target the bottom-centre floor under 30 graded (now 55).
- **priority:** 4
  
  **camera:** seated
  
  #### problem
  
  The empty seat in the left foreground is a big lit grey slab (56-62 graded) brighter than the rows behind (37). It pulls the eye from Dawn and risks perforation moire on YouTube.
  
  #### fix
  
  Extend 'flag_near_seats' 0.6 m toward -X, or add a second flag over the seat unit left of hers, so that seat falls to about 30-35 graded with only its armrest catching an edge. Increase the perforation hole size or soften its bump on that unit (or reduce its contrast by 30 %) so the dot grid does not alias at 1080p.
- **priority:** 4
  
  **camera:** wide
  
  #### problem
  
  8.9 % of pixels are below 8, concentrated in the sky above the aircraft (27 %) and the foreground seats (30 %), crushing the window that carries the place.
  
  #### fix
  
  Raise the night sky dome emission and the distant city strip about 1.5x for the wide only (via _STATE / TRIMS), and add a faint cool area light behind the wide camera (about 8 W, spread 120) aimed at the front-left seat row, so those seats separate at about 12-18 graded. Target under 5 % of pixels below 8 without lifting the median above about 26.
- **priority:** 5
  
  **camera:** window
  
  #### problem
  
  The airliner reads as a matte model: uniform grey, no visible panel or door lines, no sheen from the floods, a plank wing.
  
  #### fix
  
  In departure_gate_mats.fuselage, raise the contrast of the door and panel seams (line darkness about 0.5x base, width 6-8 mm) and add roughness variation of 0.25-0.45 with Specular IOR Level 0.5, so the mast floods put a long soft highlight along the crown. In departure_gate_aircraft.py, taper the wing to a thin trailing edge (about 0.12 m at the root, falling to 0.04 m) with a bevel on the leading edge, and mate the jet-bridge cab visibly to the forward door. Give the baggage carts a slatted side and a dark tow bar.
