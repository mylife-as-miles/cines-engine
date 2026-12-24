# critique:C14:void_stage

*Helper report, 2026-11-27 08:42 UTC*

## scores

**composition:** 7

**lighting:** 6

**materials:** 5

**set_dressing:** 5

**grounding_scale:** 7

**cast:** 4

**story_read:** 6

**technical:** 6

**pro_level:** False

## verdict

The two shots without a person are close to the bar. The two shots of Dawn are not. cell_far is the film's shrinking cell: a small lit box under a cone that clearly narrows, 39 px wide at the frame top and 230 px at the wall tops. bags is a worthy last image: a fine rim on the case handle, a hotspot that runs 73 to 121 graded across the pool, and a gap between the two bags. cell_close has a real barred shaft and a barred patch on the floor. The beam in dawn now tapers as asked. But Dawn herself fails at final size. The frame-left hand (her right) is still four fanned dark fingers. The frame-right hand has four white fingertip dots (graded 129 on a hand whose median is 22). Each sleeve ends in a pale bell cuff wider than the wrist. The trousers are straight now, but they read as short-legged stovepipes: the crotch shows about 43 % of body height from the floor and the hem stands about 15 cm off it. Hands and face (median 22-28) are darker than the cloth (37-46), which inverts the DECISIONS rule that the garment sits below the stone skin. And from the dawn camera the bun is hidden, so the top-lit hair reads as a flat cap on a broad-shouldered man. The cell is still a clean clay set: the steel unit reads as a waste bin, the lower bunk is a black hole, and nothing marks twelve years. The front of the bags pool carries spike-tape crosses that at a grazing angle look like scribbled glyphs. A fern film would cut away from Ch 07 as it stands.

## answers

These are the published frames at 4c5ff43 (frames/graded/void_stage, 1280x720), measured on the graded JPEGs and the raw PNGs. The newer code (chair, seated Dawn in cell_far, dawn_close and the others) is not in these frames, so it is not judged here.

1. Hands: no, they do not read at final size. In dawn_high, enlarged, the frame-left hand (her right) still shows four separate, fanned dark fingers against the lit floor, which is a claw. The frame-right hand (her left) shows four bright fingertip dots. In dawn there are 9 pixels above 90 graded and the peak is 129, on a hand whose median is 22. At 1280 they read as rings or glints. Both hands are nearly black: dawn left hand median 28, right 22, against cloth medians of 37-46. So they read as black gloves coming out of grey sleeves, not stone. In dawn the hands also hang at crotch level (bottom near y 440, inseam gap from y 432), which makes the arms look long and the legs short.

2. Sleeve cuffs: no. Each sleeve ends in a rounded bell that is wider than the forearm and lit from above. In dawn the frame-right arm is 13 px wide at y 345 and 23 px at the cuff (y 390). The cuffs are also the lightest part of the arm: cuff median 42 and 38 graded against 35 on the upper arm. At 1280 they read as puffed lantern sleeves or rolled-up bunches, not a plain buttoned prison cuff, and they cast the shadow that leaves the hands black.

3. Trouser outline: only partly. The leggings problem is gone. Each leg is a straight tube about 40 px (16 cm) at the thigh and 42-44 px at the hem, so there is no taper to the ankle. But the silhouette reads as a dropped-crotch boiler suit. Shirt and trousers are the same flat grey (UNIFORM uses one rgb), so the shirt hem does not read, and the leg split starts at y 432, 43 % of the 392 px figure height above the floor. A real crotch sits near 47 %, so the legs look short. The hem is a hard horizontal cut about 35-40 px (about 15 cm) above the floor, with dark shoe and ankle showing under it. That reads as stovepipe high-waters, not trousers breaking on the shoe. In dawn_high the legs read better.

4. Cell floor light: improved but not there. The patch is 186-191 graded against 125-135 for the floor around it (1.45:1, up from 1.2:1), and its six barred panes read. Four problems remain. (a) The top spot's pool edge is a hard arc across the floor right under the shaft: at x 780 the floor jumps from 48 to 134 between y 470 and y 500. That reads as a stage spotlight edge inside the room. (b) The shaft is visible only over the dark floor behind that arc and dies at it, about 100 px above the patch, so shaft and patch still do not visibly join. (c) The window glass (p90 130, max 154) is darker than the patch it throws (190), so the source reads dimmer than its light. (d) The window has a horizontal crossbar but the patch has no matching line. The panes' left end also sits on the bunk's black shadow (21 graded). With their uniform razor-sharp edges the panes read like six paper cards laid on the floor. In cell_far the same patch (217) against the floor (144) reads well.

