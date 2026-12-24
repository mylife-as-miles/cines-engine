# review_Y_lookB

The briefs this agent was given and the reports it handed back, in order, as recovered from the session log on 24 December 2026. Paths under /dev/shm/ no longer exist: the container restarted and the RAM disk was cleared.

---

## The lead's brief

You are reviewing a picture treatment for a 2D anime short film from the pictures alone. Do not read any code, briefs or notes anywhere; look only at the images named here.

Images (open each with the Read tool):
- /dev/shm/mw/review/Y/after_all.jpg — 26 test frames after the treatment (frame numbers in yellow; the labels are only on the review sheet)
- /dev/shm/mw/review/Y/pairs_1.jpg and pairs_2.jpg — before | after for the same frames
- /dev/shm/mw/review/Y/crops_1.jpg and crops_2.jpg — 1:1 crops, before | after
- Full-size single frames are in /dev/shm/mw/review/Y/f_NNNN.jpg if you need a closer look

What the director asked for: the source frames have a lot of AI blur and smear ("blurring AI effect that doesn't make sense"). The director wants shade drawn on top of every frame, by hand-drawn means, so the film turns gloomy and the blur is covered: "draw shade on top of it, like actually draw on each of the frame". Frames 2560 and 2716 are deliberately left untouched in this test (they get a separate redraw); do not score them.

Score each 0–10, with one line of evidence each (cite frame numbers):
1. Covers or hides the blur and smear (look closely at 2465, 2515, 2746, 2800, 2954, 3013, 3146, 3200 and any soft frame)
2. Reads as drawn by hand, not as a filter or posterize
3. Gloomy mood, consistent across the film
4. Faces, hands and action stay readable (no lost features, no characters erased, nothing too dark to read)
5. No new artefacts (blotches, stray shapes, outlines in wrong places, crushed blacks, banding)
Then an overall score out of 10 (not an average: your judgement of whether this is ready for the whole film), pass if 8 or more.

Then name at most five fixes, most damaging first, each with the frame numbers and exactly what is wrong in the picture (where in the frame, what it looks like) and what it should look like instead.

Write your report (under 400 words) to /dev/shm/mw/review/Y/review_1.md and also return it as your final message. Write nothing else anywhere. Do not use or save memory.

---

## The agent's report

I scored the treatment from the pictures only, leaving out 2560 and 2716. **Overall: 3/10, a fail.** The full report is also saved at /dev/shm/mw/review/Y/review_1.md.

1. **Covers blur and smear: 4/10.** 322 and 2431 look untreated and are still smeared. 2254 (fat man's face is a blob), 2318 (grass), 2515 (dust band) and 2746 (body edges, debris) still smear. 2465, 2954 and 3146 hide the blur only by wiping out the scene.
2. **Looks hand-drawn: 3/10.** The hatching is dropped in random clumps that ignore form (2800 left edge, 2515 sky, 3013 everywhere). A regular mesh pattern sits over every dark area (hair in 613 and 2318, eyes in 1850). 2465, 2954 and 3146 read as flat vector cut-outs or posterize.
3. **Gloomy and consistent: 6/10.** Most frames (100, 613, 1850, 2200, 2515, 3200) share a slate dusk look. 2431 is still bright blue and pink, 322 is still bright rust, and 3013 and 3146 are far darker than the rest.
4. **Faces, hands and action readable: 4/10.** 2954 can't be read. 3013 is crushed black. In 3146 the boy's face sinks into a black field. In 500 the boy's face and neck are washed flat red. 2465 lost about half its rocks. 613, 1850, 2200 and 3200 read well.
5. **No new artefacts: 3/10.** Pale glow halos around figures (613, 500, 1500, 2515, 2746, 3146). The cloud edge in 1500 is stair-stepped. Orange blocky blotches on the cheeks in 1850. Stray scribbles in 2746 (lower left, right side) and 1500 (bottom). Polygons with ruler-straight edges in 2465.

**Fixes, most damaging first:**
1. **2954, 2465, 3146:** The whole background is swapped for flat grey or white polygons with straight edges and black voids. The car park, cars, grass and city are gone, and some rocks are missing in 2465. Keep the drawn shapes of the source and lay shade over them, with hatching that follows the forms, so the place can still be read.
2. **500, 3146, 3013:** In 500 the boy's lower face and neck are flooded red. In 3146 his face sits inside a black mask. 3013 is crushed black with no readable shape. Keep skin at its own value, keep faces out of the dark shade, and lift the dark parts so shapes still show.
3. **322, 2431 (and 2254, 2318, 2515 dust):** Shade is missing or too thin, so the smear shows. Give these frames the same slate shade and draw hatching across the smeared areas.
4. **613, 500, 1500, 2515, 2746, 3146:** A pale glow rim runs around every figure. Remove it; the shade should meet the outline directly.
5. **Hatching across all frames:** Random clumps, stray "x" marks (2746, 1500) and an even mesh pattern over dark areas (613 hair, 1850 eyes). Hatching should follow form and light direction, sit only on the shadow side, and vary in line weight. Also fix the blocky orange blotches on 1850's cheeks and the stair-stepped cloud edge in 1500.
