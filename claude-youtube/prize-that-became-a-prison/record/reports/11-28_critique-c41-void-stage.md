# critique:C41:void_stage

*Helper report, 2026-11-28 02:57 UTC*

## scores

**composition:** 7

**lighting:** 7

**materials:** 5

**set_dressing:** 7

**grounding_scale:** 6

**cast:** 5

**story_read:** 7

**technical:** 7

**pro_level:** False

## verdict

Mean 6.4, up from 5.75. Five frames could sit in a fern film now: bags, pool, divide, dawn and cell_far. The single lit island works: smooth beams with no banding, nothing clipped at the top (max raw 228), and the motion-graphics areas are clean (cell_far left field mean 4.4, max 8). The cell also holds as one space across distances (same floor and wall values close and occupied). Four things keep the stage from pro level:
- The cast is weak where the camera gets close or Dawn sits. The dawn_close hair is a smooth swim cap with a scalloped hard hairline and a ball bun. The seated Dawn (cell_dawn, cell_far) wears the uniform as a skin-tight catsuit with a lit band across her crown, because build_seated_dawn skips the suit fit and the hair relax that the standing build runs.
- The stage floor still carries its heel-streak and scratch ridges inside the "clean" pools. In chair they form a scribble that is close to letter-like.
- In cell_dawn the foreground wall edge cuts the window slot, and Dawn's crown sits tangent to the upper rail and the towel.
- In cell_close and cell_floor, the bunk's blanket hem casts a sharp wavy shadow that reads as a spill or hole in the floor.

## answers

1. Prison uniform, standing pair (685a801) and portrait (36aba8e): passes the DECISIONS rule. Long sleeves, a collar and a loose shirt over trousers read in dawn, dawn_high and dawn_close (the collar is very clear in the close). Two faults:
   - In dawn and divide the wide trouser legs merge into one column that reads as a long skirt. The hems puddle over the shoes, so no foot shows. The legs only separate in dawn_high.
   - The shirt's back hem sticks out behind the hip like a bustle (dawn around x600 y390; divide around x895 y335 at 1280).
   - The seated uniform (cell_dawn, cell_far) fails. It is a skin-tight catsuit: buttock and back outline exposed, no hem at the hip, the sleeves like a leotard. build_seated_dawn never calls suit_fit, fit.loosen_suit or fit.clearance.

2. Lowered hands: pass. Both hang closed with curled fingers, palms toward the thighs, and read as hands at 1280 in dawn and divide. In dawn_high the frame-right hand is a little fanned and away from the thigh; acceptable. The seated hand on the thigh in cell_dawn also reads well.

3. Hair:
   - At the wide sizes (dawn, dawn_high, divide) the low bun reads correctly.
   - dawn_close fails. The cap is smooth with no carved strands. The hairline is a hard step with a lobed, scalloped outline that dips over the ear like a sideburn. The bun is a plain sphere stuck to the back. Together they read as a rubber swim cap with a ball, not sculpted hair.
   - In cell_dawn the crown shows a lit crescent band like a headband, because castkit.relax_sculpted_hair is not called for the seated build.

4. Bags match (e524326): holds. The case and duffel land where they stood on the inspection-room table, and the cut reads as a match. Grip visibility is marginal:
   - Measured at the same pixels, the void grip is mean 29.5 against the haze behind it at 23.8 (+6 levels), and its top edge peaks at p95 41.
   - In the room the grip edge peaks at p95 109.
   - The trolley posts are 20 against the haze at 24, so they sink into it.
   - At 2560 the grip reads as a silhouette. After YouTube encoding near black it will mostly go.

5. Stage pools and chair (c675a6d, fd0b3f6, 8a75b83):
   - Pool edges are clean: 5 to 89 over about 50 px at 2560, a plateau of 100-139, and a beam gradient with no banding (max step 0.07 per px).
   - The floor inside the pools is not clean. stage_floor's clean_pools fade only the board colour, the seams and the tape. The heel streaks (dk) and pale scratches (sc) stay, so pool shows a fine craquelure, and chair shows a dense scribble at lower left that could read as writing.
   - The chair's seat cushion is lumpy with glossy hot streaks, like melted vinyl.
   - The highest value in any pool is low (pool 144, bags 159 graded). The pools read as grey felt rather than a hot lamp pool.

