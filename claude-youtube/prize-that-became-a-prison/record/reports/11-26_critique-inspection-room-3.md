# critique:inspection_room#3

*Helper report, 2026-11-26 20:39 UTC*

## scores

**composition:** 6

**lighting:** 6

**materials:** 5.5

**set_dressing:** 6

**grounding_scale:** 6.5

**cast:** 4.5

**story_read:** 6

**technical:** 6.5

**pro_level:** False

## verdict

Round 3 is close, but it is not at a professional level yet. The best frames are empty and wide. Empty is a real Ch 11 image: a lit island on the steel, the light under the door, the whole scanner and conveyor in frame, and the bags at the right values. Wide is good establishing grammar. The cast still gives it away as amateur. In two_shot, Dawn's jacket and blouse render at the same value as her stone skin (raw crop), so from the front she reads as a nude mannequin with a modelled bust. That is the single worst problem in the set. The officers' caps read as pale stone pancakes. From overhead they are flat white discs like plates. In two_shot, Officer A's cap sits on the back of his crown. Overhead, Officer A's hand is a bright white mitt on the tote, 24% of the graded frame is crushed to pure black, and the 'open' extra bag reads closed, so the discovery beat is carried only by the handbags. The tag close-up has the right idea, but the card puckers radially round the eyelet like stretched cloth. It has dark gouge or mesh-tear marks at lower left, the grade turns it to near-white grey instead of manila, and the twine is a smooth tube. The charcoal case reads mid-grey here but black in the wide. The scanner is a plain grey box. Its monitor is a white card with no bezel and no spill, its curtain is flat panels, and in the wide its right half sinks into black. In two_shot the ceiling takes the top ~45% of the frame, and Officer A's open hand overlaps the bottom of the bright vision panel (a tangency). The officers' shoes are statue-grey, not black (wide, under the bench). Noise, fireflies and aliasing are clean. The tote grades to khaki or mustard, not cognac.

## fixes

- **priority:** 1
  
  **camera:** two_shot (also wide, overhead)
  
  #### problem
  
  Dawn's suit reads as bare stone skin from the front: in the raw two_shot the jacket and blouse are the same value as her face, with a modelled bust and no garment edge, so she reads as undressed. The tint in cloth() is evidently not landing on female_elegantsuit01, because the MIX lookup misses it or the garment's base colour is fed elsewhere.
  
  #### fix
  
  In inspection_room.dawn(), after cloth(), force the colour. For every material slot on Dawn_female_elegantsuit01, unlink Principled 'Base Color' and set it to (0.085, 0.08, 0.075). Keep roughness at 0.92 and Specular IOR Level at 0.04. Darken the blouse_v rgb to (0.16, 0.155, 0.145). Then print each slot's resolved base colour, and check in a 960x540 two_shot test that the jacket's mean value is no more than 45% of her face's. Add real lapel edges (hem_thickness 0.008 on the front opening) and two 12 mm dark buttons, so the front reads as a jacket.
- **priority:** 1
  
  **camera:** overhead, two_shot, wide
  
  #### problem
  
  The officers' caps read as pale stone. Seen from straight down they are flat light discs like dinner plates. In two_shot Officer A's cap sits back on the crown like a pancake, and Officer B's cap merges with the dark ceiling.
  
  #### fix
  
  Give the peaked-cap material navy cloth: crown base (0.025, 0.032, 0.06), roughness 0.75, Specular IOR Level 0.1. Make the peak a separate material, black (0.01, 0.01, 0.012), roughness 0.3. Seat the cap: rotate it forward about 12-15 deg on its local X, lower it 1.5-2 cm and move it 1 cm forward, so the peak shades the brow and the band touches the forehead above the ears. From overhead the crown should then read as a dark navy oval with a visible black peak.
