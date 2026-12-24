# ink_impact_frames

The briefs this agent was given and the reports it handed back, in order, as recovered from the session log on 24 December 2026. Paths under /dev/shm/ no longer exist: the container restarted and the RAM disk was cleared.

---

## The lead's brief

You are a 2D compositing artist working in code on a finished anime short. First read /dev/shm/mw/BRIEF.md fully (the film, paths, helper library /dev/shm/mw/lib/frames.py, the author's words, the memory rules, the machine rules). Follow its machine rules strictly: write only under /dev/shm/mw/ink/, export TMPDIR=/dev/shm/tmp, no git, nothing under /home/user/cines-engine, RAM under 2 GB, nice, ffmpeg -threads 1 or 2, no messaging the user.

Your job: make hand-drawn-looking ink impact frames for the film's 15 worst AI-smeared stretches (grade 3 in /dev/shm/mw/smear/smear_ranges.json: 2336-2342, 2370-2375, 2426-2439, 2470-2473, 2489-2496, 2557-2595, 2693-2702, 2714-2721, 2750-2752, 2850-2851, 2874-2883, 2890, 2894-2896, 2908-2911, 2950-2953). In these frames the AI smeared the characters so there is no line work left (see /dev/shm/mw/smear/smear_final.jpg and the per-stretch check sheets in /dev/shm/mw/smear/sheets/). The author wants the blur gone and the film gloomy and drawn, never a filter look.

The direction: two-tone ink frames, like a manga impact frame: one cool grey "paper" value (about RGB 200,196,210) and one ink black (about 16,12,22), with Lucy's red jacket as the only spot colour (about 160,22,30). The film already has one-frame monochrome flash frames, so a hard ink frame fits its language. A quick prototype is at /dev/shm/mw/main/notan.py (bilateral smoothing, a luminance threshold, morphological cleanup, red kept), and its output is /dev/shm/mw/main/notan1.jpg: it works well on 2716 and 2592 and fails on 2560 and 2878, where the threshold turns the sunset and the red seats into chaos and Lucy stops reading. You must do much better than the prototype:
1. Figures first. In every frame the characters' poses must read at a glance: Lucy (red jacket, dark curly hair with a white streak, jeans, white sneakers, four dark-purple oil legs) and Gaku (bald, bare tan torso, navy trousers). Head, hands and feet present wherever the source has them; nothing a character had may vanish. Decide per stretch how each figure is drawn (for example Gaku solid black against paper, Lucy red with black shadow side and black hair, oil legs black) and build a figure mask per stretch from colour keys tuned to that stretch. Check every frame against the source.
2. Per-stretch tuning. Do not use one global threshold. For each of the 15 stretches pick the threshold, the colour keys and whether the set is mostly paper or mostly ink, so the figures separate from the set. Keep red only on Lucy's jacket (not on red tram seats, the red tram body, or a sunset).
3. Drawn, not filtered: contours smoothed into confident curves; remove specks and holes below a size; snap straight structure (window frames, rails, poles, the fence) to straight ruled lines where the source is straight. A few deliberate speed lines (ruled straight strokes in the direction of motion, seeded by frame) are welcome on the fast ones, never a texture over the whole frame.
4. No boil: ink shapes must not crawl from frame to frame. Hold drawings on twos or threes within a stretch where that helps (the film is already animated on ones and twos; use /dev/shm/mw/lib/frames.py drawing_id to respect existing holds). Ink frames cut in and out hard; that is the convention, and it is fine.
5. Deterministic: same input, same output; seed any randomness with drawing_id.

Deliver:
- /dev/shm/mw/ink/ink_frames.py with FRAMES (a set of every frame index it replaces) and apply(idx, rgb) -> rgb (uint8, 1080x1920x3; rgb is the original master frame for idx; a function in the module may read neighbouring frames with frames.read if it needs them). It must run in at most about 1.5 s per frame on one core.
- /dev/shm/mw/ink/sheets/: for each stretch a sheet with first, worst and last frames as before|after pairs at 640 px, plus /dev/shm/mw/ink/motion_2557.jpg (12 consecutive frames of 2557-2595) and /dev/shm/mw/ink/overview.jpg (the worst frame of all 15 stretches after treatment, 640 px, with frame numbers).
- A plain report: what you checked at full size and what you could not check (nobody can watch playback here).
Look at your work enlarged before reporting, especially heads and hands.

---

## The agent's report

## Ink impact frames, Mutant World: report

The module, the sheets and the overview are built. All 15 grade-3 stretches are covered: 123 frames, two-tone ink with Lucy's red as the only colour. The director's note is folded in for the sets and the hold timing. But the main requirement is not met everywhere: some poses do not read at a glance. Heads, hands and feet are lost in several stretches (listed below). Treat this as a working pass that still needs fixes, not a finished delivery.

### Files
- **`/dev/shm/mw/ink/ink_frames.py`**: `FRAMES` (123 indices) and `apply(idx, rgb) -> rgb` (uint8, 1080×1920×3).
  - It needs `ink_engine.py` from the same folder and `frames` from `/dev/shm/mw/lib`.
  - All per-stretch settings and hand-placed roto data live in this file: colour centres, colour keys, figure zones, head ellipses, ground zones and hold keys.
- **`/dev/shm/mw/ink/ink_engine.py`**: the method.
- **`/dev/shm/mw/ink/sheets/<a>_<b>.jpg`**: one sheet per stretch with first, worst and last frames as before|after pairs at 640 px.
- **`/dev/shm/mw/ink/motion_2557.jpg`**: frames 2580–2591 after treatment. Labels show which frames are held (e.g. "2582 = 2581").
- **`/dev/shm/mw/ink/overview.jpg`**: the 15 worst frames after treatment, 640 px, with frame numbers.
- **`/dev/shm/mw/ink/make_sheets.py`**: rebuilds everything and runs the checks. Other tools are in the same folder.

I wrote only under `/dev/shm/mw/ink`, plus a few small text snippets in `TMPDIR=/dev/shm/tmp`. No git, nothing in the repo. I did not use or save memory after the note.

### What I changed for the director's note
- **Sets are now built, not traced.**
  - Each drawing's light/dark split becomes up to 6–10 straight shapes, in the same position as in the source: rotated rectangles where the shape is close to one (window bays, beams, facade stripes, desks, the tram body). Where it is not, a convex shape with a few straight sides.
  - Bays that run together are split and re-fitted.
  - Long straight lines are detected in the set only, never on the figures or the oil. Near-vertical ones become ink bars for the poles. Up to 2–3 others become ruled lines in the opposite tone.
  - The tram reads as a carriage in most drawings: bays down both walls, dark seats and floor, converging lines (e.g. 2577, 2581–2589).
  - Exceptions: the rail-tie stretches (2693–2702, 2714–2721) still use the traced straight-edged polygons, because the ties are already clean ruled shapes.
- **Figures are now one solid silhouette.**
  - The figure mask is closed and filled solid, then drawn as ink with the red jacket, and a 4 px paper rim where it meets dark ground.
  - New colour keys keep the jeans and trousers (dark blue) and the purple oil inside the figure.
  - Head ellipses keep Lucy's head as ink in the tram at 2560–2565 and 2585–2589.
  - No rim is drawn along my hand-drawn zone edges, so the zone polygon never shows.
- **Holds:**
  - Source holds are kept.
  - Hand-picked twos (threes at 2573–2575 and 2576–2578) on the whip stretches 2557–2595, 2426–2439 and 2874–2883.
  - The hold keys include the worst frames (2560, 2438, 2878) and the cut at 2559.
  - A held frame shows its drawing moved with the camera. If the camera move is too large to track, it stays as a plain hold.

### Checks
- **Full pass:** all 123 frames render with no errors, uint8 1080×1920×3.
- **Deterministic:** 2338, held frame 2562 and 2952 rendered twice give identical output.
- **Holds:** 2471 is byte-identical to 2470. 2491 is 2490 moved with the camera.
- **Time per frame, in playback order:** mean 0.67 s, max 1.19 s on one core.
  - Exception: opening a held frame on its own re-renders its drawing first, measured up to 1.95 s before caching. That is over the 1.5 s budget for out-of-order access.
- **Looked at full size:**
  - 2564 and 2589: Lucy and her head.
  - 2438, whole frame: Gaku's back, fist and trousers read.
  - 2560 after the hold fix: ink head, red jacket, outstretched red arm.
  - 2894: Gaku hatched, Lucy ink and red.
  - Earlier, under the older look: 2338, 2342 and 2716.
- **Everything else** I saw only at 480–640 px. Nobody can watch playback, so motion is judged only from `motion_2557.jpg` and the sheets.

### Known problems
- **Figures that do not fully read:**
  - **2560:** Lucy's legs merge into the ink seat band, because the rim is turned off near the zone edge there.
  - **2577 and 2593:** small Lucy is still mostly a red patch with a few rim strokes.
  - **2591:** an ink mass.
  - **2911:** weak.
  - **2952:** Lucy is barely there, only a few tiny marks.
  - **2494:** Lucy is a thin outline.
  - **2470:** the tan ghost copy is mostly lost.
  - **2718–2719:** chaotic.
  - **2338:** Lucy's head is a black blob.
- **Hands and feet:** Lucy's hands are mostly absorbed into the silhouette. Gaku's foot at 2438 merges into the ink ground. Sneakers survive only where the white key catches them (e.g. 2589).
- **Hatched skin:** Gaku's skin is a ruled hatch inside his outline, and in large areas it may read as a texture.
- **Set construction is automatic and can pop:**
  - A bay can be found in one drawing and missed in the next.
  - Poles and office window bars are rarely detected.
  - There is no vanishing-point model.
  - 2494 has a large ink triangle top right (dark sky) that is not a structure.
- **Speed lines** are only on the field stretches (2470–2473, 2489–2496). The tram whip has none, because I did not measure the motion direction.
- **Warp edges:** a held frame moved with the camera can show a grey edge band at the frame border, a third tone (seen on 2580, left edge).
- **Hand-placed data is approximate:** zones and head ellipses were placed from gridded sheets and are about ±50 px off.
- **Untouched:** the flash frame 2488 and the subtitles are outside my stretches.

To fix next: tighter per-drawing silhouettes or head and hand zones, mainly for the tram, the net, the office and the facade; a vanishing-point carriage model; and speed lines on the tram whip.


---

## The lead's brief

The coordinator sent a message while you were working:
Ink frames round 2. Thank you for the honest list. The tram set now reads as a carriage, which is good. The figures are the blocker: in motion_2557 Lucy is a red patch with a white outline at 2580–2588, and in the overview 2338, 2374, 2751, 2850, 2894 and 2911 read as blots. A 39-frame stretch of figures that don't read will not pass. Changes, in order:

1. **Figures in cel, set in ink.** Inside the figure mask, stop drawing a solid silhouette. Draw the figure from the source's own pixels as a 3-tone cel: per region, posterize to light / mid / shadow in its own hue (skin, red jacket, denim, hair, Gaku's skin and trousers, purple oil).
   - Grade it into the gloom.
   - Give it a solid ink contour of 2–3 px.
   - Ink only the strongest inner edges from the source (face features, jacket seams, hands). Smooth those edges and drop short fragments.
   - Keep the paper rim where it meets dark ground.

   This is the anime impact-frame look: coloured characters over a monochrome ground. It keeps faces, hands and sneakers that the silhouette loses.
   - Only where the source figure is itself unreadable (the tiny far figures at 2577 and 2593, and 2952) use a solid silhouette. Make it read: one head ellipse, torso, two arms, two legs, as clean shapes posed from the source.
