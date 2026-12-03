# How We Make Films with Claude: the added chapter 22, "A documentary built in Blender"

One chapter added to the narration script (`design/SCRIPT.md`) by Osita Miles (they/them), made with Claude. The author asked for it on 3 December 2026, during the build: "Also add and explain how to make blender YouTube like the prize that became the prison, and game trailer like crownfall". This is the Blender half. 235 spoken words in 19 lines. Narrator: Gemini TTS, voice Leda, like the rest. The lines for the voice are in `audio/vo/script_C22.json`. Every spoken fact comes from `research/05_prize_blender.md` (the SOURCES list at the end maps each claim to its section), and each was checked again on the film's branch itself (see "Fact check" at the end).

**Where it plays.** After chapter 16 (The voice experiment), before the game-trailer chapter (`design/SCRIPT_C23.md`) and chapter 17 (How Claude listens and makes sound). The number 22 is the chapter's id, not its place in the running order.

**How to read it.** As in `design/SCRIPT.md`. Each spoken line has its id (the same id as in `audio/vo/script_C22.json`). *(slow)* marks a line read at speed 0.92. Under each line, SCREEN says what we see and where the real material lives, for the edit. Paths are not text to print.

**Short names in the SCREEN notes.**

- `P/` = `claude-youtube/prize-that-became-a-prison/` on the branch `origin/ccr-1ecbd2a4-3qp65v` (tip `47a49e82`). The film is not merged into main. Read a file with `git show origin/ccr-1ecbd2a4-3qp65v:<path>`. Never check that branch out.
- `K/` = `claude-youtube/noir-kit/` on the same branch.
- `X/` = the copies the research pulled out: `/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/extra/prize/`. `X/best/` holds its 20 best pictures, `X/all/` every graded frame, sheet and board, `X/docs/` the text files, `X/crit/` the critiques. It is a scratch folder and can be cleared. The branch is the lasting source, so the media script should pull from the branch.

**Rules the screen keeps in this chapter** (from `research/05` §7.3).

- Safe to show: the film's Blender frames, contact sheets, boards and cast line-up, its code and its loop script. They show statues, not likenesses.
- Never shown: the family's photographs, news footage and news photos, frames from the reference films, and the raw pages and transcripts under `P/archive/`. The licences and permissions for them are not done.
- The film is about a living person in prison. This chapter explains how the film is made. It does not report on the case, and it names nobody in it. No real person's name goes on screen as a caption, a code line or a stage name.
- The statues are generic. Say "statues". Do not say that no statue resembles anyone: the film's last open request asks for one statue's head to match the real man for one cut.
- No moving picture of this film is in git (§7.1). So every SCREEN below is a still, a document, a terminal or a kit diagram.
- As in the main script: the screen shows names and numbers, the voice tells, and there are no source credits or citation tags.

---

## 22. A documentary built in Blender

*Plays after chapter 16, before chapter 17 · 235 words · about 1.5 min*