5. Taper of the beam: yes in dawn, dawn_high and cell_far. Dawn's haze is 250 px wide at the frame top, 323 at y 240, 357 at y 300 and about 440 just above the floor (about 1.75:1), so it reads as a cone coming down out of the dark, not a curtain. dawn_high goes from 201 to 290 px over its top 300 rows; cell_far goes from 39 to 230 px. Caveat: the beam is a ghost, peaking at 28-31 graded over a background of 3-4. That is only about 25 code values spread over hundreds of pixels, so the YouTube encode is likely to band it into steps; the grade's fine grain is all that protects it. In bags the haze is a broad 700 px glow with no taper. That is acceptable as a backdrop, but it is not a beam.

## fixes

- **priority:** 1
  
  **camera:** dawn, dawn_high
  
  #### problem
  
  The hands are still the failing human detail. Her right hand (frame left) shows four separated fingers, about 1.5 cm apart at 1280. Her left hand (frame right) has four white fingertip dots (graded 129 against a hand median of 22). Both hands are darker than the cloth, so they read as black gloves.
  
  #### fix
  
  (a) In void_stage_fit.close_hands the R side is not closing: after it, log _min_gap per finger pair for side R. If it is above FINGER_GAP (0.0026), adduct directly about local Z on f_index.01.R +6, f_ring.01.R -5 and f_pinky.01.R -10 degrees, and raise _close_on's max_deg for R until each gap is under 3 mm. (b) The dots are the distal phalanges sticking out of the cuff shadow into the lamp. Cut the distal curl in CURL to index 5, middle 6, ring 8, pinky 8 so the fingertips point down along the thigh instead of up into the light. Also in hands_stone, drive Specular IOR Level 0.3 -> 0.08 and Roughness -> 0.85 through the same handmask. (c) Lift the hands out of black: add an area light 'hand_return' of 0.6 x 0.4 m and about 30 W at (D.x, D.y - 1.4, 0.5), aimed at (D.x, D.y, 0.8), and link it to the body only with st.link_lights. Targets: hand median about 50-60 graded, no hand pixel above 1.6x that median. Check both hands in dbg_dawn and dbg_dawn_high.
- **priority:** 1
  
  **camera:** dawn, dawn_high
  
  #### problem
  
  The sleeve cuffs flare into pale bells wider than the wrist (13 px forearm vs 23 px cuff in dawn), and they are the brightest part of the arm.
  
  #### fix
  
  In void_stage_fit.loosen_suit, after the shirt pass, take the sleeve vertices (the 'sleeve' set) within 8 cm of the DEF-hand head on each side. Clamp their radial distance from the forearm axis (DEF-forearm.X.001 head to DEF-hand head) to the forearm skin radius + 10 mm. Pull the last 1.5 cm in to + 6 mm so the cuff closes round the wrist like a buttoned band, and keep the 'margin' check after it. Then darken the cuff top: either cut the suit net in light_suit from 0.42 to 0.32, or multiply Base Color by 0.75 on vertices within 6 cm of the cuff edge (a vertex-colour mask like 'handmask'). Target: cuff equal to or below the upper-arm value.
