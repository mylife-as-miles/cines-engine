# lookC_flat_cel

The briefs this agent was given and the reports it handed back, in order, as recovered from the session log on 24 December 2026. Paths under /dev/shm/ no longer exist: the container restarted and the RAM disk was cleared.

---

## The lead's brief

Read /dev/shm/mw/BRIEF.md first and follow all of it (machine rules: write only under /dev/shm/mw/look_c/, TMPDIR=/dev/shm/tmp, no git, nothing on the main disk, nice -n 10, one core).

You are one of three agents each developing a different look for the author's request: draw shade over every frame of the film to make it gloomy and to cover the AI blur and distortion so it reads as drawn. Your direction is **LOOK C, "flat cel repaint"**:
- Repaint the blurred, smeared parts as flat cel colour: segment the frame into regions (e.g. bilateral or mean-shift smoothing and quantisation in Lab, superpixels, or watershed on the existing ink lines), and in areas of mush fill each region with flat tones (light, shadow and deep shadow at most) with crisp, smooth, deliberate edges and a drawn ink outline where regions meet. Well-drawn, sharp areas (faces, eyes, hands, clean line work) stay as they are.
- Then lay graphic black shadow blocks and a gloomy, limited palette over the whole frame: desaturated night tones, colder shadows, Lucy's red and the purple oil as accents, the feel of Science SARU's *Devilman Crybaby*.
- It must not look like a posterise filter: no speckles, no stair-stepped edges, tiny regions merged into their neighbours, region boundaries smooth curves.
- The blurriest test frames are 322, 613, 1913, 2254, 2431, 2465, 2515, 2716, 2746, 2954, 3127, 3146 (see also the blur scan).
- Faces, hands, the main silhouettes and the action must stay readable; the subtitles must come out clean (`subs.protect`); the monochrome flash frames stay black and white.

Contract: `/dev/shm/mw/look_c/shade.py` exposing `class Shader` whose `__call__(self, idx, rgb)` takes a uint8 1080×1920×3 RGB frame and returns the shaded frame; deterministic, seeded by `frames.drawing_id(idx)` if anything is random; held drawings must come out the same (no crawl on holds: region edges must not flicker between two near-identical frames); target at most 1.5 s per frame on one core (the whole film is 3226 frames on 4 shared cores); measure it.

Work in rounds (at least three): render all 26 test frames, make sheets, look at them enlarged, fix the worst problems, repeat. Sheets to leave in your folder (JPG): `after_all.jpg` (all 26 after the pass, ~320 px each, labelled with the frame number), `pairs.jpg` (before|after for the 12 blurriest test frames, ~800 px per pair), `crops.jpg` (full-size crops of faces and hands from at least 6 frames, before|after), and `motion.jpg`: render frames 2190–2201 and 1500–1511 as sequences and show them, plus report the max pixel difference between the outputs of consecutive held frames.

Final answer (short, plain): what the look does, its per-frame time, what you checked, its weak points, and the paths of shade.py and the sheets.

---

## The agent's report

## LOOK C (flat cel repaint): final handback

The shader is finished and every review sheet is built from the final code. It takes in only one core and stays under 1.5 s per frame, but with a thin margin when the machine is busy. Held drawings come out identical.

**Shader:** `/dev/shm/mw/look_c/shade.py`, `class Shader`, `__call__(idx, rgb)`. `shade_v13.py` is an identical backup.

### What the look does
- **Grade:** a gloomy night grade, colder and darker, with Lucy's red and the purple oil kept as accents.
- **Flat cel repaint:** smeared areas become flat colour regions with one shadow on the side away from the light. Ink lines go where shapes meet. Deep tones become graphic black blocks.
- **Kept as drawn:** crisp line work, faces, hands and eyes stay as they are.
- **Skies:** become smooth gradients.
- **Grade-3 smears (2560, 2716 and the rest):**
  - Lucy is drawn as one solid red shape with a dark-red shadow side, an ink edge and a thin rim light.
  - Gaku is drawn as flat tan and navy shapes.
  - The set becomes a few large flat shapes.