- **C22_01** Those were two films. The same engine makes other kinds of film.  
  SCREEN: Drawn in the kit: back outside the building from chapter 3. The AI Film door closes on the two posters. Two other doors light, Claude YouTube and Claude Blender, and the view goes in through them to a dark room with one big screen. (Why two doors: the film's folder is P/, a Claude YouTube production made by driving Blender.)
- **C22_02** The Prize That Became a Prison is a true-story documentary, built in Blender.  
  SCREEN: On the big screen, a slow push on the 1920×1080 frame P/frames/graded/checkin_hall/wide.jpg (extracted: X/best/03_checkin_hall_wide_lit_island.jpg): one lit check-in desk in a dark hall, two grey statues. The film's title sits under the screen as naming text. Then the airport contact sheet slides in beside it: P/frames/sheets/1_airport.jpg (extracted: X/best/15_contact_sheet_airport.jpg). Stills only: no video of this film is in git. Never in this chapter: the names or photographs of the real people, news footage, frames of the reference films.
- **C22_03** *(slow)* It isn't finished. Here's how you make one.  
  SCREEN: Under the screen a progress strip stops short of its end: animatic v3.7 · 14:49 · 186 shots (P/design/edit/EDL_v3_7.md). Chapter 3's branch drawing comes back small: this film's branch line (tip 47a49e82, 30 Nov) has not joined main. Then a numbered clipboard like chapter 4's, with no step titles: one line ticks per step below.
- **C22_04** Blender installs as a Python package, and runs with no window.  
  SCREEN: A Claude Code terminal. Typed: pip install bpy==5.3.0 (from P/scenes/setup_container.sh: Blender 5.3 as a Python package, about 300 MB, Python 3.13, plus MakeHuman's add-on MPFB 2). Then typed: ~/bpyenv/bin/python -I scenes/shoot.py -- checkin_hall wide out/stages/checkin_hall/wide.png --res 960x540 --spp 24 (the form given in P/HANDOFF.md). No application window opens: the frame simply appears on the screen beside the terminal.
- **C22_05** Every scene is a Python script.  
  SCREEN: A code page scrolls: the head of P/scenes/stages/detention_corridor.py, its paragraph in plain words on what the place is and what each camera shows, then build(cast=True). Beside it, the frame that file makes: P/frames/graded/detention_corridor/corridor.jpg (extracted: X/best/04_detention_corridor_best_scored_7_0.jpg). At the end of the line a .blend file drops out as the output (P/blend/ holds 13 .blend files, the cast and 12 of the 19 sets; "The code is the source", P/blend/README.md). Counter: 64 Python files · 47,906 lines (the files in P/scenes/stages/ alone, which build the 19 sets).
- **C22_06** The people are free MakeHuman bodies, finished as grey stone statues.  
  SCREEN: A slow pan along the 2400×820 line-up P/frames/cast_lineup_graded.jpg (extracted: X/best/13_cast_lineup_ten_statues.jpg): the ten statues in a row, in rest pose. A code chip: person(name, gender, height_cm, age, hair), the short form of the function in K/cast.py (its full signature has more arguments: weight, muscle, proportions, location, facing). Do not show a real call from P/scenes/people.py: each one carries a real person's first name. Do not caption the figures with the real people's names.
- **C22_07** Osita chose statues, so the picture reads as reconstruction without a label.  
  SCREEN: P/frames/graded/inspection_room/two_shot.jpg (extracted: X/best/02_inspection_room_dawn_and_officers.jpg): three statues at a steel table. A drawn caption tag drifts toward the frame and is flicked away (the author's rule of 26 Nov, P/design/DECISIONS.md). Then P/frames/graded/hongkong_street/wide.jpg (extracted: X/best/09_hongkong_street_blank_signs.jpg): a wet street where every sign is a blank glowing panel.
- **C22_08** Props come from Tripo, which turns text into 3D models, after Osita's go.  
  SCREEN: P/design/TRIPO_PACKAGE.md as a document, cropped to four things: one prop's prompt (prompt 9, the luggage trolley, a standard prop), the settings line (hd · v3.1 · PBR · delight on · 20,000 faces), its cost (30 credits), and the author's "Proceed". Keep off screen the file's settings block and the suitcase rows: they carry a real person's first name. Then what came back, lit by the film, the 2560×1440 frame P/frames/graded/inspection_room/handbags.jpg (extracted: X/best/01_tripo_handbags_inspection_table.jpg): the three handbags, the only colour in the frame. The handbags are hero props (4K textures, 40,000 faces, 40 credits each), so do not set the 20,000 chip beside them. Counter: 26 props · 830 credits (Tripo's price-list figure, which the file calls reference credits; it is not a bill).
- **C22_09** Single objects work. A check-in desk came back as loose parts.  
  SCREEN: Drawn in the kit (no picture of the failed model is in the research set): a check-in desk drops onto the floor and falls apart into separate pieces; beside it, a queue post with no belt. A tally from P/design/TRIPO_PACKAGE.md: 22 good · 2 usable with care · 2 misses.
- **C22_10** So rooms are built in code: one module per set, cameras included.  
  SCREEN: The desk, rebuilt in code, stands in its set: P/design/boards/latest_checkin_hall.jpg (extracted: X/all/design/boards/latest_checkin_hall.jpg), one set seen by four of its cameras. Then a camera as one line of data, the real one from P/scenes/stages/detention_corridor.py: "corridor": dict(loc=(0.0, -2.6, 1.36), aim=(0.0, 13.0, 1.36), lens=28, focus="fx_corridor", fstop=8.0, ...). Keep two things off screen: the check-in file's own camera lines, and any list of the stage names. Each carries a real person's first name.
- **C22_11** Blender's Cycles engine renders a still in one to three minutes, on Claude's four cores.  
  SCREEN: Chapter 4's small machine, with its empty graphics slot. A frame clears from noise (drawn over the 1280×720 raw frame P/frames/raw/detention_corridor/corridor.png; no in-progress renders exist) while a clock runs. Not the check-in wide here: that frame is 1920×1080 and would not match the chip. Settings chip: Cycles · CPU · 1280×720 · 64 samples (P/HANDOFF.md, K/setkit.py). Then the grade, added afterwards by one ffmpeg filter chain (P/scenes/shoot.py), as a wipe on the same frame from P/frames/raw/detention_corridor/corridor.png (extracted: X/best/05_detention_corridor_raw_before_grade.png) to P/frames/graded/detention_corridor/corridor.jpg (extracted: X/best/04_detention_corridor_best_scored_7_0.jpg).
- **C22_12** Claude and Codex, OpenAI's coding agent, built the sets. A fresh agent scored each one.  
  SCREEN: Three desks: two Claude Code terminals and one terminal titled Codex (no logos), with three mailbox files between them: claude.md, codex.md, lead.md (P/coordination/). One header flies across, the example in P/coordination/README.md: ### 2026-11-27 03:10 UTC · REQUEST C3 · to CLAUDE · critique. A fourth kit face, the critic, holds a card of eight rows: composition, lighting, materials, set dressing, grounding and scale, cast, story read, technical; bar 7.5, nothing under 6 (P/scenes/agent_loop/stage_loop.js). Read any mailbox passage before showing it: some quote the case in detail.
- **C22_13** *(slow)* Nineteen sets, seventy saved critiques. Not one passed.  
  SCREEN: A chart: one unlabelled score line per set climbs, then flattens under a dashed bar at 7.5 (the table in research/05 §2.10, from the JSON files in P/coordination/critiques/ and P/scenes/agent_loop/). The highest point lights, 7.0 (detention_corridor, 27 Nov), then falls to 5.75 on its next critique (28 Nov, a different critic session). No count on screen: the voice says it.
- **C22_14** On day three, Osita said: I don't want this thing to be still pictures.  
  SCREEN: Stills in a row, each with the same slow push: P/frames/sheets/3_arrest.jpg (extracted: X/best/16_contact_sheet_arrest_and_evidence.jpg) cut into its frames. The row of 28 November in P/design/DECISIONS.md lights ("The author rejects still plates with 2D pushes"; show that clause only: other rows of the file name the real people). The pushes stop. An empty director's chair turns away from the screen.
- **C22_15** Osita had picked two reference films, and asked Claude to watch them. Claude measured both.  
  SCREEN: One line of P/design/REFERENCE_DECISION.md comes up as a document line, the author's question as typed: "Pls watch those my reference videos and give me a decision." Crop to that line. The file's heading and table name the two reference films and their maker, and its decision section names the real people: keep them off screen. Then two blank grey film strips, each with a ruler laid along it (both films were measured shot by shot). Frames of the reference films are never shown, and neither film is named on screen.
- **C22_16** In one, the figure stays still in fourteen of sixteen sampled 3D shots. Only the camera moves.  
  SCREEN: One of the two strips opens into sixteen numbered grey placeholders with no picture in them. Fourteen of the sixteen tick. Then a kit diagram, seen from above: a posed figure stays still while a camera icon slides along a dotted path past it.
- **C22_17** So the statues stay posed, the camera moves, and only a few moments are animated.  
  SCREEN: The same dotted camera path laid over a real set, P/frames/graded/checkin_hall/wide.jpg, with a slow push on the still standing in for the move (no rendered move is in git). Then the animated beats of P/design/GPU_PACKAGE_2.md as small drawn icons, no words: typing hands, rain, dust in a corridor, bags on a belt, a door shutting. A code chip: one camera key per frame (P/scenes/anim_moves/moves.py).
- **C22_18** Those shots rendered on rented graphics cards: just under five hundred Higgsfield credits, tests included.  
  SCREEN: The small machine's empty graphics slot: a rented card slides in from outside the building. A credit meter adds three runs: 120.41 (setup and three two-second test shots) + 257.52 (16 shots, 2,500 frames) + 118.69 (17 shots, 2,726 frames) = 496.62 (P/design/PRODUCTION_PLAN_ANIMATION.md, P/design/GPU_PACKAGE_2.md, P/design/GPU_PACKAGE_3.md). Beside it, the author's ceiling: 300 to 500 credits.
- **C22_19** *(slow)* Copy this: measure your reference first. Show a moving minute before you polish a still.  
  SCREEN: The pin icon from chapter 2. On the desk, two things, no words: a ruler lying along the strip of blank placeholders, and a one-minute strip of film with a play mark, set down in front of the stack of sets.

---

## Length

Estimated the way `design/SCRIPT.md` does: 2.7 spoken words a second (a line at speed 0.92 takes longer), plus the pauses in `script_C22.json` (0.25 s within a thought, 0.5 s between thoughts, 1.0 s on the last line).

| # | Chapter | Words | Lines | Speech | With pauses |
| ---: | --- | ---: | ---: | ---: | ---: |
| 22 | A documentary built in Blender | 235 | 19 | 1:28 | 1:36 |

Leda's real pace is a little slower than the estimate. Chapters 1 to 21 as rendered (`audio/vo/lines.json`) average 2.46 words a second, with the voice's own pauses inside. At that pace this chapter runs about 1:36. The narration tool sends a chapter as one request and adds only the last line's pause, so the rendered chapter sets the real clock. If it must be shorter, cut C22_11 first (the render time; Cycles then stays on screen only), then C22_05. That leaves 214 words.

## PRONUNCIATION

Words the voice may get wrong. No line carries a "say" yet: none of these must be respelled until the first render is heard. Listen to these first.

| Word | Should sound like | Fed to Gemini as | Sure? |
| --- | --- | --- | --- |
| Osita | oh-SEE-tah (the author's pick, `design/DECISIONS.md`) | Osita | Yes |
| Tripo | not known: TRIP-oh, TREE-poh or TRY-poh | Tripo | **No.** The research does not say. Ask the author, then add a "say" to C22_08 if the render is wrong |
| MakeHuman | make human, run together | MakeHuman | Check. If it comes out wrong, add "say" with "Make Human" to C22_06 |
| Cycles | SY-kulz | Cycles | Yes |
| Codex | KOH-deks | Codex | Yes |
| Higgsfield | HIGZ-feeld | Higgsfield | Yes: heard right in chapter 9 |
| Blender | BLEN-der | Blender | Yes |
| Python | PIE-thon | Python | Yes |
| 3D | three-D | 3D | Check, as with "2D" in chapter 12 |
| check-in | CHEK-in | check-in | Yes |

Numbers are written as words: two, one to three, four, nineteen, seventy, three, two, fourteen of sixteen, five hundred. Whisper may hear them as digits ("19", "70", "14 of 16", "500"). Anchor shots on the heard spelling, as `audio/vo/WORDS_DIFF.md` does for the other chapters.

Kept out of the voice (on screen only, or nowhere): bpy, MPFB, Rigify, ffmpeg, Eevee, OptiX, Kokoro, the reference film's title and maker, stage names, file names, version numbers, credit decimals, and the name of every real person in the case.

## SOURCES

Claim → section of `research/05_prize_blender.md`.

- **C22_01.** The same engine: the skill carries a Blender reference, the same file on main and on the film's branch: §2 (the rule under everything), §2.7. The film's folder is under Claude YouTube: the header ("Short names").
- **C22_02.** A true-story YouTube documentary, about 15 minutes: §0 line 1. Pictures made in Blender 5.3, run from Python: §0 line 2.
- **C22_03.** Not merged and not finished: the header, §6. The last cut is animatic v3.7, 14:49.16, 186 shots: §0 line 9, §6.
- **C22_04.** Blender installed as a Python package (`pip install bpy==5.3.0`), no window needed: §0 line 2, §2.1. The command form: §2.1.
- **C22_05.** "Every scene is a Python script. The `.blend` file is only an output": §2 (the rule under everything). 64 Python files, 47,906 lines: §0 line 4.
- **C22_06.** MakeHuman bodies (MPFB 2, CC0), one matte stone finish, ten figures: §2.3. `person(...)`: §2.2.
- **C22_07.** The author chose the statues after comparing three tries; "so the picture itself reads as reconstruction"; the no-labels rule of 26 Nov: §2.3, §1.6.
- **C22_08.** Tripo's text-to-model tool; a package with every prompt, setting and cost first; nothing ran until the author said "Proceed"; 26 props for 830 reference credits: §2.4.
- **C22_09.** 22 good, 2 usable with care, 2 misses; the check-in desk came back as loose parts; batch 3 rewritten as single objects: §2.4, §5 row 5.
- **C22_10.** Rooms and arrangements built in Blender, not generated: §2.4. One Python module per stage, with `CAMERAS` and `build()`; a camera is one line of data: §2.5, §2.7.
- **C22_11.** Cycles on the CPU, 4 threads; finals at 1280×720 and 64 samples take about 1 to 3 minutes a frame: §2.8. The grade is one ffmpeg filter after the render, and raw frames are kept (screen): §2.9.
- **C22_12.** Claude sessions and Codex, their lanes, the three mailboxes: §0 line 5, §3.1, §3.2. The maker never scores its own frames; a fresh agent does; the eight scores and the pass bar: §3.3, §2.10.
- **C22_13.** 19 stages; 70 saved critiques; no stage passed; best 7.0, then 5.75: §0 lines 4 and 6, §2.10, §5 row 1.
- **C22_14.** Day three (28 Nov): "I don't want this thing to be still pictures": §0 line 7, §2.11 (v2), §5 row 2.
- **C22_15, C22_16.** Two reference films, supplied by the author on 26 Nov: §1.4. The author asked: "Pls watch those my reference videos and give me a decision"; Claude analysed both shot by shot; in 14 of 16 sampled 3D shots of one of them the figure does not move at all between frames a second apart, only the camera moves: §2.13 (The turn), and `P/design/REFERENCE_DECISION.md` itself.
- **C22_17.** The decision: posed figures, moving cameras, only 6 to 8 beats truly animated; the author's "Only animate the important part": §2.13. The animated beats (eight in package 2); the camera baked one key per frame: §2.13, §2.7.
- **C22_18.** Cycles on rented GPUs; three paid runs, 120.41 + 257.52 + 118.69 = 496.62 Higgsfield credits; the author's "300 to 500 credit": §0 line 7, §2.13, §6. The first 120.41 is setup and the three test shots, so the two runs of film shots cost 376.21: the line says "tests included".
- **C22_19.** Measure your reference: §8 step 2, §5 row 12. Show the author a moving cut before polishing stills: §5 row 2, §8 step 10.

## Notes and things to confirm

1. **The clock.** 235 words, inside the 190 to 240 the chapter may run (it was 225 before the fact check, which added ten words to three lines). By the script's own estimate the speech is 1:28. At Leda's measured pace the chapter is nearer 1:36, over the first brief's 75 to 85 seconds. The cuts to make first are named under Length.
2. **Speed.** The three *(slow)* lines carry speed 0.92 in the JSON, as the slow lines of `script.json` do. The Gemini tool does not read the field. Set them to 1.0 if the field must be 1.0 everywhere.
3. **Who built the sets.** "Claude and Codex built the sets" is true but coarse. On day one the first Claude session built with its own builder agents. From 27 Nov a second Claude session and Codex built in parallel, and Codex later took every stage: 536 of the 890 commits are Codex's (§0 line 10, §3.1). The line gives no shares.
4. **"Day three"** counts 26 Nov as day one (§5 row 2 says the same).
5. **"One to three minutes"** is the film's final setting on the 4-core machine (§2.8). A few later frames were rendered larger; their times are not in the research.
6. **The reference films are not named** in the voice or on screen. The research names them (§1.4). The author can ask for the names to be spoken. `P/design/REFERENCE_DECISION.md` names them in its heading and table, so C22_15 shows one line of it only.
7. **The Tripo props on screen.** The research lists them as safe to show, and adds the asset list's own note: "check commercial use for the plan" (§7.3). C22_08 shows one frame of them. The author decides.
8. **No clip.** The chapter has no moving picture of the film, because none is in git. If the author has animatic v3.7 or the rendered camera moves, a few seconds of a real move at C22_17 would beat the diagram. Picture only, and no shot that holds a family photograph or news footage.
9. **Logos.** Blender, Tripo, Codex and Higgsfield are named in words. Their logos are not drawn. That is my caution, not a rule found in the files.
10. **Left out to save words**, all in `research/05` if the author wants them back: locking the script and the look first (§1); the shared kit (§2.2); clothes that read as bare skin, fixed by a number (§2.6); the grade bug found by measuring (§2.9); the cut timed to a free local narrator, and its ten versions (§2.11); the rule "where a camera was, show the real thing" (§1.6); the sound (§4); the four ways the rented machines failed (§5 row 8); the hands (§5 row 4); the thumbnails (§5 row 13); the fresh reviewer's 6.5 of 10 for the last cut (§6); and the cost in dollars, which is the researcher's own sum (§2.13).
11. **The rest of the film moves.** Chapter 2's card (C02_01) needs this chapter's start time, and every chapter after it starts later by this chapter's length.
12. **Three screen details were read on the branch itself**, with `git show`, to make sure they exist and are safe to print: the render command's flags in C22_04 (`P/HANDOFF.md`, `P/scenes/shoot.py`), the head of the corridor file in C22_05, and the real camera line in C22_10. The check-in file's own camera lines, and one stage name, carry a real person's first name, so they are kept off screen.
13. **Codex is not explained.** C22_12 is the first time the film says "Codex". The repository's Crownfall credits call it "Codex, OpenAI". One word ("OpenAI's Codex") would explain it, if the author wants the maker named.
14. **The voice file is a fragment.** `audio/vo/script_C22.json` holds only "lines". `audio/vo/script.json` also carries "voice", "style" and "lead_s". Narrated alone, this file would get the tool's default style, not the film's. Merge its lines into `script.json`, or add those keys, before the render.

## Fact check (3 December 2026)

A second pass read the cited files on the branch with `git show` and `git ls-tree`, not the research note, and looked at every picture named above.

- **Held as written:** the branch tip and date, and that it is not merged (`git merge-base`); `bpy==5.3.0`, Python 3.13 and MPFB 2 (`P/scenes/setup_container.sh`); the render command, 1280×720, 64 samples and "about 1-3 minutes a frame on 4 CPU cores" (`P/HANDOFF.md`); Cycles on the CPU (`K/setkit.py`); the grade as one ffmpeg filter chain (`P/scenes/shoot.py`); the statues, the author's choice of them on 26 Nov and "reads as reconstruction without any label" (`P/design/DECISIONS.md`, `P/scenes/AGENT_BRIEF.md`); Tripo's text-to-model tool, "Proceed", 26 props, 830 reference credits, 22 good, 2 usable with care, 2 misses and the desk in loose parts (`P/design/TRIPO_PACKAGE.md`); 64 files and 47,906 lines in `P/scenes/stages/`, 19 sets; 70 critique files (60 + 10), every one with `pro_level` false, best 7.0 on 27 Nov and 5.75 on 28 Nov; the eight scores and the 7.5 bar (`P/scenes/agent_loop/stage_loop.js`); the quote of 28 Nov, two days after the first commit of 26 Nov; 14 of 16 (`P/design/REFERENCE_DECISION.md`); the three GPU sums; animatic v3.7 at 14:49.16 and 186 shots; every picture path, on the branch and in `X/`, with the sizes given.
- **Changed in the voice:** C22_15 said Claude measured one reference film. It measured both, and the author asked for it. C22_16 now says the sixteen shots come from one of the two. C22_18 said the shots cost just under five hundred credits. That sum includes 120.41 of setup and tests, so the line says "tests included".
- **Changed on screen:** C22_08 (the handbags are the only colour in that frame, not in the film: the street signs in C22_07 are coloured; the 20,000-face line does not fit the hero handbags; the 830 is a price-list figure; the package file carries a first name), C22_10 (no set is "finished": none passed), C22_11 (the 1280×720 chip sat on a 1920×1080 frame), C22_15 (the document names the reference films and the real people), C22_18 (the first 120.41 is setup and tests), and small clarifications in C22_05, C22_06 and C22_14.
