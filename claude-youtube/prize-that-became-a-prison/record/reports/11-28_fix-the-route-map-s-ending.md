# Fix the route map's ending

*Helper report, 2026-11-28 03:09 UTC*

## Route maps: all three faults fixed (nothing committed or pushed by me)

You snapshotted my work in commit c03f3d0, so my files now match HEAD. To review the full change from where I started: `git diff 09c4af8 -- gfx/route.html design/gfx/`. The changed files are gfx/route.html, design/gfx/land_pacific.json and design/gfx/regions.json. The seam.html and shots changes in the working tree are not mine.

### 1. Both disputed legs now end the same way (`split`, and the Australia line in `mainland`)
- **Qingdao marker:** the bullseye ring is gone. It is now a small plain dot, 5 px radius (10 px across; measured bright area 78 px², so r = 4.98). It has a 1.5 px dark edge so it holds against the coastline. The name and its position are unchanged.
- **Gap:** both lines stop exactly 44 px from what they point at, held at that screen size at every zoom. I measured this in the page's own geometry at `split` 2.4, 4.5 and 5.0 and at `mainland` 6.2, 7.0 and 7.5:
  - **Qingdao:** arrow tip to dot edge is 44.0 px (49 px to the centre). The arrow heading is −35.6° and the bearing to the dot is −37.1°, so it points at the dot to within 1.6°.
  - **Australia:** arrow tip to the nearest lit Australian land (Melville Island, Tiwi Islands) is 44.0 px, and 44.8 px straight along the heading. Before, it was about 43 px to the unlit Tiwi Islands and 71 px along its heading to the lit mainland.
  - No city or point is marked in Australia.
- **Arrowhead:** one shared function for both lines. It is an open chevron with 15 px arms at ±28.6°, drawn in the line's own ink (3.2 px over a 6.5 px dark edge, same glow). The dash pattern is locked so both lines run into the tip on a dash, 10–11.5 px into a 12 px dash, and the dashes don't crawl.
- **Arrival:** the arrowhead rides in on the line's head over the last 10% of the draw, and the head's glow fades out as it arrives, so neither line ends on a flash.
- **Line paths:**
  - **Qingdao start moved:** departQ moved from 28.1 N 112.3 E to 27.0 N 104.5 E. Without that, a 44 px gap would have left a stub of about 56 px; the line is now 114–120 px long and nearly straight.
  - **Australia line:** it now bows a little more (−0.12) and aims at the Tiwi coast.
  - **Starts:** both starts are unmarked and rise out of the land over the same 32 map px. They are now about 54 px apart (was about 23).

### 2. Hainan is lit
- regions.json now carries every polygon of each country under a new `islands` key: 12 for China (Hainan and coastal islands) and 40 for Australia (Tasmania, the Tiwi Islands and others).
- Taiwan, Hong Kong and Macau stay unlit; Natural Earth keeps them as separate countries.
- At `mainland` 3.0 and 7.0, Hainan is now (56,63,71), identical to the mainland. Before, it was (31,40,51), the same as the unlit land in Vietnam and Laos.

### 3. Arctic slivers are gone
- **Cause:** the slits are real fjords and sounds in the 1:50m coastline. The raw Natural Earth file draws identically, and it is already the full 50m data, so less-simplified data would not help.
- **Fix:** north of 60 N, I filled in sea gaps narrower than about 3 px at the map's zoom (a morphological closing in screen space, r = 1.6 map px). Every point south of 60 N is unchanged. Real wide sounds such as Jones Sound stay open (bays over 20 px² are kept as water).
- **Results:**
  - Sea gaps narrower than 1.5 px north of 62 N: 1406 → 25 px².
  - Sea gaps narrower than 2.5 px: 2779 → 78 px².
  - Single-pixel sea runs in the reviewer's crop: 289 → 83 at `leg1` 1.5, and 294 → 56 at 4.7.
- **Why not clip at 75 N:** it would leave the 70–73 N slits in Victoria and Baffin islands and cut a straight edge across Greenland.
- The coast was already stroked after the fill.

### Rules check
- No red anywhere: 0 reddish pixels in every after still.
- The camera numbers are untouched (only refactored).
- Everything I placed is at y ≥ 110.
- No new labels.
- Three sequences rendered with no page errors. One MP4 frame matches its still (mean difference 1.38).

### Still weak
- **Australia arrowhead:** it sits in the Banda islands. Babar, a 2–3 px speck, is about 10 px ahead and about 4 px left of its line of travel. Some island is that close at every point 44 px off Australia's north coast. The clearest spot I found (about 7 px, by the Aru Islands) looked worse: the arrow seemed aimed at New Guinea.
- **Hong Kong:** the Australia line passes 8.8 px from Hong Kong, which is unmarked in `split`. Before, it passed 1.5 px away. It may still read as a Hong Kong departure.
- **The 64.7 s cut (existing, not touched):** `mainland` ends at zoom 1.181 and `split` starts at 1.12, so there is a roughly 5% zoom jump. The Australia line also vanishes there and redraws.
- **The data can't be regenerated yet:** tools/prep_land.py would rebuild the old files. The script that made the new data is …/scratchpad/r9/maps/tools/fix_data.py (it needs the …/r9/maps/geoenv venv) and should be folded into prep_land.py.
- I checked stills and sampled MP4 frames only; I did not watch the clips at speed.

From memory I applied the note on checking the design before removing a reported fault: the slivers turned out to be real geography, so I filled them in rather than deleting land. Nothing new to save.

All files are in $WORK/r9/maps/:
- `before/` and `after/`, each holding split_4.5.png, mainland_3.0.png, mainland_7.0.png and leg1_1.5.png (plus a few extra times)
- sheet_before_after.jpg
- `crops/` (qingdao, australia_arrow, hainan, the three arctic crops and starts, each before and after)
- `arrive/` (split_arrival_sheet.png, mainland_arrival_sheet.png)
- `mp4/` (split_after.mp4, mainland_after.mp4, leg1_after.mp4)
- `tools/` (fix_data.py, measure.js)
