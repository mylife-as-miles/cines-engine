# critique:C53:home

*Helper report, 2026-11-28 12:58 UTC*

## scores

**composition:** 6

**lighting:** 5

**materials:** 5

**set_dressing:** 5

**grounding_scale:** 6

**cast:** 5

**story_read:** 5

**technical:** 6

**pro_level:** False

## verdict

The stage is still split in two. The cold dining frames (dining, dining_gene, chair, chair_gene) are near fern level. The new screen cameras are not, and tv is the weakest frame in the set.

tv reads as a grey card on a grey wall, not as a television in a family's room. The panel takes 64 % of the frame width with only 6 % keystone, so it is almost frontal. The panel is raw 143 against a raw wall of 63-74, about 1.2 stops apart (graded 123 against 50). Nothing in the frame is lit by it:
- "TV blank panel" is a 0.68-strength emitter with emission_sampling NONE, and no spill light exists.
- The wall is brightest at the lower left, away from the TV (raw 74 falling to 47 at the right), so it is lit by d_sky_end.
- Because the camera has framing="dining", it also inherits the dining haze (0.012) and trims. The haze lifts the 0.016 case to a bezel of 33-38 graded.
- The only neighbours are half a picture frame cut at x≈165, which reads as a second dark screen and shows a black overlap square at its corner, a candle stub cut by the bottom edge, and the corner wall as a dark band on the right.
With real hearing or NBC footage laid in, this becomes a picture-in-picture, not a scene.

kitchen_over is a sound over-the-shoulder. The screen clearly lights the hands, the palm rest, the rim of Dawn's neck and the side of the mug. But:
- The kitchen is missing: 23 % of the lower-right quadrant and 15 % of the upper-right grade below 8.
- The aluminium palm rest grades 161 against the screen's 190, so it competes with the screen.
- The hands are high-wristed claws hovering over the keys, the same fault the last critique named in the dining room.

For the insert job, both panels are flat in the raw (std 0.4 and 1.7) and the corner JSONs match the rendered edges to under a pixel, which is good. But both are pure emitters with no glass at all. The grade's vignette, not the render, darkens the right of the TV panel from 137 to 80. Inserts must therefore go into the raw plates before the grade, and both screens need a separate glass pass to look like glass.

Not pro yet. Make the TV light the room and place it in the room first.

## answers

1) How do the screens read in the room?

TV: it does not read in a room.
- The frame is the panel: 812 x 470 px, 64 % of the width, almost frontal (left edge 478 px tall against 448 on the right).
- It is not a light source. Panel to wall is raw 143 to 63-74 (graded 123 to about 50), only 1.2 stops.
- The wall's brightest area is at the bottom left, away from the TV (raw row 660 runs 74 to 53 left to right; the right gap is 49-54), so the light comes from d_sky_end and d_sky, not from the TV.
- "TV blank panel" in home_set.television() has emission_sampling NONE and no area light, so it lights nothing, and nothing in frame could show its light anyway.
- The neighbours make it worse: the picture frame cut at x 0-165 reads as a second dark screen, a candle stub is cut at x 108-132 by the bottom edge, and the x0 corner wall is a dark band (graded 14) at the right edge.
- The TV hangs 15 cm from the side wall, overlaps the sideboard's end by 12 cm and sits 18 cm from the picture. A wider angle will show it crammed into the corner.
- This shot also inherits the dining haze (HAZE['dining'] = 0.012) through framing="dining". That veil is why a 0.016 case grades 33-38.

Laptop: it reads well as the light source.
- The panel grades 190. The hands reach p95 177, the palm rest 161, the right rim of the neck is lit and the mug's inner side catches it, against a surround of 8-17.
- What it lacks is the room: the area above the lid averages 17 and the right of the lid 8. Only the mug and the envelope corner say "kitchen at night".
- The palm rest at 161 is the second-brightest shape and nearly matches the screen, which weakens the "one light" read.

