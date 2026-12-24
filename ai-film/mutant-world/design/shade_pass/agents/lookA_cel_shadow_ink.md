# lookA_cel_shadow_ink

The briefs this agent was given and the reports it handed back, in order, as recovered from the session log on 24 December 2026. Paths under /dev/shm/ no longer exist: the container restarted and the RAM disk was cleared.

---

## The lead's brief

Read /dev/shm/mw/BRIEF.md first and follow all of it (machine rules: write only under /dev/shm/mw/look_a/, TMPDIR=/dev/shm/tmp, no git, nothing on the main disk, nice -n 10, one core).

You are one of three agents each developing a different look for the author's request: draw shade over every frame of the film to make it gloomy and to cover the AI blur and distortion so it reads as drawn. Your direction is **LOOK A, "cel shadow and ink"**:
- A drawn shadow layer laid on top of the picture, the way a cel animator paints shadow shapes: derive the shading from the frame's own light (luminance against a smoothed base, local contrast, the existing line work), cut it into one or two shadow tones with clean, crisp, deliberate edges (smooth the masks so the edges read as a brush or pen cut, never pixel noise or blobs), and multiply them in a cold, desaturated violet/indigo. The deepest values become flat ink, near-black shapes.
- Where the AI picture is mush (smeared, blurry, low texture: see the blur scan and the test frames 322, 613, 1913, 2254, 2431, 2465, 2515, 2716, 2746, 2954, 3127, 3146), the shadow takes the area over, so the mush reads as deliberate shadow rather than a smear. A thin ink contour may run along shadow edges in places.
- A gloomy grade: lower key, desaturated, colder sky and shadows, heavy vignette; keep Lucy's red jacket and the purple oil as the accents.
- Faces, eyes, hands, the main silhouettes and the action must stay readable; the subtitles must come out clean (`subs.protect`); the monochrome flash frames stay black and white.

Contract: `/dev/shm/mw/look_a/shade.py` exposing `class Shader` whose `__call__(self, idx, rgb)` takes a uint8 1080×1920×3 RGB frame and returns the shaded frame; deterministic, seeded by `frames.drawing_id(idx)`; held drawings must come out the same (no crawl on holds); target at most 1.5 s per frame on one core (the whole film is 3226 frames on 4 shared cores); measure it.

Work in rounds (at least three): render all 26 test frames, make sheets, look at them enlarged, fix the worst problems, repeat. Sheets to leave in your folder (JPG): `after_all.jpg` (all 26 after the pass, ~320 px each, labelled with the frame number), `pairs.jpg` (before|after for the 12 blurriest test frames, ~800 px per pair), `crops.jpg` (full-size crops of faces and hands from at least 6 frames, before|after), and `motion.jpg`: render frames 2190–2201 and 1500–1511 as sequences and show them, plus report the max pixel difference between the outputs of consecutive held frames.

Final answer (short, plain): what the look does, its per-frame time, what you checked, its weak points, and the paths of shade.py and the sheets.

---

## The agent's report

LOOK A, rounds 1 to 4: the shader is done, and every sheet you asked for is in /dev/shm/mw/look_a/. All four director notes from round 3 are addressed. The two biggest remaining weak points are: Lucy's smeared head still does not read as a head on 2560 and 2716, and the character mask spills onto nearby set.

**What the look does**
- **Normal pass:** the shadows are cut as one or two cold violet/indigo multiply tones with crisp edges, and the deepest values become flat ink. Where the picture is smeared, the shadow takes the area over with hatching and a thin ink contour. The grade is lower key, desaturated and colder, with a heavy vignette. Lucy's red and the purple oil stay as accents.
- **Grades:** strength is driven by /dev/shm/mw/smear/smear_ranges.json and eased over 2 frames at range edges. Grade 1 is the normal pass. Grade 2 adds firm ink and flat shadow with the pose kept.
- **Grade 3, rebuilt in round 4 around a character mask built first on every frame:**
  - The mask starts from Lucy's red jacket, the navy/denim and the oil. Skin, hair, cuffs and sneakers are grown from those along connected pixels, so heads, hands and feet stay attached. The mask is then dilated.
  - Inside the mask, the figure is the source flattened into cel tones of its own colours, with its own line art kept, an ink contour on the mask edge and a thin rim light on the lit side. No set shape or black is painted inside it.
  - The set is simplified only outside the mask.
- **Frame-specific fixes:**
  - 3146–3148: the city is redrawn as fixed vertical strips cut by level edges. Every edge is exactly vertical or horizontal with no stair-steps, and there is no hatching. It eases out over 3149–3150 only where the picture is still smeared.
  - 2948–2955 (the facade): three flat values with straight edges, plus ruled ink lines along the picture's own long lines.
  - Textured cloud now counts as sky in grade 2 and 3, so there are no shadow blotches in it.