- **priority:** 1
  
  **camera:** dawn
  
  #### problem
  
  The trouser outline reads as a dropped-crotch boiler suit with high-water stovepipe hems. Shirt and trousers are one grey, so the shirt hem is invisible. The leg split shows at 43 % of body height, and the hem stands about 15 cm off the floor over a visible dark ankle.
  
  #### fix
  
  (1) Split the values on the uniform as well: in prison_suit, when UNIFORM, colour the shirt component (the top component, as loosen_suit's shirt_c finds it) at SHIRT_RGB and the trousers at SUIT_RGB, or reverse them, at least 1.4x apart, so the shirt hem reads as a line at the hip. (2) Raise loosen_suit hem_lift from 0.015 to 0.03 and stop the shirt about 8-10 cm below the waist, so the leg reads from the hip, not from the crotch. (3) In the legs pass, for t > 0.92, move the hem vertices down along u by 0.07-0.09 m until the back of the hem is 2-3 cm off the floor and the front rests on the shoe instep. Double the break amplitude 0.0042 -> 0.008 so one or two soft rings stack above the shoe. Re-run fit.clearance afterwards.
- **priority:** 2
  
  **camera:** dawn
  
  #### problem
  
  Seen from the front, the bun is hidden behind the bowed head, so the top-lit hair reads as a flat cap. With the square shoulders and wide trousers, the figure reads as a man in a cap, not Dawn.
  
  #### fix
  
  Show the bun in silhouette. DAWN_TURN 18 -> 32 and POSE['head'] (28, 3) -> (28, -6), so the head turns back toward the lens while the body is three-quarter and the bun clears the skull outline against the beam. Then give the bun a thin rim: a copy of spot_dawn at 0.4 power linked to the '_bun' mesh only. Check in dbg_dawn that a bun shape stands off the back of the head by at least 6 px at 1280.
- **priority:** 2
  
  **camera:** bags
  
  #### problem
  
  In the near band of the pool (y 565-595), the floor's old spike-tape crosses and ragged strips are foreshortened into squiggles that look like faint handwriting or glyphs. That breaks the rule against anything letter-like, and it sits in the film's final image.
  
  #### fix
  
  In void_stage_set.floor(), drop the cross term: tape = strip(ax, ay) only, with no strip(ay, ax) * (cb > 0.6). Then align the remaining strips to one world axis, parallel to the camera's view direction, so they foreshorten into straight lines. Also multiply the tape mask by 0 for floor points closer than 0.6 m to the bags camera's pool front edge, for example a gradient on (y - G.y) < -0.9.
- **priority:** 2
  
  **camera:** cell_close
  
  #### problem
  
  The shaft and the patch still do not join. The cell pool's back edge is a hard arc (48 -> 134 graded within 30 px) right under the shaft, and the shaft disappears at that arc about 100 px above the patch. The window glass (max 154) is darker than its patch (190), and the patch lacks the window's crossbar.
  
  #### fix
  
  (a) SPOTS['cell'] blend 0.25 -> 0.5, so the back edge of the pool rolls off over about 40 cm instead of an arc. (b) In haze_box_along for 'haze_cell_shaft', end the slab 0.1 m above the floor at the patch (mid + d * t, not t + 0.25 past it), and add a second, denser haze_box_along (density 0.14) covering only the lowest 0.6 m of the ray, so the shaft shows over the lit floor all the way to the panes. (c) Give the window slot's glass a weak emission (about 2.5 strength, cool white), or put an area light behind the slot facing the lens, so the panes land near 220 graded, above the patch. (d) Make sure the crossbar casts onto the floor (it may be excluded from the window light's shadow), or remove it from the window, so window and patch agree.
- **priority:** 3
  
  **camera:** dawn, dawn_high
  
  #### problem
  
  The frames are dim: dawn's frame maximum is 145 graded (the crown) and the pool runs 83-116, so the lit island reads grey rather than lit. The figure's garment (37-46) is lighter than the hands and face (22-28), which inverts the DECISIONS rule that the cloth sits below the stone.
  
  #### fix
  
  SPOTS['dawn'] watts 4600 -> 6400 (+0.5 stop), with net 0.42, hair_net 0.28 and body_net 0.75 unchanged, so the pool centre lands near 150-165 graded. In light_suit, cut bounce_w on the suit from 80 to 45 W, and let the new hand_return light (priority 1 fix) lift the stone, so the cloth median ends at about 0.7x the hands'.
- **priority:** 3
  
  **camera:** dawn, dawn_high
  
  #### problem
  
  The shirt's bump (the BANDS wave in prison_suit, scale 6, distortion 7, bump strength 0.35) reads at final size as even horizontal stripes across the chest and upper arms, like corrugated card, not cotton folds.
  
  #### fix
  
  In prison_suit, cut the fold Bump strength 0.35 -> 0.12 and the wave scale 6 -> 3.5. Instead, raise creases() to strength 0.014 with stretch 1.0 on the sleeves, so a few irregular folds come from geometry: at the inner elbow, under the bust and at the waist.
- **priority:** 3
  
  **camera:** cell_close
  
  #### problem
  
  The cell is still a clean set. The stainless unit's cylindrical bowl on a flat panel reads as a waste bin. Under the upper deck the lower bunk is a black hole (lower mattress about 47 graded under the deck, the blanket a stiff wavy sheet). Nothing marks twelve years of occupancy.
  
  #### fix
  
  In void_stage_cell.py, rebuild the steel unit as a combination unit: a shallow sink bowl recessed into its top at 0.9 m, and a rounded-front toilet bowl (an elliptical sweep, 0.36 x 0.45 m, front lip 0.4 m high), with no lid and a 3 mm bevel on every edge. Raise the vinyl mattress rgb to about (0.10, 0.11, 0.12) so its lip reads. Give the lower blanket a straight hem and 3-4 vertical folds. Add a tied bundle of plain envelopes (0.11 x 0.22 m, warm off-white at value 0.45, no marks) beside the books, and a cup on the steel ledge.
- **priority:** 4
  
  **camera:** cell_far
  
  **problem:** A thin grey sliver (graded 41-57 at y 511-513) still lies on the void floor about 10 px under the slab's front edge.
  
  #### fix
  
  Pull the cell pool's front edge in: shrink pool ry 1.85 -> 1.78, or move its aim 5 cm toward +y. Alternatively, in floor(), extend the near-black mask round the slab outline by 0.15 m on the -Y side. Check at 1280 that no pixel below the slab rises above 12 graded.