2. **Speed lines on the tram whip (2557–2595) and any other whip stretch.** Measure the motion direction per drawing from the structure tensor of the source's luminance. A working version is in /dev/shm/mw/main/speed/speed.py: `direction()` gives the streak angle, and `streak()` is a line-integral smear. Use it for ruled ink speed lines on the paper areas only, sparse, about 12–25 lines, never over the figure.
3. **Stop the set popping.** When a window bay or pole is found in one drawing and missed in the next, carry the previous drawing's shapes forward, moved by the camera shift you already track, instead of dropping them. Cut to fresh detection only at a real cut.
4. **Small fixes:**
   - Remove the 2494 dark-sky ink triangle at top right.
   - Fill the grey edge band on warped held frames with the nearest tone, so it is not a third tone.
   - At 2560, keep the rim along the seat band so the legs separate.
5. **Keep:** the two tones plus red for the set, holds on 2s/3s, determinism, the `ink_frames.py` interface, and under 1.5 s per frame in playback order.

Then rebuild the sheets, overview.jpg and motion_2557.jpg. Look at 2560, 2585, 2589, 2338, 2751 and 2894 at full size yourself before reporting. Write only under /dev/shm/mw/ink. Do not use or save memory.

Address this before completing your current task.

---

## The agent's report

## Ink round 2, with the director's scope change

