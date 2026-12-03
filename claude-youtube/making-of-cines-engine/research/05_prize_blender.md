# 05 · The Prize That Became a Prison: a documentary built by driving Blender

Research for the making-of explainer, by Osita Miles. Written 3 December 2026. Facts only, each with its source.

- **Where the film lives.** Branch `origin/ccr-1ecbd2a4-3qp65v` (tip `47a49e82`, 30 Nov 2026 20:00 UTC). It is not merged and not finished.
- **How it was read.** With `git show <ref>:<path>`, `git ls-tree` and `git log` only. No branch was switched. Nothing was committed. Nothing paid was called. Blender was not installed.
- **Short names used below.**
  - `P/` = `claude-youtube/prize-that-became-a-prison/` on that branch.
  - `K/` = `claude-youtube/noir-kit/` on that branch.
  - A seven or eight character code such as `11bf23bd` is a commit on that branch.
  - "(memory)" marks a fact from the session's saved notes about the author, not from the repo.
- All times are UTC. All dates are 2026.
- The film is about a real person in prison. Section 7.3 lists what must not be shown.

---

## 0. The film in ten lines

1. A true-story YouTube documentary, about 15 minutes, about Dawn Michelle Hunt. Source: `P/scenes/AGENT_BRIEF.md`.
2. Pictures: Blender 5.3, run headless from Python (the `bpy` module). No Blender window was needed to make them. Source: `P/design/DECISIONS.md` (Tools), `P/scenes/setup_container.sh`.
3. People: MakeHuman bodies finished as grey stone statues. Props: 26 models from Tripo. Rooms: built in Python. Source: `P/design/DECISIONS.md`, `P/design/TRIPO_PACKAGE.md`.
4. 19 sets ("stages"), 64 Python files, 47,906 lines. 103 graded frames are in git. Source: `git ls-tree` of `P/scenes/stages` and `P/frames/graded`.
5. Three AIs worked at once: Claude, Codex, and a "lead" Claude. They talked through three mailbox files. Source: `P/coordination/README.md`, `11bf23bd`.
6. A critic that did not make the frames scored every set. 70 saved critiques. No set ever passed. Best score 7.0 of 10. Source: `P/coordination/critiques/`, `P/scenes/agent_loop/`.
7. The author rejected still pictures on 28 Nov. Hero shots were then animated and rendered on rented GPUs: 496.62 Higgsfield credits in all. Source: `P/design/DECISIONS.md`, `P/design/GPU_PACKAGE_3.md`.
8. Narrator: Kokoro `am_michael`, a free local voice, chosen by the author over ElevenLabs and Gemini voices. Source: `P/design/DECISIONS.md`, `706e2e0d`.
9. Last cut: animatic v3.7, 14:49.16, 186 shots. A fresh reviewer gave it 6.5 of 10. Source: `P/design/edit/EDL_v3_7.md`, `P/coordination/lead.md` (L6 addendum).
10. 890 commits in five days, 26–30 Nov: 354 signed Claude, 536 by Codex. Source: `git log --no-merges` on `P/` and `K/`.

---

## 1. What the film is

### 1.1 The story, as the film's own script tells it

