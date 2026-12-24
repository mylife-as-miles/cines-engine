# Fix the route maps from review 7

*Helper report, 2026-11-27 20:56 UTC*

All four faults are fixed in `gfx/route.html`. All three modes render to MP4 with no page errors and the right frame counts (leg1 156, mainland 180, split 120), and I checked the 2 fps contact sheets. Nothing is committed.

**1. Qingdao line and marker (split)**
- The elbowed cubic is replaced by one gentle arc from the shared start to an open arrowhead. It is the same `dashed()` and `arrowEnd()` as the Australia line, so the dash rhythm is identical.
- **Judgement call on curve direction:** bowed inland as you suggested, the Qingdao line and the Australia line met at the start as one bent line, the same elbow in a new place. Both lines now bow gently east, so they open as a fork of about 70° from one point. This means the Australia line is now a gentle arc rather than a great circle, in both mainland and split. Its stop point is exactly where it was before.
- The Qingdao marker is now a ring with a 6 px solid centre, drawn on a disc filled with the lit land's colour, so no coastline crosses it. It is sized in screen pixels. QINGDAO stays above-left of the marker, clear of the line.

**2. Outlines**
- **Widths:** land is 1.1 px and the region frontier 1.4 px on screen, both divided by ZOOM with round joins. The graticule is 1 px.
- **Spikes:** these were mitre joins, and none survive at 2.5x.
- **Single coast:** the China region now strokes only its land frontier, and the coast is drawn once by the land outline. Australia's region is all coast, so it gets no stroke of its own. The region fill is clipped to the land so it never spills past the coast.
- **Data:** `land_pacific.json` was already Natural Earth 1:50m, rounded to 0.05°. I extended `tools/prep_land.py` to round to 0.01° over Asia (lon 60–150, lat 0–60) and to rebuild `regions.json` at full 1:50m. That file now includes the frontier runs, and its centroids reproduce the old values exactly. The Natural Earth source files are in the scratchpad, not the repo (`ne_50m_land.geojson`, `ne/countries50.geojson`).

**3. Labels**
- Every label is drawn last. The map's fills are first drawn alone, with no lines, to a hidden canvas, and that is painted back through each word's shape widened by 7 px. So no coastline, frontier, graticule or route crosses a letter.
- This follows the word-by-word reveal and fade-out. The old soft dark halo is kept on top.

**4. Start point**
- The origin marker is gone, and `depart` is now 27 N, 111 E, with both lines leaving that exact point.
- I also made each dashed line's head glow fade in over its first few percent. Otherwise the glow sat on the start point for about 0.2 s and briefly read as a marker.

**Before/after crops** (in `$WORK/maps/final_crops/`):
- `1_split_qingdao_line_and_marker.png`
- `2_mainland_coast_2.5x.png`
- `3_australia_label.png`
- `3b_australia_last_A.png`
- `4_mainland_line_start.png`

**MP4s:**
- `$WORK/maps/mp4/route_leg1.mp4`
- `$WORK/maps/mp4/route_mainland.mp4`
- `$WORK/maps/mp4/route_split.mp4`

**Contact sheets:**
- `$WORK/maps/sheets/sheet_leg1.png`
- `$WORK/maps/sheets/sheet_mainland.png`
- `$WORK/maps/sheets/sheet_split.png`

**Still open:**
- The route lines and arrowheads still scale with the map, as before. The dashed line starts at about 10 px thick at 2.5x in the mainland pull-back. Making their width screen-constant is easy, but screen-constant dashes would visibly crawl during that zoom. Say if you want widths only.
- The Qingdao arrowhead tip sits on the Jiangsu/Shandong coastline, about 6 px below the marker.
- The unchanged Australia stop (7.3 S, 128.4 E) is strictly in the Banda Sea just north of Timor, not the Timor Sea.

All the hard rules hold: no labels beyond place names and day counts, no departure point named or marked, no red, and nothing under y 110. Other modified files in the tree (`gfx/seam.html`, `gfx/split.py`, `design/edit/*`, `audio/*`, `tools/assemble.py`) are not mine.
