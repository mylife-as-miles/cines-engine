# Re-plan shots for the V2 script

*Helper report, 2026-12-20 21:10 UTC*

## Result

The V2 shot plan is written and timed from the final narration.

- **`/home/user/cines-engine/claude-youtube/521-days-missing/design/SHOTPLAN_V2.md`**: the readable plan, laid out by chapter.
- **`/home/user/cines-engine/claude-youtube/521-days-missing/design/shotplan_v2.json`**: the same plan as data, in V1's schema.
  - It has `chapters`, `shots`, `stage_requests`, `gfx` and `sound`, plus `head`, `holds`, `tail`, `name` and `lines`.
  - I added three top-level keys: `voice` (the V2 timing file), `plates` (each shot mapped to its final render file) and `cast`.

Nothing was rendered, committed or pushed. No existing file was changed; `git status` in `design/` shows only these two new files.

## Shot count and runtime

- **92 shots in 5:14.9.** That is 311.5 s of narration, plus 1.0 s of room tone before the first word, holds of 1.2 s after 01.04 and 1.0 s after 06.04, and a 0.2 s tail so the closing black runs exactly 3.0 s.
- **Shot length:** the average is 3.4 s.
  - The shortest shots (1.6–1.9 s) are mostly pairs of identical framings where only the light changes, so each pair reads as one shot.
  - The longest is the courtroom shot at 8.6 s, held so the legal card is never cut under.
- **Your four chapters:**

  | Chapter | Time | Shots | Title on screen |
  |---|---|---|---|
  | 1 The call | 0:00–0:30.2 | 10 | none |
  | 2 Goodnight | 0:30.2–2:25.1 | 32 | GOODNIGHT / MAY 29, 2025 / UTAH, on the street at night |
  | 3 The articles | 2:25.1–3:39.0 | 24 | THE ARTICLES, on the Huntington house |
  | 4 November first | 3:39.0–5:14.9 | 26 | NOVEMBER FIRST, on the FBI meeting room |

  Titles sit in the plan's `chapters`. The five old section breaks inside chapters play straight through with no card.
- **Timing:** all 50 lines use the new durations, after the re-record.
  - Cuts land on words. I took word start times from a speech-to-text pass over each take (analysis only) and put each cut 0.04 s before its word.
  - All on-screen words and notes use the approved wordings in `lines_in.json`.
- **Validated:** I ran `tools/make_cut.py` on the plan with its output sent to the scratchpad. It accepted the plan and the shot order, and its clock matches the plan's times to within 0.005 s. It did not write `design/edit/cut.json`.
- **Ready now:** 54 distinct 3D frames are needed and 18 already exist as finished renders. 30 of the 92 shots (94 s) can be cut today; they are listed in the plan.

## New stage and graphics requests

**Stages** (full specs and output file names are in the plan):
- **relay_void, new cameras:**
  - `phones`: two phone silhouettes, with a light setting where both are dark, then only the second lit amber.
  - `phone_one`: the first phone alone, lit or dark.
- **lake_town:**
  - Night renders of `porch`, `street` and `window`.
  - New cameras: `driveway` (dawn, the jacket on the concrete, with and without an unmarked SUV), `vigil` (night; candles kept near white, never amber; no people, photo or poster) and `drone` (dawn, the lake out of frame).
- **girl_room:**
  - A dawn version, a "packed" version, and the jacket removed from the chair. The backpack goes in the packed version.
  - A new `console` camera showing the empty place on the shelf. The existing `cable` render is reused.