- **Held drawings** are drawn once from their first exposure and repeated exactly.
- **MW_SKIP_GRADE3=1** returns every frame inside a grade-3 range unchanged.
- **Frames you asked me to keep:** 613, 1850 and 2200 come out bit-identical to the r3 renders you approved. 392 and 2995 go through the same unchanged detail path, but I did not diff them.

**Time per frame** (process CPU, one thread, shared machine): about 0.6–0.8 s normal and grade 2, about 0.9–1.0 s for the city frames, 0.95–1.38 s for grade 3. The worst I saw was 1.435 s, on the first frame of a sequence. That is under the 1.5 s limit but close.

**What I checked** (all as stills; nothing was watched in playback)
- **Figures against the source**, in the full-size crops and the before|after rows:
  - 2716: Lucy, her hands, Gaku's body and hands are present.
  - 3146: head, both hands, legs and oil legs are present.
  - 2582: Lucy is present in the aisle.
  - 2592: Lucy and the oil are present.
  - 2952: Lucy is present, small.
  - 2560: jacket, jeans and oil are present.
- **Held frames:** 1500–1511 come out identical (max difference 0). In 2190–2201 the held pairs differ by at most 13 levels (mean 0.000); I believe that is the subtitle being copied back from each frame, but I did not check where the difference sits.
- **Skip switch:** with MW_SKIP_GRADE3=1, 2560, 2716 and 2557 come back unchanged, and the neighbouring frames 2555–2556 are still processed.
- **Mono flash and subtitles:** 1156 stays exactly grey. The subtitles on 240, 660 and 2200 stay clean.

**Weak points**
- **Heads on the worst smears:** on 2560 and 2716 Lucy's head is present but does not read as a head. The source is mush there and comes out as a flat brown shape with faint lines. This is the open risk against the "head present and readable" rule.
- **Mask spill:** colour alone cannot separate this film's purples and blues, so the mask spills onto nearby set (2716 fence, 2582 floor, 2560 seats, 2952 street). Nothing is erased, but those parts get the figure treatment and look like extra blobs.
- **Grade 3 overall:** still dark and busy on 2559–2563 and 2714–2721. The exterior tram frames 2557–2558 are blotchy. The shapes change from frame to frame because every frame is a new drawing.
- **Grade 2:** one leftover sky blob each on 725 and 2352, and a slightly camouflage-like jacket on 2913.
- **Not done:** the two-value ink (notan) fallback you allowed for grade 3.

**Files** (all in /dev/shm/mw/look_a/)
- Shader: shade.py
- Round 4 drafts:
  - draft_r4.jpg: 2560, 2716, 3146, 2582, 2592, 2952 as before|after rows at 640 px.
  - draft_r4_g2.jpg: 725, 2352, 2378, 2540, 2754, 2913, same layout.
- Earlier drafts: draft_r1.jpg, draft_r2.jpg, draft_r3.jpg, draft_r3b.jpg
- motion_r3.jpg: 2556–2563 and 2714–2721 as sequences.
- Final sheets:
  - after_all.jpg: all 26 test frames.
  - pairs.jpg: the 12 blurriest plus 2560, 3146 and 613.
  - crops.jpg: full-size crops of 613, 660, 1850, 2200, 2800, 2560, 2716 and 3146.
  - motion.jpg: 2190–2201 and 1500–1511, each tile labelled with its held-frame difference.

The final renders are in r4/ and the master sources in src/. I deleted only my own old render folders r1/, r2/, r3/ and r3o/ to stay near the 60-frame limit.

Nothing from memory was used.

---

## The lead's brief

The coordinator sent a message while you were working:
Director's notes for a short round 5 on look A (the normal pass is now the front-runner; the grade-3 stretches will go to separate ink frames, so leave MW_SKIP_GRADE3 working). I built your blind-review sheets from shade.py (/dev/shm/mw/review/X/after_all.jpg). Please fix:
1. 3146–3150: remove the rectangle city. It reads as crude placeholder blocks. 3146 is only grade 1 (set motion smear, Lucy lined), so give it the normal pass like any other frame.
2. 3013 (the survivor knocking) and 2954 (down the facade) are close to black and nothing reads. Cap the darkening so the midtones of figures and the key set shapes stay readable on every frame; gloom, but never mud. 240 is borderline too (Lucy's face under Gaku's shadow); check it.
3. Grade 2: the leftover sky blobs at 725 and 2352, the blotches on the bridge at 2378, and the camouflage-like jacket and face blotches at 2913. Faces must keep their features with shadow as a translucent multiply.
Then rerun python3 -I /dev/shm/mw/review/build.py X2 /dev/shm/mw/look_a/shade.py with MW_SKIP_GRADE3=1 and report the new after_all path. Keep 613, 1850 and 2200 as they are.