6. Occupied far, floor and close (d90e7af, fac93b6) against the empty cell (8a75b83): yes, it is the same space at every distance.
   - Floor: 107.5 empty close against 107.7 in cell_dawn.
   - Back wall: 22.5 against 23.1. Left wall: 19.5 against 17.7.
   - Window glass: 158 against 175. Floor patch: 184, 196 and 208 as the camera nears (acceptable).
   - cell_far keeps the box small in the black, with a clean year-counter field.
   - Problems: in cell_dawn the foreground wall end cuts the window slot's right reveal, the right foreground is a big black slab, and Dawn's crown is tangent to the upper rail and the towel hanging over it. In cell_close and cell_floor, the wavy hem shadow of the hanging blanket_low reads as a liquid puddle or hole. In cell_floor the shoe-scuff ridges make a crackle grid over about 60% of the frame.

7. Clean floor falloff: the pool edges, yes. The floor surface inside the pools, no (see 5). The circular pool edge visible inside the cell in cell_dawn's lower left is acceptable within the Void conceit.

8. Do the blank finals reach professional level?
   - bags: yes, apart from the grip.
   - pool: almost. Remove the scratches inside the pool and it is there.
   - cell_close (empty): close. The puddle shadow and scuff grid hold it back, and the desk, stool, shelf and bunk share one grey-box value.
   - chair: not yet (the cushion and the scribbled floor).

## fixes

- **priority:** 1
  
  **camera:** pool, chair, dawn, dawn_high, divide
  
  **problem:** The heel streaks and pale scratch ridges still print inside the clean pools; in chair they form a letter-like scribble.
  
  #### fix
  
  In void_stage_set.stage_floor, gate the wear layers by the clean-pool mask as well as the board: after `dk = _math(nt, "MULTIPLY", dk, _math(nt, "MULTIPLY", patch, wear))` add `dk = _math(nt, "MULTIPLY", dk, board_detail)`. Do the same for sc after its patch multiply: `sc = _math(nt, "MULTIPLY", sc, board_detail)`. These also feed roughness and bump, so all three go clean. Check that a 300x100 px crop at pool centre (pool.jpg around x 900-1500, y 1130-1260) has local std under 3 levels, with no line features.
- **priority:** 1
  
  **camera:** cell_dawn, cell_far, cell_floor
  
  #### problem
  
  The seated uniform reads as a skin-tight catsuit, and the crown has a lit headband-like band; the standing build's fitting and hair relax are skipped.
  
  #### fix
  
  In build_seated_dawn, call castkit.relax_sculpted_hair(h) right after people.dawn_prison(uniform=True). After fit.rest_seated_palms(h, GARMENT) and before seat_place, call suit_fit(h), then fit.loosen_suit(h, GARMENT), then fit.clearance(h, GARMENT), then run fit.rest_seated_palms again so the hands sit back on the loosened cloth. Check in cell_dawn that the shirt hem stands at least 1 cm off the hip and buttock (no gluteal outline) and that the collar reads at the neck.
