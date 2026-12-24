# build:time

*Helper report, 2026-12-20 19:06 UTC*

## pages

- **name:** calendar
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/gfx/calendar.html
  
  #### modes
  
  aug (04-02: August 2025, crossed through the 20th, then 3 more drawn from t0 every 0.9 s; no day is ever named), flip (04-11: September 2025 to March 2026, each page crossed and flipped up over its top edge), flip2 (04-13: April to October 2026, ends on a clean October), nov1 (07-14: November 2026 with the 1st ringed), nov24 (10-14: the 1st ringed, then the 2nd and the 4th), span (12-03: May 2025 with the 29th ringed and November 2026 with the 1st ringed, side by side on the full surface). 'screen' = PLAN.state on the page surface (albedo texture for search_desk.calendar, default aug). 'main' = PLAN.state on the full-frame surface (sheets under a lamp, default span). Every weekday is real; checked in stills: 1 Aug 2025 is a Friday, 1 Sep 2025 a Monday, 1 Feb and 1 Mar 2026 Sundays, 1 Oct 2026 a Thursday, 1 Nov 2026 a Sunday. Both flips finish inside their shots (March by 4.9 s, October by 4.3 s).
  
  #### plan_fields
  
  state, surface (page|full), aspect (page texture W/H, default 0.813), through (20), add (3), t0 (0.6), every (0.9), from, to, per, start, last (flip and flip2 ranges and pacing), ring (0.6), r2 (0.5), r4 (1.5), d1 (0.45), d2 (1.9)
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_aug_page_2.55.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_aug_page_3.4.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_flip_page_0.5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_flip_page_4.1.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_flip2_page_3.9.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_nov1_page_0.9.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_nov24_page_3.0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_span_1.0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_span_3.2.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_aug_full_3.4.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_flip_full_0.5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_flip_full_1.21.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/cal_flip2_full_4.0.jpg
- **name:** day_grid
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/gfx/day_grid.html
  
  #### modes
  
  stretch (12-04: 521 cold squares in 19 month rows from 30 May 2025 to 1 Nov 2026, arriving in day order; the last one is an empty outline; the page pulls back 8 % at a log-constant rate), found (12-08: push 2 % toward the last square, which fills cold white in 12 frames at PLAN.fill while the rest dim; '521' sets beside it 0.3 s later), main (PLAN.state). A self-check throws if day 521 is not 1 Nov 2026. The page is opaque and makes its own moves, because the assembler does not move gfx shots.
  
  #### plan_fields
  
  state, t0 (0.15), run (1.5), dur (5.5 stretch / 4.5 found), pull (8), push (2), fill (3.0), num (false hides the page's own 521)
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/grid_stretch_0.7.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/grid_stretch_3.5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/grid_found_3.2.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/grid_found_4.4.jpg
- **name:** timeline
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/gfx/timeline.html
  
  #### modes
  
  tip (07-15), call (08-17: VIDEO CALL, then POLICE RESPONSE), safe (09-10), all (10-16, steady), main (PLAN.state, default all). Four nodes on a cold line. A node lights amber in 10 frames, with an amber trail running along the line ahead of it. Its label rises below it (48 px tracked caps, two-line VIDEO/CALL and so on) and appears only once the node lights. Nothing sits on the bottom-right timestamp corner.
  
  **plan_fields:** state, tip (0.5), call (0.6), police (2.2), safe (1.0)
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/tl_tip_0.62.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/tl_tip_3.0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/tl_call_2.1.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/tl_call_3.6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/tl_safe_3.5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/tl_all_1.0.jpg
- **name:** chain_words
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/gfx/chain_words.html
  
  #### modes
  
  Transparent layer. write (01-27: each word rises as it is spoken, FBI amber), settle (06-08: a dot-and-bar row breaks into four pieces that slide under the pieces, and the faint words rise out of them), faint (07-05), lit1..lit4 (07-06..07-09: the n-th word brightens to amber in 10 frames from the match cut), pair (10-10: GIRL and OTHER PLAYER, amber), void (11-10: all four amber on relay_void.line), break (11-11: PARENT dims over 12 frames), plate (an opaque composite of a LIT state from final_chain_0/4 and the per-piece mattes, in linear light, at the plate's size; tested on synthetic stand-ins for 0001 and 2), main (PLAN.state). Positions come from data/chain_words.json. A stage file is used when it exists: out/stages/relay_void/word_positions.json exists now and is used, its word_px and max_width_px; over the relay_void preview p1_line_1111 the words sit under each pool. For game_table, the page reads any four-point .json in out/stages/game_table (except two_positions.json); until one exists it uses the shot plan's stand-ins. A missing file is never fetched; the page checks the file:// directory listing first, because tools/page_render.js fails on any console error. PLAN.follow makes the words ride the plate's push; measured against assemble.py move_affine, a 3 % push moves the word box to the expected pixel. Data can be swapped with #data=<file>.
  
  #### plan_fields
  
  state, set (chain|void), words, res, show, lit (mask '0001' or a count), at ([0.35,1.3,2.35,3.3]), t0, size, follow ({push, frames} or {size, zoom, c0, c1, frames, at} from the EDL), under (preview: composite drawn under the words)
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_write_1.0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_write_4.4.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_settle_0.25.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_settle_0.75.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_settle_1.05.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_settle_1.2.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_settle_2.5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_faint_1.5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_lit1_0.2.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_lit3_1.0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_lit4_1.0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_pair_1.5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_void_1.8.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_void_over_1.8.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_break_0.3.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_break_1.5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/chain_break_over_1.5.jpg
- **name:** table_thread
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/gfx/table_thread.html
  
  #### modes
  
  Transparent layer. draw (06-05, 11-04: a thin amber thread draws from the left pawn's base to the right one's in 20 frames, ioCubic, with a soft bright head; it sags very slightly toward camera, stops at each base's edge, and has a faint warm line of light on the table under it), on (10-09: present from the first frame), main (PLAN.state, default on). Pawn bases come from out/stages/game_table/two_positions.json in any plain shape once the stage writes it; until then, the stand-ins in gfx/data/table_thread.json. PLAN.follow keeps it on the table under the push. Checked over a synthetic two-pawn stand-in.
  
  #### plan_fields
  
  state, at (0.7), frames (20), pawns, res, r (base inset, fraction of plate width), bow (0.018), width (1.7 px), follow ({push, frames} or the EDL move)
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/thread_draw_0.85.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/thread_draw_1.1.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/thread_draw_1.3.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/thread_draw_2.6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/thread_on_1.0.jpg
- **name:** split_frame
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/gfx/split_frame.html
  
  #### modes
  
  Opaque, full frame. open (04-08: the gap opens 0 to 8 px from the centre in 12 frames as both plates slide 90 px outward, so the first frame is never dark), left (04-09: left lit, the right dims to 0.42 over 0.9 s, the left cuts to the porch at the swap time, push 2 %), right (04-10: the left dims, push 2 %), pulse (06-14: the split returns, then the gap pulses once in cold light over about 1.1 s), main (PLAN.state). Each panel has a soft inner-edge shadow. Plates come from gfx/data/split_frame.json: keys map to candidate files, and all are preloaded before READY because PLAN arrives later. *_graded files are drawn as they are; raw frames get the film's grade in the page (scenes/shoot.py curves, saturation 0.55, vignette), because the assembler does not grade gfx shots. Tested against shoot.py's own graded door preview: mean within about 1.3 levels. A key with no file draws a dark panel with no label and is listed in window.MISSING. Right now all seven keys are missing, because no stage has delivered them.
  
  #### plan_fields
  
  state, left / right ({plate, c:[x,y], z, swap:{at, plate, c}}), lit (left|right), dim (0), dimTo (0.42), part (0.08), pulse (2.4), push (%), dur (s), gap (8)
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/split_open_0.0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/split_open_0.25.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/split_open_1.5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/split_left_0.5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/split_left_2.0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/split_left_4.0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/split_right_2.0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/split_pulse_1.0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/split_pulse_2.95.jpg

## notes

All six time graphics are built and every mode the plan uses has stills. The contact sheet is /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/time/sheet.jpg (54 labelled stills; the folder is about 5 MB). Every page passed tools/page_render.js with exit 0 and no console errors: a still for each page, plus a 12-frame sequence of chain_words (1920x1080 argb).

Files I wrote:
- gfx/calendar.html, gfx/day_grid.html, gfx/timeline.html, gfx/chain_words.html, gfx/table_thread.html, gfx/split_frame.html
- gfx/data/chain_words.json, gfx/data/table_thread.json, gfx/data/split_frame.json
- gfx/data/time_overrides.json: advisory. Nothing reads it. It gives per-shot fields in the overrides.json shape: plan state and times, plate fixes, move fixes and follow.

Nothing else was edited, and nothing was committed. No names appear anywhere in my files.

Stand-ins, since no final plates exist yet:
- The chain words were checked on a dark ground and on synthetic chain renders and mattes. The relay_void words were also checked over the real preview out/stages/relay_void/p1_line_1111_graded.png; its word_positions.json is used live.
- The thread was checked over a synthetic two-pawn plate.
- The split was checked over graded previews copied from house_exterior and canyon_river.
- All of these test files were made in /dev/shm and have been deleted.

How the pages read stage files: tools/page_render.js fails on any console error, and assemble.py stops the whole cut when it fails. So my pages never fetch a missing file. They check the file:// directory listing first, which Chromium serves without errors.

For the lead (I did not touch these files):
1. make_cut plate_of builds the dial plate name as `<cam>_{'lit': '0001'}` from the dict, so no dial plate is ever found. Every chain and line shot falls back to final_chain.png or final_line.png, which do not exist. time_overrides.json sets the plates directly.
2. make_cut parse_move turns "static" and "match cut from ..." into the default push of 3 %. That would zoom the chain's match cuts (07-05..07-09) and the relay_void line shots out of register, so the overrides set {"push": 0}.
3. 07-14's gfx "calendar+counter" names a page that does not exist. Use tex calendar/screen with state nov1, plus the type group's counter layer (both are in the overrides).
4. The assembler moves a plate but not the layers over it. chain_words and table_thread take PLAN.follow, either {push, frames} or the EDL source move. It matches move_affine to the pixel.
5. Voice-clock anchors are not resolved in gfx plans. My times are seconds estimated from each line's letters (there is no word clock), so re-check them by ear.
6. FBI-only (LIT 0001) needs the composite. The command is in time_overrides.json under _chain_plates; it writes out/gfx/time/plates/final_chain_0001.png once game_table delivers final_chain_0, final_chain_4 and the four mattes. For LIT 1-3, use the stage's chain_1..3 if it renders them, otherwise the composite.
7. The calendar page texture assumes aspect 0.813 (W/H). Set PLAN.aspect from page_calendar's corners when search_desk delivers.
8. On the scratch clock, 10-16 lasts about 0.08 s, because the next shot starts almost at once. Check the plan.
9. 04-08's left panel uses search_desk.map, which is a blank board with pins and thread (the map is drawn on it by another group). For the split you can accept that, or point split_frame.json's "map" key at a still of the composited map shot.
10. File names I guessed by the final_<cam> rule: search_desk final_map, final_deputy and final_wide, and lake_town final_porch_night. The house_exterior amber0/amber1 names and basement_room final_window_night are exactly as their briefs give them.
11. day_grid draws its own "521". The type group already drops the automatic counter on 12-08, which is consistent. If you would rather keep the counter, set PLAN.num to false.
12. Disk: 12 GB free. About 121 stale /tmp/platetype-* folders (about 200 MB each, made by ../prize-that-became-a-prison/gfx/plate_type.py) are not mine, so I left them.

From memory: I read three notes: no on-screen labels, straight cuts with no black transitions, and verify video edits enlarged before reporting. They agree with the brief. The split's parting was designed so its first frame is never dark, following the second note. I found nothing new that belongs in the user's general memory.

## not_done

- Not checked over any real final plate: game_table, search_desk, lake_town and basement_room have not delivered. The chain words use the shot plan's stand-in positions until game_table writes a positions file, and the thread uses stand-in pawn bases until it writes out/stages/game_table/two_positions.json.
- The calendar has not been checked through composite.py on the real search_desk.calendar plate and corner pins; its texture aspect still needs page_calendar's real aspect.
- split_frame has not been seen with its real plates. All seven plate keys currently resolve to dark panels (window.MISSING).
- The FBI-only chain plate (final_chain_0001.png) is not produced; it needs the stage's renders and mattes.
- Shot timings in gfx/data/time_overrides.json are estimated from each line's letters, not measured by ear or from word timings.
- No full-length sequences were rendered, as the brief asked; only stills and one 12-frame sequence.
- The make_cut and assemble issues (dial plate naming, 'static' parsed as push 3 %, the calendar+counter page name, layers not following the plate's move, gfx plan anchors) are reported but not fixed: those files belong to another group.
