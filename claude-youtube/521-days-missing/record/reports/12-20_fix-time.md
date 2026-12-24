# fix:time

*Helper report, 2026-12-20 19:06 UTC*

## pages

- **name:** calendar
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/gfx/calendar.html
  
  #### modes
  
  main with PLAN.state = aug (04-02/04-11) | flip (04-13, Sep 2025 to Mar 2026) | flip2 (07-14, Apr to Oct 2026) | nov1 (10-14) | nov24 (12-03) | span (two sheets); PLAN.surface = page (an albedo texture 1440 high, aspect 0.813, which composite.py multiplies by the lit plate) | full (opaque 1920x1080 with a card, the pad and the lamp falloff). P3: each page now hinges on its top edge with a perspective rotateX, 0 to 180 degrees over PLAN.per (0.7 s, ease-in-out). It is drawn in 2 px depth strips. Its blank back is 22% darker, and less where it faces away from the lamp. Past 180 degrees it falls behind the pad to 360 degrees over 0.35 s and drops out of view. A soft shadow falls on the page under it (0.35 to 0, blur 36 px on an 860 px sheet). Motion blur covers half a frame and averages up to 16 samples (about one per 2.5 px of the page edge's travel) in premultiplied light, so no copies show. No partial row has a hard edge. The paper tooth is fine (2 px plus 1 px, about +/-3%), the full surface has one soft lamp falloff, and empty cells are tinted 2%. P4: each X is centred on its cell at 55% of the cell width, in graphite 85,88,92 at 75%. Strokes are 2.25 px, or 3 px on the 1440 page. Each cross varies by +/-3 degrees and +/-6% length, the second stroke overshoots, and the shape is seeded per date. Each ring is centred on the digits' ink box, with a radius of 0.75 of the cell's half width. It is one hand-drawn ellipse with a 12-degree overlapping tail, and its stroke width matches everywhere.
  
  #### plan_fields
  
  state, surface, per, start, from, to, last, persp (page heights: full 2.6, page 10), through, add, t0, every, ring, r2, r4, d1, d2
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_aug_full_3.4.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_aug_page_2.55.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_aug_page_3.4.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_flip_full_0.5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_flip_full_0.6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_flip_full_0.7.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_flip_full_0.85.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_flip_full_1.21.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_flip_page_0.5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_flip_page_0.6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_flip_page_4.1.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_flip2_full_4.0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_flip2_page_3.9.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_nov1_page_0.9.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_nov1_page_1.5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_nov24_page_3.0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_nov24_full_3.0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_span_full_1.0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_span_full_3.2.jpg
- **name:** chain_words
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/gfx/chain_words.html
  
  #### modes
  
  main with PLAN.state = write (01-27) | settle (06-08) | faint (07-05) | lit1..lit4 (07-06..07-09) | pair (10-10) | void (11-10) | break (11-11, on the LIT 1101 plate relay_void/line_1101, as set in gfx/data/time_overrides.json) | plate. P1: the type is never amber. Lit words are 232,236,242 and faint words 90,94,102, with no glow or shadow. A word lights over a 10-frame ramp, and break dims PARENT over 12 frames. In settle, the bar pieces slide to just under each word, never through it, and fade as their word fades in. Each word fades over 7 frames with an 8 px rise and no hard mask. P5: each word's cap top sits 0.6 of the pool's projected minor radius below the piece's contact point, centred on the piece, with a minimum cap height of 34 px. A crowd pass nudges a later word up and right until at least one cap height of clear space remains. Placement now reads relay_void's real word_positions.json (written 20:03), and the over-plate stills sit on the real relay_void preview plate p2_line_1111.png.
  
  **plan_fields:** state, set (chain|void), at, t0, lit, under, show, follow ({push, frames} or the edit-list affine)
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_write_1.0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_write_4.4.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_settle_0.25.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_settle_0.75.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_settle_0.95.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_settle_1.05.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_settle_1.2.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_settle_2.5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_faint_1.5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_lit1_0.2.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_lit3_1.0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_lit4_1.0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_pair_1.5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_void_1.8.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_break_0.3.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_break_1.5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_void_over_1.8.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_break_over_0.05.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_break_over_1.5.jpg
- **name:** table_thread
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/gfx/table_thread.html
  
  #### modes
  
  main with PLAN.state = draw (06-05 at 0.7 s, 11-04 at 0.3 s: the thread draws in 20 frames behind a soft head) | on (10-09). P2, page side: the page reads game_table's two_positions.json fields (pawns[].base_center_px and base_edge_facing_other_px, plus resolution) and ends the thread exactly at each base silhouette. Without that file it falls back to the stand-in fractions in gfx/data/table_thread.json, inset r 0.013 (25 px at 1920). Under-light: a soft amber band 12 px wide, 2.5 px below the core, at 17%. Each base gets an amber pool (r 20 px at 25%); the right pool appears as the head arrives. The core's own glow is reduced. The stills are over a stand-in table: cold 10,12,16 ground with grey pawns at the data positions.
  
  **plan_fields:** state, at, frames, pawns, res, r, bow, width, follow
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/thread_draw_0.85.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/thread_draw_1.1.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/thread_draw_1.3.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/thread_draw_2.6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/thread_on_1.0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/thread_on_push_3.0.jpg
- **name:** split_frame
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/gfx/split_frame.html
  
  #### modes
  
  main with PLAN.state = open (04-08) | left (04-09, swapping to the porch at 3.0 s) | right (04-10) | pulse (06-14). P6: the gap rests at 11 px, with the same soft 24 px shadow on both inner edges. The pulse is a 3 px cold line down the middle of the gap, rising to 58% and falling over 12 frames (sin squared), with a matching soft 24 px spill on both sides. Each plate now has its own framing in gfx/data/split_frame.json so the subject sits on the panel's inner third line. Window (house_exterior final_window_amber0): c 0.58. High: c 0.44. Porch: c [0.38, 0.6] with z 1.15, which brings the lake horizon from 0.66 to about 0.61, the lowest this plate allows. The panels from search_desk and basement_room stay centred because neither stage exists yet. high_amber1 now also accepts final_a1_high*, the house_exterior agent's AMBER=1 naming. Previews use a test data file, out/gfx/time/split_test.json, that maps high_amber1 to final_high_amber0 (no amber point) and porch_night to lake_town pv1_porch.
  
  **plan_fields:** state, left/right {plate, c, z, swap {at, plate, c, z}}, lit, dim, dimTo, part, pulse, push, dur, gap
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/split_open_0.0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/split_open_0.2.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/split_open_1.5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/split_left_1.0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/split_left_3.5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/split_right_1.0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/split_pulse_2.5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/split_pulse_2.65.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/split_pulse_3.5.jpg
- **name:** timeline
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/gfx/timeline.html
  
  #### modes
  
  main with PLAN.state = tip (07-15) | call (08-17) | safe (09-10) | all (10-16). P7: a lit node's glow has a 30 px radius at 38%. The trail's line glow is 6 px at 25%, and its head glow is 14 px at 30%. Labels are tracked 0.13 em with lines 1.15 sizes apart, in the supers' cold white 236,239,243 at full opacity. An unlit node is a 2 px ring of 120,126,136, turning amber as it lights.
  
  **plan_fields:** state, tip, call, police, safe
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/tl_tip_0.62.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/tl_tip_3.0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/tl_call_2.1.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/tl_call_3.6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/tl_safe_3.5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/tl_all_1.0.jpg
- **name:** day_grid
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/gfx/day_grid.html
  
  #### modes
  
  main with PLAN.state = stretch (12-04) | found (12-08). P8: unlit squares are solid 38,42,50. The found square fills to 236,240,246 with a soft glow. A 1 px hairline of 24,27,33 runs down the outer edge of column 1, fading in with the grid in stretch. The year gap is 1.6 row gaps (16 px plus an extra 9.6 px). 521 uses the counter's figures from tools/type.html: Archivo 560, tabular cells, no tracking, the counter's ink. Its size is measured so the figures' ink height equals one square (27 px), and it sits on the square's baseline 0.6 square to its right.
  
  **plan_fields:** state, t0, run, dur, pull, push, fill, num (false drops the number)
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/grid_stretch_0.7.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/grid_stretch_3.5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/grid_found_3.2.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/grid_found_4.4.jpg

## notes

I applied all eight fixes (P1-P8), re-rendered every still and looked at each one. The contact sheet is rebuilt at /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/sheet.jpg: 37 labelled tiles, 2880x2058.

What the stills showed and what I changed after looking:
- **Calendar flip.** Three motion-blur samples showed as separate ghost copies. It now takes up to 16 samples, scaled to how far the page edge travels.
- **Calendar colour.** The first averaging method shifted the paper toward yellow. A running mean fixed it: a lifted blank cell now measures 199,198,194 against 201,200,196 lying flat.
- **Calendar page back.** It read as a dark grey block. It is now 22% darker than the front, varying gently with angle. Pages now fall all the way behind the pad instead of stopping edge-on above it.
- **Rings and crosses.** Checked in close crops: rings are centred on the digits, and crosses are centred with varied shapes.
- **Split pulse.** At its peak the gap's centre column measures 135, against 14 at rest, and the shadows are the same on both sides.
- **Day grid.** In a zoomed crop the 521 figures are one square high and sit on the square's baseline.

**One deliberate departure from the brief.** The calendar's perspective distance is 2.6 page heights (about 2,240 px) on the full-frame version and 10 on the albedo page, not the 1,200 px asked for. At 1,200 px the turning page grows about 3.5 times and leaves the frame. Both values can be overridden with PLAN.persp.

**Plates and stand-ins used:**
- **Chain over-plate stills** sit on relay_void's real preview, p2_line_1111.png, and placement uses its real word_positions.json (written at 20:03). In that frame GIRL, OTHER PLAYER, PARENT and FBI are each centred under their own object and nothing collides; PARENT and FBI are about 60 px apart. That plate is the all-lit 1111 version, so in the break still PARENT's pool is still lit.
- **Shot 11-11** uses relay_void/line_1101 per gfx/data/time_overrides.json, which confirms the P5 check; that render does not exist yet.
- **Table thread stills** are over my stand-in, out/gfx/time/standin/game_table_two_standin.jpg. I did not render the game_table stage myself: it belongs to another agent, which was waiting on the render lock, and out/stages/game_table/ is still empty.
- **Split frame previews** read the test file out/gfx/time/split_test.json. The real gfx/data/split_frame.json lists only the true candidate files, so the cut never picks up a preview by accident.

**Housekeeping:**
- I deleted the stale split stills and the relay stand-in. The time folder is 9.5 MB.
- I rendered stills only, one Chromium at a time under nice, with no sequences.
- I wrote only my own pages (calendar, chain_words, table_thread, split_frame, timeline, day_grid), their gfx/data files, my out/gfx/time folder and scratch files.
- No commit, no push, no paid tools. The Adobe, vidIQ, ElevenLabs, Higgsfield and Tripo tools that became available mid-session were not used.

**Memory:** no memory facts were used, and nothing new needs saving.

Scratch files are in $WORK/tgfx/: the still renderer stills.js, the job files jobs_*.json, and backups of the original pages (*.before.html and earlier copies).

## not_done

- table_thread over the real game_table plate: the stage has not rendered two_positions.json or final_two. The page will read the real file when it appears, but how it looks over the graded plate has not been checked.
- chain_words break (11-11) over the real LIT 1101 plate (relay_void line_1101): not rendered yet, so PARENT's pool going dark under the dimmed word has not been seen.
- chain_words on the game_table chain plates (write, settle, faint, lit1-4, pair): no chain_positions.json or final_chain plates exist yet, so placement comes from the fallback fractions.
- split_frame framing for the search_desk panels (map, deputy, desk_wide) and basement_room (window at night): these stages do not exist, so those panels draw dark and stay centred. high_amber1 has not rendered yet, so the 06-14 preview uses amber0 with no amber point. The porch framing is set from lake_town's pv1 preview, not its final_porch_night.
- Calendar on its plates (the page surface composited by composite.py): not checked.
- Motion was judged from stills only. No .mov or sequence was rendered, per the CPU limit, so the flip timing, the 10-frame lights and the 12-frame pulse were not watched in motion.
