# lookB_pen_hatching

The briefs this agent was given and the reports it handed back, in order, as recovered from the session log on 24 December 2026. Paths under /dev/shm/ no longer exist: the container restarted and the RAM disk was cleared.

---

## The lead's brief

Read /dev/shm/mw/BRIEF.md first and follow all of it (machine rules: write only under /dev/shm/mw/look_b/, TMPDIR=/dev/shm/tmp, no git, nothing on the main disk, nice -n 10, one core).

You are one of three agents each developing a different look for the author's request: draw shade over every frame of the film to make it gloomy and to cover the AI blur and distortion so it reads as drawn. Your direction is **LOOK B, "pen hatching"**:
- Pen-and-ink hatching and cross-hatching drawn over the shadows, the way a manga or gekiga artist shades by hand: strokes as anti-aliased lines with slight jitter, taper and varied length; their direction follows the image's structure (structure tensor / edge flow) or a few angles per drawing; density in layers by darkness (one layer in mid shadow, cross-hatching in deep shadow, solid ink at the bottom).
- Where the AI picture is mush (smeared, blurry, low texture: see the blur scan and the test frames 322, 613, 1913, 2254, 2431, 2465, 2515, 2716, 2746, 2954, 3127, 3146), hatching is denser and darker, so drawn texture replaces the missing detail and the smear reads as deliberate shadow.
- A gloomy grade: darker, desaturated, colder, a subtle paper grain; keep Lucy's red jacket and the purple oil as accents.
- Strokes are regenerated only when the drawing changes (seed with `frames.drawing_id`), so they boil gently on twos like real hand-drawn shading, and never crawl on a held drawing.
- Faces, eyes, hands, the main silhouettes and the action must stay readable (keep strokes off eyes and the lit side of faces); the subtitles must come out clean (`subs.protect`); the monochrome flash frames stay black and white.

Contract: `/dev/shm/mw/look_b/shade.py` exposing `class Shader` whose `__call__(self, idx, rgb)` takes a uint8 1080×1920×3 RGB frame and returns the shaded frame; deterministic; target at most 1.5 s per frame on one core (the whole film is 3226 frames on 4 shared cores); measure it.

Work in rounds (at least three): render all 26 test frames, make sheets, look at them enlarged, fix the worst problems, repeat. Sheets to leave in your folder (JPG): `after_all.jpg` (all 26 after the pass, ~320 px each, labelled with the frame number), `pairs.jpg` (before|after for the 12 blurriest test frames, ~800 px per pair), `crops.jpg` (full-size crops of faces and hands from at least 6 frames, before|after), and `motion.jpg`: render frames 2190–2201 and 1500–1511 as sequences and show them, plus report the max pixel difference between the outputs of consecutive held frames.

Final answer (short, plain): what the look does, its per-frame time, what you checked, its weak points, and the paths of shade.py and the sheets.

---

## The agent's report

Look B (pen hatching), r4 final. The final shader is /dev/shm/mw/look_b/shade.py (a copy is at shade_v7final.py).

**Fixes from the director's notes on draft_r4_g2**
- **2913 face:** fixed. Nose, mouth, jaw, eyes and brows now come from the source. I added a face/hands mask that also catches shadowed, reddish skin: skin is slightly yellower than the jacket's crimson. Shapes next to the cloth are filled in (holes and the open mouth included). The red cloth fill never covers them, and in smeared frames no pen strokes go on them, with a small margin round face- and hand-sized shapes. Shadow on the face is only the translucent multiply, so the lines show through. The mask only acts in smeared frames (S>0).
- **2754 sky:** the top-left hatching is gone. Smeared frames now treat a plain, smooth, warm-grey backdrop touching the frame edge as sky: a clean gradient wash, no strokes. The trousers, 725 jeans and 2540 ground keep their hatching. That hatching is unchanged in style; stroke positions moved slightly because the random draw shifted.
- **Red objects (my own find):** red walls and trams were getting the cloth fill. Now a large red shape with no skin near it (the 240 wall), or with long straight edges (the 3200 tram), is left as drawn.

**What was checked (as stills)**
- **Frozen look:** 613, 1850, 2200, 660 and 500 are bit-identical to the code before today's changes. 613 and 1850 still match the r3 JPEGs apart from compression noise.
- **Held drawings:** 2190–2201 and 1500–1511 give max output difference 0 on every held frame (the sources differ by 7–18 from codec noise). A fresh Shader gives the same frame as one run in sequence (1502, diff 0). All 26 test frames come out identical on a second render.
- **Ease:** strength steps 0, .18, .37, .55 … .55, .37, .18, 0 over 2 frames at each range edge (719–729).
- **Grade-3 skip:** with MW_SKIP_GRADE3=1 every grade-3 frame comes back unchanged (2716 checked), and the frames next to those ranges ease only toward grade-2 ranges.
- **Time per frame (one core):** 0.35–0.9 s on normal and grade-2 frames, mean 0.6–0.8 s. The slowest are 2560 at 1.19–1.42 s and 2716 at 1.1–1.18 s; 2560 is close to the 1.5 s limit when the CPU is shared. Held frames take about 0.45 s.

**Weak points**
- 2954 (grade-2 set) turns into abstract flat dark shapes: the cars and ledge vanish and a mid-pink area goes near-black. Not fixed.
- 100: Lucy's jacket fill runs onto the red object beside her.
- 2560 and 2431 under my own grade-3 treatment: 2560's carriage is abstract and Lucy doesn't show in 2431. These are left to the ink-impact agent.
- In 2913 her hair became a smooth dark shape.
- 2540's jeans are very dark.
- The face-size limit (8.5% of the frame) separates 2913's face from Gaku's torso in 2754, but the margin is thin.
- 1850's skin keeps some orange blotching, which is part of the frozen r3 look.

**Sheets in /dev/shm/mw/look_b/**
- draft_r4_g2.jpg: final grade-2 pairs (725, 2352, 2378, 2540, 2754, 2913), rendered with MW_SKIP_GRADE3=1.
- 2560 and 2716 full-size before|after: full_2560.jpg and full_2716.jpg. These show my own grade-3 pass (env var unset).
- after_all.jpg (all 26 test frames).
- pairs.jpg (the 12 blurriest at 800 px).
- crops.jpg: 10 face and hand crops from 613, 1850, 2200, 660, 500, 2913, 725 and 2754.
- motion.jpg (held sequences with differences).
- draft_r1/r2/r3.jpg (earlier rounds).

No memory facts were used.