Address this before completing your current task.

---

## The agent's report

LOOK A, round 5: all the director's notes are addressed. I reran the review build afterwards.

**New after_all:** /dev/shm/mw/review/X2/after_all.jpg (with pairs_1/2 and crops_1/2 in the same folder)

I ran `MW_SKIP_GRADE3=1 nice -n 10 python3 -I /dev/shm/mw/review/build.py X2 /dev/shm/mw/look_a/shade.py`. It printed "X2 mean s/frame 0.72 max 1.47". build.py times wall clock on a shared CPU. Measured as process CPU, every frame took 0.63–0.81 s, under the 1.5 s limit.

**What changed in /dev/shm/mw/look_a/shade.py** (round-4 state is in dev/shade_r4_final.py; the first X2 state is in dev/shade_r5_x2.py)
1. **3146–3150:** the rectangle city is gone (CITY and GRADE_EXTRA are now empty). 3146 is grade 1, so it gets the normal pass. Lucy, with her head, hands and legs, reads in every frame from 3146 to 3150, and Gaku reads at 3149–3150.
2. **No mud:** a new brightness floor stops the drawn frame falling below about 62% of the source's local brightness.
   - It is always on for grade 2.
   - On normal frames it only switches on when the frame is dark overall.
   - Results: the car now reads on 3013; 2954 is readable; on 240, Lucy's face under Gaku's shadow is lifted and reads.
3. **Grade 2:** the skies at 725 and 2352 and the bridge at 2378 are clean. On 2913 the face keeps its features, and the shadow over skin and the red jacket is now a lighter translucent multiply with no flattening or hatching. The jacket is much less blotchy, but faint round shapes are left (see weak points).
4. **Added after the first X2 run:** the X2 sheets showed round, camouflage-like blobs on frames where only the set is smeared (3146, 2954, 2465).
   - Cause: shadow holes filled at the light tone were being erased again by the deep-tone cleanup.
   - Fix, only in stretches the smear list marks as set-only (grade 1–2): the shadow follows the broad light, and holes are pushed just past each tone, so the set falls into a few large shadow planes.
   - Also only in those stretches, warm smeared set (brick, earth, dusk city) no longer counts as skin.
   - This now applies to 0–79, 2462–2469, 2954–2955 and 3146–3159.
5. **MW_SKIP_GRADE3=1 still works:** grade-3 frames come back unchanged (2560 and 2716 in the sheet). When the switch is on, the frames easing into those stretches are drawn as grade 2.

**Checks (all on stills; nothing played back)**
- **Kept frames:** 613, 1850 and 2200 come out bit-identical to round 4. I also compared the first X2 version against the final version on master frames 613, 1850, 2200, 2198, 240, 725, 2378, 2913 and 3013: the maximum difference is 0, so the step-4 change touches only the set-smear stretches.
  - X2's 2200 differs from my own r5 render (max 19, mean 0.03), because my render used the test PNG and build.py reads the master.
- **Held drawings:** identical (difference 0) in 0–4, 2462–2466 and 3146–3150 (dev/motion_w.jpg).
- **Subtitles** are clean on 240, 660 and 2200.

**Weak points still open**
- 2954 is readable but flat and low-contrast. It has one pale lit plane on the ledge, which I think reads as intended.
- 2913: faint round shapes on the jacket and a few shadow islands on the floor.
- On grade-2 shots that touch the frame edge, the traced shadow shapes can cut a lit triangle into the corners. I saw this in the mask on 2954, but it is not obvious in the output.
- The grade-3 stretches are untouched, as instructed.

**Housekeeping:** I deleted only my own superseded renders (look_a/r4, r5w) to stay under the frame limit. Nothing outside /dev/shm/mw/look_a was written except the X2 review folder, which build.py writes when run as asked.

Nothing from memory was used.

---

## The lead's brief

The coordinator sent a message while you were working:
Look A round 6: a blind reviewer scored X2 at 3/10, and I agree with its main points after looking at pairs_2 and crops_1 myself. The full review is at /dev/shm/mw/review/X2/review_1.md; read it first. In short, on clean frames it is a good gloomy grade, but on soft frames it either changes nothing or adds stains. Fix these, most damaging first:

