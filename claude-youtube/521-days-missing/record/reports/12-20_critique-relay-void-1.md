# critique:relay_void#1

*Helper report, 2026-12-20 19:06 UTC*

## scores

**composition:** 5

**lighting:** 6

**materials:** 5

**set_dressing:** 6

**grounding_scale:** 7

**cast:** 7

**story_read:** 5

**technical:** 7

## rule_violations



**pro_level:** False

## verdict

No hard-rule breaches: no people, no text or logos, no red, and amber only on the phone and the line. The close shots are the strongest part. The headset close is near pro: real leather cups, a boom and cord lying on the floor, scuffed hardboard. The handset close also works. The stage fails on its one job, the signal. The girl's phone, which starts the whole chain, reads in every frame as a matt tan card or coaster. It has no bezel, no glow and no amber spill, because the grade turns raw (191,152,112) into a grey-brown (112,102,94). The line reads as a beige dowel or tape stuck to the floor, not as light. The four line_* wides are toy-like: 35 mm from 2.5 m and 0.55 m up, so four tiny objects sit in a thin band across the middle of a mostly empty frame. Pool 1 is cut by the left edge. The laptop faces away, so in 1111 and 1101 the FBI pool's lit screen cannot be seen at all, only its spot. In the laptop close the screen is a flat paper-grey lightbox rather than a cold glow, and the base's front-right corner touches the frame edge. Lighting craft is decent: soft pool falloff and haze columns, no clipping, no fireflies. The haze columns have hard vertical edges like curtains, and a faint horizon where the floor ends crosses every wide. Also note that word_positions.json plans the words GIRL / OTHER PLAYER / PARENT / FBI under the pools. Check that this does not become an on-screen label, which the author has banned. Critique saved to /home/user/cines-engine/claude-youtube/521-days-missing/scenes/agent_loop/reports/relay_void.critique1.json.

## fixes

- **priority:** 1
  
  **camera:** line_1000,line_1100,line_1110,line_1111,line_1101,headset
  
  #### problem
  
  The phone does not read as a phone with a lit amber screen. It reads as a flat tan card, and the grade turns its colour to grey-brown. This is the origin of the chain and the least legible object in the set.
  
  #### fix
  
  In relay_void_props.PHONE, shrink the display to give it a real black bezel: disp_w 0.064, disp_l 0.136, offset 3 mm toward the top. Saturate relay_void_set.AMBER for emission to about (1.0, 0.30, 0.02). Raise the phone's screen_strength from 4.5 to 14-18 (relay_void.py line ~218) and phone_light_w from 2.2 to about 8 W, so a warm halo spreads about 10-15 cm on the floor round the phone and catches the haze above it. Give the phone frame a thin satin metal rim (metallic 0.8, roughness 0.35). Target: on the graded frame, the screen centre has R minus B of 70 or more and is the brightest warm thing in the line wide.
- **priority:** 1
  
  **camera:** line_1100,line_1110,line_1111,line_1101,headset,handset
  
  #### problem
  
  The amber line reads as a beige dowel or tape on the floor, not as light. Its spill band is invisible in the wides, and the grade leaves it nearly unsaturated.
  
  #### fix
  
  In relay_void_set.bead, raise line_strength from 7 to 20-25 with the saturated AMBER. In relay_void.py, raise GLOW_W from 0.6 to about 2.5 W/m so a warm band 3-4 cm wide shows on the floor on both sides. Raise KICK_W from 0.10 to 0.3 so each object it reaches takes a visible amber edge. Keep the strip's base colour near black. Check on the graded line_1111 that the line is clearly orange (S over 0.5), not tan.
- **priority:** 1
  
  **camera:** line_1000,line_1100,line_1110,line_1111,line_1101
  
  #### problem
  
  The wide looks like a toy diorama: 35 mm from 2.5 m and 0.55 m up. The objects are 40-80 px, the upper 40% and the bottom 25% of the frame are empty, and pool 1 is cut by the left frame edge.
  
  #### fix
  
  Change LINE to a low, close, longer-lens view up the diagonal with the phone as a large foreground subject. Try loc (-0.75, -1.15, 0.24), aim (1.9, 0.15, 0.05), lens 50, fstop 4. The phone's pool should sit fully inside the lower-left third, the laptop at about 2/3 width on the upper third line, and the pools overlapping in depth so there is no empty top band. Keep the framing identical for all five masks and regenerate word_positions.json.
- **priority:** 2
  
  **camera:** line_1111,line_1101
  
  #### problem
  
  The laptop faces away from the line camera, so the FBI pool's lit state shows only as a spot on the back of a black lid. The cold screen glow is invisible.
  
  #### fix
  
  Turn LAPTOP_AT so the line camera sees the screen three-quarter or edge-on, about 140-150 deg instead of 185, and re-aim the laptop camera to match. Alternatively keep 185 but raise laptop_light from 15 to about 40 W with spread 120 deg, so a cold blue-white wash spills round the lid onto the floor and deck and the lid's back edges get a cold rim. Target: in 1111 the laptop pool shows a cold glow distinct from the grey spot, and in 1101 it is the only cold-lit point beyond the break.
- **priority:** 2
  
  **camera:** laptop
  
  #### problem
  
  The screen is a uniform paper-grey lightbox (graded about 205), not a cold glow. The base's front-right corner touches the right frame edge. The base front lip looks misfitted, with a step and crease at the front-right corner.
  
  #### fix
  
  Set LAPTOP_GLOW to 2.6-3.0. In st.screen, deepen the edge falloff (maprange 1.0 to 0.72 instead of 0.9) and tint SCREEN_COLD to about (0.70, 0.83, 1.0), with the deck and keys picking up the cool spill. Reframe so the whole base is inside frame with about 40 px to spare: aim about (3.06, 0.02, 0.08) or lens 35. Check the prop's lower shell against the deck at the front edge and close or bevel the gap.
- **priority:** 3
  
  **camera:** handset
  
  #### problem
  
  The cordless handset reads as a TV remote or walkie-talkie: a straight pill with an antenna knob. In 1110, the unlit segment toward the laptop runs into the bottom-right corner as a hard black stick cut by the frame.
  
  #### fix
  
  In handset_body, make it a household cordless phone: length about 0.155 m, a slight 4-6 deg banana curve, an earpiece end about 8 mm wider than the mouthpiece end, a short 8 mm stub antenna or none, a faint battery-door seam, and keep the grille slots. Move the handset camera about 0.15 m to +y, or aim a little left, so the dark segment leaves the frame low-centre rather than slicing the corner.
- **priority:** 3
  
  **camera:** line_1000,line_1100,line_1110,line_1111,line_1101
  
  #### problem
  
  The haze columns end in hard vertical edges that look like hanging curtains. A faint horizontal edge where the floor ends runs across every wide at y of about 240.
  
  #### fix
  
  In haze_cone, widen r_top from 0.05 to about 0.25 and fade density with height (gradient from 1.0 at the floor to 0.3 at the lamp) so the columns feather out. Add a very low global volume (density about 0.0015). Extend stage_floor to at least 25 m or fade its sheen to the void colour before the edge, so no horizon line shows.
- **priority:** 4
  
  **camera:** headset
  
  #### problem
  
  The best frame, but the out-of-focus phone behind reads as a tan card, and the line ends in a squared tan stub under the left cup.
  
  #### fix
  
  After fixes 1 and 2, re-check that the phone's amber glow shows as a soft bokeh blob. Give the line's arriving end the same rounded, slightly brighter kick tip as the far end so it reads as light reaching the headset.
