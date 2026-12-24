# review_X2_lookA_r5

The briefs this agent was given and the reports it handed back, in order, as recovered from the session log on 24 December 2026. Paths under /dev/shm/ no longer exist: the container restarted and the RAM disk was cleared.

---

## The lead's brief

You are reviewing a picture treatment for a 2D anime short film from the pictures alone. Do not read any code, briefs or notes anywhere; look only at the images named here.

Images (open each with the Read tool):
- /dev/shm/mw/review/X2/after_all.jpg — 26 test frames after the treatment (frame numbers in yellow; the labels are only on the review sheet)
- /dev/shm/mw/review/X2/pairs_1.jpg and pairs_2.jpg — before | after for the same frames
- /dev/shm/mw/review/X2/crops_1.jpg and crops_2.jpg — 1:1 crops, before | after

What the director asked for: the source frames have a lot of AI blur and smear ("blurring AI effect that doesn't make sense"). The director wants shade drawn on top of every frame, by hand-drawn means, so the film turns gloomy and the blur is covered: "draw shade on top of it, like actually draw on each of the frame". Frames 2560 and 2716 are deliberately left untouched in this test (they get a separate redraw); do not score them.

Score each 0–10, with one line of evidence each (cite frame numbers):
1. Covers or hides the blur and smear (look closely at 2465, 2515, 2746, 2800, 2954, 3013, 3146, 3200 and any soft frame)
2. Reads as drawn by hand, not as a filter or posterize
3. Gloomy mood, consistent across the film
4. Faces, hands and action stay readable (no lost features, no characters erased, nothing too dark to read)
5. No new artefacts (blotches, stray shapes, outlines in wrong places, crushed blacks, banding)
Then an overall score out of 10 (not an average: your judgement of whether this is ready for the whole film), pass if 8 or more.

Then name at most five fixes, most damaging first, each with the frame numbers and exactly what is wrong in the picture (where in the frame, what it looks like) and what it should look like instead.

Write your report (under 400 words) to /dev/shm/mw/review/X2/review_1.md and also return it as your final message. Write nothing else anywhere. Do not use or save memory.

---

## The agent's report

I reviewed the X2 treatment from the five images only; frames 2560 and 2716 are not scored. **Overall 3/10: fail.** It works as a grade on the clean frames, but on the soft frames it either changes nothing or adds stains. The report is saved at /dev/shm/mw/review/X2/review_1.md.

## Scores
1. **Covers blur and smear: 3/10.** Only 2954, 3146 and 2465 got shapes over the blur, and the smear still shows through them. 2746 (the navy smears around the shoe), 2318 (the tendril trails and grass), 322, 2515 (the tree mass and the soft rock) and 2800 are only darker.
2. **Reads as hand-drawn: 3/10.** It is mostly a grade plus a vignette. The parts that are drawn are outlined blobs that follow no form: the tan puddle shape in 2954, the contour-map shapes in 3146 and the outlined bruise in 1850. The ruled hatching on the 2318 jacket and trousers looks mechanical.
3. **Gloomy and consistent: 6/10.** 500, 613, 660, 1850 and 3127 have a good cold navy dusk. 2431 is still bright blue, pink and orange, and 2746 (bright blue sky) and 2800 (pale bright skin) also break the mood.
4. **Faces, hands and action readable: 6/10.** The faces in 613, 1850 and 2200 read. But the foreground hair in 240 is one featureless black mass, the hair in 613 and 500 is crushed flat, the trousers in 2318 are near-black, and skin turns corpse-grey (the face in 2200, the bald man in 613).
5. **No new artefacts: 3/10.**
   - 1850: the bruise has a hard outline.
   - 240: the red wall has stain blobs.
   - 2465: an outlined blob covers the ground and the top-right corner goes black.
   - 2954: a tan puddle shape sits across the centre.
   - 3146: contour-line blobs cover the background.
   - 3200: purple smudges.

## Fixes (most damaging first)
1. **2954, 3146, 2465:** large see-through flat blobs with thin dark outlines are laid over the background with no regard for what is there.
   - 2954: a pale tan puddle crosses the road and wall in the centre.
   - 3146: a dark mountain-like silhouette with contour lines covers the buildings behind the hanging boy.
   - 2465: an outlined dark mass covers the right-hand ground, and the top-right corner goes black.

   Instead, draw solid cel shade and line that follow the real edges (building faces, road, cars, ground slope), dense enough that no smear shows through.
2. **2746, 2318, 322, 2515, 2800:** the smear is untouched. Paint over it with drawn shapes, not just darkening: the smeared shoe and the blobs to the right of the face in 2746, the tendril trails and grass in 2318, the trees and rock in 2515, and the streaks in 322.
3. **1850:** the soft bruise under the frame-right eye is now a hard, flat purple lozenge with an outline. That eye's black fill also turned navy with a light inner ring. Keep the bruise soft and keep both eyes the same solid black.
4. **240, 613, 500:** the hair is crushed to a flat navy-black.
   - The foreground head in 240 is the worst: no strands and no edge against the shadow. Keep the hair line art and lift it a little.
   - The red wall in 240 also gets pale outlined stain patches at the top right. Either add no shapes there or add shade that follows the wall's planes.
5. **2431, 2746, 2800 and skin tones:** bring these frames down to the navy dusk of 613 and 3127. Keep some warmth in the skin so the faces in 2200 and 613 don't look grey and dead. Replace the uniform ruled hatching in 2318 with shade shapes or loose hand-drawn hatching.

I wrote nothing else and did not use or save memory.