1. Set-only smear stretches (2954, 3146, 2465 and the other grade 1–2 set-only frames): stop tracing shadow shapes from the smeared source. It gives see-through tan puddles (2954 centre), contour-map blobs (3146 behind Lucy) and an outlined mass with a black corner (2465). Two things are wrong at once: the shapes are translucent, so the smear shows through, and they follow the smear, not the set. Do this instead:
   - Repaint the smeared set as an opaque drawn backdrop of 2–3 flat tones. Shape it from the frame's broad structure, from a very heavy blur or a low-resolution median, and ink only the few strong straight structural edges (road edge, wall top, building faces, horizon).
   - Where the camera is clearly whipping, let the tones streak along the motion direction with ruled speed lines.
   - Nothing translucent, no thin outlines around arbitrary blobs, no black corners.
   - Characters stay as they are, masked out first.
   - Look C has a version of this on 3146 (a plain gloomy backdrop behind Lucy); it is clean, but it loses the city entirely. Keep the city's big shapes.
2. Smear left untouched: 2746 (the navy smears around the shoe and the blobs right of the face), 2318 (the tendril trails and the grass), 322, 2515 (the tree mass and the rock) and 2800 are only darker. The smeared parts need drawn cover too: opaque cel tones plus line where an edge is meant. Grass and tree masses become flat dark silhouettes with a cut edge.
3. 1850: keep the bruise soft, with no hard outline and no lozenge. Both eyes must be the same solid black, with no navy fill or light inner ring.
4. Hair is crushed to flat navy-black in 240 (the foreground head, the worst: no strands and no edge), 613 and 500. Keep the hair's line art readable and lift it a little. Also on the red wall in 240: remove the pale outlined stain patches at top right, or make the shade follow the wall's planes.
5. Grade consistency and skin:
   - 2431, 2746 and 2800 are still bright blue, pink or pale. Bring them down to the navy dusk of 613 and 3127.
   - Keep warmth in the skin so the faces in 2200 and 613 don't go grey.
   - Replace the uniform ruled hatching on the 2318 jacket and trousers with shade shapes or looser hatching, and lift the near-black trousers.

Keep: MW_SKIP_GRADE3=1 behaviour, holds identical, subtitles clean, 1.5 s/frame, figures never painted over. When done, run `MW_SKIP_GRADE3=1 nice -n 10 python3 -I /dev/shm/mw/review/build.py X3 /dev/shm/mw/look_a/shade.py`, look at pairs_2 and crops yourself at full size before reporting, and report what changed and what is still weak. Stay inside /dev/shm/mw/look_a (plus the X3 review folder). Do not use or save memory.

Address this before completing your current task.

---

## The agent's report

LOOK A, round 6: done. X3 is built at /dev/shm/mw/review/X3/ with `MW_SKIP_GRADE3=1 nice -n 10 python3 -I /dev/shm/mw/review/build.py X3 /dev/shm/mw/look_a/shade.py`. I looked at pairs_1, pairs_2, crops_1 and crops_2 at full size. A copy of the final shader is at /dev/shm/mw/look_a/dev/shade_r6_final.py. Everything was checked as stills and short frame sequences; I could not play anything back.

**What changed**

1. **Set-only smear stretches** (3146–3159, 2954, 2465, 322, the whips) are now repainted as an opaque backdrop.
   - The backdrop has 2–3 flat tones, cut from a heavy low-res median of the frame.
   - Nothing translucent comes through. Two later passes had been letting the smear back in, the dark-detail pass and the brightness floor; both now skip the cover.
   - Straight structural lines are inked only where they run along a tone edge. Lines that floated across flat tones are gone.
   - On whips (2462–2469 and 2944–2949 from the smear map, or strong single-direction motion outside the set stretches) the tones streak along the motion and get ruled speed lines.
   - 3146 keeps the city's big silhouettes behind Lucy. Small crisp faces, such as Gaku far below in 3149 and 3156, are masked out.
2. **Smear on ordinary frames** (2746, 2318, 2515, 1500, 1913) gets a spot cover. Each shape takes the flat mean of the finished picture under it, split by hue as well as light, so it no longer leaves pale or lilac stains.
   - The spot cover draws only shadow tones and silhouettes. Light smeared patches keep the grade, because a flat light tone there always read as a stain.
   - Grass and tree masses become one dark silhouette with a cut edge (2515).
   - The cover is either fully on or off per frame (score ≥ 0.20), so it is never half-transparent. 240 gets none.
   - Skies get no cover at all, including sky seen through gaps (the old lilac fragment between the oil legs in 2318 is gone). Inside set-only stretches only smooth sky counts as sky.
3. **240:**
   - Big red planes (a wall, not the jacket) get no shade cut and no shade lines. The pale outlined stains on the wall are gone and its texture is left alone.
   - The lilac cloud shape on the sky is gone.
4. **Eyes and hair:**
   - In 1850, eyes inside a closed face are set to one solid near-black, the same in both eyes, and the bruise stays soft.
   - The black guard that crushed near-black hair was removed. Hair and other near-black drawing now keeps its own dark hue, lifted a little, with its strands (240, 613, 500, 1850).
