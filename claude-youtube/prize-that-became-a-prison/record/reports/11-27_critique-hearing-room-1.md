# critique:hearing_room#1

*Helper report, 2026-11-27 00:38 UTC*

## scores

**composition:** 5.5

**lighting:** 4.5

**materials:** 4.5

**set_dressing:** 5

**grounding_scale:** 5.5

**cast:** 4

**story_read:** 6

**technical:** 5

**pro_level:** False

## verdict

Not at fern level yet. The wide works as a concept: one small figure in the only pool of light, facing two tiers of empty chairs. It is the strongest frame and it carries the beat. The dais frame is the second strongest: leather chairs and the pleated, grazed drape are the best materials in the set. The rest falls short of the reference films. (1) HANDS is unusable as delivered. Graded mean luminance is 73 against 13-26 for the other three frames. The 'charcoal' suit renders pale grey (sleeve about 110-125 graded, skin about 195, while the same suit in WITNESS is about 40), which breaks continuity. The two hands interpenetrate: the left hand's fingers pass through the right hand's fingers. The felt is a saturated flat blue plane. (2) WITNESS: the hands are not folded. Both lie splayed on the paper and the right one is a raised claw, the exact 'hovering/splayed' fault in the brief's lessons. Tim reads as an androgynous 25-year-old with a ribbed swim-cap hairpiece, not a man of 55. Shirt, tie and jacket share one value, so he looks like he wears a black shirt. The foreground holds a big flat grey nameplate slab cut by the bottom edge, and a black opaque 'water glass' (a shot glass on a cut-off black block) also cut by the bottom edge. The microphone stands about 0.5 m to his side instead of in front of his mouth. The background statue is a looming ghost head beside the mic head (the tangency makes it read as horror, not as public). (3) WIDE: 49% of pixels are at or below 3/255 after the grade. The left third and the whole foreground are dead black, the side walls and wainscot that would tell the room do not read, and the room is a void beyond the dais. The two broadcast lights are bare white grid tiles floating in the black, aimed at the lens, with no visible yoke or bar. An unexplained small bright square sits at left (x~145, y~297). The two 'still statues' are invisible at normal viewing. (4) DAIS: the walnut is warm-ish in the raw (about 52/47/43) but the grade turns it into flat grey cardboard with only faint grain. The lower fascia panels are lit as evenly as the chairs, so the bottom 35% of the frame is a flat grey slab with no falloff. The curve barely reads, and the right third is black. The 'low angle' sits roughly at seated eye height. Thin bright hairlines appear on the drape's pleat crests in WIDE and DAIS. Microphones are small and identical. The set is restrained and correctly free of text and emblems, but dressing is thin for a hearing room: there is no press table, no staff seats or side tables, and the timer box is barely visible. Paper is one weightless sheet. In short: the wide is about 6.5, dais about 5.5, witness about 4.5, hands about 3.

## fixes

- **priority:** 1
  
  **camera:** hands
  
  #### problem
  
  The frame is overexposed by about 1.5 stops against the stage (graded mean 73 against 13-26 for the others; paper about 200). The charcoal suit sleeve reads pale grey (about 115 graded) next to skin about 195, while the same suit reads about 40 in WITNESS. This breaks continuity.
  
  #### fix
  
  Re-render with the TRIMS already written (tv_key_light 0.3, tv_fill_light 0.3, dl_table_spot 0.4) and add an extra -1.0 EV for this camera, either per camera in apply_camera via sc.view_settings.exposure = EXPOSURE - 1.0 or by trimming dl_table to 0.35. Target graded: paper peak 150-170, sleeve 30-45, felt 15-25 and nearly unsaturated, mean 25-35. Check that the sleeve is clearly darker than the hand. If it still lifts, set the jacket material's Specular IOR Level to 0.2 and Roughness to 0.85, which stops the soft overhead key from greying it.
