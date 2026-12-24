# review_X4_lookA_r7

The briefs this agent was given and the reports it handed back, in order, as recovered from the session log on 24 December 2026. Paths under /dev/shm/ no longer exist: the container restarted and the RAM disk was cleared.

---

## The lead's brief

You are an independent reviewer for a look-development pass on a 2:14 hand-drawn-style anime short (24 fps, 1920x1080). The film was made with AI video models, so many frames carry soft, smeared "AI blur". The director asked for a pass over every frame: "draw on top of it, like use your own art... to make it gloomy... there's a lot of blurring AI effect that doesn't make sense. So I want you to like draw shade on top of it, like actually draw on each of the frame."

A shader produced the treatment you are judging, called X4. Judge only what you see. Do not open any other folder under /dev/shm/mw/review/ except the files named here, and do not read any code.

## Files (all read-only)
- /dev/shm/mw/review/before_all.jpg: the 26 test frames in the source, numbered.
- /dev/shm/mw/review/X4/after_all.jpg: the same 26 frames after the treatment.
- /dev/shm/mw/review/X4/pairs_1.jpg and pairs_2.jpg: before | after pairs of key frames.
- /dev/shm/mw/review/X4/crops_1.jpg and crops_2.jpg: full-size crops of faces and hands.
- /dev/shm/mw/review/X4/f_NNNN.jpg: each treated frame at full size. Open the full-size frame for anything you score, not just the small sheets.
- /dev/shm/mw/look_a/dev/mt_sheet_a.jpg (frames 3142–3157) and mt_sheet_b.jpg (3150–3165): 16 consecutive treated frames each, to judge stability in motion. Hand-drawn texture that changes shape from frame to frame "boils" in playback; a style that flips between neighbouring frames pops.
- Frames 2431, 2560 and 2716 pass through untreated in this build (a separate pass handles them). Do not score them.

## Rubric (score each 0–10, with the frame numbers that justify it)
1. Covers the blur/smear: smeared areas are replaced or covered by something drawn, and the place underneath stays recognisable (no wiped-out sets, no veil over the smear).
2. Reads as hand-drawn: shade looks like drawn cel shadow that follows the form, ink where ink belongs; not a filter, darkening, vignette or posterize.
3. Gloomy and consistent: one mood across the film.
4. Readability: faces, hands, figures and places still read at full size and at phone size.
5. No new artefacts: halos, fringes, stray blobs, seams, ghost lines, flicker or boiling in the motion sheets.

The overall score is the lowest of the five. The pass bar is 8/10.

## Output
Write /dev/shm/mw/review/X4/review_1.md with: the five scores, each with reasons and frame numbers; the overall score and PASS/FAIL; then at most five fixes, most damaging first, each naming frames and what exactly to change. Be specific and blunt; do not soften. Also say in one line which three frames are the strongest and which three the weakest.

## Machine rules
- Write only that one file.
- The main disk is nearly full, so write nothing under /tmp or /home. If you need scratch space, use /dev/shm/rev_x4/ and keep it small.
- Run any Python with `python3 -I`.
- Don't use memory tools or outside services.

When done, reply with the scores, PASS/FAIL and the fix list (the same content as the file).

---

## The agent's report

X4 fails: overall 2/10 against a pass bar of 8. The review is written to /dev/shm/mw/review/X4/review_1.md. I deleted my scratch crops in /dev/shm/rev_x4 afterwards. I did not score 2431, 2560 or 2716.

## Scores

**1. Covers the blur/smear: 2/10**
- **Darkened, not drawn over:** 322, 2954, 3013 and 3146. These frames have a mean luma of about 28–37, against about 60 for the rest, and a 95th percentile of only 39–45. The smear is still there, just dark. In 2954 the added contour lines trace the edges of the smear, so the result is inked blur.
- **Left untouched:** 2254 (the big man's face is still a featureless blob, and the cleaver is still smeared), 2318 (the youth's legs, the tendrils and the grass) and 2746 (the trouser mass, now posterized into contour rings, and the shoe).
- **Covered, but the set is gone:**
  - 1180: the dirt eruption is now a translucent purple-black slab.
  - 2465: the grass bank is now flat purple bands with speed lines.
  - 2515: the foreground grass is now a flat dark strip.