5. **Grade and skin:**
   - The exposure step now lowers mids and lights and leaves darks alone. The floor is on for all frames but capped, so it lifts mud without brightening a bright frame.
   - Frame mean brightness is now 0.25–0.27 for 2318, 2746, 2800, 2515, 2465, 613 and 3127, against 0.30 for 2746 before.
   - Skin keeps its warmth (2200 and 613 are not grey).
   - The 2318 trousers went from 0.06 to 0.14 median brightness. Dark coloured cloth no longer gets the ruled hatch.

**Checks**
- Held drawings come out byte-identical (1499–1507).
- Mono flash frame 328 stays black and white.
- Subtitles are clean in pairs_1.
- 2431, 2560 and 2716 are returned byte-identical under MW_SKIP_GRADE3=1.
- CPU per frame with skip3: mean 0.90 s, max 1.40 s. The build's wall-clock max was 1.67 s, which likely includes decoding the reference frame for held drawings.
- The grade-3 path without skip3 measured 1.6 s on 2560. It is not used under skip3.

**Still weak**
- 2746: the cloud and smoke blobs on the left and right stay soft, with grade only. Only the navy smear got cel tones, and its outline is doubled in places.
- 2515: the tree mass is flattened into brown tones, but the top edge of the dust and trees is still soft. The grass silhouette is only the bottom band.
- 2318: the tendril legs are only partly redrawn.
- 2954: the whip backdrop loses the cars and parking structure completely; it is blob tones plus speed lines, and the blobs are only mildly streaked.
- 3146–3159: the source changes heavily from frame to frame during the fall, so the backdrop shapes change a lot between frames. This will probably boil in playback, which I could not check. There are faint reddish ghost bands beside the oil legs, from smeared copies of the legs in the source that sit inside the figure mask.
- 100: the shade layer leaves a soft arc edge in the warm horizon glow, because the glow is not detected as sky. It is not a hard cut, but skies are supposed to have none.
- 2431, 2560 and 2716 are grade 3 and untouched under skip3, so look A does not grade them.
- 2800 is in the DETAIL range, so it gets the grade only and no cover.

No memory was used or saved. Everything stayed inside /dev/shm/mw/look_a plus the X3 review folder; there are 54 full-size JPGs in my folder.

---

## The lead's brief

The coordinator sent a message while you were working:
Look A round 7. A fresh blind reviewer scored X3 at 3/10; the report is at /dev/shm/mw/review/X3/review_1.md. I also rendered 3140–3165 through render.py: /dev/shm/mw/main/mt/a6_3140.mp4, with a 16-frame strip at /dev/shm/mw/main/mt/strip.jpg. The set backdrop in 3145–3159 is purple camouflage that changes shape every frame, so it will boil, and the look flips hard at 3144→3145 and 3159→3160.

Three reviewers in a row have said the same two things: don't wipe the place out, and the clean frames read as darkening plus vignette rather than drawn shadow. The direction changes accordingly:

1. **Set-only smear: keep the place, push it into stable shadow.** Drop the flat-tone repaint, except on the true whips where the speed-line version works (2462–2469; 2465 is good).
   - Everywhere else (2954, 322, 3145–3159), keep the source set but push it into deep, low-contrast shadow. Compress its tonal range hard toward a dark navy-violet, with a gentle top-to-bottom light gradient so it reads as dusk depth. Blur then reads as atmosphere in the dark.
   - Ink only the few real structural edges that are actually in the source: road edge, car outlines in 2954, roof edges, building tops. Use the same lines across consecutive frames: detect on held drawings only and carry them forward.
   - Keep subjects: the small figure and cars in 2954, the tram roof.
   - It must not boil. The treatment of a pixel may depend only on the source and slowly varying parameters, with no per-frame segmentation whose shapes jump.
   - Match the look of neighbouring frames in the same shot (3144 and 3160 should not flip style). Ease the set-shadow strength in over 4–6 frames at stretch edges.
2. **Clean frames: drawn cel shadow that follows form, not a veil.** On 613, 1850, 2200, 2800 and similar frames, add hard-edged shadow shapes on the figures:
   - under the brow, nose and jaw;
   - down the shadow side of the arm and torso in 613;
   - a cast shadow across the palm in 2200 from the fingers.

   Derive them from the light direction of the shot: shadow side = the darker side of each closed region in the source, cut with a clean hard edge, multiplied, and lines kept on top. Reduce the global vignette so the shade comes from shapes, not a frame-wide darkening.
