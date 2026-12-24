# smear_map

The briefs this agent was given and the reports it handed back, in order, as recovered from the session log on 24 December 2026. Paths under /dev/shm/ no longer exist: the container restarted and the RAM disk was cleared.

---

## The lead's brief

Read /dev/shm/mw/BRIEF.md first and follow all of it (machine rules: write only under /dev/shm/mw/smear/, TMPDIR=/dev/shm/tmp, no git, nothing on the main disk, nice -n 10, one core, ffmpeg -threads 1).

Your job: make a map of every stretch of the film where the AI picture is smeared or distorted (the "blurring AI effect" the author wants covered with drawn shade), graded by how bad it is, so the drawn pass can lean harder where it is worst.

What "smear" means here, from the author's own examples at full size:
- Frame 2560 (glass breaking in the tram): the carriage is streaky brush-stroke smear, the glass translucent smeared sheets, Lucy's face has no features, a figure on the left is a ghost of pale shapes.
- Frame 2716 (turn under the rail): Gaku's trousers have no line work, his and Lucy's hands are tan blobs with no fingers.
A sharpness measure alone fails on these (the streaks count as "detail"; the existing scan at /dev/shm/mw/scan/blur.csv rates them as fairly sharp), so build a better detector and **verify by eye**: e.g. the share of the frame with strong gradients but no thin dark ink lines; directional streak energy; colour bleeding across edges; low line density inside character-coloured regions (skin, Lucy's red jacket, Gaku's navy trousers); comparison with neighbouring drawings. Calibrate it on 2556–2579 and 2714–2719 (bad) against clean shots like 1850 (her face close-up) and 613 (the neck lift).

Then look at contact sheets of the whole film (e.g. every 4th frame at ~320 px, plus full-size crops of candidates) and decide by eye. Grade each stretch: 3 = no drawing left in the subjects (faces or hands missing, figures ghosted, everything streaked), 2 = subjects readable but parts smeared (hands, legs, oil, debris), 1 = background soft or smeared, subjects fine. Ignore deliberate effects that read as designed (speed lines, the one-frame monochrome flashes, impact smears drawn by the cleanup pass as clean shapes).

Deliver:
- `/dev/shm/mw/smear/smear_ranges.json`: a list of {"start": f, "end": f, "grade": 1–3, "what": "short description", "where": [x0, y0, x1, y1] or null (the smeared region in 1920×1080 if it is local)}, covering the whole film, ranges inclusive, frame numbers of master v2.
- `/dev/shm/mw/smear/sheets/`: JPG sheets that show each grade-3 and grade-2 stretch (a few frames each, with full-size crops), labelled with the frame number.

Final answer (short, plain): how many stretches of each grade and the total frames, the ten worst with frame ranges, how you verified, and the paths.

---

## The agent's report

The smear map is finished. Every grade-2 and grade-3 stretch was checked by eye at full resolution before I listed it.

**Totals:** 61 stretches covering 573 of the film's 3226 frames.
- **Grade 3** (no line work left on the figures, like 2560 and 2716): 15 stretches, 123 frames.
- **Grade 2** (soft, but the pose reads): 24 stretches, 148 frames.
- **Grade 1** (mild, mostly the set): 22 stretches, 302 frames.

**Ten worst:**
1. 2557–2595: tram smash and oil hook. Carriage in brush streaks, glass as smeared sheets, Lucy's face featureless, poles warped.
2. 2714–2721: turn below the rail. Gaku's trousers have no lines and his hands are tan blobs with no fingers.
3. 2874–2883: office window. Lucy and Gaku are one blob bursting through the glass.
4. 2908–2911: downward hammer. The two bodies are one smeared mass.
5. 2336–2342: catch of the oil leg. Gaku's torso and Lucy's head are smeared into the oil.
6. 2426–2439: fence roll. Lucy is a red-black blob in the net, and Gaku is a ghost behind the mesh at the start.
7. 2693–2702: under the rail. Gaku's head and torso are a smear, and Lucy is a ghost.
8. 2370–2375: rolling recovery. Lucy is a red blob.
9. 2489–2496: shoulder flash and release. Lucy is a red smear trailing oil, and the Gakus have no lines.
10. 2750–2752: Gaku reverses the throw. Both bodies are mush.

