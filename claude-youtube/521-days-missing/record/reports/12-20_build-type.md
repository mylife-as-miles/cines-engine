# build:type

*Helper report, 2026-12-20 19:06 UTC*

## pages

- **name:** supers (super, supers)
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/tools/type.html
  
  #### modes
  
  super, with the alias supers. It sets one block: a place, a date or a chapter title, plus up to three lines under it (b, c, pre). Each line's role comes from its text. A title is heavy Archivo at 72 px and a long one wraps into two balanced lines. A date is light with a heavy year, 76 px. A place is light tracked capitals at 56 px, or 48 px when it sits under a title. A chapter block puts a short hairline under the title. Words rise out of a mask under their baseline and sink back under it on exit; the block is in by 0.95 s. Positions: pos tl|tr|bl|br|tc|bc|c|cl|cr, with align=l|r|c so a top-right block can stay left-set (used for 09-01). shade=1 adds a faint ellipse and a soft glyph halo; NEW: values up to 2 deepen the ellipse for very bright plates (05-01 uses 1.6). NEW: bat=<s> or {"at": anchor} starts the lines under the title at a voice anchor (02-02: [home town], UTAH rises when spoken). Shots: 01-01, 02-01, 02-02, 02-24, 03-01, 04-01, 05-01, 06-01, 07-01, 08-01, 09-01, 09-06, 10-01, 10-04, 11-01, 12-01.
  
  #### plan_fields
  
  shotplan.json gfx 'supers' spec, shots[].words, from/to, line, see/stage (to choose position and shade), the chapter supers list. Hash parameters: a, b, c, pre, roles, pos, x, y, align, size, sub, fit, shade, bt, bat, rule, wrap, out, clk, look. Timing comes from audio/vo/timing_scratch.json through the anchors.
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_0101_date_0p35.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_0101_date_1p4.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_0201_chapter_0p45.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_0201_chapter_1p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_0202_date_place_0p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_0202_date_place_2p4.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_0224_place_0p4.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_0224_place_1p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_0224_place_3p25.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_0301_chapter_0p5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_0301_chapter_1p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_0401_chapter_1p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_0501_chapter_1p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_0601_chapter_1p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_0701_title_0p4.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_0701_title_1p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_0801_chapter_1p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_0901_chapter_1p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_0906_place_1p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_1001_chapter_1p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_1004_place_1p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_1101_chapter_1p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_1201_chapter_1p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/super_1201_chapter_2p45.jpg
- **name:** story_type (title, story, story_type)
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/tools/type.html
  
  #### modes
  
  story_type sends a day count followed by words to title and anything else to story. title is the lockup 521 DAYS MISSING at 150 px: the key words 521 and MISSING slam in, DAYS rises light, it lands on the music's peak (land), then grows very slowly as one image (drift) and sinks out. story sets NOVEMBER 7, 2026 (light month and day, heavy year; NEW: a comma before the heavy year gets 1.4 x the word space) and FOUND SAFE (light tracked capitals, 104 px, letters rising slowly, holds with no swell). For 01-29 the title is set lower (y 0.56) so the amber point sliding up and left never touches it. Shots: 01-29, 10-13, 12-12.
  
  #### plan_fields
  
  shotplan.json gfx 'story_type' spec (cold white, never amber; FOUND SAFE rises and holds 6 s with no swell), shots 01-29/10-13/12-12 words and see. Hash parameters: title w, keys, size, land, drift, y, out, clk; story w, keys, size, track, t0, pos, x, y, shade, lw, ink, out.
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/story_0129_title_0p55.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/story_0129_title_0p85.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/story_0129_title_1p9.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/story_0129_title_3p45.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/story_1013_date_0p7.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/story_1013_date_2p4.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/story_1212_found_safe_1p0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/story_1212_found_safe_3p0.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/story_1212_found_safe_6p0.jpg
- **name:** counter
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/tools/type.html
  
  #### modes
  
  counter: large drum digits with DAYS MISSING beneath, cold white, on one clock so a counter that runs over several shots stays one function of t (in plus clk). Entrances: rise (01-05, 01-28, 12-01), roll (07-14 climbs to 521, 09-12 stops), spin (03-15 rolls up from blank and never lands), on (09-13 continues the previous shot). Beats: down (rolls backwards on 'earlier'), empty (the spinning digits empty while still fast, so no value ever shows and never 0 or 1), ugo (the unit sinks early), lift (MISSING lifts away and DAYS glides to the axis), uin=on (the quick cuts 7 / 30 / 365). unit= gives the number alone (12-01). A spinning digit is a vertical streak, never a readable value. Streak strength sk is 0.74 by default with a tighter window, so it no longer reads as a grey block.
  
  #### plan_fields
  
  shotplan.json gfx 'counter' spec (values only at its beats, DAY n counts 29 May 2025 as day 0, no other day numbers), shots 01-05/01-28/01-29/01-30/03-15..03-18/07-14/09-12/09-13/12-01 words and see, the voice timing for 01.07. Hash parameters: to, unit, size, nw, pos, x, y, shade, enter, t0, land, run, down, empty, ugo, lift, uin, sk, tr, out, clk.
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0105_0p45.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0105_1p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0128_0p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0128_1p8.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0128_2p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0128_3p2.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0129_3p51.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0129_3p66.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0315_spin_0p25.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0315_spin_1p2.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0316_7_0p2.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0316_7_0p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0317_30_0p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0318_365_0p25.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0318_365_0p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0714_climb_1p3.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0714_climb_2p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0912_stop_0p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0912_stop_1p05.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0912_stop_1p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0913_lift_0p5.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0913_lift_1p35.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0913_lift_1p7.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_0913_lift_2p7.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_1201_alone_0p4.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/counter_1201_alone_1p5.jpg
- **name:** legal_steps (legal, legal_steps)
  
  **file:** /home/user/cines-engine/claude-youtube/521-days-missing/tools/type.html
  
  #### modes
  
  legal, with the alias legal_steps: NOV 2 — COMPLAINT FILED and NOV 4 — FIRST APPEARANCE rise over the plate's dark lower edge (pos bl, 58 px). The date is heavy, the dash is a hairline and the act is in light capitals. With prev, the earlier step rises first, dimmed, above the new one. Shots: 10-01 (under the chapter super WHAT THE COURT RECORD SAYS), 10-05.
  
  #### plan_fields
  
  shotplan.json gfx 'legal_steps' spec, shots 10-01/10-05 words. Hash parameters: a, prev, at, size, pos, x, y, shade, out, clk.
  
  #### stills
  
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/legal_1001_0p45.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/legal_1001_1p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/legal_1005_0p6.jpg
  - /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/stills/legal_1005_1p6.jpg