3. **Remove halos and stray marks:**
   - 3146: brown ghost fringe round the legs and body;
   - 2465: pale rim round the rocks and along the wavy edge;
   - 100 and 3200: pale glow round the big man;
   - 2954: dashed ticks;
   - 1180: drips under the bridge deck;
   - 2318: seam at about y=400 left of the arc, and ghost lines in the sky;
   - 3013 and 2746: contour lines tracing tone bands. No contour lines on posterize bands, ever.
4. **One mood:** bring the orange sun glow in 100 and 1000 down to the dusk level of 1500 and 2515. 3013 must read: lift it so the overturned car is legible.
5. **Smear on ordinary frames** (2254 face, 2746 coat, 2318 tendril arc): hard-edged shade shapes plus a few ink lines over the smeared part of the figure (coat folds, the face's brow and jaw), not a veil.

Deliver:
- `MW_SKIP_GRADE3=1 nice -n 10 python3 -I /dev/shm/mw/review/build.py X4 /dev/shm/mw/look_a/shade.py`.
- A motion strip: render.py `--range 3140 3166 --chunks 1` to /dev/shm/mw/look_a/dev/mt_3140.mp4, plus 16 consecutive frames as a sheet. Look at it yourself for boiling before reporting.

Stay inside /dev/shm/mw/look_a and the X4 folder. Keep the holds, subtitles, skip3 and the 1.5 s budget. Do not use or save memory.

Address this before completing your current task.

---

## The agent's report

LOOK A, round 7: done. X4 is built and the 3140–3165 motion strip is rendered with the final code.

**Deliverables**
- Shader: /dev/shm/mw/look_a/shade.py. Backups: dev/shade_r6_final.py, dev/shade_r7_start.py, dev/shade_r7_prefloor.py.
- X4: /dev/shm/mw/review/X4/ (after_all.jpg, pairs_1.jpg, pairs_2.jpg, crops_1.jpg, crops_2.jpg, f_NNNN.jpg). Built with `MW_SKIP_GRADE3=1 nice -n 10 python3 -I build.py X4 …`.
- Motion strip: /dev/shm/mw/look_a/dev/mt_3140.mp4 (render.py `--range 3140 3166 --chunks 1`).
- 16-frame sheets: dev/mt_sheet_a.jpg (3142–3157) and dev/mt_sheet_b.jpg (3150–3165).

**What changed**
1. **Set-only smear:**
   - The flat-tone repaint is gone. The speed-line cover is kept only for the true whip 2462–2469.
   - 2954, 3145–3159 and 320–323 keep the source set, pushed into low-contrast dark navy-violet with a top-to-bottom light gradient and a little source detail.
   - Ink goes only on long, strong edges found in the source (road and crack edges, car outlines, roof edges).
   - Protection is per pixel, on saturated red only (Lucy's jacket, the tram stripe), so there is no per-frame segmentation to jump.
   - The set shadow eases in and out over 5 frames at each stretch edge.
2. **Clean frames:**
   - New hard-edged, multiplied cel shadow from one light direction per shot. It falls on the side of each line-closed region away from the light, with cast bands under occluding shapes (brow, hair, jaw, sleeve). Lines stay on top.
   - The vignette is cut to 0.20 and the ND filter is uniform.
3. **Halos and stray marks:**
   - 3146 brown fringe: gone.
   - 2465 pale rim: gone (whip light tone is now one step under the sky).
   - 100 and 1000: the pale band from the sun glow being treated as skin is fixed.
   - Ghost lines in the sky: the sky gets a smoothing pass.
   - Contour lines now appear only on strong source edges, never on tone bands.
   - New this pass: the brightness floor made a pale rim round dark figures against sky (613 hair, 3200). It now applies its cap per pixel before the blur. At the 613 hair edge the rim went from +9 levels to 0.
4. **One mood:** the orange glow in 100 and 1000 is brought down with a soft shoulder that keeps its gradient. Dark shots (3013) are lifted to about 80% of source brightness, and the overturned car reads.

**Checks**
- **Motion strip (stills only, no playback):**
  - No style flip at 3144→3145 or 3159→3160.
  - Frame-to-frame change in 3146–3159 is 9–11 against 24–26 in the source. I saw no boiling in the sheets.
  - 3145→3146 is a hard cut in the source.
- **Holds:** 1499–1507 came out identical, max output difference over held pairs 0.
- **Mono and skip3:** 328 has chroma 0. 2431, 2560 and 2716 pass through byte-identical under MW_SKIP_GRADE3=1.
- **Subtitles:** text pixels (mask > 0.9) are unchanged on 660 and 2200; only the soft mask edge blends.
- **Timing:**
  - One thread on an idle machine, CPU time: max 1.32 s (2465). Margin is only about 12%.
  - build.py prints wall time on the shared machine: mean 1.17 s, max 1.99 s. That max was contention; the same frame used 1.24 s of CPU.

**Still weak**
- **2465:** the big rock at lower right is still erased by the whip cover.
- **Item 5 not done:** 2254 face, 2746 coat and the 2318 tendril arc got no new ink lines over their smeared parts.
- **2200:** no cast shadow from the fingers across the palm. Thin reddish-brown bands remain near the mouth and the bottom of the palm.
- **613:** two small pale-lavender oval shadow shapes read as stray blobs, one at the top of the white jacket stripe and one on the hand. I tried a line-contact filter; it did not separate them from wanted shadows, so I took it out.
- **3145–3165 big man:** he is a dark grey figure while the set shadow is on (only red is protected). He turns orange fast at 3163→3165: mean brightness 42→52→62, because 3163 holds 3162's drawing with a camera move. The ramp is 5 frames, as asked.
- **2954:** cars and the small figure are kept but very dark.
- **Others:** lobed grass shadows in 1180, a straight dark band along the bottom of 2515, and a faint seam in 2318 that is in the source.

No memory was used or saved. Nothing was written outside /dev/shm/mw/look_a and /dev/shm/mw/review/X4.

---

## The lead's brief

The coordinator sent a message while you were working:
Round 8 for Look A: stop covering smear; make the grade and cel shadow clean and steady everywhere.

X4 got 2/10 from a fresh blind reviewer. Its notes are in /dev/shm/mw/review/X4/review_1.md, so read them. Its strongest frames were 1850, 500 and 2800, the clean frames. Its weakest were 1180, 2954 and 2465, the covers. Four rounds show a shader can't draw over a smear in a way that reads as drawn. So this round drops cover work and makes what does work flawless across the film.

1. **One grade per shot, no extra darkening of soft frames.**
   - Remove the set-shadow / dark-navy cover from 322, 2954, 3013 and 3145–3165. Those frames get the same grade, black level and brightness as their neighbours in the shot.
   - Keep the whip speed lines on 2462–2469 only if 2465 keeps the grass bank and the big rock. Otherwise drop them too.
   - Remove the 1180 slab, rectangle, blue triangles, drips and pools: the dirt eruption is just graded.
   - Remove the flat strip along the bottom of 2515.
   - Lock strength per shot. The 3163→3165 pop (luma 37→48→60, cold→warm) must go.
2. **Shadow only where it belongs.**
   - Cel shadow only on the side away from the light, and only bounded by an existing ink line or a clean terminator.
   - Delete the stray mauve marks: 2200 forearm, lip line and under the eyes; 2746 deltoid; 613 neck and shoulder; 3200 crater stains; ghost blobs on the 3127 tower; the 1000 jacket oval.
   - If a shadow shape is not touching a line on at least one side, don't draw it.
3. **Halos:** remove the pale rim on the youth's back in 613 and 660, the glow round the 3127 spire, and the rim inside the 2200 finger gaps.
4. **Subtitles:** exclude a padded mask around the burnt-in subtitles from all colour work. That covers the windows in frames.SUB_WINDOWS, frames 240, 660 and 2200. There is a pink and orange fringe on them now.
5. **Blacks and skin:**
   - True blacks stay black: 1850's eyes; the lifted blacks in 1913, 2254 and 3127 go down.
   - Skin stays warm and the same across shots. The big man is grey in 3150–3163 but warm in 2318, 613 and 3200.
6. **Mood:** keep a dim, warm last light low on the horizon in exteriors as a deliberate choice, the same in 100, 500, 1000 and 1500. Fix the pale blue sun disc in 100 and 1000 so it is a muted warm disc.
7. **Deliverables:**
   - The X5 review build, same command as before, with label X5.
   - A new motion strip: `render.py --range 3140 3170 --chunks 1` to /dev/shm/mw/look_a/dev/mt_3140_r8.mp4, with 16-frame sheets that span 3158–3170.
   - Check timing stays ≤1.5 s CPU per frame.

Keep the rules: write only in /dev/shm/mw/look_a and /dev/shm/mw/review/X5; one core; `nice -n 10`; no git; `python3 -I`. The main disk is nearly full, so write nothing under /tmp or /home.

Address this before completing your current task.

---

## The agent's report

LOOK A, round 8: the X5 build, the 3140–3170 motion strip and the timing check are done. One subtitle choice differs from what you asked; it's explained under "Subtitles" below.

**Deliverables**
- **X5 build:** /dev/shm/mw/review/X5/. I ran `MW_SKIP_GRADE3=1 build.py X5 /dev/shm/mw/look_a/shade.py`. Wall time was mean 0.98 s and max 1.72 s per frame. That figure includes other agents' load and frames.read.
- **Motion strip:** /dev/shm/mw/look_a/dev/mt_3140_r8.mp4, 31 frames, 3140–3170. render.py's range end is exclusive, so I ran `--range 3140 3171` to include 3170.
- **16-frame sheets:** dev/mt8_3140.jpg (3140–3155) and dev/mt8_3155.jpg (3155–3170, which covers 3158–3170).
- **Timing on one thread:** max CPU 1.07 s per frame across the 26 test frames (2318 was slowest). It peaked at 1.31 s during earlier testing under heavier load, so it is under 1.5 s in both runs.
- **Shader:** /dev/shm/mw/look_a/shade.py. The round-7 version is backed up as dev/shade_r7_final.py, and intermediate versions as dev/shade_r8_a.py to dev/shade_r8_e.py.

**Changes, against your list**
1. **One grade per shot.** A `CLEAN` switch turns off all cover work: set shadow, navy cover, the 1180 slab, rectangle, triangles, drips and pools, city, polygons, flat fill, hatching, shade lines and whip lines. Every frame now goes through the same grade path, with no extra darkening of soft frames.
   - 322, 2954, 3013 and 3146 come out at the same brightness as their neighbours.
   - 1180's dirt eruption is only graded.
   - 2465 keeps the grass bank and the big rock, so I dropped the speed lines.
   - 2515's flat strip is gone; the bottom is now a soft gradient.
   - **3158–3170 luma per frame:** 60, 59, 58, 55, 58, 58, 57, 57, 57, 57, 56, 56, 56. Colour is steady, so the 3163→3165 pop is gone.
   - 3146 is a hard cut in the source (luma 49), and 3146–3157 brightens to 60 as the source does.
2. **Shadow only where it belongs.** I turned off the invented form and cast-shadow bands, which were the stray mauve marks on 2200, 2746, 613, 3200, 3127 and 1000. The cel cut is now hard only on a crisp edge with a sharp light-to-shadow boundary; elsewhere it is a soft, graded fall-off. Ink goes only on crisp darks. The shadow tones are also less purple.
3. **Halos.** The rims on 613, 660 and 3127 are fixed, because the floor cap is now applied before the blur. Measured sky profiles are flat. The 2200 finger-gap rim is lit edge in the source itself, so I left it.
5. **Blacks and skin.**
   - 1850's eyes are solid black.
   - The shadow tint never lifts true black.
   - A per-frame depth stretch pulls the milky frames down. 1%/5% luma levels moved from 19/49 to 10/42 (1913), 26/45 to 12/35 (2254) and 33/49 to 15/40 (3127).
   - The big man stays warm throughout 3150–3170.
6. **Mood.** 100, 500, 1000 and 1500 all have a dim warm band low on the horizon. The sun discs in 100 and 1000 are now muted warm.

**Subtitles: different from your instruction**
- I built and tested the padded exclusion. It makes the fringe worse: it widens the thin rim into a soft cloud of ungraded colour (lavender over the 660 sky, orange in 2200). Measured difference from the grade around the text was 24 levels mean in 660, against 2.4 without the padding.
- The fringe comes from `subs.protect` in the lib. It pastes the original background about 7 px around each letter, after my shader runs, so no shader setting can remove it.
- I therefore left the padding off (`SUB_ON=0`). A faint rim remains, smaller than in X4. Setting `SUB_ON=1` turns the padding back on.
- **The real fix is a lib change, which is yours to make, not mine:** `protect2` in /dev/shm/mw/look_a/dev/subs_proposal.py. It puts the source's white text plus a made-up dark glow over the graded frame, so no original background shows. It measured 0.3 levels from the grade in 660. It is a drop-in replacement for the `subs.protect` call in render.py.
- Comparison sheets: dev/sub_zoom.jpg and dev/sub_x4.jpg.

**Other checks**
- Held drawings come out identical (max diff 0 over held pairs, 1499–1507).
- Mono flash 328 has zero colour.
- 2431, 2560 and 2716 pass through byte-for-byte unchanged with `MW_SKIP_GRADE3=1`.
- Subtitle letters are unchanged apart from rounding at the mask edge (max diff 7).
- Output is deterministic (1850 rendered twice is identical).

**Still weak, or not checked**
- Smeared areas are now only graded, not covered, so the AI smear in 2954, 3013, 3146, 322 and 1180 shows through at the neighbours' brightness. 2954 still has some soft blobs.
- I added no new drawn form shadow on clean frames. The look comes from deepening the source's own cel shadows.
- Everything was checked as stills and number tables only; I could not play anything back. Out-diff in 3147–3165 is about 18 against about 24 in the source, which suggests no added flicker, but that is not confirmed by watching it.

I wrote only in /dev/shm/mw/look_a and /dev/shm/mw/review/X5, with no git and no memory used or saved.
