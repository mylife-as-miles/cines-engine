# Recolor indoor and table sets

*Helper report, 2026-12-22 07:38 UTC*

All my cameras are in the queue and nothing is left to build. I stopped my old waiting job (pid 20559).

**In line**
- **Priority 0 (previews):**
  - `evidence_table/c1_page.png`
  - `map_table/c2_string_low_cold.png` and `c2_string_low_amber.png`
  - `courtroom/c1_wide.png` and `c1_wide_word.png`
- **Priority 6 (finals):** `game_table/color_{pair,two,two_thread,shadow,top}.png`

None of these has rendered yet. What I say below about how they look comes from paint-only views and my light estimate, not from renders. After these I will have used 10 of 12 previews.

**What changed**
- **map_table:**
  - The near pin is now Salt Lake City. It stands on dry land, 16.6 mm from the shore, and the string crosses the Great Salt Lake just beyond it.
  - I left the smaller lakes within 330 km of that pin off the sheet, so none draws the eye, and tinted the southern desert ochre to keep the look you approved.
  - The town's name is out of all my stage files.
  - Cold preview luma was 71/125/149 (mean/p90/p99). That mean is above the 35–60 range; I left the exposure alone because you approved the picture.
- **courtroom:**
  - No surface in the old wide could hold the text, so I recomposed the camera. The upper bench wall is now plain mahogany above an oak rail, with the window whole on the right.
  - `wide_word` adds cream enamel letters in four lines. The date's capitals are 81–100 px and the sentence's 48–59 px at 1080.
  - Estimated luma is about 168–198 on the letters, 42–53 on the wall behind them and 61 for the frame mean.
  - The planned 3 % push keeps the text in frame.
- **game_table:**
  - `two_thread` is `two` plus a 2 mm orange filament in one bow, touching both feet. It lights the table and the lower pawns.
  - Its light is slightly yellower than the thread, because pure signal orange turns red on walnut.
  - The three fixes you asked for on `two`, `shadow` and `top` are in.

**For you**
- **Old map preview:** `map_table/c1_string_low_cold*.png` still shows her home town. I kept it only as the look reference; please delete it once c2 is approved.
- **Town name elsewhere:** it is still in files that are not mine: `scenes/AGENT_BRIEF.md`, `scenes/agent_loop/stages.json`, `scenes/stages/girl_room.py` and `gfx/data/map_region.json`.
- **`EDL_v2.json`:** when you swap in the `color_*` plates, set `size` to [1920,1080] and point the page pins at `color_page.corners.json`.
- **Not checked yet:** whether the masks line up with the pictures, which needs the real `color_page` and `color_string_low_*`. The courtroom `bench` and `table` cameras share the rebuilt wall and I have not checked them in colour.

Nothing here came from memory.