2) How clearly do the bezels separate from the surroundings?

TV: the bezel separates, but softly.
- Profiles: wall 50-58, then a 3-4 px dark outline at 11-18 (the cabinet's side and its shadow), then the bezel at 33-38, then the panel at 111-123 in one pixel.
- The bezel is about 12 px at the sides, 8 px at the top and 20 px at the bottom. Bezel to wall is only about 1.4:1, so it reads as a grey frame on a blue-grey wall, not as a black TV.
- With the haze off and the room fill cut, the case would fall to about 12-18 and separate cleanly.
- The panel sits 2 mm proud of the cabinet face (panel at TV y, cabinet front at y-0.002). Real panels are recessed behind the bezel. It is invisible at this angle but will show in a wider one.

Laptop: clean on three sides, weak on the left.
- Bottom: panel 188, then bezel 11.
- Right: bezel 74-77 (a gloss reflection), lid edge 63-71, void 9.
- Top: void 27-28, dark line 13, bezel 37-48.
- Left: bezel 16-24 against a void of 12-14. The lid's left side disappears and only the screen's own edge defines it.

Both corner JSONs are accurate to under 1 px:
- TV: the top edge at x 700 is predicted at 98.7 and measured at 98-99; the left edge at y 330 is predicted at 321.7 and measured at 321-322.
- Laptop: the right edge at y 280 is predicted at 858.4 and measured at about 858.5; the bottom at x 650 is predicted at 416.9 and measured at about 417.

3) Is there room for a slow push with all four corners visible?

TV: yes, numerically.
- An 8 % push about the frame centre puts TR at (1173, 85), TL at (294, 72) and BL at (294, 588). All margins stay at 72 px or more, and the cabinet's outer edge stays in.
- The limit is the right edge, at about 29 %.
- It will read as a 2D zoom on a flat wall, though. The wall is at 1.80-1.94 m with nothing in front of it, and 8 % is a dolly of about 0.14 m with no parallax. The push needs a foreground layer.
- The panel is off centre (its centre is at 726,331). The grade's vignette (shoot.py, vignette=angle=PI/4.4) takes the flat raw 143 down to 137 at the centre, 106 at the left and 80 at the right edge. An insert laid on the graded frame will not match. Composite into the raw and regrade, or centre the TV.

Laptop: plenty of room.
- Corners span x 435-870 and y 136-442. An 8 % push leaves 118 px or more at the top, and they stay in up to about 60 %.
- There are two real problems.
  - (a) At 8 % the panel is about 450 px wide, too small for an email body to be read. Only a large subject line or a single highlighted phrase will read, so the email needs its own screen insert angle or a much longer push.
  - (b) Dawn's head and shoulder sit at about 0.3-0.5 m against the screen at 1.3 m. Depth parallax from a single still will tear at the neck and shoulder edge over the hands and keyboard. It needs a no-cast clean plate, or a real end frame.

4) Lead note, the insert job:
- Flat enough: yes. Raw std is 0.4 on the TV and 1.7 on the laptop.
- Dark enough: only for a replace composite. The TV panel is a mid grey of 143 and the laptop a near white of 205, which is wrong for an additive or screen composite.
- Glass reflection: there is none. Both are pure emission with zero specular, so nothing fights the insert, but nothing sells glass either. The insert will look like a sticker.
- Light source when lit: the laptop works. The TV does not, and its spill should match the average of the footage (a hearing room mid-grey, not white).
- The real NBC footage will carry NBC's peacock bug and chyrons. That is real media, not 3D text, but it touches DECISIONS' no-brand-marks line, so the lead should decide crop or keep before compositing.

## fixes