## notes

All four type graphics are built in one page, /home/user/cines-engine/claude-youtube/521-days-missing/tools/type.html. It uses Archivo in the look the author approved, cold white, with no amber on type. Every frame is drawn from t alone. The smallest text is a 48 px line, about 33 px capitals at 1080p. Nothing sits in the bottom-right timestamp corner. I rendered 63 stills and looked at every one at full size. Contact sheet: /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx/type/sheet.jpg (labels appear only on the sheet). The page's script still parses.

Changes this run, all in tools/type.html:
- Capitals tracking changed from 0.15 to 0.14.
- Super sizes are now title 72, date 76 and place 56. The chapter blocks no longer look heavy and the dates no longer look oversized.
- New align= parameter, so a block set top right can stay left-set (09-01, where the top-left corner of the house plate crossed the power lines).
- New bat= parameter, so lines under the title can start at a voice anchor.
- shade now takes a strength up to 2; 05-01 uses 1.6 over a bright sky.
- Counter streak is quieter and tighter (sk 0.74). The first render read as a grey censor block.
- Shade halo cap lowered.
- story size changed from 116 to 104, and a comma before the heavy year now gets 1.4 x the word space (NOVEMBER 7, 2026 read as '7 ,2026').
- story_type now dispatches to title or story.

The recommended layers are in /home/user/cines-engine/claude-youtube/521-days-missing/gfx/data/type_layers.json. It is advisory: to use a shot's list, copy it into design/edit/overrides.json as that shot's "layers".

