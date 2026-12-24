# shot-plan

*Helper report, 2026-12-03 23:41 UTC*

**plan_md:** /home/user/cines-engine/claude-youtube/521-days-missing/design/SHOTPLAN.md

**plan_json:** /home/user/cines-engine/claude-youtube/521-days-missing/design/shotplan.json

## base

T2 "The distance" (highest judges' total, 13.5). It is kept as the spine: the map, the cold ruler, the climbing day counter, the map_table string that turns amber at 08.06, the closed night door that opens by day on the same pixel, amber only on the signal with none from 02.07 to 05.03 (2 min 44 s of film), and Archivo supers instead of the rejected serif.

Grafts:
- From T1: two phones in one frame, built from canyon_river with a new water_close camera instead of T1's river_bed stage. The lobby folding into one row. Grey lobby rows. The amber line rising out of the map plane. The patrol-car fallback (no cars at the house). The HARD notes written into each hard-line row.
- From T3: the cold-open chain with only the FBI block lit (0001), with the words written as they are spoken. The shorthand breaking into the four chain words. relay_void in chapter 11 only, with four objects and no free-standing door; the real open door carries RESCUE, and 'remove any one' is LIT 1111 to 1101. The chair turning from desk to door as a match cut. The speakerphone light going from cold to amber at 07.03. The hard line 03.03 shot outside and far away. The girl's figure moved to 05.07. Record pages framed without identifiers and soft until verified. Marks only under the record's own caution.

Cuts:
- Every mileage figure.
- The day numbers 490 and 504, and any DAY 0 or DAY 1.
- The second chain pass in chapter 07.
- The route out of [home town] (road_out).
- The map with borders lighting at 10.01, the Boise map point, and the extra map returns.
- The calendar riffle over the map board.
- The game's name set as type.
- The timeline event on the knife line.
- The girl_room dawn shot, and the game table in the last 30 s.

Ending: the porch light switching off (T1) was rejected on the safety ruling. The film ends on a match cut from the night lake to dawn on the same framing, then FOUND SAFE.

The plan was validated by loading the JSON in Python:
- All 91 lines from 01.01 to 12.07 are covered from 0 to 1 with no gap or overlap, and the shots are in film order.
- Every stage and camera exists in stages.json or is listed in stage_requests.
- Every graphic a shot uses has a spec.
- No shot between the river (02.07) and the Wi-Fi reset (05.03) carries amber.

The generator and validator are in $WORK/shotplan/: shots.py holds the data, build.py writes both files, and validate.py checks them. Memory was not used. No name of the girl, the other child or the parent appears in either file.

**shot_count:** 227

**distinct_3d_frames:** 74

**graphics_count:** 19

## stage_requests

- **stage:** all stages
  
  **cam:** all
  
  **is_new_stage:** False
  
  #### what
  
  Write a depth (Z) pass beside every final render so the edit can move each still as parallax layers, never as a flat 2D zoom. Plates that are cut as inserts render at 2560x1440: call_room.listen, call_room.over, game_table.ring, desert_road.day_response, desert_road.night_away, desert_road.stop, lake_town.porch (dusk), lake_town.street (dusk), girl_room.wide and canyon_river.road.
- **stage:** house_exterior
  
  **cam:** wide, approach, window, high, road_far
  
  **is_new_stage:** False
  
  #### what
  
  Add a dial AMBER=0|1 at TIME=night. AMBER=0 keeps the basement window dark (chapters 03-04, 05.02 and the hard line 03.03). AMBER=1 gives the faint amber glow (the cold open, and from 05.04 on). Nothing else may change between the two renders, so they register.
- **stage:** house_exterior
  
  **cam:** road_far
  
  **is_new_stage:** False
  
  #### what
  
  New camera, about 135 mm, from far down the valley and low: fence posts and dry grass in the foreground, three hazed layers of hills, the house a dark speck a third of the way in, and sky over two thirds of the frame. It must not look like a toy. Render at night with AMBER=0 and with AMBER=1.
- **stage:** house_exterior
  
  **cam:** door
  
  **is_new_stage:** False
  
  #### what
  
  The door camera at TIME=afternoon with CARS=0: the door standing open in flat daylight, nobody in frame. It must register to the pixel with the night render (same camera and lens; only TIME changes) for the 09.01 match cut. The frame is held, so the porch materials must be real.
- **stage:** house_exterior
  
  **cam:** wide
  
  **is_new_stage:** False
  
  #### what
  
  Add a dial CARS=0|1 at TIME=afternoon. This plan uses CARS=0 only: no patrol cars at the house and no people; the cars appear only on desert_road. The front door is open. The afternoon 'street' frame is not used.
- **stage:** basement_room
  
  **cam:** phone
  
  **is_new_stage:** False
  
  #### what
  
  Add a dial PHONE=off|dark|on (no phone, black glass, lit). Frame it so the screen's centre sits at P (x 0.50, y 0.56), at the same size as the phone in canyon_river.water_close. Render the dark and lit states with identical seeds, and return the screen corners.
- **stage:** basement_room
  
  **cam:** room, window, stairs_door
  
  **is_new_stage:** False
  
  #### what
  
  room and window at TIME=day with PHONE=off. window also at TIME=night with PHONE=off. stairs_door is rendered once at PHONE=off with nothing amber in frame, because it is reused after the phone exists.
- **stage:** basement_room
  
  **cam:** figure
  
  **is_new_stage:** False
  
  #### what
  
  One render only: the small hooded statue seen from behind and at a level angle, bent toward the glow, with the hands hidden by the body and no facial feature visible. Check it enlarged.
- **stage:** canyon_river
  
  **cam:** water
  
  **is_new_stage:** False
  
  #### what
  
  A 24-frame sequence with the camera locked: rings spreading and the amber glow descending, with the glow and the phone at P. Composite the amber from a mask after the grade, because the current grade turns it nearly white.
- **stage:** canyon_river
  
  **cam:** water_close
  
  **is_new_stage:** False
  
  #### what
  
  New camera, closer through the black water onto the phone under the surface: screen dark, rings faint, the phone at P and the same size in frame as basement_room.phone. Keep it cold and stylised: no river-bed stones, nothing that reads as recovered evidence.
- **stage:** call_room
  
  **cam:** speaker
  
  **is_new_stage:** False
  
  #### what
  
  New camera, close on the speakerphone with its small light lit amber; the cold state is made in the comp by recolouring that light. The laptop glows soft behind. No pen may lie across a notepad anywhere in the room.
- **stage:** game_table
  
  **cam:** chain
  
  **is_new_stage:** False
  
  #### what
  
  Render LIT=0 and LIT=4 only, plus a matte pass for each piece, so that LIT=1, 2, 3 and the FBI-only state 0001 can be composited. If the composites read false, render those four states as well (+4 frames).
- **stage:** game_table
  
  **cam:** ring_out
  
  **is_new_stage:** False
  
  #### what
  
  New camera: one pawn alone just outside the lamp's pool, with the ring soft in the light behind. Low, shallow focus, never square-on.
- **stage:** game_table
  
  **cam:** two
  
  **is_new_stage:** False
  
  **what:** Keep the table clear between the two pawns for the composited amber thread, and return the two pawns' base positions.
- **stage:** gamer_room
  
  **cam:** chair
  
  **is_new_stage:** False
  
  #### what
  
  Add a dial CHAIR=desk|door, with identical framing for both states, for the match cut at 06.08 to 06.09. The desk camera uses CHAIR=door.
- **stage:** lake_town
  
  **cam:** lake, dawn_lake
  
  **is_new_stage:** False
  
  #### what
  
  The lake framing at TIME=night and at TIME=dawn must register to the pixel, because the film's last cut is a match cut from night to dawn. The dawn is pale gold behind the mountains, cool at the edges, with no flare.
- **stage:** map_table
  
  **cam:** string_low
  
  **is_new_stage:** True
  
  #### what
  
  New small stage; it can be built as a dial of evidence_table. It holds a matt paper map sheet page_map about 1.2 x 0.8 m, two cold-white map pins, and a taut thin cotton string between them. Dial STRING=cold|amber. The string_low camera is 85 mm at f/2, 3 cm above the paper, looking along the string. Hero: a 48-frame move at STRING=amber.
- **stage:** relay_void
  
  **cam:** line, headset, handset, laptop
  
  **is_new_stage:** True
  
  #### what
  
  New void stage, used in chapter 11 only. Four real-sized objects sit in four overhead pools along a receding diagonal: the slab phone (amber screen), a headset, a household phone lying face down, and an open laptop. A thin amber line on the floor joins the lit pools. Dial LIT as a mask: 1000, 1100, 1110, 1111 and 1101. The line camera leaves clear floor under each pool for a word and returns those positions; headset, handset and laptop are closes. No door frame and no people; keep angles low and never square-on.
- **stage:** evidence_table
  
  **cam:** page, page_foot, overhead
  
  **is_new_stage:** True
  
  #### what
  
  New to this film: copy the last film's evidence_table and remove its props. Re-grade the lamp neutral-cold, leave the pages blank for the typeset records, and return the page corners. The framing must never include a name, initials or a victim designation.

## gfx

- **name:** supers
  
  #### spec
  
  Chapter titles, places and dates in Archivo, cold white, rising over 22 frames on the dark part of an establishing shot, never on black; held 3-4 s.
  
  **shots:** 16
- **name:** story_type
  
  #### spec
  
  The title lockup 521 DAYS MISSING, NOVEMBER 7, 2026 and FOUND SAFE in the supers' type, cold white. FOUND SAFE holds 6 s with no swell under it.
  
  **shots:** 3
- **name:** counter
  
  #### spec
  
  Rolling digits with DAYS MISSING beneath, cold white. It shows values only at its beats: 521; a roll down in the title that empties before any value; 7, 30 and 365; 521 again; the stop at 09.06, where MISSING lifts away. 29 May 2025 counts as day 0, and no other day numbers appear.
  
  **shots:** 12
- **name:** map
  
  #### spec
  
  One fixed projection of Utah, Idaho and Oregon in cold lines. It shows only what the narration says: [home town], a cold point at Huntington from 02.03, plain arcs with no road or pickup town, a ruler with no mileage, and a soft zone over Oregon that tightens to a point at 08.06. Amber appears only on the live signal; the line leaving Oregon rises out of the map plane. Borders never light.
  
  **shots:** 20
- **name:** map_continent
  
  #### spec
  
  North America at night: points arriving from everywhere at 04.01; at 11.05 the wider online world as faint points, with one path lit amber.
  
  **shots:** 3
- **name:** calendar
  
  #### spec
  
  Plain paper wall-calendar pages from May 2025 to November 2026, past days crossed in pencil. States: page flips; NOVEMBER with the 1st ringed; the 2nd and 4th ringed; and the May and November pages side by side.
  
  **shots:** 6
- **name:** day_grid
  
  #### spec
  
  521 small cold squares, one per day, grouped by month. The view pulls back to show them all, then the last square fills.
  
  **shots:** 2
- **name:** phone_status
  
  #### spec
  
  An unbranded status screen on the phone plate: NO SERVICE in cold white, then the Wi-Fi mark in amber with Wi-Fi CONNECTED. A wordless paths state shows a dashed line to a tower glyph that stops short, and amber arcs leaving the frame. No router, network name or password.
  
  **shots:** 4
- **name:** call_window
  
  #### spec
  
  Two tiles of undifferentiated blurred shapes, so nothing stands for her. An amber waveform runs on smooth noise, never driven by a voice, and never changes on any word. A waiting state shows empty tiles and a flat cold line.
  
  **shots:** 10
- **name:** lobby
  
  #### spec
  
  Ten grey rows, each a dot and a blank bar, with no names and no game palette; only her dot is amber. States: two rows joined by a line, the rows folding into one, and every row cold.
  
  **shots:** 8
- **name:** platform_panel
  
  #### spec
  
  A blank panel with one amber dot standing for another platform, with no messages; full frame and on the other player's monitor.
  
  **shots:** 3
- **name:** table_thread
  
  **spec:** A thin amber thread drawn between the two pawns on game_table.two over 20 frames.
  
  **shots:** 3
- **name:** chain_words
  
  #### spec
  
  GIRL, OTHER PLAYER, PARENT, FBI under the four chain pieces and under the four relay pools. The words light in step with their piece, are written as spoken at 01.06, and PARENT dims at 11.04. It also composites the chain's LIT states.
  
  **shots:** 10
- **name:** timeline
  
  #### spec
  
  TIP, VIDEO CALL, POLICE RESPONSE, SAFE RECOVERY; each node lights amber in 10 frames at 07.07, 08.08 and 09.05. Never on the knife line.
  
  **shots:** 4
- **name:** records
  
  #### spec
  
  The verified release text typeset in IBM Plex Mono on the evidence-table pages. A pale cold mark appears only under neutral phrases or the record's own cautions. No name, initials or victim designation, and no redaction bars. Pages stay soft and unmarked until verified.
  
  **shots:** 14
- **name:** legal_steps
  
  **spec:** NOV 2 — COMPLAINT FILED and NOV 4 — FIRST APPEARANCE, rising over the dark edge of the plate.
  
  **shots:** 2
- **name:** split_frame
  
  #### spec
  
  Two plates side by side with a thin cold gap that parts from the centre. One side lights while the other dims, a panel can change plates, and the gap can pulse.
  
  **shots:** 4
- **name:** search_pins
  
  #### spec
  
  Cold pins and thread on the search_desk map board, all in Utah. At 04.01 they spread across the board and past its edges, but never to Huntington or anywhere in Oregon.
  
  **shots:** 5
- **name:** speaker_light
  
  **spec:** Recolours the speakerphone's light from cold to amber inside the shot at 07.03; it is steady amber at 11.06.
  
  **shots:** 2

## open_questions

- Stills: every 3D shot is a still moved as depth-pass parallax, and only the canyon water (24 frames) and the amber string (48 frames) get real moves. The author rejected flat 2D pushes on the last film. Is parallax on stills acceptable here, or should the budget for real moves grow?
- Cut rate: the cold open has 30 cuts in 72 s, and the first three minutes have 70 cuts (27, 22 and 21 a minute). That is about twice the treatments' rate but still under the references' 41-44 in the fastest minute. Should it go faster?
- Chapter 06's super drops the game's name and reads THE STRANGER / OCTOBER 2026, so that a real brand is never set as type. Does the author agree?
- The viral shorthand is never typed: the lobby folds into one row, which breaks into the four chain words. Does the author want SHE ASKED FOR HELP set as type, without the game's name?
- Ending: the porch light switching off at dawn was rejected because it invents a family fact and stages a homecoming. The film instead ends on a match cut from the night lake to dawn, then FOUND SAFE. Agreed?
- 10.04 and 10.05 are out of date: an indictment was reported on 10 November (one source says 11 November), he was ordered detained, and the case moved to the District of Utah. Should the narration be updated?
- 02.01 says [home town], but the complaint is reported to put the pickup in Perry, Utah. The map names no pickup town and draws no route. Should Perry appear anywhere, or should the line change?
- 09.03 says 'arrested separately', which conflicts with outlets quoting the FBI statement as 'found with her'. If the conflict is confirmed, desert_road.stop comes out and the timeline carries the line.
- 02.02 (the mother's interviews), 09.02 (protective custody and medical care) and 08.09 ('that afternoon') have no source. The pictures under them assert nothing, but the narration may need the author's word.
- No official record has been read yet, so every document shot stays soft and unmarked until its text is verified. The online-spaces warning may be in the FBI's wording rather than the Justice Department's.
- Photographs C02, C12/C14 and C19 have not been viewed and their licences are not confirmed. Each has a 3D fallback, and the Huntington photograph must not show any house.
- Are chapter titles allowed on screen as supers? DECISIONS lists story typography as only dates, places, the day count, the chain words and document text.