- **priority:** 1
  
  **camera:** tv
  
  #### problem
  
  The TV lights nothing, and the room around it is lit by other sources. The panel is only about 1.2 stops over the wall (raw 143 vs 63-74), so it cannot read as the room's light source.
  
  #### fix
  
  1. In home.py, generalise screen_light(scr) to screen_light(scr, size, energy, name) and call it for bpy.data.objects['television_screen'] with size (0.86, 0.48), energy about 25 W (tune it), colour (0.78, 0.86, 1.0), spread_deg 120 and visible_camera False. The panel faces +Y.
  2. Give CAMERAS['tv'] its own framing='tv', with TRIMS['tv'] = {'d_sky_end': 0.3, 'd_sky': 0.25, 'street': 0.3, 'street_side': 0.3} and HAZE['tv'] = 0.0. It currently inherits the dining trims and 0.012 haze.
  3. Targets on the graded frame: wall beside the TV at 18-25, case and bezel at 12-18, panel to wall at 4:1 or more. The sideboard top, brass candlesticks and the picture frame's lower member should be the brightest non-screen surfaces (60-90 on the faces turned to the TV).
- **priority:** 1
  
  **camera:** tv
  
  #### problem
  
  The frame is the panel with the room cropped away: a frontal grey card with a half picture frame (reads as a second screen), a cut candle stub and a dark corner band. A push on a flat wall at 1.9 m has no parallax and reads as a 2D zoom.
  
  #### fix
  
  1. Re-frame it as a shot inside the dining room: camera back and lower, angled about 25-30 degrees off the TV's normal, with a dark dining-chair back (one of DINING_CHAIRS, or a copy) soft in the near foreground at 0.6-0.9 m.
  2. Include the full sideboard end with both candlesticks catching the TV spill. Keep the picture either wholly in frame or wholly out.
  3. Start from about loc (2.6, -0.6, 1.25), aim (1.62, -2.245, 1.45), lens 35-40, f/4. Have frame_metadata check that all four corners are in_frame at both the start and the end of an 8 % dolly.
  4. Keep the current tight angle as a second camera, tv_insert, re-aimed so the panel centre sits within 20 px of (640, 360): aim about (1.64, st.TV[1], 1.57). That puts the vignette symmetric on the insert.
- **priority:** 2
  
  **camera:** tv, kitchen_over
  
  #### problem
  
  Both screens are pure emitters with no specular, so a composited insert will look like a sticker. The grade's vignette, applied after rendering, darkens the right of the TV panel from 137 to 80 while the raw is flat.
  
  #### fix
  
  1. Add a glass pass. With an env flag (e.g. HOME_SCREEN_OFF=1), set the 'TV blank panel' and 'screen' emission strength to 0 and give both panels a Principled surface: base (0.005, 0.005, 0.006), roughness 0.04-0.06, IOR 1.5, coat 0. Leave the spill lights on and render the same camera again to the same corners.
  2. Composite on the raw PNG: insert by corners, then add the glass pass inside the panel matte at about 30-60 %. Then run the A-fixed grade (scenes/regrade_frames.sh) so the vignette and grain fall on the insert too.
  3. Set the TV spill energy from the insert's mean luminance, about 0.35 for hearing footage, not a white panel.
- **priority:** 2
  
  **camera:** kitchen_over
  
  #### problem
  
  The hands are high-wristed hovering claws. The right hand's fingers stand splayed and near-vertical with the thumb up, and the left hand floats flat above the keys. Dawn is reading, not typing, and at 113-177 graded the hands are the brightest skin in frame.
  
  #### fix
  
  1. In home.py's kitchen pose (the arms_on_table / SOLVE block around lines 316-420), put the right hand on the trackpad: heel of the palm on the palm rest, index slightly extended, the other fingers curled 30-40 degrees at MCP and PIP. Rest the left heel on the palm rest left of the trackpad, fingers curled 25-30 degrees with the pads touching the home row and the thumb on the space bar.
  2. Wrist height above the deck should be 15-25 mm. Print it as the existing debug line does.
  3. Verify from both kitchen and kitchen_over, since they share Dawn.