- In 2014 a Chicago woman, Dawn Michelle Hunt, flew to China on a trip she believed she had won. Source: `P/scenes/AGENT_BRIEF.md`, `P/design/script/SCRIPT_V3.md`.
- She was given "prize" designer handbags. At the airport, drugs were found sewn into their linings. Source: `P/scenes/AGENT_BRIEF.md`.
- Officers asked if the bags were hers. She said "yes". The script builds the film on that word. Source: `P/design/script/SCRIPT_V3.md` ("The first 30 seconds").
- In 2017 a court gave her a death sentence with a two-year reprieve. It was later changed to life. Source: `P/design/STYLE_PLAN.md` (Ch 07), `P/design/script/SCRIPT_V3.md`.
- Her brother Tim testified to a U.S. commission in 2024 and 2026. Her father Gene died on 25 January 2026, aged 92. Source: `P/design/DECISIONS.md` (Gene Hunt's dates), `P/audio/VOICE_PLAN.md`.
- The film ends on her question to her brother: "When?" Source: `P/design/script/SCRIPT_V3.md` (loop L0).
- The script says to check her status again before upload. Source: `P/design/script/SCRIPT_V3.md` ("Publication gate").

### 1.2 Length and the three scripts

| Version | Date | Words | Length | Chapters | What it is | Source |
| --- | --- | --- | --- | --- | --- | --- |
| V1 | 5 Nov (filed 26 Nov) | 2,015 | about 15:28 | 12 | The author's locked narration, as a PDF, with visual, sound and fact-check notes | `P/design/script/Dawn_Hunt_Script.pdf`, `5fcd0cb0` |
| V2 | 27 Nov | 1,689 counted ("about 1,700") | about 12:55 | 10 | "Cinematic, high hook". Present-tense cold open on the baggage fee. Facts still come from the PDF | `P/design/script/SCRIPT_V2.md`, `P/audio/VOICE_PLAN.md`, `53d71a0f` |
| V3 | 28 Nov | 1,152 narrator words, plus about 4:45 of real voices | about 13:50 planned | 10 | "The Held Sentence". Tim Hunt's real recorded testimony is the spine | `P/design/script/SCRIPT_V3.md`, `1c3cfd4e`, `5a4e62e7` |

- Why V2. The author, 27 Nov: "Don't stick exactly with the pdf script but use it as inspiration and foundation... Even the direction... I want this to be high hook, engaging and intense". Source: `P/design/DECISIONS.md`, `P/design/script/SCRIPT_V2.md`.
- V3 was fact-checked by an adversarial pass: 1 must-fix, 16 should-fix, 18 nits, all applied. Source: `P/design/script/SCRIPT_V3.md`.
- V3's device: one sentence of Tim's is stopped at 0:58 and finished at 12:02. Source: `P/design/script/SCRIPT_V3.md` ("Why this keeps viewers").

### 1.3 Chapters

| # | V1 (PDF, 12 chapters) | V2 (10 chapters) | V3, as cut in v3.7 |
| --- | --- | --- | --- |
| 00 | The question at the airport | Cold open: Overweight | The same question |
| 01 | A woman who loved to travel | The winner | It all started |
| 02 | The email that opened the door | Eighteen days | The itinerary |
| 03 | The vacation that made it believable | The gift | Two bags |
| 04 | The gift inside the gift | Yes | Yes |
| 05 | The moment the trip ended | Three years | It wasn't enough |
| 06 | Three years without an answer | The sentence | Found guilty |
| 07 | The sentence | The wait | Locked up as well |
| 08 | What twelve years can take | The father | An American of Americans |
| 09 | A family makes its case in public | When? | When? |
| 10 | The father who did not get to see her | | |
| 11 | The question without a date | | |

Sources: `P/design/STYLE_PLAN.md` (V1), `P/design/script/SCRIPT_V2.md` (V2), `P/design/edit/EDL_v3_7.md` (V3).

### 1.4 The look, decided on day one

- Look: "cinematic investigative noir". Desaturated blue, fluorescent airport light, deep shadows. The author, 26 Nov. Source: `P/design/DECISIONS.md`.
- Three scene styles, by share of running time: Fluorescent Noir 50 %, Evidence Table 30 %, Void Stage 20 %. The author chose this after three option boards. Source: `P/design/DECISIONS.md`, `ca6bcfb1`, `P/scenes/style_options.py`.
- The Void Stage is kept for the death sentence and the passing years. Source: `P/design/STYLE_PLAN.md`.
- References: two animated true-crime films the author supplied, both studied cut by cut. One is fern's *The Kids Who Hacked The CIA* (23:05, 334 shots). The other is *The Hunt for the King of the Dark Web* (18:50, 198 shots). Source: `P/design/REFERENCES.md`.
- Red is used for one thing only: the seam of the bag. Source: `P/design/DECISIONS.md` (open question 4), `P/gfx/README.md`.

### 1.5 The narrator

| Step | Date | What happened | Source |
| --- | --- | --- | --- |
| Scratch voice | 28 Nov 02:42 | Kokoro `am_michael`, picked from three Kokoro auditions with earshot. 101 lines, 12:00. Every line was transcribed back and checked against the script | `a6ce976d`, `P/audio/VOICE_PLAN.md` |
| Plan | 27 Nov | Claude recommended ElevenLabs "George", with "Brian" as the alternate | `P/audio/VOICE_PLAN.md` |
| Gate 1 | 28 Nov 03:57 | The cold open in ElevenLabs George and Brian, after the author's go | `871611b6` |
| Gemini | 28 Nov 04:15 | Gemini TTS cold opens: podcaster-4, podcaster-1, storyteller-1 | `1937ad5f` |
| Designed voice | 28 Nov 04:28–05:18 | ElevenLabs Voice Design, two rounds, from a written brief, "never a real person". "Voice 3" read the cold open for 499 credits, then was put on hold | `1a416195`, `7aaed8e4`, `309efba8` |
| First decision | 28 Nov 12:01 | The author: "I'll prefer the narrator of that 12 mins version you sent me" | `521de8d7`, `P/design/DECISIONS.md` |
| Final | 28 Nov 12:36 | Six Gemini voices read the V3 script. The author: "I prefer the current voice with Kokoro" | `4fc57028`, `706e2e0d`, `P/design/DECISIONS.md` |

- Kokoro-82M is Apache-2.0, runs locally and costs nothing. It is "a stock synthetic voice, not a likeness of anyone". Source: `P/design/DECISIONS.md`.
- Pace: about 1.0 in the story chapters, about 0.8–0.88 in the grief chapters. Source: `P/design/DECISIONS.md`.
- One name stayed hard: Kokoro read "Baiyun" as "BAY-yun" until it got a phoneme hint. Source: `P/audio/VOICE_PLAN.md`.

### 1.6 Two rules from the author

**No on-screen labels, ever.**
- 26 Nov. Claude had recommended the reference films' habit of labels on screen. The author: "Never add this." Source: `P/design/DECISIONS.md`, `0c982032`; (memory) `feedback_no_onscreen_labels.md`.
- It bans source credits on shots, citation codes, "reconstruction", "AI voice" and "opinion" tags. It also bans the label set in the author's own script. Source: `P/design/DECISIONS.md`.
- The narration carries the attribution. Sources go in the YouTube description. Source: `P/design/DECISIONS.md`.
- Story type is not a label and stays: dates, "YES", "WHEN?", "DEATH SENTENCE / 2017". Source: `P/design/DECISIONS.md`.
- Inside 3D the rule is stricter: no readable text at all. Signs are blank panels. Screens glow blank. Source: `P/scenes/AGENT_BRIEF.md` (Hard rules).

**Real archival media in true-story documentaries.**
- 28 Nov. The author: "like fern or lemmino... You'll need to add real voice over from the story... real images, articles, newspaper images, footages, videos". Source: `P/design/DECISIONS.md`, `abd70c7a`.
- The author also said to search the internet, Reddit included, and to list what could not be fetched so they could get it. Source: (memory) `feedback_documentary_real_archival_media.md`.
- Still forbidden: any fabricated or imitated voice of a real person, and any invented or generated photo of a real person. Source: `P/design/DECISIONS.md`.
- Every item is logged with its owner and rights. Source: `P/archive/MEDIA_CATALOGUE.md`, `cfbff9e0`.
- V3's picture rule: where a camera was, show the real thing. Where no camera was, show statues. Source: `P/design/script/SCRIPT_V3.md` ("Three rules keep it honest without labels").

---

## 2. How the Blender pictures are made

The rule under everything: every scene is a Python script. The `.blend` file is only an output. Source: `origin/main:.claude/skills/cines-engine/references/claude-blender.md`, `P/blend/README.md` ("The code is the source").

### 2.1 Setup: Blender with no window

- Blender is installed as a Python package: `pip install bpy==5.3.0` into a virtual environment. About 300 MB to download. It needs Python 3.13. Source: `P/scenes/setup_container.sh`.
- MakeHuman for Blender (MPFB 2, CC0) is cloned from GitHub and copied into Blender's extensions folder. Source: `P/scenes/setup_container.sh`.
- One script sets up a fresh machine in 5–10 minutes and builds three people as a check. Source: `P/HANDOFF.md`, `P/scenes/setup_container.sh`.
- Scripts run as `~/bpyenv/bin/python -I scenes/shoot.py -- <stage> <cam> <out.png>`. Source: `P/HANDOFF.md`.
- A habit that matters: `import bpy` before `bmesh` or `mathutils`. Units are metres, Z is up, the floor is z = 0. Source: `P/scenes/AGENT_BRIEF.md`.
- First bug on a fresh machine: Debian's Python 3.13 had no `ensurepip`. Codex fixed the script to use `uv`. Source: `a65eb966`, `P/coordination/codex.md` (first entry).

### 2.2 The kit: one shared set of parts

`K/` is "the channel's shared character and set system". Source: `K/README.md`.

| File | What it does |
| --- | --- |
| `K/cast.py` | Builds a person: `person(name, gender, height_cm, age, hair)`. Dresses them: `dress()`. Adds a hat: `hat()` |
| `K/rigged.py` | Poses any figure: `pose_figure(holder, {"head": (down, turn), "l_arm": (forward, out, elbow)})` |
| `K/props.py` | Loads a Tripo model, sizes it to a real measure, and grades its texture (saturation, value, hue, roughness) |
| `K/setkit.py` | Set parts: materials, tiles, wood, bevelled boxes, cylinders, area lights, haze, camera, and the Cycles render settings |
| `K/fit.py`, `K/mannequin.py` | Earlier tries, kept as fallbacks only |
| `K/tools/unpack_glb.mjs` | Decompresses Tripo downloads so Blender can read them |

Source: `K/README.md`, `P/scenes/AGENT_BRIEF.md`.

### 2.3 People: MakeHuman bodies, finished as statues

- Three tries in one morning (26 Nov). First a mannequin made of capsules. Then the author's Rigify "rigged human structure". Then MakeHuman bodies. Source: `K/README.md`, `308dbd83`, `e8f6a55f`.
- The author chose the MakeHuman statues after comparing all three. Source: `P/design/DECISIONS.md` (Character asset), `1c1b255c`.
- The finish: one matte stone colour (0.5 grey), blank statue eyes, sculpted hair, no skin, no strands. Source: `K/cast.py` (`STONE = (0.5, 0.5, 0.51)`), `P/design/DECISIONS.md`.
- Why statues: "so the picture itself reads as reconstruction" with no label. Faces are generic and "never modelled on a real person". Source: `P/design/DECISIONS.md`, `K/cast.py`.
- Clothes: first, garments from Sketchfab were fitted in code. They looked wrong. The author switched to MakeHuman's own CC0 clothes, which fit the bodies by design. Source: `P/design/DECISIONS.md` (Outfits), `b0a9173e`, `d3982746`.
- Continuity: every stage must build people through one file, `P/scenes/people.py` (`dawn()`, `dawn_prison()`, `officer()`, `staff()`, `tim()`, `man()`). Source: `P/scenes/people.py`, `6e8c1402`.
- The cast is ten figures: Dawn in 2014, Dawn in prison, three officers, two staff, Tim, an organiser, Gene. Source: `P/blend/README.md`.
- Each person takes about 10 seconds to build. Source: `P/scenes/AGENT_BRIEF.md`.
- A rig rule: never scale a Rigify rig to resize a person. Scale a parent instead. Source: `K/README.md`.

### 2.4 Props: Tripo makes single objects

- A skill was installed first: `.claude/skills/tripo-studio-mcp/` (7 files), with Tripo's own installer. It is instructions only. The Tripo connection itself is a claude.ai connector, added separately. Source: `d21336cd` (26 Nov 10:29).
- Claude wrote a package before spending anything: every prop, its exact prompt, the settings and the cost. Nothing ran until the author said "Proceed". One candidate per prop. Source: `P/design/TRIPO_PACKAGE.md`, `881dc6e0`.
- Settings for every prop: tool `tripo_text_to_model`, family `hd`, model `v3.1-20260211`, PBR textures, `delight` on, 20,000 faces. Hero props (the suitcase, the three handbags, the empty chair) got 4K textures and 40,000 faces. Source: `P/design/TRIPO_PACKAGE.md`.
- `delight` strips baked-in light, so the film's own lighting does the work. Source: `P/design/TRIPO_PACKAGE.md`.
- The negative prompt bans logos, brand names, text, people and base plinths. Source: `P/design/TRIPO_PACKAGE.md`.
- Result: 26 props in three batches for 830 reference credits. 22 good, 2 usable with care, 2 misses. Source: `P/design/TRIPO_PACKAGE.md`, `bb34cfd1`, `56774c1a`, `4c661027`.
- The two misses were multi-part things: a check-in desk came back as loose parts, a queue post had no belt. Both were rebuilt in Python. Source: `P/design/TRIPO_PACKAGE.md` (Batch 2 results).
- So batch 3 was rewritten as single objects only. Source: `f16ccf25`.
- After download: decompress, scale to the real size, regrade the texture, check which way the model faces. Source: `P/design/TRIPO_PACKAGE.md`, `K/README.md`.
- Built in Blender, not generated: all rooms, flat surfaces, arrangements, and any paper that carries text. Source: `P/design/TRIPO_PACKAGE.md` ("Built in Blender, not generated").
- The 26 props are in git, 104 MB. Source: `K/assets/props/`, `eb553d8c`.

### 2.5 Sets: one Python module per "stage"

- A stage is `P/scenes/stages/<stage>.py`. It defines three things: `CAMERAS`, an optional `EXPOSURE`, and `build(cast=True)`. Source: `P/scenes/shoot.py` (docstring).
- A camera is one line of data: `dict(loc=(x, y, z), aim=(x, y, z), lens=28, focus="object name", fstop=8.0)`. Source: `P/scenes/stages/detention_corridor.py`.
- Big stages split into files: `<stage>_set.py` for geometry, `<stage>_mats.py` for materials. Source: `P/scenes/stages/` (64 files).
- The 19 stages: inspection_room, checkin_hall, departure_gate, baggage_belt, aircraft_cabin, hongkong_street, hotel_room, train, leather_market, detention_corridor, courtroom, void_stage, visiting_room, prison_exterior, home, chicago_night, tim_desk, hearing_room, evidence_table. Source: `P/frames/graded/`.
- A stage module opens with a paragraph in plain words: what the place is, what is in it, what each camera shows. Source: `P/scenes/stages/detention_corridor.py` (the one module read in full at its head).
- A coverage map tied the sets to the script: 184 picture beats over 928 seconds, each marked yes, partly, planned or no. Source: `P/design/COVERAGE.md`, `5ed57fb6`.

### 2.6 Light, exposure and materials

- "Lit island, not fill." Light with the lamps that would really be there. Let the rest fall into shadow. Source: `P/scenes/AGENT_BRIEF.md` (Lessons).
- A blank screen is a light: it must glow and spill onto what is near it. Source: `P/scenes/AGENT_BRIEF.md`.
- Exposure sits near -2.0 to -1.0. Never fix a washed-out prop by greying its texture. Source: `P/scenes/AGENT_BRIEF.md`.
- Every edge that catches light gets a real bevel. Source: `P/scenes/AGENT_BRIEF.md`.
- Haze is a simple volume box (`setkit.haze`). Source: `K/setkit.py`.
- The fabric fix. Clothes read as bare skin in every early critique. Measured cause: a garment at 0.09 beside 0.5 stone skin shows as mid grey, and Blender's default specular (0.5) greys even black cloth. Fix: render garments at 0.4 of their written colour, specular 0.2, roughness 0.85. Source: `P/HANDOFF.md`, `P/scenes/people.py`, `64304f49` (26 Nov 22:17).

### 2.7 Cameras

- In this film, cameras are the `CAMERAS` dicts above. One script, `P/scenes/shoot.py`, places the camera and renders. Source: `P/scenes/shoot.py`.
- For real camera moves, the move is baked: one key per frame for position, rotation, focal length and focus distance. Source: `P/scenes/anim_moves/moves.py`.
- Each moving shot has a 10-frame handle at each end. The move runs at constant speed in the body and eases only inside the handles. Source: `P/scenes/anim_moves/moves.py`.
- Camera speed was measured against the reference: fern's median is 3.23 % of frame width per second. The film's eight moves run 2.15 to 4.42. Source: `P/design/GPU_PACKAGE_2.md`.

**The skill's camera tool, camrig.**
- The cines-engine skill carries `scripts/blender/camrig/` (`camrig.py` 588 lines, `shoot.py` 201 lines). It is anyshot's camera rig, MIT, by Apekshik Panigrahi. Source: `origin/main:.claude/skills/cines-engine/scripts/blender/camrig/NOTICE.md`, `ddc72309`.
- A shot list is plain JSON, `shots.json`: move type, frames, keys, lens, focus. Moves: push_in, truck, crane, pan, tilt, orbit, path, dolly_zoom. Source: `origin/main:.claude/skills/cines-engine/references/claude-blender.md` §6.
- Its gates, in order: a framing sheet (start, middle, end), a lens chart (18–135 mm from one spot), a stamped preview, a clearance check (camera at least 0.45 m from any solid), then finals. Source: same file, §6.
- The skill's Blender reference is the same file on `origin/main` and on the film's branch (`git diff` is empty).
- **The film did not use camrig.** The only mention in `P/` is one line in `P/design/REFERENCES.md`. No `shots.json`, lens chart or framing sheet exists for this film. It used its own `shoot.py`.

### 2.8 Render engine and settings

**On the 4-core CPU (all still frames).**

| Setting | Value | Source |
| --- | --- | --- |
| Engine | Cycles, device CPU, 4 threads | `K/setkit.py` (`render`), `P/scenes/shoot.py` |
| Sampling | Adaptive, noise threshold 0.03, denoiser on | `K/setkit.py` |
| Bounces | 6 max, 0 volume bounces | `K/setkit.py` |
| Colour | AgX view, "AgX - Base Contrast" look | `K/setkit.py` |
| Preview | 960×540, 24 samples, `--nocast` about 30 s faster | `P/scenes/AGENT_BRIEF.md` |
| Final | 1280×720, 64 samples, named `final_<cam>.png` | `P/HANDOFF.md` |
| Time | About 1–3 minutes a frame | `P/HANDOFF.md` |
| Limit | One render at a time, through a machine-wide file lock. At most 12 renders per agent run | `P/scenes/shoot.py`, `P/scenes/AGENT_BRIEF.md` |

- Some later frames were rendered larger: three of the extracted frames are 1920×1080 or 2560×1440. Source: image sizes of `P/frames/graded/checkin_hall/wide.jpg`, `inspection_room/handbags.jpg`, `void_stage/bags.jpg`.
- The skill's own measure for this kind of machine: no GPU; Cycles on CPU about 5.8 s a frame at 960×540 and 16 samples on a trivial scene. Source: `origin/main:.claude/skills/cines-engine/references/claude-blender.md` §1.

**On rented GPUs (moving shots).** See 2.13.

### 2.9 The grade

- The grade is one ffmpeg filter, applied after the render, never inside Blender. Source: `P/scenes/shoot.py` (`GRADE`).
- "Grade A": curves that cool the shadows, saturation 0.55, a vignette, fine grain. Source: `P/design/DECISIONS.md` (Grade).
- Raw PNGs are kept, so the grade can change without rendering again. Source: `P/frames/README.md`.
- A bug found by measuring: the vignette ran in limited-range YUV and pushed dark edges below video black. 24 % of pixels were under 8/255. With the vignette in RGB: 8.6 %. Source: `P/design/DECISIONS.md` (Grade), `9bd3947a`, `6733d599`.
- The author chose "A fixed" on 27 Nov, from a three-way board. A stronger grade B was declined. Source: `3e022afe`, `P/frames/grade_A_Afixed_B.jpg`.

### 2.10 The stage loop and the critics

- The loop is a workflow script: `P/scenes/agent_loop/stage_loop.js`. It runs with Claude Code's Workflow tool, with the author's opt-in. Source: `P/HANDOFF.md` ("Running the loop with agents").
- Three roles, three prompts: `buildPrompt`, `critiquePrompt`, `fixPrompt`. Source: `P/scenes/agent_loop/stage_loop.js`.
- One builder agent per stage. Then critique, fix, critique, up to 3 critiques. Source: `stage_loop.js` (`MAX_CRITIQUES = 3`).
- The critic "did not make" the frames. It opens every graded frame and scores eight things from 1 to 10: composition, lighting, materials, set dressing, grounding and scale, cast, story read, technical. Source: `stage_loop.js` (`CRIT_SCHEMA`).
- Pass: mean 7.5 or more, nothing below 6, and `pro_level` true ("would sit in a fern film without looking amateur"). Source: `stage_loop.js` (`passes`).
- The critic must return fixes "a Blender Python author can act on": what object, what change, roughly what values. Source: `stage_loop.js` (`critiquePrompt`).
- All agents read one brief, `P/scenes/AGENT_BRIEF.md`. After the first critiques failed (means 4.6 and 5.1), the reasons were written into it as lessons. Source: `95e49afd` (26 Nov 16:08).
- Cost of one wave: 4–5 stages took 6–8 hours and 4–5 million tokens. Two agents at a time on 4 cores. Source: `P/HANDOFF.md`.
- Later rule for open-ended shifts: if two critiques in a row raise a stage by less than 0.2, stop polishing it and say what is holding it back. Source: `P/coordination/README.md` ("Plateau rule"), `2071e560`.

**What the scores did.** 70 critiques are saved as JSON: 60 in `P/coordination/critiques/` and 10 in `P/scenes/agent_loop/`. The table gives the mean of the eight scores, in the order the files were committed. Day-one scores are from the table in `P/HANDOFF.md`; their JSON files were not all kept.

| Stage | Day one, to the pause (27 Nov 01:30) | 27 Nov | 28 Nov | Best | Last |
| --- | --- | --- | --- | --- | --- |
| detention_corridor | 4.8, 5.9 | 6.62, 7.0 | 5.75 | 7.0 | 5.75 |
| prison_exterior | | 6.75 | | 6.75 | 6.75 |
| home | 5.4 | 6.31, 6.69 | 5.5, 5.38, 5.81 | 6.69 | 5.81 |
| checkin_hall | 4.6, 5.1, 5.1 | 5.12, 5.75, 5.62, 6.0, 6.12 | 6.38 | 6.38 | 6.38 |
| void_stage | 5.2 | 6.25, 5.75, 5.75, 5.75 | 6.38 | 6.38 | 6.38 |
| departure_gate | 4.4, 5.4, 5.3 | 5.31, 5.94, 6.06, 6.12 | 6.25 | 6.25 | 6.25 |
| evidence_table | 5.1, 5.9 | 6.0, 6.25, 5.5, 5.75, 5.75, 5.75, 5.62 | 5.5, 5.62 | 6.25 | 5.62 |
| visiting_room | 5.2 | 6.25 | 5.44 | 6.25 | 5.44 |
| inspection_room | 5.1, 4.8, 5.9 | 5.81, 6.19, 5.94, 6.06, 5.5 | 5.56, 5.62 | 6.19 | 5.62 |
| courtroom | 5.1, 5.9 | 6.12 | | 6.12 | 6.12 |
| hearing_room | 5.0 | 6.12 | | 6.12 | 6.12 |
| chicago_night | | 4.81, 6.0 | | 6.0 | 6.0 |
| baggage_belt | | 5.69 | 5.88 | 5.88 | 5.88 |
| leather_market | 5.0 | 5.0, 5.88, 5.88 | 5.25, 5.31 | 5.88 | 5.31 |
| hotel_room | | 5.25, 5.5 | 5.75 | 5.75 | 5.75 |
| train | | 5.0, 5.62 | 5.75 | 5.75 | 5.75 |
| aircraft_cabin | | 5.69 | 5.69 | 5.69 | 5.69 |
| tim_desk | | 5.69 | 5.5, 5.0, 5.38 | 5.69 | 5.38 |
| hongkong_street | | 4.75, 5.19 | 5.44, 5.56 | 5.56 | 5.56 |

- All 70 saved critiques have `pro_level: false`. No stage passed. Claude's handback says the same: "**No stage passed.**" Source: the JSON files; `P/coordination/claude.md` (27 Nov 07:42).
- Reading the table: scores rose in the first rounds (chicago_night 4.81 → 6.0, hearing_room 5.0 → 6.12, void_stage 5.2 → 6.25). Then they stalled or fell. Seven stages ended below their own best.
- The three stages that were handed from Claude to Codex scored lower on 28 Nov than on 27 Nov, with a different critic session: detention_corridor 7.0 → 5.75, home 6.69 → 5.81, visiting_room 6.25 → 5.44. The files do not give one reason. By then each set had new cameras (an `envelope_high` insert, a `reverse` angle, TV screens), and the critic judged whether the frames cut together as a sequence. Source: `P/coordination/lead.md` (REPLY C44, C45, C53).
- By 28 Nov each critique was "checked by a second reader against the frames". Its fixes named pixel values and the exact line of code to change. Source: `P/coordination/lead.md` (REPLY C44).

### 2.11 From stills to a film: the animatics

One tool makes the cut: `P/tools/assemble.py` (1,789 lines). Its only hand-edited input is a cut plan (`P/design/edit/cut*.json`). Shots are anchored to the narration, so re-timing the voice re-times the cut. Source: `P/tools/assemble.py` (docstring).

| Version | Date | Length, shots | What changed | What it taught | Source |
| --- | --- | --- | --- | --- | --- |
| v1 | 28 Nov 02:42 | 12:08.95, 167 | First full cut, on Script V2, with the Kokoro scratch voice. Still plates with a slow 2D push | The voice sets the clock | `P/design/edit/EDL.md`, `a6ce976d` |
| v2 | 28 Nov, after 03:04 | about 12 min | Pushes became dollies with parallax. Depth came from Depth Anything V2 Small, on CPU, 5–10 s a plate. Full sound mix | The author rejected it: "I don't want this thing to be still pictures". But they kept its narrator | `2e194e7e`, `P/tools/depth_estimate.py`, `P/design/DECISIONS.md` |
| v3 | 28 Nov 16:19 | 12:39, 221 | New direction: Script V3, real voices, kinetic captions, fern's coverage pattern | More angles and faster cuts stand in for animation | `d6d4d6dc`, `P/design/REFERENCE_DECISION.md` |
| v3.1 | 28 Nov 19:07 | 12:50.12, 223 | Camera moves at fern's measured speed. New lines | Measure the reference's motion, then match the number | `4dacc13c`, `P/design/edit/EDL_v3.md` |
| v3.2 | 29 Nov 14:03 | 12:50.12, 224 | The 16 GPU renders replace 25 plate moves | Never stretch or hold a render. Cut to another angle instead | `e5cf98a2` |
| v3.3 | 29 Nov 15:18 | 14:19.50, 210 | No depth warp. Chapter cards. The family's photographs. Tim's own voice in chapters 01–02 | "the 2.5D warp stretched faces" | `52f012fc`, `772cd171`, `f08fb8cd` |
| v3.4 | 29 Nov 16:41 | 14:54.87, 215 | Tim's whole spoken 2026 statement, found by the author. A script checks every cut against the 30-degree rule: six same-angle cuts became none | A cut rule can be a script | `5d23fe72`, `P/tools/v3_4/angle_audit.py` |
| v3.5 | 29 Nov 19:52 | 14:39.37, 210 | 16 of the 17 package-3 camera moves cut in. Room tone instead of digital silence. Captions off faces | A fresh reviewer finds what the makers stopped seeing | `2e248fe0` |
| v3.6 | 30 Nov 08:14–10:40 | 14:42.62, 208 | From a fresh review of v3.5 (6/10): chapters as title cards, breaks moved to the start of a thought, a de-esser on archive clips, two hands reframed | Bad hands can be framed out in the edit | `89d9dccc`, `e32ddcf8` |
| v3.7 | 30 Nov 11:10–16:15 | 14:49.16, 186 | From a fresh review of v3.6 (6/10): the cold open cut from 34 shots and 62 s to 13 shots and 36 s. A music bed under the whole film | Shorter open. Music under talk goes far down | `9a2a3283`, `b98e0faa`, `P/design/edit/EDL_v3_7.md` |

- v2's own date and change list are not written in one place. The row above is pieced from `2e194e7e` and `P/design/DECISIONS.md`.
- v3.7 against the targets taken from fern: 3D 62.2 % (target 40–45), kinetic text 4.5 % (target 25–30), documents and screens 14.4 % (about 15), real footage and photos 18.9 % (about 15). Cuts a minute in the first 3 minutes: 16.0 (target 30–35). Source: `P/design/edit/EDL_v3_7.md`.

### 2.12 Motion graphics, documents and screens

- All type and graphics are code: HTML canvas pages where every frame is a function of time, rendered with Playwright. Source: `P/gfx/README.md`, `P/design/DECISIONS.md` (Tools).
- A real document is pinned onto a blank sheet in a Blender plate, through the sheet's corner points. It is lit by the plate. A marker lights one phrase. Source: `P/gfx/doc_composite.py`, `P/gfx/README.md`.
- The stage writes those corner points itself as a `.corners.json` beside the frame. Source: `P/scenes/shoot.py` (`frame_metadata`).
- The laptop shows an invented, unbranded mail client. The scale display fills a bar and blinks OVERWEIGHT with no number, because the sources say only "slightly over". Source: `P/gfx/README.md`.
- The red seam follows a path Codex projected from the 3D bag: 212 sample points. Source: `P/gfx/README.md`, `952fff2a`.
- Public U.S. records are typeset again as plain pages, with no seals or logos, from their checked text. Source: `P/gfx/records/README.md`.
- Type, first try: three looks on one board. The lead session chose a cinema serif, Cormorant Garamond. Source: `0b4e34ad`, `P/design/boards/type_looks.jpg`.
- The author rejected it on 28 Nov: "Your text, the way you're using your text is so bad... It's boring". Source: `P/design/DECISIONS.md` (Animation and text).
- Type, second try: Archivo for words, IBM Plex Mono for typed records, one cyan (#8AD8E4) kept for time. The author: "And I love this". Source: `P/design/DECISIONS.md` (Text look), `e346bdc8`, `09ecf3f2`.
- The graphics went through at least 11 review reels. Reel 2's fresh reviewer gave 6.4 of 10 and listed fifteen faults. Source: `P/design/reviews/GFX_REVIEW_01.md`, `7f32ff56`.
- A colour bug: an encode path converted colour wrongly. After the fix the worst test patch was 2.7 levels off, down from 40. Source: `f8e0707e`, `P/tools/check_colour.py`.

### 2.13 Real motion: Cycles on rented Higgsfield GPUs

**The turn (28 Nov).**
- 08:07. The author rejected still plates. Claude priced a fully animated film: about 14,000 frames, about 10,000 credits, about $500–525. Source: `e85b2cd7`, `P/design/PRODUCTION_PLAN_ANIMATION.md`.
- 10:11. The author: "Let's stick to blender only." No Unreal, no Houdini. Source: `4093e3c1`.
- 10:15. The author: "Only animate the important part like rain etc... Hand typing etc...". Source: `9ae43f4f`, `P/design/DECISIONS.md` (Animation scope).
- 10:23. The author: "I meant 300 to 500 credit". Source: `ddef4be4`.
- By 10:46. The author had asked: "Pls watch those my reference videos and give me a decision." Claude measured them: in 14 of 16 sampled 3D shots of fern's film, the figure does not move at all. Only the camera moves. Source: `P/design/REFERENCE_DECISION.md`, `ad9428e3`.
- The decision: posed figures, moving cameras, 4–6 angles per set, real media on screens inside the sets, and only 6–8 beats truly animated. Source: `P/design/REFERENCE_DECISION.md`.

**How a moving shot is built.**
- A script builds the stage, adds the motion, bakes the camera, sets the final render settings and saves one self-contained `.blend`. The GPU box needs only Blender 5.3. Source: `P/scenes/anim_tests/common.py`, `P/scenes/anim_moves/moves.py`.
- Everything is a function of the frame number. Every random choice is seeded. Source: `P/scenes/anim_tests/common.py`.
- The typing hand is "solved, not keyed by eye". Each finger is fitted to its key every frame; a key moves only when a finger pushes it. About 4.5 keys a second, 1.4 mm of key travel. Source: `P/scenes/anim_tests/shot_a_typing.py`.
- Rain, dust and ripples are node trees. Curtain strips are shape keys. Nothing needs baking on the box. Source: `P/scenes/anim_beats/RUN_BEATS.md`.
- Previews are made locally and free. Paid frames come last. Source: `P/design/PRODUCTION_PLAN_ANIMATION.md` ("Preview before paying").
- Cost is estimated before renting: each blend is timed on the CPU and scaled by the measured CPU-to-GPU ratio. Source: `P/design/GPU_PACKAGE_2.md` ("How the costs were estimated").

**The three paid runs.** GPU: one RTX PRO 6000, 98 credits per GPU-hour, two Blender processes per card.

| Run | Date | What | Settings | Credits | Source |
| --- | --- | --- | --- | --- | --- |
| Calibration | 28 Nov | Three 2-second shots (typing hand, walk to the scale, corridor dust), each in Cycles and in Eevee | 1920×1080, 24 fps, Cycles 128 samples with OptiX; Eevee 64 samples | 120.41 with setup | `479ba82c`, `P/design/PRODUCTION_PLAN_ANIMATION.md` |
| Package 2 | 29 Nov | 16 shots, 2,500 frames: 8 camera moves and 8 animated beats | Cycles 128 samples, adaptive 0.03, denoiser, motion blur at 180°, AgX | 257.52 (ceiling 315) | `b0e793b5`, `P/design/GPU_PACKAGE_2.md` |
| Package 3 | 29 Nov | 17 shots, 2,726 frames: real camera moves on plate shots | Cycles 32 samples with OIDN on the card | 118.69 (hard stop 120) | `2e248fe0`, `P/design/GPU_PACKAGE_3.md` |
| **Total** | | | | **496.62** | `P/design/GPU_PACKAGE_3.md` |

- At the plan's rate of about $0.05 a credit, 496.62 credits is about $25 (my arithmetic).
- Eevee was tested and dropped. It left ghost edges on fingertips, lost the windows and the night city, and gave blocky shadows. Source: `P/design/PRODUCTION_PLAN_ANIMATION.md` ("Calibration test results").
- Cycles cost 2–6 credits per second of finished animation, about a fifth of the first guess. Source: same file.
- Measured GPU time in package 2: 1.27 to 8.45 seconds a frame. Rain and dust were the slowest. Source: `P/design/GPU_PACKAGE_2.md` ("Measured GPU seconds per frame").
- The animated beats in package 2: hands typing, the walk to the scale, corridor dust, Dawn walking in Hong Kong rain, bags on the belt (two angles), the officer lifting the tote, the cell door shutting. Source: `P/design/GPU_PACKAGE_2.md`.
- Each clip is checked by a script: even camera steps, no flicker, no missing frames. Source: `P/design/GPU_PACKAGE_2.md` ("Checks on every MP4").
- The rendered clips are in `out/` and are not in git. Source: `b0e793b5`.

---

## 3. Several AIs at once

### 3.1 Who

| Agent | When | Its lane | Source |
| --- | --- | --- | --- |
| The original Claude session, later "LEAD" | 26–30 Nov | Day 1: everything, with builder, fixer and critic subagents. From 27 Nov: new stages, the critic for Codex, then motion graphics, the edit and the sound | `P/coordination/README.md`, `P/design/DECISIONS.md` (Lanes) |
| A second Claude session, "CLAUDE" | 27 Nov 02:00–07:42 | Seven stages, and the critic for Codex's stages | `P/coordination/claude.md` |
| Codex | 27 Nov 02:02 – 29 Nov 22:00 | Five stages, then all of them. Also "the kit engineer": the shared code | `P/coordination/README.md`, `a65eb966`, `520900e8` |

- Codex committed under the author's git name: 536 commits (371 on 27 Nov, 163 on 28 Nov, 2 on 29 Nov). Source: `git log` on `P/` and `K/`.
- Of Claude's 354 commits, 346 carry an Opus 5.5 co-author line and 8 a Fable 5.2 line. Source: commit trailers.
- Why a second tool at all: the original session was paused at 01:30 on 27 Nov, and wrote a handoff "for any agent". Source: `P/HANDOFF.md`, `e5e34592`.

### 3.2 The structure

- One contract file: `P/coordination/README.md`. Written 27 Nov 01:56. Source: `11bf23bd`.
- One table says who owns which files. "Edit only what you own." Source: `P/coordination/README.md`.
- Three mailboxes, append only: `claude.md`, `codex.md`, `lead.md`. Each agent writes its own and reads the others'. Source: `P/coordination/README.md`.
- Entry types: `INFO`, `REQUEST <id>`, `REPLY <id>`, `BLOCKED`, `HANDBACK`. Source: `P/coordination/README.md`.
- An entry looks like this: `### 2026-11-27 03:10 UTC · REQUEST C3 · to CLAUDE · critique`. Source: `P/coordination/README.md`.
- Volume: 227 entries in Codex's mailbox, 77 in the lead's, 26 in Claude's. Requests ran C1–C57 (critiques), K1–K4 (kit changes), L1–L6 (lead to Codex). Source: the three files.

### 3.3 The rules, in a few facts

- The maker never scores its own frames. A fresh agent that did not make them does. Source: `P/coordination/README.md` ("Critique request").
- Read the other mailbox at the start, before each stage, after every push, and at least every 30 minutes. Source: `P/coordination/README.md`.
- Git: small commits, `pull --rebase` before every push, never force-push, no pull requests. On a conflict in a file you do not own, keep the other agent's version. Source: `P/coordination/README.md` (Git).
- Nobody edits the author's decisions file. Propose changes in your mailbox. Source: `P/coordination/README.md`.
- "Never wait idle and never stop to ask the author." Source: `P/coordination/README.md` ("Open-ended shifts").
- Memory: "Everything that matters must be in a mailbox entry or a commit, not only in your head." Source: same section.
- An agent that cannot look at images must say so and check renders by numbers. Source: `P/coordination/README.md` ("Both").
- Later pipeline: LEAD builds a new stage, hands it to Codex with its first critique, Codex improves it, LEAD reviews. Source: `05c02ebe`, `P/coordination/README.md`.
- A real example. Claude asked for a prison garment (K3, 04:44). Codex replied with a long-sleeved uniform ten minutes later (04:54). Source: `ca91a175`, `6fc185b7`.

---

## 4. Sound

### 4.1 Narration

- Kokoro `am_michael`, local and free (see 1.5). The V3 read is `P/audio/vo/scratch_v3/` (87 line files). Source: `git ls-tree` of `P/audio/vo`.
- A speech recogniser transcribed every line back to catch wrong words. Source: `P/audio/VOICE_PLAN.md`, `P/audio/vo/tools/asr_check.py`.
- The narrator is the only made voice. No voice is made for any real person. Source: `P/audio/VOICE_PLAN.md` ("The rules this voice follows").
- Real voices come from real recordings: the 2024 and 2026 hearings, press interviews, in short excerpts. Source: `P/design/DECISIONS.md`, `P/archive/MEDIA_CATALOGUE.md`.
- Where a recording of Tim's 2024 words was not in hand, the narrator reads them after a spoken lead and a half-second pause, with quotation marks on screen. Source: `9a2a3283`.

### 4.2 Music

- Planned as a small chamber score in D minor: felt piano, low strings, a pulse at 76 bpm, a four-note "prize" motif (A C F E) that is warm over F major and cold over D minor. Source: `P/audio/SCORE.md`.
- Made with Lyria 3.5 after the author's go, 28 Nov 04:01. 14 requests, 13 billed, about $1.04. Source: `P/audio/score/generations.json`.
- Ten takes are kept, as FLAC: `P/audio/score/takes/G1.flac` … `G11.flac`.
- Each take was measured and retuned to A = 440. G1 came back in C-sharp minor and was shifted to D minor. Source: `P/audio/score/takes.json`.
- The low drone and the two impacts are local sound design, tuned to the same D. Source: `P/audio/SCORE.md` (M4).

### 4.3 Effects and room tones

- 36 sounds made free and locally on 27 Nov: 24 pass earshot's rule, 12 "want a person's ear first". Source: `P/audio/sfx/INDEX.md`.
- Three sources: Stable Audio 3.0 Small on the CPU, earshot's coded sound bank, and numpy synthesis for beeps, chimes and hum. Source: `P/audio/sfx/INDEX.md`.
- Plus 13 CC0 sounds from wyzowl's sfx-kit for the graphics. Source: `P/audio/SOUND_PLAN.md`.
- Few and quiet: 26 placements of 16 effects in 12:55, about one every 30 seconds, 11–24 dB under the voice. Source: `P/audio/SOUND_PLAN.md`.
- Every place has its own room tone: 19 beds. Source: `P/audio/SOUND_PLAN.md`.
- No crowd voices anywhere. Every bed was checked for speech by a tagger. Source: `P/audio/SOUND_PLAN.md`.
- A small truth: the tubes hum at 100 Hz, from China's 50 Hz mains, not America's 60 Hz. Source: `P/audio/SOUND_PLAN.md`.
- Silence is planned: 27 silences and drops, one before every turn of the story. Source: `P/audio/SOUND_PLAN.md`.

### 4.4 Mix

- The mix is a script that reads the edit: `P/audio/tools/mix_v3.py`. ffmpeg measures, numpy mixes. Source: its docstring.
- Every cue is anchored to a shot, a line or a word, so a re-cut moves the sound with it. Source: `P/audio/SOUND_PLAN.md`, `P/audio/tools/edl_anchor.py`.
- Target: -14 LUFS, true peak under -1 dBTP. v3.7 measured -14.1 LUFS and -1.4 dBTP. Source: `b98e0faa`.
- In v3.7 the score is ducked 16.5 dB under voices and lifted 8.5 dB between lines: "the author's rule for music under talk". Source: `b98e0faa`.
- The references measure flat: fern's CIA film is -15.6 LUFS with a 6.0 LU range. Source: `P/audio/SOUND_PLAN.md`.

---

## 5. What failed, and what was learned

| # | What happened | The lesson | Source |
| --- | --- | --- | --- |
| 1 | No set ever passed the critic. 19 stages, 70 saved critiques, best 7.0, all ended between 5.3 and 6.8. Seven stages ended below their own best (the best-scored one fell from 7.0 to 5.75 with a new critic) | A critic loop raises a weak frame fast and then stalls. A new critic does not keep the old one's scale. Set a plateau rule and stop polishing | `P/coordination/critiques/`, `P/scenes/agent_loop/`, `P/coordination/README.md` |
| 2 | The author rejected the whole still-plate film on day three: "I don't want this thing to be still pictures... It's boring" | Show a moving minute to the author before building twelve sets of stills | `P/design/DECISIONS.md`, `e85b2cd7` |
| 3 | Clothes read as bare skin for a whole day. The cause was a number, not taste | Measure values on the rendered frame. Next to 0.5 skin, cloth must be far darker than it is written | `P/HANDOFF.md`, `64304f49` |
| 4 | Hands kept failing: hovering, claw-like, "coming out of the waist". The author named one by its timestamp: "fix the hand of timestamp 00:04" | Statue hands are the weak point. Give them something to rest on, check them from every camera, or frame them out | `P/scenes/AGENT_BRIEF.md`, `P/coordination/lead.md` (L5), `P/coordination/claude.md` (K4) |
| 5 | Tripo failed on two multi-part props. One model was a 1.1 m deep block behind a good front. Models face no fixed way | Generate single objects. Build arrangements and anything flat in code. Check each model's front | `P/design/TRIPO_PACKAGE.md` |
| 6 | The fake depth move (2.5D parallax) stretched faces. It was removed from every plate | Depth warps are fine for rooms and bad for faces. Use a plain push, or render a real camera move | `52f012fc` |
| 7 | Eevee looked wrong in all three test shots. Cycles on the GPU cost a fifth of the estimate | Pay for a small test first. It changed both the engine and the budget | `P/design/PRODUCTION_PLAN_ANIMATION.md` |
| 8 | GPU runs broke in four ways. A box crashed (35.60 credits). A second died on its first frame because the OptiX denoiser would not start (13.82). An idle box stopped itself (14.2). Upload links expired after 1–2 hours, not 24 | Render one probe frame on the box first. Watch the first log lines. Keep frames on storage that survives. Issue upload links just before use | `P/design/GPU_PACKAGE_2.md`, `P/design/GPU_PACKAGE_3.md` |
| 9 | With Cycles keeping the scene between frames, an object that stopped moving left a stale shadow: the shut door rendered black | Give every moving object a sub-pixel drift so it never fully stops | `P/scenes/anim_beats/RUN_BEATS.md` |
| 10 | Ten agents shared one render lock. It is not first-come-first-served. Waits passed an hour and queued renders were killed | One render at a time is right on 4 cores, but the queue needs an order and long timeouts | `P/coordination/claude.md` (Process notes) |
| 11 | Two silent colour bugs: a vignette that crushed blacks, and an encode that shifted colours by up to 40 levels | Check pictures with numbers too, not only by eye | `P/design/DECISIONS.md` (Grade), `f8e0707e` |
| 12 | The cut never reached the reference's pace or mix: 16 cuts a minute against a target of 30–35, 62 % 3D against 40–45 %. Fresh reviewers gave 6, 6 and 6.5 of 10 | Measuring a reference gives honest targets. Missing them is a fact you can see, not a feeling | `P/design/edit/EDL_v3_7.md`, `89d9dccc`, `P/coordination/lead.md` |
| 13 | Three sets of thumbnails were made. The author judged the first two bad. The third scored 37–38 of 60 against a bar of 42 | Grey statues on grey do not sell a thumbnail | `P/thumbs/README.md`, `47a49e82` |

---

## 6. Where it stands now

- The branch tip is `47a49e82`, 30 Nov 20:00. Nothing has been committed there since. It is not merged into main.
- The film's `README.md` is still the empty template. `P/film/` holds only a `.gitkeep`. No film file is in git. Source: `P/README.md`, `git ls-tree`.
- The last cut is animatic v3.7: 14:49.16, 186 shots, with a full mix. It lives in `out/`, which git ignores. Source: `P/design/edit/EDL_v3_7.md`, `P/.gitignore`.
- Its fresh review: 6.5 of 10. The reviewer counted the prison chapters as "a loop" of repeated plates. Source: `P/coordination/lead.md` (L6 addendum).
- Open requests to Codex, unanswered. Codex's last commit is 29 Nov 22:00; the requests are from 30 Nov. Source: `P/coordination/lead.md` (L4, L5, L6), `520900e8`.
  - L4: one Dawn across the film, a Chinese courtroom, officers' caps, the open lining.
  - L5: Dawn's hand on the check-in ledge.
  - L6: the 3D Tim's head does not match the real man in the film's match cut; Dawn seen from overhead has no hair; the train's rack is too dark; second cameras are needed for the most repeated plates; the passport prop is a blank book.
- The narration is still the Kokoro read, labelled "scratch" in the edit list. Source: `P/design/edit/EDL_v3_7.md`.
- Thumbnails: set 3 is with the author and under the bar. The winner line reads "to be filled in". Source: `P/thumbs/README.md`.
- Not done before any upload: licences for the news clips, the family's permission for photographs, a re-check of the case's status, and a human editor's sign-off. Source: `P/design/script/SCRIPT_V3.md` ("Publication gate").
- GPU budget: 496.62 of the author's 300–500 credits are spent. Source: `P/design/GPU_PACKAGE_3.md`.
- (memory) The author's slate note of 1 Dec lists other films as next. It does not mention this one. Source: `project_film_slate_order.md`.

---

## 7. Visual material

### 7.1 What is committed on the branch (all under `P/` unless marked)

| Path | Count, size | What it shows |
| --- | --- | --- |
| `frames/graded/<stage>/<camera>.jpg` | 103 JPEGs, 9.2 MB | Every final frame of the 19 stages with the film's grade. Mostly 1280×720; a few 1920×1080 or 2560×1440 |
| `frames/raw/<stage>/<camera>.png` | 129 PNGs, 148 MB | The same frames straight out of Blender, before the grade |
| `frames/sheets/1_airport.jpg` … `5_home_us.jpg` | 5 sheets | Story-order contact sheets: airport, China trip, arrest, trial and prison, home and U.S. |
| `frames/cast_lineup_graded.jpg`, `frames/cast_lineup.png` | 2 | The ten statues in a row, in rest pose |
| `frames/cast_fabric_fix.png`, `frames/dawn_outfits.png` | 2 | The cast after the fabric fix; Dawn's three outfits |
| `frames/grade_A_Afixed_B.jpg`, `frames/grade_A_vs_B.jpg` | 2 | Seven frames in three grades side by side; the board the author chose from |
| `design/boards/latest_<stage>.jpg` | 19 strips | One strip of each stage's latest frames |
| `design/boards/20261127_pause_1.jpg` … `_4.jpg` | 4 | All frames at the pause of 27 Nov 01:30, in film order |
| `design/boards/type_looks.jpg` | 1 | Three type looks over the same three frames (2014 / CHINA, YES, DEATH SENTENCE 2017) |
| `design/boards/chapter_titles.jpg` | 1 | The nine chapter titles in the serif look the author later rejected |
| `design/boards/place_supers.jpg` | 1 | Place and date supers |
| `thumbs/thumb_a.jpg`, `thumb_b.jpg`, `thumb_c.jpg`, `thumbs/SHEET_thumbs.jpg` | 4 | Thumbnail set 1, from the film's own frames: SHE SAID YES., WHEN?, YOU WON. |
| `thumbs/set2/` | 4 | Thumbnail set 2, in the genre's idiom |
| `blend/<stage>.blend`, `blend/cast.blend` | 13 files, 382 MB | 12 stages and the cast, to open in Blender 5.3 |
| `K/assets/props/*.glb` | 26 files, 104 MB | The Tripo props |
| `scenes/stages/*.py` | 64 files, 47,906 lines | The code that builds every set. Good for a "this is the scene" code shot |
| `scenes/agent_loop/stage_loop.js` | 1 | The loop script |
| `coordination/claude.md`, `codex.md`, `lead.md` | 3 | The mailboxes. Good for a "two AIs talking" shot |
| `coordination/critiques/*.json`, `scenes/agent_loop/<stage>_r<N>.json` | 60 + 10 | Critiques with scores and fixes |
| `design/gfx/relief_pacific.jpg`, `design/gfx/route_map.html`, `gfx/*.html` | | The map relief and the graphics pages (canvas code, not rendered video) |
| `archive/hong_kong_skyline_cc0.jpg` | 1 | A CC0 photograph of Hong Kong at night |

Not in git: every animatic, every GPU clip, every preview and every graphics render. They are in `out/`, which is ignored. So no moving picture of this film can be taken from the repo.

### 7.2 Extracted for the animation team

Scratch folder: `/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/extra/prize/`

**The 20 best**, in `best/` under that folder:

| # | Extracted file (in `best/`) | Git path (on the branch, under `P/`) | What it shows | Size |
| --- | --- | --- | --- | --- |
| 01 | `01_tripo_handbags_inspection_table.jpg` | `frames/graded/inspection_room/handbags.jpg` | The three Tripo handbags on the steel table. The film's only colour | 2560×1440 |
| 02 | `02_inspection_room_dawn_and_officers.jpg` | `frames/graded/inspection_room/two_shot.jpg` | Dawn and two officers at the table. Statues, caps, the bags | 1280×720 |
| 03 | `03_checkin_hall_wide_lit_island.jpg` | `frames/graded/checkin_hall/wide.jpg` | The check-in desk as one lit island in a dark hall | 1920×1080 |
| 04 | `04_detention_corridor_best_scored_7_0.jpg` | `frames/graded/detention_corridor/corridor.jpg` | The corridor, from the set that got the film's best score (7.0, 27 Nov) | 1280×720 |
| 05 | `05_detention_corridor_raw_before_grade.png` | `frames/raw/detention_corridor/corridor.png` | The same frame before the grade. A before-and-after pair with 04 | 1280×720 |
| 06 | `06_prison_gate_rain.jpg` | `frames/graded/prison_exterior/gate.jpg` | The prison gate in rain under one lamp | 1280×720 |
| 07 | `07_void_stage_two_bags_pool_of_light.jpg` | `frames/graded/void_stage/bags.jpg` | The two bags in a pool of light in the dark. The YES / WHEN? frame | 2560×1440 |
| 08 | `08_home_empty_chair_blind_light.jpg` | `frames/graded/home/chair.jpg` | The empty chair and its shadow in blind light | 1280×720 |
| 09 | `09_hongkong_street_blank_signs.jpg` | `frames/graded/hongkong_street/wide.jpg` | A wet Hong Kong street with every sign blank. Shows the no-text rule | 1280×720 |
| 10 | `10_visiting_room_phone_at_glass.jpg` | `frames/graded/visiting_room/glass.jpg` | A statue at the visiting-room phone, behind glass | 1280×720 |
| 11 | `11_evidence_table_three_purses.jpg` | `frames/graded/evidence_table/purses.jpg` | The three handbags on the dark evidence table | 2560×1440 |
| 12 | `12_chicago_night_warm_room.jpg` | `frames/graded/chicago_night/wide.jpg` | The one warm set: a room, a suitcase, the night city | 1280×720 |
| 13 | `13_cast_lineup_ten_statues.jpg` | `frames/cast_lineup_graded.jpg` | The whole cast in a row | 2400×820 |
| 14 | `14_grade_A_vs_Afixed_vs_B.jpg` | `frames/grade_A_Afixed_B.jpg` | Seven frames in three grades. The author's choice board | 1936×2582 |
| 15 | `15_contact_sheet_airport.jpg` | `frames/sheets/1_airport.jpg` | Contact sheet: check-in, gate, baggage belt, cabin | 2448×1120 |
| 16 | `16_contact_sheet_arrest_and_evidence.jpg` | `frames/sheets/3_arrest.jpg` | Contact sheet: inspection room, corridor, evidence table | 2448×1676 |
| 17 | `17_contact_sheet_trial_and_prison.jpg` | `frames/sheets/4_trial_prison.jpg` | Contact sheet: courtroom, prison gate, visiting room, Void Stage | 2448×1120 |
| 18 | `18_type_looks_three_options.jpg` | `design/boards/type_looks.jpg` | Three type looks on the same three frames | 2880×1620 |
| 19 | `19_chapter_titles_serif_later_rejected.jpg` | `design/boards/chapter_titles.jpg` | Nine chapter titles in the serif the author rejected | 1920×1080 |
| 20 | `20_thumbnails_set1_sheet.jpg` | `thumbs/SHEET_thumbs.jpg` | Thumbnail set 1 at full size and at 160 px | 2004×2586 |

**Everything else that is small**, in `all/` under the same folder (150 files, 17 MB), with the branch's own layout:
- `all/frames/graded/<stage>/<camera>.jpg`: all 103 graded frames.
- `all/frames/sheets/`: the five contact sheets.
- `all/frames/`: both cast line-ups, the fabric fix, Dawn's outfits, both grade boards.
- `all/design/boards/`: all 26 boards.
- `all/thumbs/` and `all/thumbs/set2/`: the eight thumbnail files.

The text files I read are in `docs/` under the same folder. The 70 critique files (and two other JSON files from the loop folder) are in `crit/`. The raw PNGs (148 MB), the `.blend` files (382 MB) and the props (104 MB) were not extracted. Read them with `git show origin/ccr-1ecbd2a4-3qp65v:<path>`.

Nothing was rendered for this research.

### 7.3 What must not be shown, and why

**Not in git. Do not go looking for them.**
- **The family's photographs of Dawn and Gene.** The author's copies are "research copies, rights unconfirmed". Using them needs the family's permission. Source: `fa64e40d`, `P/thumbs/README.md`, `P/design/script/SCRIPT_V3.md` ("Licences").
- **Thumbnail set 3.** It is built on those photographs. It was kept out of git on purpose: "this repository is public and the photos are the family's". Source: `P/thumbs/README.md`.
- **News footage and photos**: NBC Chicago, Reuters, Fox, C-SPAN, NTD, an AFP photo. All are copyrighted, some with a high Content ID risk. At the last commit their licences were still on the film's to-do list. Source: `P/archive/MEDIA_CATALOGUE.md` (rights column), `P/design/script/SCRIPT_V3.md` ("Licences").
- **Frames from the reference films** (fern and others). The board made from them was not committed "because the frames belong to other people". Source: `5fcd0cb0`.

**In git, but leave out or handle with care.**
- `P/archive/S1_tim_hunt_cecc_written_submission_2024.pdf`: a real man's letter to a commission. The film's rule is that his phone and e-mail are in no frame. Do not show the raw page. Source: `P/design/script/SCRIPT_V3.md` ("Rights"), `cfbff9e0`.
- `P/archive/media_*_transcript.json` and `P/archive/text/`: word-for-word transcripts of broadcasts and testimony by real people. Do not put them on screen.
- `P/gfx/records/*.pdf` and `*.html`: public-domain U.S. records, typeset again. Fine by rights, but they name a real prisoner and her family.
- `P/audio/vo/audition_el/` and `P/audio/vo/voice3/`: ElevenLabs audition reads that the author did not choose. Not for use in the explainer's sound.

**Safe to show.**
- All Blender frames, sheets, boards and both committed thumbnail sets. They show statues, not likenesses: "no real person's likeness". Source: `P/thumbs/README.md`, `P/design/DECISIONS.md` (Character asset).
- The MakeHuman bodies and clothes (CC0), the fonts (SIL Open Font License), `P/archive/hong_kong_skyline_cc0.jpg` (CC0). Source: `K/assets/README.md`, `P/gfx/fonts/README.md`, `P/archive/SOURCES.md`.
- The Tripo props. They were made on the author's own Tripo account. The asset list adds: "check commercial use for the plan". Source: `K/assets/README.md`.
- The map relief `P/design/gfx/relief_pacific.jpg`. It is the hillshade of Natural Earth's public-domain shaded relief. Source: `P/tools/maps/prep_relief.py`.
- Code, the loop script, the mailboxes and the critique JSON. Check a mailbox passage before showing it: some quote the case in detail.

**Three cautions for the explainer's own script** (my reading, not a rule found in the files).
- The film is about a living person in prison. The film's own gate says to re-check her status before upload and never to predict a release. The explainer should describe the film, not report on the case.
- The author's no-labels rule covers their videos in general (memory: `feedback_no_onscreen_labels.md`). File paths and captions on screen in the explainer may need the author's say.
- The decisions file says the statues are "never modelled on a real person". The last open request (L6) asks for Tim's statue to match the real man's head for one match cut. So say "generic statues", and do not say "no statue resembles anyone".

---

## 8. How to make one, in 12 steps

Distilled from the files above. Each step names where the film did it.

1. **Lock the words and the look first.** A script with sources for every fact. One file of decisions. Three option boards, and the author picks. (`P/design/DECISIONS.md`, `P/scenes/style_options.py`)
2. **Measure your reference.** Count its cuts, shot lengths, how much is 3D, how fast the camera moves. Those numbers become your targets. (`P/design/REFERENCES.md`, `P/design/REFERENCE_DECISION.md`)
3. **Install Blender as a Python package.** `pip install bpy`, plus MakeHuman's add-on. Put it in one setup script so any machine or agent can start in ten minutes. (`P/scenes/setup_container.sh`)
4. **Build a small kit before any scene.** Materials, boxes with bevels, lights, haze, a camera, a render function. One file for the people, so everyone matches in every scene. (`K/setkit.py`, `P/scenes/people.py`)
5. **Make the cast once.** MakeHuman bodies, one finish, their own clothes, posed through one function. Render a line-up and get it approved. (`K/cast.py`, `P/frames/cast_lineup_graded.jpg`)
6. **Generate only single props, with approval.** Write every prompt, setting and cost in a package. Wait for a yes. One candidate each. Build rooms, flat things and arrangements in code. (`P/design/TRIPO_PACKAGE.md`)
7. **Write each set as one module.** A plain-words paragraph on top, then `CAMERAS`, `EXPOSURE` and `build()`. Light with the lamps that would be there. Leave every sign blank. (`P/scenes/stages/detention_corridor.py`, `P/scenes/AGENT_BRIEF.md`)
8. **Render through one script, one render at a time.** Small previews first, then finals. Keep the raw frame. Grade afterwards with one ffmpeg filter. (`P/scenes/shoot.py`)
9. **Let a fresh agent judge every set.** Fixed scores, a pass bar, concrete fixes, at most three rounds, and a plateau rule. Write what fails back into the shared brief. (`P/scenes/agent_loop/stage_loop.js`, `P/coordination/README.md`)
10. **Cut an animatic early, timed to the voice.** A free local narrator is enough. Anchor shots and sounds to words. Show the author a moving cut before polishing stills. (`P/tools/assemble.py`, `P/audio/vo/`)
11. **Pay for motion last and small.** Keep figures posed and move the camera. Animate a handful of beats. Preview free, run one paid test, estimate each shot, set a credit ceiling, probe one frame on the box. (`P/design/PRODUCTION_PLAN_ANIMATION.md`, `P/design/GPU_PACKAGE_2.md`)
12. **Finish with sound and a stranger's eyes.** Room tones, few effects, planned silences, a mix script to -14 LUFS. Then a reviewer who has seen no earlier cut. Fix, and ask a new one. (`P/audio/SOUND_PLAN.md`, `P/audio/tools/mix_v3.py`, `89d9dccc`)

If more than one AI works at once, add a step zero: one contract file, one owner per file, append-only mailboxes, and the rule that nobody scores their own work. (`P/coordination/README.md`)

---

## 9. What could not be found

- **Any video of the film.** Animatics, GPU clips and graphics renders are all in the ignored `out/` folder of the sessions that made them.
- **Animatic v2's own notes.** Its date and its change list are not written in one place.
- **How the GPU box was rented**, step by step. The run notes give the commands typed on the box, not the calls that rented it.
- **A camrig shot list for this film.** There is none. The film did not use camrig, lens charts or framing sheets.
- **The author's exact words** on the thumbnails and on some reviews. The files paraphrase them.
- **Total cost.** GPU credits (496.62), Tripo reference credits (830) and the Lyria estimate ($1.04) are recorded. ElevenLabs spend is only partly recorded (499 credits for one read). Tokens are given for one wave only.
- **The Tripo price for `delight`.** The package says Tripo's table gives none.
- **The reference Blender films** named in the brief (`/home/user/leonxlnx/...`) and anyscene. They were outside the repo and are not on this machine.
- **A reply from Codex to requests L4–L6.**

## 10. What was read

- On `origin/ccr-1ecbd2a4-3qp65v`: `P/HANDOFF.md`, `P/README.md`, every `.md` under `P/design/`, `P/coordination/`, `P/audio/`, `P/frames/`, `P/blend/`, `P/gfx/`, `P/thumbs/`, `P/archive/` (catalogue header and sources), the three scripts, the eight edit lists' headers, `P/scenes/AGENT_BRIEF.md`, `stage_loop.js`, `shoot.py`, `people.py`, `setup_container.sh`, one stage module, the headers of the animation and GPU tools, `assemble.py`, `depth_estimate.py`, `mix_v3.py`, all 70 critique files (scores), `K/README.md`, `K/cast.py`, `K/setkit.py`, and `.claude/skills/tripo-studio-mcp/SKILL.md`.
- On `origin/main` and on that branch: `.claude/skills/cines-engine/references/claude-blender.md`, `references/external.md`, `scripts/blender/camrig/` (README, NOTICE).
- The full commit log of `P/`, `K/` and the Tripo skill: 934 commits with merges, 890 without.
- `claude-youtube/making-of-cines-engine/research/04_history.md` (the Dawn Hunt entries). One thing it could not find is answered here: animatic v3.7 runs 14:49.16 (`P/design/edit/EDL_v3_7.md`).
- Images looked at: the five story sheets, the cast line-up, the fabric fix, Dawn's outfits, the three-grade board, the type looks, the chapter titles, one pause board, thumbnail set 1, and twelve single frames.