- **basement_room (new stage):** `phone` (dark or lit), `call` and `call_wide` (her from behind, small, the phone's back to camera), and `wall` (empty).
- **call_room (new stage):** `wide`, `listen`, `over` and `speaker`. The laptop face is only a plain glow, and there is no pen or blade shape in the room.
- **gamer_room (new stage):** `screen`, `parent`, `parent_call` (new pose `call_hold`) and `table`. `table` is new for 06.02: the family's kitchen table, nobody at it, a phone face down.
- **Checks only, on stages already rendering:** map_table, desert_road, courtroom and canyon_river's `road` camera.

**Cast poses:** only one new pose is needed, the other player's parent seated with the phone held up (`call_hold`). The teen's `sit_floor`, the parent's standing pose and the three agents already exist.

**Graphics:**
- `gfx/articles.html` (new): typeset real coverage with no masthead, logo or byline, everything identifying blurred in place. It has nine modes, and the 06.04 dateline gives way to OCTOBER 2026.
- `gfx/records.html`: requested in V1 and still not built. Two modes.
- `map.html`: three new modes, `broad`, `broad_wide` and `broad_zone`. None of them shows a [home town] pin, a ruler or a route.
- `tools/type.html`: a new `card` mode for the legal card.
- `split_frame`: a new `ends` mode for the two ends of the call.
- `gfx/black.html` (new): the only black, at the end.
- **Reused as built:** calendar, lobby, platform_panel, phone_status (status icon only, no words), table_thread, speaker_light, day_grid, and the type page's super, counter and story modes.

## Tool changes the V2 edit needs before its first assembly

1. **The narration timing file.** `tools/assemble.py` reads V1's timing file from a fixed path, and V2's line ids are the same as V1's.
   - The cut should carry the plan's `voice` path, and the assembler should use it.
   - Until then, an edit would silently time V2 to V1's durations.
2. **Render file names.** `make_cut.py`'s `plate_of` does not turn light settings into the real render names (for example `final_window_amber1`). It should read the plan's `plates` map.
3. **The black page and the `card` mode** are new.

## V1 assets V2 no longer needs

Every V1 shot is replaced by a new plan. The full list is in the plan; the main items:

- **Finished renders not used:**
  - house_exterior: approach and high (both light states), and road_far lit.
  - game_table: ring, ring_out and all the chain frames.
  - relay_void: line_1000, line_1100, headset, handset and laptop.
  - canyon_river: water, water_gone and water_matte.
  - evidence_table: page_foot and overhead.
  - girl_room: backpack, and the current `wide` render, which has the jacket on the chair.
- **Cameras not needed:** canyon_river rail, away and the water sequence; courtroom bench and table; desert_road day_side; map_table sheet; every lake_town lake view.
- **V1 stage requests dropped:** call_room.screen; the whole search_desk stage; basement_room room, window, stairs_door and figure; gamer_room door, headset, desk and chair; the depth-pass row.
- **Graphics dropped:** call_window, search_pins, map_continent, timeline, chain_words, the legal steps, the title lockup and FOUND SAFE, and map.html's V1 modes.
- **Cast not needed:** deputy, the girl's mother, the teen's sit_edge and stand poses.

## Where V2's directions conflict with DECISIONS.md, and how I resolved them

1. **"Label it illustrative":** no label. The articles are typeset real coverage, masked, several overlapping; the narration carries the attribution.
2. **"Cut to black, hold three seconds":** a straight cut to `gfx/black.html`, held 3.0 s, the only black in the film. This is V2's own direction and already the exception in DECISIONS.
3. **"No invented chat, FBI interface or recordings":** V1's call window is dropped. The laptop is a plain glow, and both phones in the call show their backs.
4. **Broad map with no route:** new map modes, because V1's modes draw the [home town] pin and a ruler.
5. **521 days is elapsed time, not time confined:** 521 DAYS sits over the Utah porch, never the Oregon house.
6. **"Let the room go quiet" (08.03) against your rule that music never stops inside a piece:** I treated it as the film's one change of music. The first piece ends, about 2 s of room tone follow, and the second piece starts under 08.04.
7. **"Hold for two beats" (06.04):** the voice holds for 1.6 s plus 1.0 s while the music keeps flowing.
8. **Nine section headings against your four chapters:** titles only at chapters 2–4, nothing on the cold open.
9. **The goodnight quote (02.02):** heard in the narrator's voice only, never typed.
10. **girl_room as built:** its jacket and backpack contradicted V2, so they are removed in the versions V2 uses.
11. **The approved wordings:**
    - 05.04: the game is never shown on a phone; the cut goes to the basement window's glow, then to the lobby full frame.
    - 06.02 and 09.03: the articles reach the family's kitchen table and a plain point standing for a household, never a child.
    - 08.05: nothing about where he was is staged.
    - 04.04: an empty porch replaces the mother.
    - The legal card uses the new wording, on one 8.6 s shot.
12. **The accused's name:** it appears only as release text on 03.01, never marked or enlarged.

## Still open

- **Article text:** which real articles you will clear (published before October 2026 and mentioning 9:44 p.m.). `articles.html` cannot be finished without them.
- **Goodnight quote:** it still needs checking against Dateline, or paraphrasing.
- **Legal card and release text:** the card's wording needs checking against the docket, and the Justice Department and FBI pages stay soft until their text is verified.
- **Runtime:** the scratch voice gives 5:15, under V2's own 6–8 minute estimate. A slower final read only moves the times.
- **Thirty miles:** the narration says "about thirty miles"; the fact-check has 27 miles in a straight line. Nothing on screen shows a distance.

## Facts from memory

Five working rules came from the user's memory notes:
- music keeps playing under the voice and changes piece only at a major turn;
- no labels or credits on screen;
- no fades to black or dissolves, and supers sit over an establishing shot;
- the intro stays under 45 s and pays its promise early;
- the screenplay is not law.

Nothing new needs saving.

## Scratchpad (to regenerate if the narration changes)

- `$WORK/v2plan/align.py` — finds the word start times for each take.
- `$WORK/v2plan/gen.py` — holds the shot list and does the timing.
- `$WORK/v2plan/emit.py` — writes both files.
- `$WORK/v2plan/words.json` — the word times.

Run `align.py`, then `gen.py`, then `emit.py` (`gen.py` and `emit.py` take the project folder as their argument). A new take moves only the times, not the shots.
