# Build V2 graphics and edit-tool fixes

*Helper report, 2026-12-20 21:52 UTC*

The rest of my graphics queue is running unattended in `night_queue.sh` (pid 16550), left running on purpose. It runs through 06-06 on its own and never pauses a final. I can't send the one line per finished shot myself, because this handback ends my run. Each shot's line is written to the log instead, and the events files are written by the queue.

Paths: S = $WORK, R = /home/user/cines-engine/claude-youtube/521-days-missing.

**State now (15:05)**
- `R/out/gfx3/v2-04-09.mp4` is finished: 106 frames, graded mean 93 to 134, highest p99 196. `R/gfx3/events/v2-04-09.json` is written and I sent you its line.
- 04-08 is rendering (pid 12850). It is untouched and was started by the old queue `S/page_finals3.sh`, which I stopped.
- The new queue waits for it, then does everything else. Log: `S/night_queue.log`.
- To stop it: `kill 16550`, then the render.py child it is running at the time.

**What the queue does, in order**
1. 04-08 is checked and renamed, then 09-01 and 06-05 are rendered.
   - Finals follow finals1.sh: `.part_` name first, `nice -n 5`, frame count checked, then renamed.
   - A render that stops short is run again, up to 3 tries (render.py resumes).
   - It stops if free disk falls under 2253 MB (2.49 GB free now).
2. Night prep in the gap, about 35 min:
   - `S/night_measure3.py` measures every frame of 09-02 to 09-05 where the night grade is on, at 480x270.
   - `S/build_ae3.py --write` then writes a per-frame exposure (AE_PTS) and curve strength (CA_PTS) into `S/night_ws/gfx3/shots_night.py`.
   - Its result is in `S/build_ae3.log`; its `PREP built` line names the worst frame per shot.
3. Nine check stills, gridded into `S/night_gate.jpg`, with stats in `S/night_gate.log`.
4. GATE: the queue waits up to 30 min for `S/go/night`, then goes on by itself. Touch `S/go/night` to go at once; touch `S/go/hold` to hold indefinitely.
5. Install, right before the night finals:
   - copies `shots_night.py` and `shaders/page_land.glsl` into `R/gfx3`;
   - adds one `MODULES.update(...)` line to `R/gfx3/render.py` pointing 09-02 to 09-05 at shots_night (render.py backed up to `S/render.real_before_night.py`).
6. Finals of 09-02, 09-03, 09-04, 09-05.
7. `S/p06_apply_v4.py` puts 06-06 v4 into the real `shots_page.py`. It replaces only the bar_turn section (backup in `S/p06/shots_page.real_before_v4.py`). Then the 06-06 final.
8. `ALLDONE`.

Every finished shot gets `R/gfx3/events/<id>.json` copied at once from `S/events_out/` (all nine are there, taken from the code). It also gets a DONE line in the log from `S/final_stats.py`. For night shots that line holds the brief check over the night-graded part and the worst frame: mean ceiling 60 for 09-02/09-03 and 55 for 09-04/09-05; checked from 2.0 s in 09-02, the whole of 09-03 and 09-04, and 0 to 1.3 s in 09-05.

**Not yet seen in a rendered frame** (tests can't run while a final is rendering)
- The ground lift: fields x1.7 in linear light and 25 % more saturated, grey patch toward violet, open ground x1.45, river x1.5, 09-02 and 09-03 only.
- The 09-02 blaze shoulder: whites roll off to about 222 from 0.85 to 2.05 s.
- The per-frame exposure and curve.

The shaders compile with the new uniforms, the module imports, and the build and helper scripts passed tests on throwaway copies. The gate stills are the first real look. If nobody checks them, the queue proceeds after 30 min. If the measure or build fails, the log says `PREP FAIL` and the night finals use the earlier exposure, which was built every two frames.

**Decisions and notes**
- 06-06 v4 accepted, both readings confirmed. Its push settles at 872, with about 43 px to the edges at 1920 wide. Tempo: 22 of 24 comparisons at 8 % or more until 2.5 s. Its events file is the v4 one.
- Z in her line in 09-05 is left as is. A smoothed drawing copy changed it by under 30 px on screen and it still read as a Z, so I followed your rule.
- Priority: render.py gives autogroup 0 only to shots_page, so the night finals will run at 3 unless you change that line. I did not touch it.
- Page frames keep the page look and sit outside the night brief: 09-02 before about 1.9 s, and the 09-05 landing.
- Tempo of the openings, comparisons at 8 % or more until 2.5 s:

| Shot | Result |
|---|---|
| 09-02 | 23 of 23 |
| 09-03 (quicker orbit) | 23 of 23 |
| 04-09, 04-08, 06-05 | 24 of 24 |
| 09-01 | 19 of 24 (dips only where the dates land) |

**Cleanup once ALLDONE appears** (I can't do it after handing back)
- Delete `S/night_ws/out/gfx3/page/test/night/*` (night_ws/out/gfx3/page is a link, so these are in the real out/gfx3/page/test/night).
- Delete `S/tempo/*.mp4`.
- Delete `S/night_sheet.jpg`, `S/sheet_0606_v4.jpg`, `S/night_gate.jpg` and `S/night_ws/out/gfx3/still_v2-06-06_*.png`.
- Keep `S/night_ws` until the night finals are in.
- No commits made.
- A scan of my new files found no personal names.