- **priority:** 2
  
  **camera:** dawn_close
  
  **problem:** The sculpted hair reads as a rubber swim cap: a smooth cap, a hard lobed hairline step and a sphere bun.
  
  #### fix
  
  Do this only for the standing figure's `_hair` and `_bun` meshes.
  - Grooves: add a Wave texture (BANDS, bands direction X, using the head's object coordinates so the grooves run front to back toward the bun), scale about 45, distortion 2.5, detail 3. Feed it through a Bump node (strength 0.35, distance 0.0015) into the hair BSDF Normal.
  - Bun: add a RINGS wave on a coordinate rotated 25 degrees so it reads as a twisted wrap.
  - Hairline: make a vertex group of the hair mesh's boundary loop plus 2 rings, feathered 1.0/0.6/0.3, and add a Displace (NORMAL, strength -0.0025) on it, so the edge tucks into the scalp instead of standing as a step.
  - Smooth the outline: a Smooth modifier, factor 0.5 and 8 iterations, on the boundary group only, so the scallops become one smooth arc over the ear.
- **priority:** 2
  
  **camera:** cell_dawn
  
  #### problem
  
  The foreground wall edge cuts the window slot; Dawn's crown is tangent to the upper rail and the towel; the black wall slab fills the right side.
  
  #### fix
  
  In CAMERAS['cell_dawn']:
  - Move loc x from C+1.94 to about C+1.72 and lower z from 1.35 to 1.22, keeping aim. Then check that the window's right reveal clears the wall end by at least 40 px at 2560, and that the upper-deck rail sits at least 25 px above her crown.
  - In void_stage_cell.furnish, move towel_over_rail('towel', ...) further down the rail so it is at least 15 cm clear of her head on screen (y0/y1 from yF+0.30/0.62 to about yF+0.95/1.27), or hide it for the seated cameras.
- **priority:** 2
  
  **camera:** cell_close, cell_floor, cell_dawn
  
  **problem:** The hanging blanket_low hem casts a sharp wavy shadow on the floor that reads as a spill or hole under the bunk.
  
  #### fix
  
  Soften the cell lamp's shadow: in build_cell_island pass radius=0.18 to st.spot('spot_cell', ...), and give its hotspot the same shadow_soft_size. Lower the hem ripple amplitude in void_stage_cell.blanket for blanket_low by about half, so the hem hangs in a few broad folds. Check in cell_floor that the shadow boundary reads as a soft gradient of at least 15 px with no lobes.
- **priority:** 3
  
  **camera:** cell_floor, cell_close
  
  **problem:** The cell floor's shoe scuffs form a crackle grid over most of the low frame.
  
  #### fix
  
  In void_stage_set.cell_floor:
  - Lengthen the ridges, stretch (1,6) to (1,14) and (6,1) to (14,1).
  - Restrict them to the paths: replace `ADD(path*0.8, 0.15)` with `path*0.8`.
  - Drop the mix weight from 0.6 to 0.25.
  The worn-paint strips stay as they are.
- **priority:** 3
  
  **camera:** bags
  
  #### problem
  
  The trolley grip is only about 6 levels above the haze, and the posts sink into it; the match frame's grip edge reaches p95 109.
  
  #### fix
  
  Add one more return in build_bags_island: st.area('grip rim', (hx, hy+0.45, 0.95), aim at the grip centre (hx-0.04, hy+0.07, 0.62), size (0.25, 0.08), about 0.04 W, visible_glossy True, specular on, linked by st.link_lights to the case's handle and post meshes only, and hidden off the bags camera through _STATE['case_returns']. Tune it so the grip's top edge reaches graded 80-100 and the posts about 40 at x 915-1035, y 505-545, while the haze behind stays at 24.
- **priority:** 3
  
  **camera:** dawn, divide
  
  #### problem
  
  The trouser legs merge into a long-skirt column, the hems hide the shoes, and the shirt's back hem kicks out like a bustle.
  
  #### fix
  
  - In LEGS, change the free leg L to thigh (3.0, 6.0) and shin (-1.5, 6.0), so a lit floor gap shows between the hems from the dawn camera.
  - In fit.loosen_suit (or after it, in this module), shrink the trouser hem ring to at most 1.1 times the calf circumference, and lift it 3 cm so the black shoe toes show.
  - Pull the shirt's back hem 1.5 cm in toward the body with a Displace (NORMAL, negative) on the hem vertex group behind the hip.
  - Recheck in dbg_dawn.
- **priority:** 4
  
  **camera:** chair
  
  **problem:** The seat cushion is lumpy with glossy hot streaks, like melted vinyl.
  
  #### fix
  
  Raise the cushion material's roughness to 0.7 and cap its specular at 0.2. Halve the cushion mesh's lump displacement or noise, or add a Corrective Smooth at factor 0.6. The home set uses the same chair (dining.dining_chair), so make the change there too, or the cut no longer matches.
- **priority:** 4
  
  **camera:** pool, bags, dawn, divide
  
  **problem:** The pools top out at graded 137-159, so they read as grey felt rather than a hot lamp pool.
  
  #### fix
  
  Raise the hotspot gain in SPOTS hot for dawn and bags from 0.9 to about 1.3, so the pool centre reaches graded 175-190 while the edge stays where it is. Leave the black field alone. Keep cell_far's left field under 10 and check that Dawn's crown and the case top stay under 200.