**Short version:**
- I followed the scope change. Only the true impact bursts are inked now: **54 frames, down from 123**, chosen by stretch and listed in `ink_frames.py`.
- The other grade-3 frames are out of FRAMES, and `apply` returns them untouched.
- Inside the chosen frames I carried on with round 2: cel figures, speed lines along the motion, a stable set, and the small fixes. I added a bold notan flash on the hit drawings.
- All checks pass: determinism, frames left untouched outside FRAMES, and timing. In playback order the mean is 0.68 s per frame and the slowest is 1.05 s (2561).
- There was no playback, so I have not seen any of this move.

### Deliverables (all under /dev/shm/mw/ink)
- **`ink_frames.py`:** the interface is unchanged: `FRAMES` and `apply(idx, rgb)`.
  - `IMPACT` holds, per stretch: the inked frames, the flash drawings, and a one-line reason.
  - The method is in `ink_engine.py`.
- **`picks.jpg`:** every grade-3 source frame of each stretch. Inked frames have a red frame and an "INK" tag, flash frames are tagged "flash", and each stretch's reason is in its header.
- **`overview.jpg`:** one frame per stretch, the most chaotic, numbered: 2340, 2371, 2432, 2473, 2493, 2559, 2694, 2718, 2751, 2850, 2878, 2890, 2894, 2910, 2952.
- **`motion_2555.jpg`:**
  - Covers 2555–2568: master → ink at 2557 → back to master at 2566.
  - Held frames are tagged "= key".
  - The master frames stand in for the main look: I found no main-look module I could call.
  - I deleted the old `motion_2557.jpg`; it showed 2580–2591, which are no longer inked.
