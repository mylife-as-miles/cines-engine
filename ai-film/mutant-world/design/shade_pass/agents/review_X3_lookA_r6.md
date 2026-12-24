# review_X3_lookA_r6

The briefs this agent was given and the reports it handed back, in order, as recovered from the session log on 24 December 2026. Paths under /dev/shm/ no longer exist: the container restarted and the RAM disk was cleared.

---

## The lead's brief

You are reviewing a picture treatment for a 2D anime short film from the pictures alone. Do not read any code, briefs or notes anywhere; look only at the images named here.

Images (open each with the Read tool):
- /dev/shm/mw/review/X3/after_all.jpg — 26 test frames after the treatment (frame numbers in yellow; the labels are only on the review sheet)
- /dev/shm/mw/review/X3/pairs_1.jpg and pairs_2.jpg — before | after for the same frames
- /dev/shm/mw/review/X3/crops_1.jpg and crops_2.jpg — 1:1 crops, before | after
- Full-size single frames, if present, are /dev/shm/mw/review/X3/f_NNNN.jpg

What the director asked for: the source frames have a lot of AI blur and smear ("blurring AI effect that doesn't make sense"). The director wants shade drawn on top of every frame, by hand-drawn means, so the film turns gloomy and the blur is covered: "draw shade on top of it, like actually draw on each of the frame". Frames 2431, 2560 and 2716 are deliberately left untouched in this test (they get a separate redraw); do not score them.

Score each 0–10, with one line of evidence each (cite frame numbers):
1. Covers or hides the blur and smear (look closely at 322, 2465, 2515, 2746, 2800, 2954, 3013, 3146, 3200 and any soft frame)
2. Reads as drawn by hand, not as a filter or posterize
3. Gloomy mood, consistent across the film
4. Faces, hands and action stay readable (no lost features, no characters erased, nothing too dark to read)
5. No new artefacts (blotches, stray shapes, outlines in wrong places, crushed blacks, banding, halos)
Then an overall score out of 10 (not an average: your judgement of whether this is ready for the whole film), pass if 8 or more.

Then name at most five fixes, most damaging first, each with the frame numbers and exactly what is wrong in the picture (where in the frame, what it looks like) and what it should look like instead.

Write your report (under 400 words) to /dev/shm/mw/review/X3/review_1.md and also return it as your final message. Write nothing else anywhere. Do not use or save memory.

---

## The agent's report

# Review 1: X3 shade treatment (2431, 2560, 2716 not scored)

I judged from the pictures only, and the same report is saved at /dev/shm/mw/review/X3/review_1.md. There was no "before" image for 322, so for that frame I judged only the result.

## Scores
1. **Covers blur/smear: 3/10.** Where smear is gone (322, 2954, the right half of 2465, the 3146 background) the picture underneath was wiped out and replaced. Elsewhere it is still there under a dark veil: the face in 2254, the coat and sky in 2746, all of 3013, the tentacle arc and grass in 2318, the grass band in 2515 and the lower background in 1500.
2. **Reads as hand-drawn: 3/10.** 613, 1850, 2200 and 2800 just look darker with a vignette, like a filter. The drawn parts (2954, 322, 3146) are flat vector blobs with airbrushed gradients. 3013 and the coat in 2746 show posterize contour bands.
3. **Gloomy, consistent: 6/10.** Navy and violet run through most frames, but 100 and 1000 keep a hot orange sun glow, and 2954, 322 and 3146 sit in a flatter mauve.
4. **Readability: 5/10.** Faces hold up in 613, 1850, 2200, 2800 and 3200. 2954 lost the road, the cars and the small figure. 322 shows nothing. 3013 is too dark to tell what it is. The man's face in 2254 is a blob.
5. **No new artefacts: 3/10.** There are halos (3146, 2465, 100, 3200), dashed edge ticks (2954), drips (1180), a seam and ghost lines (2318) and flat cut-out patches (2515 left dust, 1500 bottom right).

**Overall: 3/10. FAIL.** This is not ready for the whole film.

## Fixes (most damaging first)
1. **2954, 322, 3146 background, 2465 right half:** the shot is replaced by flat mauve blobs. In 2954 the road, the parked cars and the figure are gone. Redraw what is actually in the shot as simple inked shapes with shade on top, and keep the subject.
2. **2254, 2746, 3013, 2318, 2515, 1500:** the smear is untouched under the veil. Draw hard-edged shade shapes with ink lines over it: give the 2254 man a face, give the 2746 coat folds, and lift 3013 so the object reads.
3. **613, 1850, 2200, 2800:** the shade is an even darkening plus vignette. It should be cel shadow shapes that follow the form: under the brow and jaw, across the arm in 613, a cast shadow across the palm in 2200.
4. **Halos and stray marks to remove:**
   - 3146: brown ghost fringe round the spider legs and body.
   - 2465: pale rim round the rocks and along the wavy edge.
   - 100 and 3200: pale glow round the big man.
   - 2954: black dashed ticks along the blob edges.
   - 1180: drips hanging under the bridge deck.
   - 2318: horizontal seam at about y=400 left of the arc, and white ghost lines in the sky centre.
   - 3013 and 2746: contour lines tracing tonal bands.
5. **100 and 1000:** the orange sun and sky glow stay bright. Bring them down to the dusk level of 1500 and 2515 so the film holds one mood.