**2. Reads as hand-drawn: 3/10**
- **What works:** a few drawn marks: the head shading in 613 and 660, the dust lines in 2515 and the speed lines in 2465.
- **Mostly not drawn:**
  - Darkening: the frames listed under score 1.
  - Lifted, milky blacks: 1913, 2254 and 3127 (5th percentile 45–49).
  - Posterize: 2746 and 3013.
  - Stray mauve marks that don't follow the form, sitting off the ink lines: 2200 (forearm, lip line, under the eyes), 2746 (deltoid), 613 (neck and shoulder) and 3200 (crater stains).
  - Other stray shapes: ghost blobs on the 3127 tower and an oval like a hole on the 1000 jacket.

**3. Gloomy and consistent: 5/10**
- The film is gloomy throughout (a cold navy dusk), but not consistent.
- 100, 500, 1000 and 1500 keep a warm horizon glow, and the sun in 100 and 1000 is a pale blue disc.
- The darkened frames (luma about 30) look like a different film from the rest (about 60).
- Inside one shot the look pops: from 3163 to 3165 luma goes 37, 48, then 60, and the grade turns from cold to warm. The man on the walkway goes from grey skin to orange even though he is outside the impact.
- His skin is grey in 3150–3163 but warm in 2318, 613 and 3200.

**4. Readability: 5/10**
- The faces in 1850, 613, 660, 2200 and 2800 read well.
- At phone size, 322, 2954 and 3013 show almost nothing.
- In 3146 the spider legs go black on black.
- 1500 is a murky grey silhouette.
- The face in 2254 does not read at all.
- In 1850 the black eyes are lifted to brown.

**5. No new artefacts: 2/10**
- **1180:** a straight rectangular top edge on the slab, hard blue triangles of sky inside it, drips under the bridge and dark pools in the grass.
- **Halos:** a pale rim on the youth's back in 613 and 660, a glow around the spire in 3127, and a rim inside the finger gaps in 2200.
- **Subtitles:** the burnt-in subtitles in 660 and 2200 now have a pink and orange glow fringe.
- **Stray blobs:** see score 2.
- **2465:** warm source colour leaks through at the top edge (x about 850–960, y 0–60), and the cut-out edge is wavy.
- **2515:** a hard-edged strip runs across the bottom.
- **Motion:** the pop at 3163–3165. I saw no boil in 3142–3163, but the sheet tiles are too small to rule out fine boil.

## Fixes, most damaging first
1. **Stop darkening soft frames to near-black, and stop changing the look frame by frame.** This covers 322, 2954, 3013 and the run 3146–3165. Give them the same grade and black level as their neighbours. Cover the smear by inking the real structure (roads, cars, buildings, car panels) with 2–3 flat tones from the local colour. Lock strength and grade per shot, then re-check 3160–3170.
2. **Draw over the smears the pass left alone.**
   - 2254: draw the big man's features, and give the cleaver and arm clean edges.
   - 2318: give the legs and tendrils inked silhouettes with flat fills.
   - 2746: replace the posterized trouser mass and the shoe with inked folds and two tones.
   - 3146: replace the background streaks with drawn building silhouettes.
3. **Redo the wiped sets.**
   - 1180: an opaque inked column of dirt and grass. Remove the rectangle band, the blue triangles, the drips and the pools.
   - 2465: keep the grass bank, draw tufts and hatching over it in its own darkened brown, and plug the warm leak.
   - 2515: remove the flat strip, or redraw it as grass.
4. **Delete the stray mauve marks and blobs, and the halos.**
   - Remove the marks in 2200, 2746, 613, 660, 3200, 3127 and 1000.
   - Allow shade only on the side away from the light, bounded by an existing ink line or a clean terminator.
   - Remove the rims on 613, 660, 3127 and 2200.
   - Mask the burnt-in subtitles (240, 660, 2200) out of the pass.
5. **Unify the mood.** Choose one of two:
   - Remove the warm horizon and the blue sun disc from 100, 500, 1000 and 1500.
   - Or keep a warm last light on the horizon in every exterior, as a deliberate choice.

   Either way, also:
   - Pull down the lifted blacks on 1913, 2254 and 3127.
   - Keep skin warm and the same across shots.
   - Keep 1850's eyes truly black.

**Strongest:** 1850, 500, 2800. **Weakest:** 1180, 2954, 2465.

I did not use memory, and nothing here came from it.