- **Fixed inputs:** subtitles go through `subs.protect`, and monochrome flash frames are returned unchanged.

### Fixed this round
- **Palm wound, 2190–2201:**
  - Before, the red wound disappeared and the hole was painted over as palm.
  - Now the wound stays red as it heals, and the hole reads as a window onto the field.
  - Two causes: the wound was being treated as Lucy's jacket, and the field had no region of its own, so the palm swallowed it.
- **Red seats in the tram, 2567–2581:** they had turned into stray red "Lucy" blobs. Now only Lucy is red.
- **Window crash, 2556–2558:** Lucy had vanished. When her red is in the frame but no clean figure is found, the frame now gets the plain flat-cel pass instead of the set repaint, so the action stays visible.
- **Painterly frames (392, 555, 1320, 2810, 2995, 3060):** these were being flattened, which the brief forbids. Where the smear map lists nothing, fine detail is now kept:
  - the 392 skyline and the 555 grass are back;
  - the purple glow in 2810 is back.
- **Smaller fixes:**
  - 3146: the dark blob and the red specks are gone.
  - The light rim against the sky is reduced.

### Checks
- **Timing (CPU seconds per frame, one core):**

  | Set | Mean | Max |
  |---|---|---|
  | 26 test frames | 0.84 | 1.21 |
  | Grade-3 samples | — | 1.28 |
  | Painterly frames | — | 1.06 |
  | Tram stretches 2554–2581 and 2712–2721 | — | about 1.2 typical |

  - In the tram stretches, one frame measured 1.47 s while the machine's load average was 1.6–1.9. Re-timed in a running process, the same frames took 1.14–1.23 s.
- **Holds:** in 2190–2201 and 1500–1511, all 10 held frames have a max pixel difference of 0 against the previous output.
  - Without the hold cache, one held pair (2191→2192) differs by up to 78 on 0.25% of pixels. That would show as slight crawl if a render chunk starts in the middle of a hold, so start chunks on drawing boundaries.
- **Mono flash:** 328 and 2488 come out identical to the input.
- **Other:** subtitles are clean on 240, 660 and 2200. The edges of the 2556 and 2579 ranges ease without popping beyond what the cuts already have.

### Weak points
- **Figure detection is by colour only:**
  - 2716: Lucy's face is lost.
  - 2560: her head is a dark mass and few tendrils survive.
  - 3146: her face is small and faint.
  - 2471: the Gakus are ghostly.
  - 2850: Gaku's body is flattened into a brown field.
  - 2492 now gets the plain pass instead of the redraw.
- **Smeared sets are very sparse:** the tram interior is a few grey bands with a staircase step.
- **Painterly detail is only partly kept:**
  - 1320: the jacket wrinkles are still flattened, following the 613 jacket direction.
  - 3060: very dark.
- **Hole interior:** the field inside the palm hole at 2193–2195 is somewhat patchy.

### Sheets (all in `/dev/shm/mw/look_c/`)
- `draft_r4.jpg`: same grid as r3 (2560, 2716, 613, 1850, 2200, 3146), final code. `draft_r3.jpg` is kept.
- `after_all.jpg`: all 26 test frames.
- `pairs.jpg`: the 12 blurriest plus 2560 and 2716.
- `crops.jpg`: full-size face and hand crops from 613, 1850, 2200, 2746, 3146 and 2800. The 2560 and 2716 before|after crops are at the bottom.
- `motion.jpg`: 2190–2201 (the palm wound) and 1500–1511.
- `motion_smear.jpg`: 2554–2581 and 2712–2721.
- `g3_r4.jpg`: the grade-3 samples.
- `painterly.jpg`: the painterly frames plus the mono flash check.

### Other
- I added `motion.py` (sequence sheets with hold differences) and `seqpairs.py` (before|after pairs read from the master).
- Machine rules were kept: only my folder was written, one core, `nice -n 10`, no git. About 41 full-size frames are on disk.
- I did not use the Adobe, vidIQ, ElevenLabs or Higgsfield tools that appeared during the session.
- No stored memory was used, and I have nothing new to save.
