# critique:time

*Helper report, 2026-12-20 19:06 UTC*

**score:** 6.2

**pass:** False

## rule_breaches

- chain_words: the lit words GIRL / OTHER PLAYER / PARENT / FBI are set in amber with a glow (chain_write_4.4 FBI, chain_lit1_0.2, chain_lit3_1.0, chain_lit4_1.0, chain_pair_1.5, chain_break_*, chain_void_*, *_over). Type is not the signal: the shot plan sets chain_words 'in the supers' type' (cold white) and says the words 'brighten', and story type is 'never amber'. Amber belongs only on the lit piece and the connection line, so this is amber off the signal.
- table_thread (all five stills), conditional: the frame is a warm sepia-brown ground (about RGB 63,59,56) with flat stand-in pawns. If it reached the cut, that would be warmth off the signal. It is the page's preview stand-in, because out/stages/game_table/ is empty, so the layer has not been judged over the real plate.

## verdict

Not passed: one breach, one conditional breach, and the craft is about 1.3 points short of the bar.

This is a competent, quiet system that does not yet meet the house standard. Nothing here shows a face, name or figure for the girl. The accused is not pictured, and there is no game art, brand, label, route, mileage or text in the bottom-right corner.

The calendar dates and the 521-square grid are factually right:
- Every page checked starts on the right weekday.
- The grid adds up to 521: 2 + 214 + 304 + 1, counting 29 May as day 0.

**Timeline.** The best page: clean type, an exact grid, amber only on the nodes and line, cold-white labels. Its glow halos and wide tracking are a touch heavy for fern or LEMMiNO.

**Calendar.** The type pairing (light tracked month, bold year) matches the last film's supers, but the craft breaks on movement and marks:
- The page flip is a flat vertical squash with no hinge, shadow or back. It leaves a hard-cut strip of the next page showing (cal_flip_full_1.21).
- The pencil crosses are identical stamped X's that start on the digits and bury them.
- The paper is blotchy cloud noise.
- The rings sit off centre and cut into the 1, 2 and 4.

**Chain words.** They break the colour rule by going amber with a bloom halo. Over the relay plate they sit at uneven distances from their pieces: GIRL hangs about 130 px below the phone in the dark, while PARENT and FBI crowd each other.

**Split frame.** It works mechanically, but every panel crops the plate's exact centre, which leaves about 70% empty sky in split_pulse. The pulse is a hard 8 px cold-white bar with a shadow on one side only.

**Stand-in plates.** table_thread and split_frame were judged only on stand-in plates: game_table and search_desk have no renders yet. Motion was judged from stills only.

The critique is saved at /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/critique.json, and the enlarged crops are in /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/crit/.

## fixes

- **priority:** 1
  
  **page:** chain_words
  
  #### problem
  
  The lit words are amber with an outer glow. That is amber off the signal, and the bloom softens the type below the house's crisp supers. The settle reveal also slices the glyphs in half mid-move (chain_settle_1.05).
  
  #### fix
  
  Set the lit state to the supers' cold white (about RGB 232,236,242), keep the faint state at about 90,94,102, and ramp from faint to lit over 10 frames. Remove the glow, or cap it at a 2 px blur at 12%. Amber stays only on the piece and the line in the plate. Apply this to the write, lit1-4, pair, break and void modes. For settle, replace the hard horizontal mask with a 6-8 frame fade and an 8 px rise per word, so no letter is ever cut mid-glyph.
- **priority:** 2
  
  **page:** table_thread
  
  #### problem
  
  Every still sits on a warm sepia stand-in ground with flat pawns, so the layer has never been judged on the real plate. The specified faint amber line of light on the table under the thread is not visible (thread_on_1.0), and the thread stops short of the right pawn's base (it ends at about x 1078 while the base edge is at about 1085).
  
  #### fix
  
  Render game_table.two, write out/stages/game_table/two_positions.json, and re-render over the graded plate. Make the preview background cold near-black (about 10,12,16). Add the under-light as a 10-14 px soft amber band 2-3 px below the core at 15-20% opacity, plus a small amber pool (r about 20 px, 25%) at each base. End the thread exactly at each base's silhouette.