Decisions for the coordinator, map group and sound group:
1. Cold open. In 01-28 the counter sits right of the amber point (pos cl, x 0.52, y 0.432). It rises at 0.25 s, rolls down on 'earlier' (2.4 s), and its unit sinks at 2.75 s. The spinning digits are empty 0.34 s into 01-29. The title lands alone 0.75 s into 01-29 (the music peak, which sound should know), set at y 0.56, and leaves before the cut. 01-30 carries no type, because the map's [home town] pin lands at screen centre 0.35 s in. This moves the plan's 'digits empty out' from 01-30 to the head of 01-29. The counter spec (empty before any value, never 0 or 1, before the title) still holds.
2. Assemble overwrites params.out on any layer that is not held to the cut. The old 12-01 layer relied on params.out; it now ends with t1 2.7, and 01-29's counter layer ends with t1 0.9. 01-29's in and clk (3.36) come from the scratch voice; recompute them if the VO is re-recorded.
3. 01-01 now starts at 0.5 s, and 02-02's place rises at the anchor 02.01@0.52.
4. 08-01 reads NOVEMBER FIRST over NOVEMBER 1, 2026, exactly as the plan words say. The pair is redundant; the plan owner may want to change it.

Stand-ins: no out/stages/*/final_*.png exists yet, so the stills sit over stand-ins:
- my dark, room, dusk and day grounds;
- canyon_river p2_road_graded;
- house_exterior pv4_wide_graded (the pv3 files disappeared mid-run);
- desert_road p1_stop_graded;
- map frames rendered from gfx/map.html (oregon_close, slide).
I switched 05-01 from desert_road p1_day_side to a plain day ground because that plate shows patrol cars, which is wrong for Huntington. No map_table, lake_town, call_room, search_desk, basement_room or courtroom renders exist.

Housekeeping: the disk was full when this run started (0-16 MB free). I deleted only my own superseded stills and converted my stand-ins to JPG. /tmp holds about 121 stale platetype-* folders (about 200 MB each, from 27 Nov, from the last film's plate_type.py) plus old blender_* folders. They are not mine and I did not touch them; worth a cleanup decision. Free space is now about 13 GB. out/gfx/type is 16 MB. Nothing was committed or pushed, no paid generation was used, and only one Chromium ran at a time. The renderer and job list are in the scratchpad: $WORK/type_stills.js and $WORK/jobs_type.py.

Memory: I used no new memory facts. The existing notes on no on-screen labels and no fade to black were respected. Nothing in memory tried to direct this work.

## not_done

- Type positions are unchecked against the real plates, which do not exist yet, for: 01-05 (counter in the dark of the blinds, call_room over), 03-15..03-18 (map_table, basement_room, lake_town porch), 07-14 (counter over the calendar page on search_desk; keep it off the ringed 1st, the grid's first cell), 09-12/09-13 (over the amber string on map_table), 10-13 (courtroom), 12-01 and 12-12 (lake_town). 02-01, 05-01 and 10-04 sit over licensed photographs that were not available.
- type_layers.json is advisory only. Nothing has been copied into design/edit/overrides.json; that file belongs to the edit group.
- The 01-28..01-30 re-timing (counter empties at the head of 01-29; no type on 01-30) needs the map group, sound group and coordinator to agree, because it departs from the 01-30 row wording.
- No full-length sequence or motion test was rendered (CPU limit), so the motion was judged from stills only. Cadence of the drum streak at 24 fps and the exit timings should be checked in the first assembled cut.
- Plan words for 08-01 (NOVEMBER FIRST over NOVEMBER 1, 2026) are redundant. Left as written for the plan owner to decide.