- **priority:** 1
  
  **camera:** hands, witness
  
  #### problem
  
  The hands are not folded. In HANDS the left hand's fingers interpenetrate the right hand's. In WITNESS both hands lie splayed with the fingers spread, and the right hand is lifted as a claw on its fingertips (the lesson the brief calls out explicitly).
  
  #### fix
  
  In hands_folded(), lay the right hand flat on the papers (rest_on R = TOP + 0.003 is fine) and put the left hand over the right hand's BACK rather than its fingers: shift the L wrist target about 3 cm toward the R wrist and raise rest_on L to TOP + 0.035. Set the fingers curl to about 15-20 degrees (the current 'fingers': 40 curls them into claws) and give the thumbs 10 degrees. After solving, run a distance check of the L hand's vertices against the R hand's mesh (BVHTree.FromObject); if any vertex lies inside, raise wrist.z on L in 3 mm steps. Verify from both the witness and hands cameras.
- **priority:** 1
  
  **camera:** wide
  
  #### problem
  
  49% of the graded frame is at or below 3/255. The left third and the public rows are dead black, the walnut wainscot, pilasters and side walls never read, so the room is a void. The two seated statues cannot be seen.
  
  #### fix
  
  Light the room with its own practicals instead of fill. Turn on the existing wall sconces on both side walls at roughly 15-25 W point lights each, with a 0.15 m radius, warm-neutral (1.0, 0.92, 0.82), so each throws a scallop onto the plaster above the wainscot. Raise dl_pub_-2.4_-4.8 and dl_pub_2.4_-4.8 to about 160 W with size_deg 60, so the two statues each sit in a faint cone (target their heads at about 25-35 graded). Add an aisle-floor graze. Lift the grade's black point for this stage by about 0.02 so the shadow floor sits at 6-10/255 rather than 0. Target: under 20% of pixels at or below 3.
- **priority:** 2
  
  **camera:** witness
  
  #### problem
  
  There is a flat grey nameplate slab in the foreground, cut by the bottom edge. The 'water glass' is an opaque black tumbler on a black block, also cut. Both are the 'big flat slab in the foreground' and 'cut at the frame edge' faults.
  
  #### fix
  
  Move the nameplate holder 0.25 m toward Tim's right (+x in his frame) so it sits whole in the lower right third with 5% headroom from the bottom edge, or drop it from this camera. Give the plate the walnut_h material with a 3 mm bevel, at a value of about 0.05, not mid grey. For the tumbler: Principled with Transmission 1.0, IOR 1.5, Roughness 0.02, base white, plus an inner water volume at IOR 1.33 filled to 60%, standing on a felt coaster or directly on the cloth. Move it so the whole glass and its contact shadow are in frame, or move it out entirely. Raise the witness camera by 0.1 m or tilt it 2 degrees down so nothing is cut.
- **priority:** 2
  
  **camera:** witness, wide
  
  #### problem
  
  Tim does not read as a 55-year-old father. The face is young and androgynous, the hair is a ribbed cap, and shirt, tie and jacket share one value (a black-shirt look). The mic sits beside him, not in front of his mouth, so he is not 'speaking into the microphone'.
  
  #### fix
  
  Use people.man's age parameter at about 0.65-0.7 and weight about 0.6 for a heavier jaw and neck, and the short sculpted hair with a less regular groove pattern (or smooth it with Subdivision plus a noise bump at 0.002 m). Tint the shirt pale (0.55, 0.57, 0.6) × FABRIC_VALUE and keep the tie at 0.06, so the V of the collar separates from the jacket. Move the gooseneck mic to his front-left, base about 0.25 m from the table edge and 0.12 m off his centre line, with the head angled to about 0.3 m from his mouth. Head pose: chin up 5 degrees toward the dais, eyes aimed about 15 degrees above the lens.
- **priority:** 2
  
  **camera:** witness
  
  #### problem
  
  The background statue's head floats just beside the mic head (a tangency). In the graded frame only its lit face survives, so it reads as a ghost looming over Tim's shoulder.
  
  #### fix
  
  Move that Public figure one seat further from the witness camera's axis (about 1.2 m along x) so its head clears the mic by at least 80 px. Either light its whole body with the dl_pub can, so it reads as a seated person (torso about 15-20 graded), or drop it to complete darkness. Do not leave a lone half-lit face.