- **priority:** 3
  
  **page:** calendar (flip modes, paper)
  
  #### problem
  
  The flip is a flat vertical scale with no hinge, perspective, shadow or back (cal_flip_page_4.1). It leaves a hard-cut strip of the next page's last row, showing as a lone chevron (cal_flip_full_1.21, y 860-910). The paper texture is blotchy, 100-200 px cloud noise.
  
  #### fix
  
  Hinge each page on its top edge with a perspective rotateX (perspective about 1200 px, 0 to 180 degrees over the page's 0.7 s, ease-in-out). Give it a blank back 20-25% darker and a soft shadow on the page below (opacity 0.35 falling to 0, blur 30-40 px), plus a half-frame motion blur, and never reveal a partial row with a hard edge. Replace the cloud noise with fine paper tooth (1-3 px grain, about ±3% luminance) and one soft lamp falloff, and cut the empty-cell tint to about 2%.
- **priority:** 4
  
  **page:** calendar (crosses and rings)
  
  #### problem
  
  Every X is the same stamped shape, anchored at the digit's top-left, so 10-31 are buried under the strokes (cal_aug_page_3.4). The rings sit up and left and cut the 1, 2 and 4 (cal_nov24_page_3.0, and the 1 on cal_span_3.2). The 29 is a wide ellipse while the 1 is a tight circle.
  
  #### fix
  
  Centre each X on its cell at about 55% of the cell width, in graphite (about 85,88,92 at 75%), 2-2.5 px full frame and 3 px on the page. Vary each one by ±3 degrees, ±6% length and an overshoot on the second stroke, seeded per date. Centre each ring on the digit's bounding box with radius about 0.75 of the cell half-width, using one hand-drawn ellipse with a 10-15 degree overlapping tail, at one stroke width throughout.
- **priority:** 5
  
  **page:** chain_words (placement over the plates)
  
  #### problem
  
  The word offsets are uneven. GIRL sits about 130 px below the phone, outside its pool, while FBI sits about 60 px under the laptop and about 55 px from PARENT (chain_void_over_1.8, chain_break_over_1.5). In the break preview PARENT is dimmed while the amber line still runs unbroken through its pool.
  
  #### fix
  
  Anchor each word's cap-top a fixed screen distance below its piece's contact point (about 0.6 of the pool's projected minor radius), centred on the piece. Clamp the depth scaling to a minimum cap height of 34 px, and keep at least one cap height clear between words. For 11.04, confirm the composite uses the LIT 1101 plate so the line visibly stops at PARENT.
- **priority:** 6
  
  **page:** split_frame
  
  #### problem
  
  Every panel crops the plate's exact centre (c [0.5, 0.5] for all plates in gfx/data/split_frame.json), leaving about 70% empty sky in split_pulse. The pulse is a hard 8 px cold-white bar (about 119,129,141) with a dark band on the right panel only.
  
  #### fix
  
  Set c per plate once the search_desk and house_exterior finals exist, with the subject on the panel's inner third and the horizon at about 0.4-0.6 of the height. Make the pulse a 3 px line at 55-60% that rises and falls over 12 frames, with a matching soft 20-30 px shadow on both sides. At rest, keep the gap at 10-12 px.
- **priority:** 7
  
  **page:** timeline
  
  #### problem
  
  The node glow halos (about 70 px radius) and the label tracking (about 0.25 em) push the page toward a UI look. The unlit hollow nodes nearly vanish at phone size (tl_tip_0.62).
  
  #### fix
  
  Cut the node glow to about 28-32 px radius at 35-40%, and the line glow to 6 px at 25%. Tighten the label tracking to 0.12-0.14 em and the line spacing to about 1.15. Raise the unlit rings to about RGB 120,126,136 at 2 px. Keep the labels cold white.
- **priority:** 8
  
  **page:** day_grid
  
  #### problem
  
  The unlit squares are a heavy mid-grey (about 57,61,70) that competes with the found square. The month logic (one row per month, the column as the day of the month) does not read, so the lone two squares at the top-right (30-31 May) look like a stray.
  
  #### fix
  
  Drop the unlit squares to about RGB 38,42,50 and keep the found square at 236,240,246 with its glow. Add a faint 1 px hairline (about 24,27,33) at the column 1 edge and set the year gap to 1.6 times the row gap. Set the 521 in the counter's Archivo at the counter's weight, its cap height matching one square, baseline-aligned to it.