- **priority:** 2
  
  **camera:** overhead
  
  #### problem
  
  The discovery beat is weak. The 'open' extra bag reads closed, Officer A's right hand is a glowing white mitt (the brightest thing on the bench), and 24% of the graded frame sits at 0-3/255, so the floor round the bench, Dawn's legs and the operator crush.
  
  #### fix
  
  Swap in extra-bag-open with its zip mouth turned to the lens and the zip parted 8-10 cm (scale the opening's verts, or a lattice on the top panel). Put a slightly lighter lining (0.10 grey) visible inside, so the opening reads as a dark slot with a lit lip. For the hands from overhead, call hands_stone(value=0.22) for this beat, or light-link the troffer's area light to exclude a 'hands' collection and give them a 0.5x copy. Lift the overhead floor: cut the grade's vignette strength for this camera by about 40%, or add a 6-10 W area light, 2 m square, linked to the floor only, so the tile 1.5 m from the bench sits at roughly 6-10% value, not 0.
- **priority:** 2
  
  **camera:** tag
  
  #### problem
  
  The tag looks like crumpled fabric, not card stock. It has radial puckers round the eyelet, a soft melted lower edge, and dark gouge/tear artefacts at lower left (raw, around x 630-720, y 510-560). The raw cream colour grades to near-white grey, and it is the brightest thing in the frame. The twine is a smooth white tube. The charcoal case reads mid-grey, which breaks continuity with the wide, where it is black.
  
  #### fix
  
  Remove the eyelet pucker and displacement and rebuild the tag as a flat 0.35 mm solidified card. Give it one soft bend (Simple Deform BEND 10-15 deg about its short axis, two-thirds of the way down), one dog-eared corner and a fine paper-fibre bump (noise scale 2000, strength 0.05). Delete whatever produces the gouges: check for flipped normals or a displace texture hole. Manila albedo (0.50, 0.40, 0.26), roughness 0.9, so after the cool grade it stays buff, not white. Make the twine a 0.9 mm two-ply twist (curve bevel with an offset profile, or a wave-texture bump along the length) in warm jute (0.42, 0.34, 0.22), with sparse 0.3-1 mm fibre hairs. Drop the camera exposure from -3.5 to about -4.1, or dim the raking light about 35%, so the case reads charcoal.
- **priority:** 3
  
  **camera:** wide, empty, overhead
  
  #### problem
  
  The X-ray scanner is an undetailed grey box. The monitor is a white card with no bezel and no light spill, the tunnel curtain is flat vertical panels, and in the wide the right half and side vanish into black. Three unexplained pale boxes on the right wall pull the eye.
  
  #### fix
  
  Bevel the housing's edges at 2 cm. Add side access-panel seams (2 mm grooves) and a kick plate. Replace the curtain with 9-10 separate 4 mm lead-rubber strips (0.02 grey, roughness 0.6) with 3 mm gaps and slight random X rotation (+/-3 deg). Make the monitor a 3 cm dark bezel (0.03) around a recessed face emitting cool grey at strength 0.8-1.2, on a short arm, with an 8-12 W area light 15 cm in front aimed at the scanner top. Add a small operator console (a slanted keyboard plinth) on the near side. Add a weak 10-15 W area light or a green status lamp at the exit end, so the scanner's silhouette and right side hold at about 8-12% value. Darken the three right-wall boxes to the wall's value, or remove them.
- **priority:** 3
  
  **camera:** two_shot
  
  #### problem
  
  Framing: the ceiling grid fills about 45% of the frame, so the people sit low and Dawn is cut at the thighs. Officer A's open palm overlaps the bottom of the bright vision panel (a tangency), and the operator's behind-back hand pokes out splayed and white at frame right.
  
  #### fix
  
  Lower the aim from z 1.82 to about 1.62 (or lift the camera to z 1.35), keeping the whole troffer in frame, so the ceiling takes at most about 30%. Move the duffel_hover target 8-10 cm toward the bench and 5 cm down, or slide the camera 10 cm in Y, so the palm sits in clear wall below the panel with at least 3 cm of separation. For OfficerB in ch00 set fingers 55 and tuck the 'behind' wrists 5 cm closer to the spine, so no hand breaks his silhouette.
- **priority:** 4
  
  **camera:** wide
  
  #### problem
  
  Officer A's 'palm-up' gesture reads palm-down and splayed, as if he is pressing on the duffel. The operator's shoes visible under the bench are statue-grey, not black.
  
  #### fix
  
  Supinate the forearm a further 40-60 deg so the palm faces up, with fingers curled 20-25 deg and the thumb slightly out. Raise the hand to about 8 cm above the duffel's top surface and keep the elbow bent 25-35 deg away from the body. Set both officers' shoe material to black leather (0.015, 0.015, 0.017), roughness 0.35.
- **priority:** 4
  
  **camera:** wide, overhead, two_shot
  
  #### problem
  
  The cognac tote grades to pale khaki or mustard, not cognac leather. In overhead it reads yellow beside a near-white hand.
  
  #### fix
  
  Shift the tote's hue about -0.02 back toward red-brown and lower val about 15% (more saturation, +0.1). Check that the graded frame shows a mid-dark tan-brown (graded sRGB roughly 120/85/55), not beige. Add a slightly darker edge-paint line on the handles and seams (an AO-driven 0.7x darken).
- **priority:** 5
  
  **camera:** overhead
  
  **problem:** Seen straight down, the bench top shows horizontal light streaks round the tote that read as wood grain on steel.
  
  #### fix
  
  Cut the brushed-steel streak contrast on the bench top by about half (lower the wave/noise texture's ColorRamp spread or the anisotropy to about 0.3), and add a faint large-scale smudge/wipe roughness variation instead.
