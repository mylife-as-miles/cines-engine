# build:map_table

*Helper report, 2026-12-20 19:06 UTC*

## cameras

- **name:** string_low
  
  **variant:** cold
  
  **beat:** 03-12 HERO, 03-15, 08-10 (plain cold cotton thread)
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/map_table/final_string_low_cold_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/map_table/final_string_low_cold.png
- **name:** string_low
  
  **variant:** amber
  
  #### beat
  
  08-13 HERO, 09-12, 09-13, 12-09 (thread with a weak amber core and a faint amber line on the paper; raw amber-only matte in final_string_low_amber_matte.png)
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/map_table/final_string_low_amber_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/map_table/final_string_low_amber.png
- **name:** sheet
  
  #### beat
  
  the whole sheet from above at about 20 degrees, pins and thread, for the map graphic (all four corners in frame, returned in final_sheet.corners.json)
  
  **graded_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/map_table/final_sheet_graded.png
  
  **raw_path:** /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/map_table/final_sheet.png

## changes

New stage map_table: scenes/stages/map_table.py, with helpers map_table_set.py and map_table_mats.py. evidence_table is not imported. I used 13 of the 16 renders: three preview rounds (9) and the finals (4, including the amber matte). The report is at scenes/agent_loop/reports/map_table.json.

The set:
- A heavy, worn four-board table (2.4 x 1.3 m) with joints, apron and legs, in a dark plaster room. The west window has a slatted blind, a cold night glow and a weak area light.
- A grey softboard under the sheet, turned 1.2 degrees off the paper so its margins don't read as a frame.
- page_map: a blank 1.2 x 0.8 m sheet of matt, slightly warm paper. It keeps the memory of its folds: crease ridges that catch raking light, a slow bow and a 9 mm curl at the north-west corner, and it lies flat round each pin. Its material has crease hairlines, pin-hole pucker, edge darkening, sheen and translucency.
- Two steel pins with glossy cold-white heads, at sheet fractions (0.62, 0.62) for Utah and (0.18, 0.30) for Oregon, each leaning 4 degrees toward the other.
- A three-ply twisted cotton thread with fibre bump and 2600 stray fibres. It is wound 1.75 turns round each shaft, has frayed tails, and runs straight and taut 5.8 mm above the paper, never less than 2.5 mm clear. It casts a fine shadow.
- Restrained dressing on the wood: a spool of the same thread, two spare pins and a plain pencil. A faint room haze.

The lamp: one task lamp (base, two arms, conical shade with a reflector, LED bulb, spot key). A render hook rebuilds it at its own mark for each camera:
- For the sheet: tall at the north-east corner, giving a soft pool.
- For string_low: low at the south edge, raking the thread from the left at about 13 degrees. The thread and pin heads are lit, the paper stays dim, and the foreground and the paper beyond Oregon fall dark.

The STRING=cold|amber dial: amber swaps in a cotton with a weak amber glow (strength 1.2) at the thread's core. It also turns on a 0.008 W amber line light 1.1 mm under the span, which draws the faint line on the paper. Cold is plain off-white cotton. string_low_cold and string_low_amber are string_low with the dial fixed, so one call renders both with identical framing.

Files written beside each final:
- corners.json: the four corners (top-left is the map's north-west), whether each is in frame, their depths, the paper's lift at each corner, and the pins and span ends in pixels. It also has a sheet-to-pixel homography; it agrees with Blender's projection to 0.001 px.
- A cryptomatte mask of page_map.
- For amber, a raw amber-only matte to composite after the grade.

The lighting was reworked twice over the previews:
- First, a backlight left the far half of the thread and the Oregon pin unlit.
- Then a 40-degree side light left the thread no brighter than the paper.
- The low raking light used in the finals fixes both.

No frame is clipped.

## weaknesses

- string_low is f/8, not the brief's f/2. At 30 cm, an 85 mm lens at f/2 keeps about 1.5 mm sharp, less than the pin head, and the Oregon pin disappeared completely in preview 2. At f/8 the Utah head and coil are sharp and the Oregon pin is a soft disc about 100 px wide at 1280. f/5.6 is the next step if the edit wants it softer.
- In string_low the camera is 30 cm behind the Utah pin and 3 cm above the paper. Only the north-west corner of the sheet is in frame; the other corners are flagged off-frame, and one is behind the lens. Use the homography in corners.json to place the map graphic in this shot.
- The corners and homography describe the flat plane. The paper rises up to about 3.5 mm along its folds and 9.3 mm at the north-west curl (corner_lift_m in corners.json). Because the low view is so oblique, a flat graphic may slide slightly along the folds there.
- The lamp sits at a different mark for each camera, a cheat between cuts. The light on the paper comes from different directions in the sheet shot and the low shot.
- 08-13 HERO asks for a real 48-frame camera move along the string. Not built: these are stills only, within the 16-render budget, and the camera has no path.
- In the amber state the whole thread glows, including the coil round the Utah shaft and its frayed tail, and the matte includes them too, not only the span between the pins.
- shoot.py's grade turns the amber pale beige in final_string_low_amber_graded.png. The signal colour reads properly only if final_string_low_amber_matte.png is laid over after the grade.
- The sheet frame still reads a little like a bright panel. The pool falls off by about a stop toward the west edge and the lamp's soft edge crosses the east margin, but the paper is the only bright thing in the frame. The board's dark margin can still read as a mount, and the pins are only about 4 px wide at 1280.
- In string_low the out-of-focus far half of the thread spreads into a soft, widening band that can read as a beam of light. The paper's folds are out of focus, so the foreground paper is a smooth dim grey that darkens toward the bottom.
- No depth or Z passes, as the AGENT_BRIEF requires, although SHOTPLAN's stage request asks for them.
- Not checked: no animation or flicker test, and no render on any other machine or GPU.

## helper_issues

- The disk was full when the run started (0 to 10 MB free), and command output was lost. Free space recovered to 11-13 GB after something else freed space. 121 stale /tmp/platetype-* folders dated 30 Nov hold about 11 GB. They are not mine and I did not delete them.
- Waits for the render lock were long: 17 min for preview 2, 30 min for preview 3 and 61 min for the finals, with seven to ten stages queued.
- SHOTPLAN's map_table request says the stage 'may be built as a dial of evidence_table' and asks for Z passes. This task forbids importing evidence_table and the brief forbids depth passes, so I followed the task and the brief.
- shoot.py names multi-camera outputs <out>_<cam>.png and cannot add a variant suffix to one camera. To get final_string_low_cold and final_string_low_amber from one call (one seed, identical framing), the stage defines two cameras with the dial fixed. The plain string_low camera still follows the STRING environment variable.