- **priority:** 3
  
  **camera:** dais, wide
  
  #### problem
  
  The walnut fascia reads as flat grey MDF after the grade (raw about 52/47/43, graded about 40/44/45). In DAIS the lower panels get the same light as the chairs, leaving the bottom third a flat grey slab with no falloff.
  
  #### fix
  
  In materials(), darken walnut to about (0.035, 0.02, 0.011), raise veneer contrast to 0.55 and use coat 0.5 with coat_roughness 0.15. This gives the panels a dark lacquer with a grazing highlight on the bevels instead of grey. Narrow the tier cans dl_t0_* to size_deg 32 with blend 0.5 and aim them at the desk tops (z about zd), so the fascia falls off from the cap down to the floor rail: cap about 60 graded, bottom rail 10-15. Optionally add a faint rim along the caps.
- **priority:** 3
  
  **camera:** dais
  
  #### problem
  
  The 'low angle' is near seated eye height, the curve hardly reads, the right third is black, and the lower panels fill the frame.
  
  #### fix
  
  Lower the camera to z 0.55-0.65, move it 0.6 m further left (x about -1.65) and aim at (1.0, 5.4, 2.3) with lens 28. The fascia then sweeps away in a visible arc from the left foreground and the upper tier and drape take the upper half. Lose the black right third by bringing the dais end and its endcap into frame, or let the curve exit right.
- **priority:** 3
  
  **camera:** wide
  
  #### problem
  
  The broadcast lights are bare white grid squares floating in the dark, facing the lens, with no fitting or bar visible. An unexplained small bright square sits at left (about x 145, y 297).
  
  #### fix
  
  Build each tv_light as a fixture: a 0.6 × 0.45 m black housing about 0.12 m deep with barn doors, a yoke and a 0.5 m pipe drop to a visible black ceiling bar, all bevelled. Tilt it so its emissive face points at the witness table, not the camera, so the lens sees housing and edge glow rather than a lit white face. Keep the emissive face visibility to camera on but its strength at about 3-5 so it reads at about 200 graded, not 255. Identify the small square at left: either remove it, or make it a blank door-exit pictogram box with a visible frame and a spill light under it.
- **priority:** 4
  
  **camera:** hands, witness
  
  #### problem
  
  Paper is one weightless sheet with no thickness. The felt is a flat CG plane with no weave and no fall at the edge. The table reads as a blue slab.
  
  #### fix
  
  Stack 3-4 sheets of 0.1 mm thickness with 2-6 mm offsets and 1-3 degree rotations, each with a slight curl (Simple Deform bend 2-4 degrees). Make the paper warm off-white (0.78, 0.76, 0.7), roughness 0.85, with a faint fibre noise bump at 0.0003 m. For the felt: add a Sheen of 0.4 tinted pale blue, a Voronoi or noise bump at scale 800 and strength 0.08 for the nap, and drop its saturation about 30% (base about (0.02, 0.026, 0.045)) so the grade does not leave a saturated blue sheet. Round the cloth's top edge over with a visible 15-20 mm radius.
- **priority:** 4
  
  **camera:** wide, dais
  
  #### problem
  
  Thin bright hairlines run on the drape's pleat crests, on the upper-left of the drape in WIDE and along the top of the drape in DAIS. The washer catches the sharp crests as specular lines.
  
  #### fix
  
  Set the velour material's Specular IOR Level to about 0.15 and Roughness to 0.9 (or use sheen only). Add a Subdivision level and smooth the pleat crests, or widen the washer's spread so it grazes without catching every crest. Check at 1280 that no single-pixel vertical lines remain.
- **priority:** 5
  
  **camera:** wide
  
  **problem:** The set dressing is thin for a hearing room and only the dais tells the place.
  
  #### fix
  
  Add a low press or staff table at the side of the well with two dark chairs and a closed laptop or blank folders, a clerk's desk below the lower tier centre, and a camera tripod silhouette at the back of the public rows (no brand). Keep all of them dim and secondary, about 10-20 graded.