- **`sheets/<a>_<b>.jpg`:** first, most chaotic and last inked frame of each stretch, before | after at 640 px.

### The choice (inked frames; flash frames in brackets)

| Stretch | Inked | Impact |
|---|---|---|
| 2336–42 | 2338–2341 | Lucy torn loose, roll, tendril whip |
| 2370–75 | 2370–2373 | Lucy flung upside down through the tendrils |
| 2426–39 | 2429–2434 | whip pan over sky and fence, no figure |
| 2470–73 | 2472–2473 [2473] | tendril strike |
| 2489–96 | 2492–2495 [2493] | the strike, then Lucy thrown back as a red streak |
| 2557–95 | 2557–2565 [2557–58], 2593–2595 [2593–94] | your entry and exit smash |
| 2693–2702 | 2693–2695 | the head hit |
| 2714–21 | 2717–2721 | sneaker swoosh and jacket-flare chaos |
| 2750–52 | 2750–2751 | smeared roll |
| 2850–51 | 2850–2851 | close tumble blur |
| 2874–83 | 2877–2878 [2878] | the desk slam |
| 2890 | [2890] | the explosion |
| 2894–96 | 2894 | the burst behind Gaku |
| 2908–11 | 2909–2911 [2910–11] | head first into the floor |
| 2950–53 | 2951–2953 | whip down the facade |

- The tram has 12 frames because you named them. 2592, where the exit glass starts to burst, is a candidate you may want to add.

### Changes this pass
- **Notan flash:** on a flash drawing each figure goes solid in the tone opposite its ground (ink on paper, or paper where at least 85% of its surround is ink). The jacket stays red, sneakers go paper, and the rim is doubled.
  - I tried it on 2693 and dropped it there: Gaku merged into the scaffold.
  - I also tried 2850; it became a nearly black frame, so I kept that one as cel.
- **Cel tiers:** now cut on the region's large-scale shading rather than the source texture (lsig 6, splits at 30/88). The base tone dominates and the shadow shapes are fewer and larger. They looked like camouflage before.
- **Speed lines:** auto speed lines added on 2336, 2370, 2714, 2750, 2890 and 2950. They are drawn only where the whip direction is coherent.
- **Ruled set lines:** kept off the figures. A paper line was running through Lucy's legs at 2581.
- **Tram oil key:** now requires L<120, so the lilac sky through the smashed windows no longer turns into an oil mass at 2591–2595.
- **Puppets removed:** the 2593 standing pose contradicted the source, where she bursts through the glass with tendrils. The 2576 puppet is gone because that frame is no longer inked.
- **No 2952 puppet:** the only dark mark in the source there is an oil speck, and I would not invent a Lucy.
- **Holds:** each inked run starts on its own drawing, and set carry-forward works only within a run. Holds stay on 2s.

### Checked at full size myself
- **2560:** head, jacket, arm and legs, with the rim along the seat band. The head has no features.
- **2593 and 2878 (flash):** clean, bold ink and red shapes, but read as a burst rather than a body. Lucy's head and hands are not distinct.
- **2338:** the fist reads, with finger strokes.
- **2751:** the red jacket and navy mass read; the jacket still has blotchy tiers.
- **2894:** Gaku's torso and Lucy's jacket.
- **2585 and 2589:** no longer inked, so not rechecked.
- I also looked at the 2581 line problem, which is now fixed, and at 2591 at 1:1.

### Weak spots and not checked
- **2850–2851:** brown cel over almost the whole frame, because the figure zone is the full frame. Neither cel nor flash works there.
- **2432 (fence whip):** ruled lines run in many directions, not one motion direction.
- **2951–2953:** set and speed lines only, with no figure.
- **2890 flash:** messy.
- **2557 flash:** reads as a red splash in a window, not as Lucy.
- **Holds:** 2558/2557, 2431 and 2433 show the key's ink unchanged. The camera warp gave nothing, so they are plain 2s holds; through 2558's zoom that may pop.
- **The cut:** 2556→2557 and 2565→2566 are hard cuts between the two looks, and I could not judge them in motion.
- **Not checked:** everything else was seen only at 480–640 px.

Memory was not used or saved. Backups of the pre-scope versions: `/dev/shm/mw/ink/work/ink_frames_r2a.py` and `/dev/shm/mw/ink/work/ink_engine_r2a.py`.