The other grade-3 stretches are 2470–2473, 2850–2851, 2890, 2894–2896 and 2950–2953. 2950–2953 is borderline: the set is a soft wash with no lines, but at full size Lucy is only a tiny dark silhouette.

**Your 960 px findings, frame by frame:**
- 2582 and 2592 are inside 2557–2595, grade 3.
- 2952 is in 2950–2953, grade 3. 2954–2955 is grade 2. 2944–2949 and 2962 are grade 1. 2960 is drawn and not listed.
- 3087 is in 3087–3089, grade 2: the set and oil legs are streaked but Gaku's arm reads. 3090 is grade 1.
- 392 is grade 1: Lucy's hair and jacket are noisy and unlined.
- 2600 and 2604 are grade 1, in 2600–2606.
- 2687 is grade 1, in 2685–2692. The rail passing the lens is an intended blur, apart from a tan smear of Gaku's arm.
- 555, 1320, 2810, 2995 and 3060 are not listed.
- **One disagreement:** I kept 2538–2541 at grade 2, not mild. At full size Lucy's hand at 2540 is a bloody mush.

**Changed from the draft I sent earlier:**
- 722–725 is now grade 2: Lucy's pose reads at full size.
- 2458–2461 is now grade 2.
- 2722 is grade 2 on its own, and 2723 is clean.
- The 0–79 opening, 2201–2207, 2223–2240 and 3013–3039 are now grade 1.
- 2489–2496 went up to grade 3, and 2702 joined grade 3.
- `draft_worst.json` and `draft_worst.jpg` are superseded by `smear_final.jpg`.

**How it was verified:**
- I re-weighted the score as you asked. Missing ink on the characters' edges counts most, then unlined character edges, then streaks; background texture and sharpness are dropped, and frames with no character on screen count less.
- It still rates some painterly frames nearly as high as real smears (2810 scores 1.09, against 1.35 for 2560), so it only pointed me at candidates.
- For every grade-2 and grade-3 stretch I looked at the first, worst and last frames at 640 px, plus two crops at full 1920×1080 resolution. I set boundaries from per-frame strips.
- I also checked the score's new candidates by eye (243, 330, 364, 1166, 1316, 1465, 1590, 2176, 2243, 2520, 2530, 2859, 2930, 2965–3005, 3054, 3149). All are drawn and left out.
- The one-frame monochrome flashes are excluded, and no stretch overlaps another.

**Files are in /dev/shm/mw/smear/:**
- `smear_ranges.json`: each entry has start, end, grade, what, where (a box, or null), smeared (from face, hands, body, glass, set, oil) and, for grades 2–3, the worst frame.
- `smear_final.jpg`: the worst frame of every grade-3 (red label) and grade-2 (amber label) stretch at 640 px, with frame number and range.
- `sheets/g{grade}_{start}-{end}.jpg`: 39 check sheets, one per grade-2/3 stretch, each with 3 frames and 2 full-resolution crops.
- `score2.py` and `score2_runs.txt` (re-weighted score and its candidate runs), plus `feats.csv`, `score.csv` and the whole-film overview sheets in `cs/`.

**Notes:**
- Every Bash command reported its output lost because the disk holding /tmp/claude-0 is full (0 MB free). The commands still ran; I sent their output to files under /dev/shm and read those instead.
- I wrote nothing outside /dev/shm/mw/smear/ and deleted only my own old check sheets. No processes are left running.
- Possibly worth saving to memory (from this session): for this film, a smear detector built on sharpness or texture is fooled by painterly skies and textured jackets. Missing ink on character edges is the best cue, but painterly figures still trip it, so a full-resolution eye check is required before listing a stretch.