- **priority:** 2
  
  **camera:** kitchen_over
  
  #### problem
  
  There is no kitchen behind the laptop: above the lid averages 17 graded, right of the lid 8, and 23 % of the lower-right quadrant grades below 8. The shot reads as a laptop in a black void.
  
  #### fix
  
  1. On the wall the camera faces (K y0 = -2.4, about 3.5 m away and defocused at f/3.5), add one practical shape: a half-open doorway with a thin vertical strip of warm hall light, either an emissive slit 0.04 x 1.9 m at strength about 0.6 or a dim area light raking the door edge. Place it so it lands in the frame's upper right, behind the lid's right edge.
  2. Target 25-45 graded for that shape, and lift the table top right of the laptop from 12 to 20-30 with the existing screen_spill or a small cool bounce.
  3. Keep it soft. It is context, not a second subject.
- **priority:** 3
  
  **camera:** kitchen_over
  
  #### problem
  
  The aluminium palm rest and trackpad grade 161 against the screen's 190. The deck reflects the screen and competes with it as a bright shape.
  
  #### fix
  
  Make the laptop space grey, a common, unbranded finish:
  1. In home_set.materials(), give 'alu' a base of about 0.18-0.22 and roughness of 0.4 or more on the deck.
  2. Darken 'trackpad' to a base of 0.12.
  3. Target the palm rest at 90-120 graded, so the screen is the single brightest shape and the hands are second.
- **priority:** 3
  
  **camera:** kitchen_over
  
  #### problem
  
  The email cannot be read at this size: about 420-450 px wide at 1280, even after an 8 % push. Dawn's head and shoulder at 0.3-0.5 m will tear in a depth-parallax push from one still.
  
  #### fix
  
  1. Add a camera kitchen_screen: a near-square-on insert over Dawn's right shoulder with the panel filling about 70 % of the frame width (lens 85, focus fx_screen, f/2.8). Keep the hands' tips soft at the bottom edge, and have it write its own corners JSON.
  2. For kitchen_over, also render a --nocast clean plate at the same camera, plus a Z/depth pass if shoot.py does not already write one, so the parallax push can fill what the moving shoulder reveals.
  3. Alternatively, render a real end frame with the camera dollied 0.09 m along its view axis.
- **priority:** 3
  
  **camera:** tv
  
  #### problem
  
  The picture frame shows a black square at its corner (about x 120-155, y 585-615). d_frameL/R (0.72 tall) overlap d_frameT/B (0.92 wide) in 5 x 5 cm blocks with coincident front faces. The TV panel also sits 2 mm proud of its cabinet.
  
  #### fix
  
  1. In home_set.dining(), make the L/R members 0.62 tall (fz plus or minus 0.31) so they butt between T and B, or mitre them. Check chair and chair_gene afterwards, which show the same picture.
  2. In television(), move the panel back to y + 0.003 behind the cabinet's front face (cabinet front at y - 0.002 + 0.006). This gives a real 3-4 mm recess, with the bezel lip shading the panel edge.
- **priority:** 4
  
  **camera:** kitchen
  
  #### problem
  
  kitchen.jpg dates from 27 November and is older than the code: the index finger points down at nothing and 30 % of its right third grades below 8. It will be cut against kitchen_over in the same coverage, and the hands will jump between angles.
  
  #### fix
  
  Re-render kitchen at 1280x720 with the current home.py after the hand re-pose (fix 4). Check that the mug, envelope, hands and laptop angle match kitchen_over at the cut.
- **priority:** 4
  
  **camera:** dining_family
  
  #### problem
  
  Gene's hands are still spread-finger claws flat on the table either side of his plate. Both men's blind-striped wall shadows are cold blue in a scene meant to read warm.
  
  #### fix
  
  1. Curl Gene's fingers 25-35 degrees. Rest one hand on the table edge and give the other a fork or the cup by his plate.
  2. For the family layout, lower street and street_side further (0.05) or light-link them away from the figures, so the end wall carries the warm pendant falloff instead of cool striped silhouettes.
