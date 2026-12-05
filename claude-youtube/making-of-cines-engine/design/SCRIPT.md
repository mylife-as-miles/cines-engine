# How We Make Films with Claude: cines-engine: the narration script

A long-form explainer by Osita Miles (they/them), made with Claude. Narrator: Kokoro `am_michael`. 2,593 spoken words in 227 lines and 21 chapters, after a 12-second cold open with no voice. Chapter plan: `design/OUTLINE.md`. Facts: `research/01`-`04` (the SOURCES list at the end maps each claim to its section).

**How to read it.** Each spoken line has its id (the same id as in `audio/vo/script.json`). *(slow)* marks a line read at speed 0.92. Under each line, SCREEN says what we see; paths are relative to the repository root and say where the real material lives, for the edit. They are not text to print.

**Rules the screen keeps.**

- The screen names, labels and shows numbers; the voice tells. On-screen text never repeats the narration, except where a real screen or document would show those words.
- No source credits, citation tags or file names as captions on screen (the author's standing rule against on-screen labels). Sources go in the video's description.
- Not shown: frames from other films (the Villeneuve and Odyssey study sheets, StillsLab and FrameThrower frames, composition reels), the illustrator-signed style pictures, and The Weight of Heaven's Lyria song and string theme. They are described in words or drawn in the kit as diagrams. Clips of The Weight of Heaven's cut v32 play picture only, because its montages carry the Lyria song.
- Neither the author nor Claude is drawn as a person. The author is an empty director's chair; Claude is the desk, the laptop and the hands of the work.

**Spelling for the voice.** The lines below use real spellings. `script.json` feeds Kokoro the respellings in the PRONUNCIATION list (for example "Vil-nuhv" for Villeneuve); nothing else differs.

---

## 0. Cold open (no voice, about 12 s)

- SCREEN: 0:00-0:03. THE D-WORD at 1:22-1:25 of ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4: Stan gives Chaz the finger without looking up. Its own sound.
- SCREEN: 0:03-0:05. The Weight of Heaven: ai-film/the-weight-of-heaven/out/takes/Q13C_t1.mp4, the gloved hand closing on the stone by the lamp. The take's own sound (lamp hiss, stone on paper).
- SCREEN: 0:05-0:07.5. THE D-WORD at 4:23.6-4:26: "Jesus Christ. That's depressing." Cut on the last word, before cue A enters.
- SCREEN: 0:07.5-0:09. The Weight of Heaven: ai-film/the-weight-of-heaven/out/review/Q14_scene.mp4, the fleet over the plain (a MAGI-2 take). Takes' own sound only.
- SCREEN: 0:09-0:12. THE D-WORD at about 7:18.5-7:21.5: "Why would anyone do that?" "I don't know." (the line lands at 7:20.5). Straight cut into chapter 1.
- SCREEN: Rule for this chapter: no clip of The Weight of Heaven's cut v32 with its music. Cut v32 carries the Lyria song and string theme, whose rights are not checked (ai-film/the-weight-of-heaven/design/SONG.md). Use the raw takes in ai-film/the-weight-of-heaven/out/takes/ or the cut's own effects.

## 1. The hook

*Starts about 0:12 · 90 words · about 0.6 min*

- **C01_01** Two films, one film-maker, and Claude.  
  SCREEN: The two films side by side as posters on the wall of the kit's flat-cartoon studio: The Weight of Heaven (art: ai-film/the-weight-of-heaven/refs/ENV_E01_cathedral.jpg) and THE D-WORD (art: ai-film/d-word/refs/X01_title-art.png).
- **C01_02** Osita Miles wrote both stories.  
  SCREEN: The screenplay's title page (ai-film/the-weight-of-heaven/design/source/The_Weight_of_Heaven_Screenplay_Draft3.pdf, "Written by Osita Miles") slides in.
- **C01_03** Claude wrote the prompts, built the tools, and did the cleaning, mixing and checking.  
  SCREEN: Beside it, the D-Word treatment's logline (ai-film/d-word/design/TREATMENT.md); then a desk of real working files: a prompt (ai-film/d-word/prompts/K05_whats-funny.md), a fix script (ai-film/d-word/tools/fix_k10.py), a mix lane view.
- **C01_04** The first is live action, made in six days.  
  SCREEN: Under the first poster, counters roll up: 36 takes · 489 s of video · about $102 on fal · about 267 Higgsfield credits quoted. (Not "six days": the voice says it.)
- **C01_05** *(slow)* Some scenes work. The film is on hold.  
  SCREEN: The council plays (ai-film/the-weight-of-heaven/out/takes/Q05_t1.mp4, picture only), then a pause icon settles over the frame.
- **C01_06** The second is a cartoon comedy, made in twenty-nine hours.  
  SCREEN: Under the second poster: 14 takes in CapCut on free credits · 174 Higgsfield credits · runs 8:44.
- **C01_07** *(slow)* It's finished.  
  SCREEN: The D-Word's last hold, Stan typing, at 7:26 of ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4.
- **C01_08** Here's the twist.  
  SCREEN: Kit: a desk with a laptop, the film playing on it.
- **C01_09** Claude can't watch a film or hear a song the way you do.  
  SCREEN: On the laptop, the moving film turns into what Claude actually gets: a grid of stills and a flat waveform. No sound icon.
- **C01_10** *(slow)* So we gave it eyes, ears and a handbook.  
  SCREEN: Three things drop onto the desk: a contact sheet of the D-Word (made with .claude/skills/cines-engine/scripts/contact_sheet.py), a pair of headphones marked earshot, and a book marked cines-engine.
- **C01_11** Here's how all three work, and how to build your own.  
  SCREEN: The camera of the drawing pulls back: the desk sits inside a small building with six doors (chapter 3's set).

## 2. What you'll get

*Starts about 0:51 · 47 words · about 0.3 min*

- **C02_01** First, the engine, and a recipe to build one.  
  SCREEN: Chapter card (the times are estimates on the narration clock; recompute them from the rendered narration): 1:10 What cines-engine is; 2:15 Build your own; 3:36 The Weight of Heaven: the story; 4:25 Look and camera; 5:34 References; 6:32 The auteur prompt; 7:31 Generating the takes; 8:27 Edit, grade and sound; 9:15 The D-Word: the story; 10:04 A 2D look, and the references; 11:04 Takes in CapCut; 11:46 The free clean-up; 12:52 Sound for the D-Word; 14:03 The voice experiment; 14:49 How Claude listens and makes sound; 16:04 Skills, agents and reviews; 16:52 Where it falls short; 17:27 Cost, and what we'd keep. The first group (3-4) lights.
- **C02_02** Then the live-action film, from script to the day we stopped.  
  SCREEN: The chapter card: the Weight of Heaven group (5-10) lights.
- **C02_03** Then the cartoon, from script to final mix.  
  SCREEN: The D-Word group (11-16) lights.
- **C02_03b** Then two more kinds of film: a documentary built in Blender, and a game trailer.
  - SCREEN: two more items join the list: a Blender documentary (The Prize That Became a Prison) and a game trailer (Crownfall). Added 3 December at the author's request.
- **C02_04** Then the sound, the reviews, and where it all falls short.  
  SCREEN: Chapters 17-20 light.
- **C02_05** Each step ends with one thing worth copying.  
  SCREEN: A small pin icon (no text) appears beside every chapter: it returns at each chapter's last line.

## 3. What cines-engine is

*Starts about 1:10 · 159 words · about 1.1 min*

- **C03_01** cines-engine is one repository: a single folder, kept in git, that holds every film.  
  SCREEN: The repository drawn as a building. Up its side runs a strip of 1,803 commit ticks, 5 Nov to 3 Dec 2026.
- **C03_02** Inside are six studios, one for each kind of video.  
  SCREEN: Six doors, named as in the root README: Claude Film · Claude Game · Claude YouTube · Motion Graphics · AI Film · Claude Blender.
- **C03_03** Films drawn in code live behind one door. Films made with video models, behind another.  
  SCREEN: The Claude Film door opens on a frame of One Too Many (claude-film/one-too-many/frames/S01_cast.jpg, from origin/main); the AI Film door opens on the D-Word at 0:58 of ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4.
- **C03_04** Each production gets its own folder, built the same way every time.  
  SCREEN: A folder opens: README.md · design/DECISIONS.md · tools/ · audio/ · out/ (greyed: kept out of git). The starter command is typed: python3 .claude/skills/cines-engine/scripts/new_production.py <studio> <slug> "<Title>".
- **C03_05** A decisions file holds every choice the author settles, with its reason, so later sessions start from it.  
  SCREEN: ai-film/d-word/design/DECISIONS.md opens: a two-column table, Decision | Choice. Rows scroll; the row where Stan becomes "Level 9-B Manager" (commit b25eff3e) is lit.
- **C03_06** Each production also lives on its own branch.  
  SCREEN: A branch line leaves main carrying the-weight-of-heaven, twelve and d-word (branch ccr-0244e8fe-7z8rbw).
- **C03_07** When the author says it's finished, it merges into the main line.  
  SCREEN: Merge commits land on main: 730a3bf6 Long Distance · e2109e9f Seven Days of No · 2bbf429d Firstborn.
- **C03_08** Then comes the step that makes it an engine: Claude writes down what that film taught.  
  SCREEN: After each merge, its skill commit: 89b94b8d "what Long Distance taught" · cf8ede1a "what Seven Days of No taught" · ff28a26c "what Firstborn ... taught".
- **C03_09** The handbook is a Claude Code skill.  
  SCREEN: The book opens on its contents: .claude/skills/cines-engine/SKILL.md (73 lines), .claude/skills/cines-engine/references/ (one per studio, plus sound.md, environment.md, research.md, external.md), .claude/skills/cines-engine/scripts/, .claude/skills/cines-engine/assets/ai-film/ (the author's templates).
- **C03_10** Claude loads it for any video job, even if nobody says its name.  
  SCREEN: SKILL.md's description line, lit: "...even if 'skill' or 'cines-engine' is never said".
- **C03_11** To use it, Osita simply asks for a film.  
  SCREEN: The first row of ai-film/d-word/design/DECISIONS.md: the author's brief of 1 Dec, "We will be working on D Word: Employee of Eternity".
- **C03_12** Claude restates the brief, starts the branch and folder, and asks only what it can't decide.  
  SCREEN: The new folder appears inside the AI Film door; a single question card goes to the author.
- **C03_13** *(slow)* Copy this: the handbook only describes finished, accepted work.  
  SCREEN: The book goes back on a shelf beside thumbnails of the merged films (claude-youtube/*/thumbs/thumb_a.jpg on origin/main).

## 4. Build your own

*Starts about 2:15 · 199 words · about 1.4 min*

- **C04_01** Want your own? Here's the recipe.  
  SCREEN: A clipboard with twelve numbered lines, no step titles. Each ticks as it is told and shows only the real file to copy.
- **C04_02** Start with one repository, sorted by kind of video, one folder per production.  
  SCREEN: Step 1 ticks: README.md (root) and the six studio READMEs.
- **C04_03** Write a skill whose description makes it load on any video request.  
  SCREEN: Step 2: .claude/skills/cines-engine/SKILL.md, its front matter and routing table.
- **C04_04** Write one reference per studio, only from finished work, with exact commands.  
  SCREEN: Step 3: .claude/skills/cines-engine/references/claude-film.md (its new-film checklist), .claude/skills/cines-engine/references/sound.md.
- **C04_05** Ship a few small scripts with it.  
  SCREEN: Step 4: .claude/skills/cines-engine/scripts/new_production.py · .claude/skills/cines-engine/scripts/contact_sheet.py · .claude/skills/cines-engine/scripts/canvas_render.js.
- **C04_06** The most useful one turns a video into a single page of frames.  
  SCREEN: contact_sheet.py runs on ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4; the sheet builds tile by tile.
- **C04_07** That's how Claude looks at a film.  
  SCREEN: The finished sheet lands on the desk from chapter 1, next to the headphones.
- **C04_08** Write the way of working down, in order: decide, look, build, check.  
  SCREEN: Step 5: a row of ten icons, no words: brief, decisions, branch, look, build, check, sound, deliver, merge, teach (SKILL.md, The way of working). At look, the Autopilot look board (claude-film/autopilot/frames/BOARD_looks.jpg, origin/main) flashes up.
- **C04_09** Build the picture in code wherever you can.  
  SCREEN: Step 6: claude-film/autopilot/film/FILM.md, the line FILM.renderAt(t).
- **C04_10** Seed every random number, so every frame repeats exactly.  
  SCREEN: Two renders of one frame side by side; a pixel diff shows zero.
- **C04_11** Install the sound tools, so Claude has ears.  
  SCREEN: Step 7: the install lines from .claude/skills/cines-engine/references/sound.md §1 typed in a terminal: earshot, audio.cpp, Soundbox, opus-sound-layer.
- **C04_12** Connect the paid services, and keep every key out of the repository.  
  SCREEN: Step 8: plugs on the studio wall: Higgsfield · Gemini · ElevenLabs · FrameThrower · Google Drive. The keys sit in a locked box outside the building.
- **C04_13** *(slow)* Quote the cost first. Nothing paid runs without the author's go.  
  SCREEN: A quote slip from ai-film/the-weight-of-heaven/prompts/Q15.md ("quoted 62.5" credits) and the author's tap on "Go (Recommended)" (ai-film/the-weight-of-heaven/design/DECISIONS.md).
- **C04_14** Have fresh reviewers judge the work before the author sees it.  
  SCREEN: Steps 9 and 10 tick: a DECISIONS file per production; claude-youtube/seven-days-of-no/design/REVIEW_preview2.md.
- **C04_15** Split big jobs across a team of agents, each owning its own files.  
  SCREEN: Step 11: .claude/skills/cines-engine/references/claude-youtube.md §3, the team note.
- **C04_16** And when a film is done, deliver it, document it, merge it, and teach the skill.  
  SCREEN: Step 12: git show cf8ede1a --stat typed; the skill's files light.
- **C04_17** Claude's machine is small: four cores, about fifteen gigabytes of memory, no graphics card.  
  SCREEN: The machine drawn as a small box with a fan and an empty graphics slot (.claude/skills/cines-engine/references/environment.md). No numbers on screen.
- **C04_18** *(slow)* If you copy one step, copy the last. Every film should make the handbook better.  
  SCREEN: Step 12's tick glows; the book on the shelf gets one page thicker.

## 5. The Weight of Heaven: the story

*Starts about 3:36 · 116 words · about 0.8 min*

- **C05_01** Now the first film, The Weight of Heaven.  
  SCREEN: The Visual Bible's cover (ai-film/the-weight-of-heaven/design/source/The_Weight_of_Heaven_Visual_Bible_v1.pdf) beside the screenplay, third draft, 24 November 2026.
- **C05_02** A floating kingdom is sinking under its own weight.  
  SCREEN: ai-film/the-weight-of-heaven/refs/ENV_E01_cathedral.jpg, slow push; then the underside of the city with its chain, about 2:00 of ai-film/the-weight-of-heaven/out/review/film_v32a_full.mp4 (picture only).
- **C05_03** The admiral sent to save it brings it down instead.  
  SCREEN: The admiral's three-quarter face, cropped from ai-film/the-weight-of-heaven/refs/CHAR_C01_serath.jpg (ai-film/the-weight-of-heaven/refs/crops/).
- **C05_04** Osita wrote the screenplay and the visual bible.  
  SCREEN: Script pages fan out (ai-film/the-weight-of-heaven/design/screenplay.txt).
- **C05_05** Claude broke the script into beats. A beat is one change.  
  SCREEN: ai-film/the-weight-of-heaven/design/BEATS.md as 42 cards pinned in eight rows, one row per movement.
- **C05_06** Then into shots, one paid generation each.  
  SCREEN: ai-film/the-weight-of-heaven/design/SHOTS.md: 26 cards, Q01 to Q26.
- **C05_07** At the bible's pace, the film ran fourteen minutes. Osita cut it to six minutes forty.  
  SCREEN: A timeline bar shrinks: 14:05 and about 140 shots, to 6:40.
- **C05_08** Two paid rounds of one scene, staged just as written, came back wrong.  
  SCREEN: ai-film/the-weight-of-heaven/out/takes/Q08A_t1.mp4 and Q08B_t2.mp4 side by side, dimmed, muted; a price tag: about $10.67.
- **C05_09** Osita's note: remove what is not good.  
  SCREEN: The two takes fold away.
- **C05_10** *(slow)* The screenplay may have them tripping, but remove that.  
  SCREEN: In the script, one action line is struck through in the kit's red pencil.
- **C05_11** *(slow)* Copy this: the screenplay is not law. Cut what won't work on screen before you pay for it.  
  SCREEN: The yard montage cut from those same takes' clips plays briefly (around 2:10-2:20 of ai-film/the-weight-of-heaven/out/review/film_v32a_full.mp4; check the time; picture only, as its music is the Lyria song).

## 6. Look and camera

*Starts about 4:25 · 166 words · about 1.2 min*

- **C06_01** Osita's bible sets the look in four words: light above, heavy below.  
  SCREEN: Split frame: the white cathedral above (ai-film/the-weight-of-heaven/out/takes/Q01_t1.mp4) and the dark valley under the mass below (ai-film/the-weight-of-heaven/refs/relit/ENV_E03_anvil-vale_low-light.jpg). No caption.
- **C06_02** Each accent colour belongs to one thing only.  
  SCREEN: Five swatches, each with its owner: gold #C8A45A collar and cup · seal red #9E2A22 her seal · vale green #5D7A4A Sarn Vale · lamp amber #E0A050 · dusk amber #D98A3D (ai-film/the-weight-of-heaven/design/DECISIONS.md).
- **C06_03** For the camera, Osita chose Denis Villeneuve. For the storytelling, James Cameron.  
  SCREEN: Two empty director's chairs drawn in the kit, one with a small camera icon on its back, one with a small open book. No names (the voice says them) and no frames from their films.
- **C06_04** *(slow)* Borrow the method. Never copy a frame.  
  SCREEN: A film frame-shaped hole stays empty between the chairs.
- **C06_05** From one, a small figure in a huge frame. From the other, real weight.  
  SCREEN: Kit diagrams: a tiny figure in a vast frame; a ship's crane setting a load on a quay (the bible's own Cameron example).
- **C06_06** Osita sent composition reels too. Since then, every shot names one composition.  
  SCREEN: Twelve composition diagrams drawn in the kit (no reel frames): symmetry, leading lines, depth, thirds, negative space, frame in a frame, over the shoulder, silhouette, spiral, diagonal, triangle, radial balance. Then ai-film/the-weight-of-heaven/design/boards/Q14_board.jpg: five shots, one composition each.
- **C06_07** And every shot has a person in it, or a written reason why not.  
  SCREEN: Q14's board: the figure in each panel circled.
- **C06_08** Midway, Osita asked: does this pass for a Villeneuve film?  
  SCREEN: The hall scene plays (about 3:00-3:30 of ai-film/the-weight-of-heaven/out/review/film_v32a_full.mp4, picture only).
- **C06_09** Three independent critics compared it with about two hundred and forty of his frames.  
  SCREEN: Three critic cards (light · frame · cut) from ai-film/the-weight-of-heaven/edit/reviews/hall_v22_critics.md, each with its scores out of 10: hall 4.5 / 5 / 4.5, yard 5 / 4 / 3.5. The reference frames are shown only as grey placeholders.
- **C06_10** *(slow)* All three said no.  
  SCREEN: Three thumbs down drawn on the cards.
- **C06_11** Their rules became the standard: one light plan per scene, and nobody looks into the lens.  
  SCREEN: Kit diagram: one light source per set; an eye-line arrow that never meets the lens.
- **C06_12** At the very end, Claude designed a wide: square on, centred, balanced.  
  SCREEN: ai-film/the-weight-of-heaven/out/takes/Q15A_t1.mp4 plays at speed: the great wheel square on, people in a row along the bottom.
- **C06_13** It passed every measurement.  
  SCREEN: Green ticks pop up beside the frame: camera still, prop steady, actions on time.
- **C06_14** *(slow)* Osita said it looked like a toy.  
  SCREEN: The ticks fall off. The frame shrinks onto a tabletop, like a model.
- **C06_15** Nothing stood in front of anything.  
  SCREEN: A plan view of that wide: camera far back, wheel centred, nothing in the foreground.
- **C06_16** *(slow)* Copy this: depth before symmetry. A foreground, an angle, a person near the lens.  
  SCREEN: The plan view redrawn: a shoulder near the lens, the camera angled, the wheel off centre.

## 7. References

*Starts about 5:34 · 141 words · about 1.0 min*

- **C07_01** Osita's order: references before video, and places before people.  
  SCREEN: A corkboard fills with the 64 locked references from ai-film/the-weight-of-heaven/refs/, grouped: 13 locations, 20 props, 6 ships and kingdoms, 12 character sheets, 7 supporting, 6 crowds.
- **C07_02** Locations took five rounds. Later rounds kept the winners attached, so every place agrees.  
  SCREEN: The location contact boards flip, round 2 to 5 (ai-film/the-weight-of-heaven/out/BOARD_locations_round2.jpg ... round5.jpg); the kept ones pin to the cork. Round 1 was the author's own generation.
- **C07_03** There are no actors. So each character was first cast as an original person, in one still.  
  SCREEN: A casting still, then ai-film/the-weight-of-heaven/refs/CHAR_C01_serath.jpg: three panels on mid-grey.
- **C07_04** Once Osita approved the face, it became a sheet.  
  SCREEN: The other sheets slide in behind it (ai-film/the-weight-of-heaven/refs/CHAR_C02_karst.jpg ...).
- **C07_05** One candidate per image: Osita's rule, after Claude made a batch in pairs.  
  SCREEN: A pair of prop candidates; one fades out (ai-film/the-weight-of-heaven/refs/candidates/).
- **C07_06** A take gets at most eight images, in a stated order.  
  SCREEN: ai-film/the-weight-of-heaven/design/boards/Q01_refs.jpg: eight images in @Image order.
- **C07_07** And the model takes its light from the picture you attach.  
  SCREEN: The flat green valley reference (ai-film/the-weight-of-heaven/refs/ENV_E03_anvil-vale.jpg).
- **C07_08** A flat green reference gave a flat green shot. So Claude relit references first, for free.  
  SCREEN: ai-film/the-weight-of-heaven/design/boards/Q03A_v2_light_before_after.jpg.
- **C07_09** For study, Claude read StillsLab, a library of film stills.  
  SCREEN: A drawn library shelf of blank frames. No StillsLab frames are shown.
- **C07_10** Its terms forbid bulk copying, so none of its frames went into the repository.  
  SCREEN: A padlock closes on the shelf.
- **C07_11** *(slow)* Copy this: whatever you attach comes back. Crop each reference to the one thing the shot needs.  
  SCREEN: A prop sheet with printed labels (ai-film/the-weight-of-heaven/refs/PROP_P01_marriage-bell.jpg) is cropped to one view, the labels falling away (ai-film/the-weight-of-heaven/refs/crops/).

## 8. The auteur prompt

*Starts about 6:32 · 145 words · about 1.0 min*

- **C08_01** Every take is driven by Osita's own template: the auteur video prompt.  
  SCREEN: .claude/skills/cines-engine/assets/ai-film/auteur-video-prompt.md opens. Its sixteen headings light one by one as the next lines play.
- **C08_02** Its first rule: no generic prose. Every line names this film's own things.  
  SCREEN: The template's header rule, lit ("Never generic prompt prose...").
- **C08_03** It opens with what the scene does.  
  SCREEN: SCENE INTENT lights.
- **C08_04** Then locks: who each person is, what they wear, where everything stands.  
  SCREEN: GLOBAL LOCKS lights.
- **C08_05** Each speaker's voice is one fixed paragraph, pasted unchanged into every prompt.  
  SCREEN: VOICE DNA (immutable) lights; the admiral's paragraph from ai-film/the-weight-of-heaven/prompts/sent/Q11_v2.txt is shown.
- **C08_06** Then every shot, second by second, down to how it ends.  
  SCREEN: SHOT-BY-SHOT BREAKDOWN lights with its tags: [TIME] [CAM] [BLOCK] [ACT] [DIALOGUE] [SFX] [STATE OUT]; then PHYSICS, AUDIO and CONTINUITY LOCKS and GENERATION PRIORITY ORDER.
- **C08_07** And last, the feeling the take must leave behind.  
  SCREEN: FINAL STATE lights.
- **C08_08** Here's one as sent: a gloved hand lifts a stone off a sheet of paper.  
  SCREEN: ai-film/the-weight-of-heaven/prompts/sent/Q13C_v2.txt scrolls in a terminal window; ai-film/the-weight-of-heaven/out/takes/Q13C_t1.mp4 plays beside it.
- **C08_09** One image, five seconds. It came back right first time.  
  SCREEN: The take plays through to its last frame: the sheet, the dust, the lamp.
- **C08_10** But look at its last section. It describes a picture, not a feeling.  
  SCREEN: The FINAL STATE section of Q13C_v2.txt, enlarged.
- **C08_11** That drift ran for thirty prompts.  
  SCREEN: A stack of prompt files (ai-film/the-weight-of-heaven/prompts/sent/, 41 as sent) riffles from Q05 on; each FINAL STATE flashes.
- **C08_12** *(slow)* Then Osita pasted the template back and asked: are you still using my prompt?  
  SCREEN: The template file drops back onto the desk.
- **C08_13** *(slow)* Copy this: check every prompt against the template, section by section.  
  SCREEN: Prompt and template side by side; the sixteen headings tick down both.

## 9. Generating the takes

*Starts about 7:31 · 134 words · about 0.9 min*

- **C09_01** *(slow)* Nothing is generated before Osita has seen it.  
  SCREEN: A sealed envelope on the desk, waiting.
- **C09_02** Claude builds a package: storyboard, images in order, exact prompt, settings and price.  
  SCREEN: The envelope opens: ai-film/the-weight-of-heaven/out/review/Q14_animatic.mp4 playing, ai-film/the-weight-of-heaven/design/boards/Q14_board.jpg, the prompt file, and the cost lines from ai-film/the-weight-of-heaven/prompts/Q14.md.
- **C09_03** An independent reviewer reads it cold. Then Osita says go, or doesn't.  
  SCREEN: A reviewer card with notes (a prompt review from ai-film/the-weight-of-heaven/edit/reviews/); then the author's tap on "Go, 10 s (Recommended)".
- **C09_04** One take each, at draft size. Osita ruled out paying for the top resolution.  
  SCREEN: Two frame outlines: 992 × 432 (the drafts) inside a larger one, which is greyed.
- **C09_05** The early takes ran on Seedance, paid by the second: about twenty-two cents.  
  SCREEN: Takes as film strips filling a reel; a price meter labelled fal ticks up.
- **C09_06** *(slow)* Then, mid-film, the account answered: exhausted balance.  
  SCREEN: fal's refusal in a terminal (29 Nov); the meter stops.
- **C09_07** Osita moved the work to Higgsfield, and asked to try a model called MAGI-2.  
  SCREEN: A Higgsfield plug goes into the wall; the meter now counts credits.
- **C09_08** It animates a still you've approved, and gives about twice the movement asked.  
  SCREEN: A Q14 still, then its MAGI-2 take from ai-film/the-weight-of-heaven/out/review/Q14_scene.mp4 (gunports opening).
- **C09_09** One early take had a rough block-out video attached. The model copied its flat, centred frames.  
  SCREEN: ai-film/the-weight-of-heaven/out/review/Q03A_t1_vs_previs.jpg: block-out frames above, the take below.
- **C09_10** *(slow)* Osita: it's not cinematic. Only use image references.  
  SCREEN: The block-out video (ai-film/the-weight-of-heaven/refs/blockout/Q02A_blockout.mp4) is dragged to the bin.
- **C09_11** *(slow)* Copy this: try anything new alone, in a short take, before paying for the whole scene.  
  SCREEN: Two price tags: the hand alone, 5 s, $1.10 · inside the scene's take, $4.63.

## 10. Edit, grade and sound

*Starts about 8:27 · 117 words · about 0.8 min*

- **C10_01** Every cut is a script and an edit list, so any version can be rebuilt.  
  SCREEN: Cut versions stacked like cards, I_bell v1 to film v32 (ai-film/the-weight-of-heaven/edit/film_vNN.md); a cut script (ai-film/the-weight-of-heaven/tools/combine_film_v32.py) open beside them.
- **C10_02** Many fixes were free: a stray man painted out, a frozen cloud made to drift.  
  SCREEN: ai-film/the-weight-of-heaven/out/review/cloud_test_before.mp4 and cloud_test_after.mp4 side by side.
- **C10_03** The grade is three looks, built in code. No other film's frames were matched.  
  SCREEN: ai-film/the-weight-of-heaven/grade/look_board.jpg: five shots across source, matched, Orison White, Bell Iron, Illuminated Vellum.
- **C10_04** The video model's own sound is only a guide.  
  SCREEN: A take's waveform greys out.
- **C10_05** Osita asked for effects made locally, with Stable Audio.  
  SCREEN: The 25 effects of cut v9 (ai-film/the-weight-of-heaven/audio/sfx/v9/) drop in as coloured waveforms.
- **C10_06** Claude made twenty-five, and checked them with an ear model.  
  SCREEN: One verdict typed: the gunport lid, "a heavy wooden hatch or door thudding open", 82 % (ai-film/the-weight-of-heaven/edit/film_v32.md).
- **C10_07** Its Lyria song and string theme aren't cleared, so you won't hear them here.  
  SCREEN: Silence. A drawn record sleeve with no sound (ai-film/the-weight-of-heaven/design/SONG.md, ai-film/the-weight-of-heaven/design/SCORE.md).
- **C10_08** Then the toy wide came back, and Osita paused the film.  
  SCREEN: ai-film/the-weight-of-heaven/out/review/film_so_far_with_Q15.mp4 runs to its end on the Q15 wide; a progress bar shows the cut at 5:15 of a planned 6:40.
- **C10_09** *(slow)* Osita said we'd continue it later. It waits at cut thirty-two.  
  SCREEN: The reel goes into a can on the shelf.
- **C10_10** *(slow)* Copy this: edit before you pay for another take.  
  SCREEN: The cloud before/after again, small.

## 11. The D-Word: the story

*Starts about 9:15 · 117 words · about 0.8 min*

- **C11_01** The second film, The D-Word. Hell is an office, and nobody on Earth is dying.  
  SCREEN: The floor as the announcer speaks, 1:45.7-2:00 of ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4 (its sound low under the voice).
- **C11_02** So the work stops, and Stan, the manager, finds out everyone has a life except him.  
  SCREEN: 4:45 (Karen into the elevator on her phone), then 5:05 (Stan's empty personal calendar).
- **C11_03** Osita wrote the treatment and the screenplay, and sent the sheets.  
  SCREEN: ai-film/d-word/design/TREATMENT.md beside ai-film/d-word/refs/C00_lineup.png.
- **C11_04** The treatment's aim: laugh at Stan before understanding him.  
  SCREEN: 2:42-2:46: Stan's forced laugh, Chaz and Ron frozen.
- **C11_05** And Hell stays bright. Stan is lonely in a world still having fun.  
  SCREEN: 5:50-5:58: "We got noodles." "Fascinating."
- **C11_06** On day one, Osita made Stan the boss.  
  SCREEN: ai-film/d-word/design/DECISIONS.md: the row "Level 9-B Manager".
- **C11_07** *(slow)* Osita's reason: he has authority, but he has no life.  
  SCREEN: Stan's corner with its STAN / MANAGER nameplate (ai-film/d-word/refs/E06_stans-corner.png).
- **C11_08** A line Claude proposes stays marked proposed until Osita says yes.  
  SCREEN: ai-film/d-word/design/VOICE_BIBLE.md: line cards L01 to L62 fan out. A card marked (proposed) waits; a second card gets the author's "Yes" (L47, commit 9b00f3ee).
- **C11_09** Four never got a yes, so that scene plays as wordless chatter.  
  SCREEN: Take 1's wordless chatter (inside 0:30-0:56 of ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4; find the spot with ai-film/d-word/out/checks/K01_chatter_before_after.mp4).
- **C11_10** *(slow)* Copy this: for every proposed line, write what happens if it's refused.  
  SCREEN: ai-film/d-word/prompts/K05_whats-funny.md, the list "Choices of mine, for the author to overrule".

## 12. A 2D look, and the references

*Starts about 10:04 · 149 words · about 1.0 min*

- **C12_01** This film is drawn, not shot: 2D cel animation.  
  SCREEN: 0:05-0:09 of ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4: Stan chewing a pen in the intro.
- **C12_02** Osita stopped Claude early: no camera words. This is not 3D.  
  SCREEN: A camera icon on the desk is swapped for an animator's light box.
- **C12_03** So Claude rewrote the template in an animator's words. Same sections, same order.  
  SCREEN: .claude/skills/cines-engine/assets/ai-film/auteur-video-prompt.md and auteur-video-prompt-2d.md side by side; headings swap across: MOVIE COLOR to COLOUR KEY, Camera package to Layout and timing, [CAM] to [LAYOUT], PHYSICS LOCKS to ANIMATION LOCKS.
- **C12_04** A shot is described by what fills the frame, not by a lens.  
  SCREEN: Take 5, cut 2: "Stan from the waist up at the left..." over its frame (ai-film/d-word/out/takes/K05_cel.mp4 at about 4 s; cut 2 in the prompt, check the frame).
- **C12_05** One painted light plan for the whole film: cream ceiling light, lava glowing behind the windows.  
  SCREEN: ai-film/d-word/refs/E01_open-office.png with its light sources ringed in the kit's style.
- **C12_06** For study, Claude looked through nearly three thousand frames in StillsLab.  
  SCREEN: ai-film/d-word/design/REFERENCES_STILLSLAB.md scrolls: titles and counts (Paperman 58, Fantastic Mr. Fox 263, Into the Spider-Verse 385, Across the Spider-Verse 478, Totoro 244, Perfect Blue 88, Arcane 890 of 1,825, Your Name 359). No frames shown.
- **C12_07** Each pick says what it's for: a grin held too long, for Stan's forced laugh.  
  SCREEN: The note "Fantastic Mr. Fox frame 17, a wide toothy grin held" beside the D-Word's own frame at 2:44.
- **C12_08** Osita also connected FrameThrower, or, in their words, the flame throwers.  
  SCREEN: ai-film/d-word/design/REFERENCES_FRAMETHROWER.md: the titles it found. No frames shown.
- **C12_09** It found an anime where Hell is a bureaucracy.  
  SCREEN: The title Hozuki's Coolheadedness, lit in that list.
- **C12_10** None of these is ever attached. Only the film's own pictures go to the model.  
  SCREEN: Take 5's package: the table "Inspiration for each cut (study only, never attached)", then its seven attached images.
- **C12_11** And once the model has drawn a place, its last frame becomes the next take's reference.  
  SCREEN: ai-film/d-word/out/frames/K09_last_frame.png slides onto the board and becomes ai-film/d-word/refs/E07_stans-corner.png, the watermark gone.
- **C12_12** *(slow)* Copy this: match what was drawn, not what was planned.  
  SCREEN: E06 (the author's sheet) and E07 (the film's frame) side by side; E07 stays on the board.

## 13. Takes in CapCut

*Starts about 11:04 · 102 words · about 0.7 min*

- **C13_01** Who pressed the button? For the story takes, Osita did.  
  SCREEN: Fourteen thumbnails, K01 to K14 (ai-film/d-word/out/takes/K01_capcut_take1.mp4 ...).
- **C13_02** All fourteen were made in CapCut, on its free credits, from Claude's packages.  
  SCREEN: A package goes out; a file comes back: 1280 × 720, 24 fps, 30.04 s.
- **C13_03** Each take is one thirty-second generation with its own cuts inside, so a scene plays whole.  
  SCREEN: Take 5's 30 s strip with its ten cuts marked.
- **C13_04** A package holds the dialogue, word for word, and the images in their numbered order.  
  SCREEN: ai-film/d-word/prompts/K05_whats-funny.md opens: the dialogue list, then C01, C03, C02, C08, E03, P01, P05 laid out as @Image 1 to 7.
- **C13_05** It lists Claude's choices for Osita to overrule, and names every earlier fault.  
  SCREEN: The sections "Choices of mine..." and "What CapCut got wrong before, named in the prompt".
- **C13_06** It even flags what a content filter might refuse.  
  SCREEN: The filter-risk note (strong language, the finger).
- **C13_07** In take five, all eight lines came back word for word, in order, once each.  
  SCREEN: 2:44-2:56 of ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4 plays with its sound, ending on Stan's last line.
- **C13_08** *(slow)* Copy this: write the last take's mistakes into the next prompt.  
  SCREEN: A fault note moves from one take log into the next prompt's [NEGATIVE] list.

## 14. The free clean-up

*Starts about 11:46 · 163 words · about 1.1 min*

- **C14_01** Every take came back with faults. Most were fixed for free, in code.  
  SCREEN: ai-film/d-word/tools/: 36 Python tools listed, 13 of them fix_*.py, 9,417 lines.
- **C14_02** First, the watermark in the corner.  
  SCREEN: The top-left corner of ai-film/d-word/out/takes/K09_capcut_take1.mp4, enlarged.
- **C14_03** Filling it in smeared nearby lines.  
  SCREEN: A smudge across Stan's collar after the fill (ai-film/d-word/tools/remove_watermark.py).
- **C14_04** So Claude worked out how the see-through mark was blended, and took it back out.  
  SCREEN: The sum drawn: seen = picture × (1 − a) + white × a; then the clean collar (ai-film/d-word/tools/clean_mark.py).
- **C14_05** Then the cel pass. Osita asked for it to feel more hand-drawn.  
  SCREEN: ai-film/d-word/out/tests/T01_compare_side_by_side.mp4: the raw take left, the cel pass right.
- **C14_06** Each drawing is held two frames, like hand animation, and every line is inked again.  
  SCREEN: A strip of frames, pairs bracketed; the lines redrawn in one dark brown (ai-film/d-word/tools/cel_look.py).
- **C14_07** Flattening the shading afterwards broke faces and turned eye whites blue.  
  SCREEN: Drawn in the kit (no frame was kept): a face breaking into patches, the eye whites tinted blue (ai-film/d-word/tools/toon_shade.py notes).
- **C14_08** The flat look has to be in the drawing the model is given.  
  SCREEN: Back to the model sheet ai-film/d-word/refs/C01_stan_sheet.png.
- **C14_09** Then the faults, with a fix script for most takes.  
  SCREEN: Before/after pairs at the same instant: K04 at 2.0 s, Stan cheering, then typing (ai-film/d-word/out/takes/K04_capcut_take1.mp4, K04_cel_v3.mp4).
- **C14_10** A character drawn twice. Stan mixed with Gary. A countdown counting up.  
  SCREEN: K03 at 18.0 s: double Karen and the Stan-Gary mix, then the redraw (ai-film/d-word/out/takes/K03_capcut_take1.mp4, K03_cel.mp4); the SOUL INTAKE counter, then K03_counter.mp4 rolling down to 000.
- **C14_11** Stan's name typed wrong. Karen dissolving as she walks out.  
  SCREEN: K11 at 15.65 s, "Stanni" then "Stan"; K08 frames 682-687, Karen fading legs first, then K08_cel_v2.mp4.
- **C14_12** Each take was checked cut by cut: every character against its sheet, every word by Whisper.  
  SCREEN: A take log from ai-film/d-word/prompts/K08 (its package file), with its "what the first check missed" list.
- **C14_13** Only where code couldn't fix it did Claude pay, after Osita said go.  
  SCREEN: The two take-3 wides redrawn on MAGI-2 (ai-film/d-word/out/takes/K03_magi_wide1.mp4, K03_magi_wide2.mp4); a ledger: take 2 redraws 45 credits, take 3 wides 31.5.
- **C14_14** *(slow)* Copy this: free first. Pay only for what free can't do.  
  SCREEN: The before/after pairs shrink into a grid.

## 15. Sound for the D-Word

*Starts about 12:52 · 175 words · about 1.2 min*

- **C15_01** For the intro, Osita asked for a new song from Google's Lyria.  
  SCREEN: ai-film/d-word/prompts/I00_intro.md: the lyrics page.
- **C15_02** After Osita approved the lyrics, one request, about eight cents, made big-band swing.  
  SCREEN: 0:00-0:14 of ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4 plays under the voice: the intro with its song.
- **C15_03** The singer also sang Claude's stage direction, group shout. That bar was cut.  
  SCREEN: A lyric sheet with "Group shout!" in its margin; scissors take one bar out of the song's waveform.
- **C15_04** The stings after each joke were written as notes in Python, then played through a free synthesizer.  
  SCREEN: A piano roll of the button and wah-wah stings (MIDI from ai-film/d-word/audio/stings/src/make_stings_midi.py), in E-flat at 120 BPM; ai-film/d-word/out/checks/D-WORD_stings_listen.mp3 plays.
- **C15_05** A sting starts after the last word, never on it.  
  SCREEN: Two lanes at 2:55.6-2:59 of ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4: the line, then the muted-trumpet sting at 2:58.4.
- **C15_06** Some jokes get none. The silence is the joke.  
  SCREEN: 2:18-2:30: the silence, Stan's eyes closed, the clock.
- **C15_07** The score uses the method of Osita's earlier film, Twelve.  
  SCREEN: TWELVE's score tool, ai-film/twelve/tools/score_render.py, and its sound bank.
- **C15_08** Notes are written in code, then played on free sampled instruments.  
  SCREEN: ai-film/d-word/tools/score_compose.py's note list; ai-film/twelve/tools/score_render.py; the bank: Salamander piano, VSCO-2-CE cellos, VSO2 contrabass.
- **C15_09** The tune is the song's hook, slowed right down, in a minor key.  
  SCREEN: The hook on two staves: as sung at 120 BPM, then in C minor at 64.
- **C15_10** It enters when Stan starts to be lonely, on solo piano. No swells.  
  SCREEN: 4:23.6-4:32 of ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4: "That's depressing.", then cue A enters (ai-film/d-word/out/checks/D-WORD_score_cueA.mp3).
- **C15_11** On the first final mix, Osita said the effects buried the music.  
  SCREEN: The mix as lanes (dialogue, takes' own sound, music, stings) from final v1: the takes' lane is tall.
- **C15_12** So Claude lowered the takes' own sound between lines, kept every line full, and let the music lead.  
  SCREEN: ai-film/d-word/tools/shape_bed.py: the takes' lane dips 14 dB between lines, from "That's depressing" to the alarm; the dialogue lane stays full height.
- **C15_13** The announcer was made to sound like office speakers, for free.  
  SCREEN: 1:45.7 of ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4, the PA line; a spectrum narrows to a small speaker's band (ai-film/d-word/tools/pa_voice.py).
- **C15_14** *(slow)* Copy this: let the music lead the feeling, but never lose a word.  
  SCREEN: The lanes settle; the music lane rises under the lonely stretch.

## 16. The voice experiment

*Starts about 14:03 · 109 words · about 0.8 min*

- **C16_01** Each CapCut take invents its own voices, so Stan could sound different from scene to scene.  
  SCREEN: Two Stan lines from different takes, their waveforms side by side.
- **C16_02** Osita asked to fix it with Higgsfield's Seed Audio, and approved twenty credits.  
  SCREEN: The Higgsfield balance before the run: 858.84 credits (ai-film/d-word/audio/voices/REVOICE.md).
- **C16_03** Osita picked one reference voice per character.  
  SCREEN: ai-film/d-word/audio/voices/ref_*.wav as seven waveforms, one per character, each tagged with its take.
- **C16_04** Claude split each take into voice and room, and had forty-two lines spoken again.  
  SCREEN: A take's sound splits into two stems, voice and background (ai-film/d-word/audio/voices/SEPARATION.md); 42 line cards relight.
- **C16_05** Every measurement said it worked: every word right, every voice closer to its reference.  
  SCREEN: Two meters: words read 42 of 42; speaker match, median 0.86 to 0.90.
- **C16_06** *(slow)* Nobody had listened.  
  SCREEN: The meters hold. Silence.
- **C16_07** *(slow)* Osita did. The new voices were bad, they said. They preferred the old.  
  SCREEN: ai-film/d-word/out/cuts/D-WORD_voices_before_after.mp4: one pair, old then new.
- **C16_08** The film went back to its own voices, and kept every picture fix.  
  SCREEN: Final v4 at 7:16-7:21 of ai-film/d-word/out/cuts/D-WORD_final_v4_old-voices.mp4: "Has anyone ever retired from here?" ... "I don't know."
- **C16_09** *(slow)* Copy this: send one test line, beside the old one, before you pay for the rest.  
  SCREEN: Two small speaker icons, old and new, side by side, and a waiting go card.

## 17. How Claude listens and makes sound

*Starts about 14:49 · 183 words · about 1.2 min*

- **C17_01** Mostly, Claude listens with earshot: free ear models that run on an ordinary processor.  
  SCREEN: A terminal: earshot doctor --load. The headphones from chapter 1 plug into the laptop.
- **C17_02** Ask it if a sound is a car door closing, and it gives a verdict.  
  SCREEN: earshot match car_door_close.wav "a car door closing" → strong (z +4.1) (claude-film/autopilot/audio/gen/check.json).
- **C17_03** It ranks several takes, and finds the best window in a long one.  
  SCREEN: earshot rank (claude-film/autopilot/audio/vo/refrain_v2.json); earshot find, a window at 4.23 s (claude-film/one-too-many/audio/score/windows.json).
- **C17_04** Bells for a game film were heard as a doorbell, until a deeper prompt passed.  
  SCREEN: Six bell takes for the House Ealdholt opening (claude-game/crownfall-ealdholt-opening): five flagged, the sixth, "deep, low toll", passes.
- **C17_05** Effects come from Stable Audio, run locally on the processor, for free.  
  SCREEN: The audiocpp_cli line from .claude/skills/cines-engine/references/sound.md §3 typed; a prompt with its seed (claude-film/autopilot/audio/gen_plan.json, origin/main).
- **C17_06** Describe the texture, the source and the space.  
  SCREEN: Three words light in the prompt: a texture, a source, a space.
- **C17_07** Never ask it for no music. It doesn't hear the no.  
  SCREEN: A prompt line with a negative in it; a music note sneaks into the waveform.
- **C17_08** Tiny clicks and latches come from free recordings instead.  
  SCREEN: A drawer of CC0 recordings (opus-sound-layer's library) opens.
- **C17_09** Score and songs can come from Google's Lyria, about eight cents a cue.  
  SCREEN: A Lyria request typed (the prompt shape in .claude/skills/cines-engine/references/sound.md §7).
- **C17_10** It comes back in any key, so Claude measures it and shifts it.  
  SCREEN: A key meter: the take's key, a shift of a few semitones, the series key, E-flat.
- **C17_11** Voices come from Gemini, reading this to you now, or Kokoro, or ElevenLabs.  
  SCREEN: Three lanes: this video's own narration (Gemini, Leda) live, then a Kokoro waveform and an ElevenLabs waveform (tools/media/d.sh). Not labelled as any one film's audition.
- **C17_12** A separator splits voice from music. Whisper times every word.  
  SCREEN: Demucs stems; a word-times strip (claude-youtube/i-told-one-person/audio/vo/words.json) with each word on the clock.
- **C17_13** And every mix is measured: louder for YouTube, quieter for film.  
  SCREEN: Two loudness meters: −14 LUFS (YouTube) and −18 LUFS (film masters).
- **C17_14** Its limits: it calls synthetic voices robotic, and misses quiet music under loud sound.  
  SCREEN: An earshot verdict "robotic" on a TTS line; a quiet piano line hidden under a loud bed.
- **C17_15** *(slow)* So the handbook's rule is plain: Claude measures. The author's ears decide.  
  SCREEN: The headphones go from the laptop to an empty director's chair.

## 18. Skills, agents and reviews

*Starts about 16:04 · 118 words · about 0.8 min*

- **C18_01** The handbook has changed twenty times since it was born.  
  SCREEN: The skill's history as dated commits, ddc72309 (19 Nov) to 678fd0e4 (1 Dec).
- **C18_02** Big jobs go to a team of agents, each owning its own files.  
  SCREEN: Agent cards around a table: characters · sets · engine · sound · packaging · thumbnails; one team note pinned.
- **C18_03** One orchestrator passes messages, saves snapshots, and runs the reviews.  
  SCREEN: Snapshot commits: 9d9d2ea9, 233c8497.
- **C18_04** Reviewers are fresh agents who have never seen the work.  
  SCREEN: A new reviewer card, blank.
- **C18_05** They see the picture alone first, score a fixed list, and name five fixes at most.  
  SCREEN: Rubric rows: Hook, Clarity, Staging, Acting, Motion, Look fidelity, Text legibility, Sound, Ending. Pass bar 7.5, nothing under 6.
- **C18_06** The lower score counts.  
  SCREEN: Two reviewer scores; the lower one is circled.
- **C18_07** Seven Days of No, the first explainer in the series, failed three rounds.  
  SCREEN: claude-youtube/seven-days-of-no/design/REVIEW_preview2.md: 7.2 · 7.0 · 7.4 against the 7.5 bar.
- **C18_08** It shipped with its gaps said plainly, and Osita signed it off.  
  SCREEN: Its thumbnail (claude-youtube/seven-days-of-no/thumbs/thumb_a.jpg, origin/main) goes up on the shelf.
- **C18_09** Between sessions, Claude keeps short notes of Osita's rules, like: the screenplay is not law.  
  SCREEN: A small notebook on the desk; its pages are blank lines (no text shown).
- **C18_10** *(slow)* Copy this: when two rounds stop improving, stop, and tell the author what's still short.  
  SCREEN: Two flat score lines on a chart; a note card goes to the director's chair.

## 19. Where it falls short

*Starts about 16:52 · 86 words · about 0.6 min*

- **C19_01** So where does it fall short?  
  SCREEN: The studio dims.
- **C19_02** Claude can't watch or listen the way you do. It measures.  
  SCREEN: The contact sheet and the flat waveform from chapter 1.
- **C19_03** The new voices measured better and sounded worse. The toy wide passed every number.  
  SCREEN: The before/after voice reel's waveform; the Q15 wide, small (ai-film/the-weight-of-heaven/out/takes/Q15A_t1.mp4).
- **C19_04** Paid takes went wrong. Two rounds of one scene, about ten dollars, were both refused.  
  SCREEN: The Q08 takes, dimmed.
- **C19_05** The money ran out mid-film, and a Gemini key hit its monthly cap.  
  SCREEN: fal's refusal; an empty meter.
- **C19_06** The handbook has drifted apart across branches.  
  SCREEN: Four copies of the book on four branches, each a different thickness (main, the AI-film branch, Oren's, the Dawn Hunt branch).
- **C19_07** Two hundred and seventy-four lessons from The Weight of Heaven aren't in it yet.  
  SCREEN: ai-film/the-weight-of-heaven/LESSONS.md scrolling fast, outside the book.
- **C19_08** *(slow)* And that film is on hold.  
  SCREEN: The film can on the shelf from chapter 10.

## 20. Cost, and what we'd keep

*Starts about 17:27 · 66 words · about 0.5 min*

- **C20_01** What did it all cost?  
  SCREEN: Two receipts print.
- **C20_02** The Weight of Heaven: about a hundred and two dollars of generation, plus Higgsfield credits.  
  SCREEN: Receipt 1: fal about $102.45 (references about $10.89, video the rest) · Gemini: two Lyria pieces, listed $0.08 each, plus checks · Higgsfield about 267 credits quoted · six days · on hold.
- **C20_03** The D-Word: free CapCut credits, Higgsfield credits for the intro, redraws and voices, and eight cents of music.  
  SCREEN: Receipt 2: CapCut, free credits · Higgsfield 174.26 credits (test 20, intro 50, title card 10, take 2 redraws 45, take 3 wides 31.5, re-voicing 17.76) · Lyria about $0.08 · 29 hours.
- **C20_04** What we'd keep: nothing paid without a go.  
  SCREEN: Five drawn icons appear one by one, no words: a go card,
- **C20_05** Image references only. Free fixes first.  
  SCREEN: a picture with a paperclip, a code bracket,
- **C20_06** The author's ear has the last word.  
  SCREEN: the headphones on the director's chair,
- **C20_07** *(slow)* And after every film, teach the handbook.  
  SCREEN: and the book, one page thicker.

## 21. End card

*Starts about 17:55 · 11 words · about 0.2 min*

- **C21_01** Osita tells the stories. Claude keeps the handbook. Thanks for watching.  
  SCREEN: End card: the title and "a film by Osita Miles", held about 8 s past the last word, with room for YouTube's end-screen elements.

---

## Length

Estimates at 2.7 spoken words a second (a line at speed 0.92 takes longer), plus the pauses in `script.json` (0.25 s within a thought, 0.5 s between thoughts, 1.0 s at chapter ends). The cold open is 12 s; the end card holds about 8 s after the last word.

| # | Chapter | Words | Outline budget | Speech | With pauses | Starts |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 0 | Cold open | 0 | 0 | 0:00 | 0:12 | 0:00 |
| 1 | The hook | 90 | 90 | 0:34 | 0:39 | 0:12 |
| 2 | What you'll get | 47 | 50 | 0:17 | 0:20 | 0:51 |
| 3 | What cines-engine is | 159 | 170 | 0:59 | 1:04 | 1:10 |
| 4 | Build your own | 199 | 230 | 1:15 | 1:22 | 2:15 |
| 5 | The Weight of Heaven: the story | 116 | 120 | 0:44 | 0:49 | 3:36 |
| 6 | Look and camera | 166 | 170 | 1:03 | 1:09 | 4:25 |
| 7 | References | 141 | 150 | 0:53 | 0:58 | 5:34 |
| 8 | The auteur prompt | 145 | 150 | 0:55 | 1:00 | 6:32 |
| 9 | Generating the takes | 134 | 140 | 0:51 | 0:56 | 7:31 |
| 10 | Edit, grade and sound | 117 | 120 | 0:44 | 0:48 | 8:27 |
| 11 | The D-Word: the story | 117 | 130 | 0:44 | 0:48 | 9:15 |
| 12 | A 2D look, and the references | 149 | 150 | 0:56 | 1:01 | 10:04 |
| 13 | Takes in CapCut | 102 | 110 | 0:38 | 0:42 | 11:04 |
| 14 | The free clean-up | 163 | 170 | 1:01 | 1:06 | 11:46 |
| 15 | Sound for the D-Word | 175 | 170 | 1:05 | 1:11 | 12:52 |
| 16 | The voice experiment | 109 | 110 | 0:41 | 0:45 | 14:03 |
| 17 | How Claude listens and makes sound | 183 | 190 | 1:08 | 1:15 | 14:49 |
| 18 | Skills, agents and reviews | 118 | 120 | 0:44 | 0:48 | 16:04 |
| 19 | Where it falls short | 86 | 90 | 0:32 | 0:36 | 16:52 |
| 20 | Cost, and what we'd keep | 66 | 80 | 0:25 | 0:27 | 17:27 |
| 21 | End card | 11 | 15 | 0:04 | 0:12 | 17:55 |
| | **Total** | **2,593** | 2,725 | **16:12** | **18:07** | |

Spoken words alone come to 2,593 / 2.7 = about 16.0 minutes, the brief's "about 15 minutes". With the pauses, the cold open and the end-card hold, the video runs about 18.1 minutes. Kokoro's real pace sets the final clock: render, then time the words with Whisper.

## PRONUNCIATION

Kokoro (through `kokoro-onnx`) turns text into sounds with espeak-ng, which guesses at names. Words it may get wrong, how they
should sound, and what `script.json` feeds it. Listen to these first in the first render.

| Word | Should sound like | Fed to Kokoro as | Sure? |
| --- | --- | --- | --- |
| Osita | oh-SEE-tah (the usual reading of the Igbo name) | Osita | **No.** The author has not said. Ask, and check the first render: it is spoken 43 times |
| cines-engine | not decided: the author has not said how "cines" is said | cines-engine | **No.** Ask. Spoken once (C03_01); elsewhere it is on screen only |
| Villeneuve | vil-NUHV | Vil-nuhv | Fairly |
| Denis | deh-NEE (French) or DEN-iss (usual in English) | Denis | Either is fine; espeak will likely say DEN-iss |
| Seedance | SEED-dance | Seed-dance | Yes |
| Higgsfield | HIGZ-feeld | Higgsfield | Check |
| Lyria | LEER-ee-uh | Leeria | Fairly; not confirmed with the author |
| Kokoro | KOH-koh-roh | Koh-koh-roh | Yes |
| CapCut | KAP-kut | CapCut | Check |
| earshot | EER-shot | earshot | Yes |
| MAGI-2 | the author writes "magi 2": MAH-jee two or MAY-jye two | Magi Two | **No.** Ask |
| StillsLab | STILLS-lab | Stills Lab | Yes |
| FrameThrower | FRAME-throw-er | Frame Thrower | Yes |
| ElevenLabs | eleven labs | Eleven Labs | Yes |
| auteur | oh-TUR | auteur | Check it is not read "AW-ter" |
| cel | sel (like "cell") | cel | Check it is not spelled out |
| 2D, 3D | two-D, three-D | two-D, three-D | Yes |
| D-Word | DEE-word | D-Word | Check |
| Gemini | JEM-in-eye | Gemini | Yes |
| anime | AN-ih-may | anime | Check |
| Twelve | the film TWELVE | Twelve | Yes |

Kept out of the voice so Kokoro never meets them (they appear on screen only): fal, Seedream, Nano Banana, Demucs, fluidsynth,
MIDI, LUFS, ASC CDL, LUT, ffmpeg, Hozuki's Coolheadedness, Q-numbers, version numbers and file names.

## SOURCES

Claim → research file and section. `01` = `research/01_weight_of_heaven.md`, `02` = `research/02_d_word.md`,
`03` = `research/03_cines_engine.md`, `04` = `research/04_history.md`.

**0. Cold open.** Times and moments in final v4: 02 §9 "Best moments". The Weight of Heaven's takes and their files: 01 §8;
the Lyria music's rights not checked: 01 §6 "Music", §8 "Do not use".

**1. The hook.** Six days, 25-30 Nov, on hold: 01 §0 and timeline. 36 takes, 489 s: 01 §5 "Models and routes". About $102 on
fal, about 267 Higgsfield credits quoted: 01 §5 "Costs in total". The author wrote both stories: 01 §1 "How the story was
written"; 02 §1 "Where it came from". Claude's share (prompts, tools, clean-up, mix, checks): 02 §3-§5; 01 §4-§6. Twenty-nine
hours to final v4; 174 credits: 02 §8. Fourteen CapCut takes on free credits: 02 §3 "Who generated what". 8:44: 02 §0.
Claude cannot hear, earshot is how it listens: 03 §4 (principle).

**2. What you'll get.** The chapter plan: `design/OUTLINE.md`.

**3. What cines-engine is.** One repo, six studios, a folder per production with README, DECISIONS, tools, audio, out: 03 §0,
§1.1, §1.2. 1,803 commits, 5 Nov-3 Dec: 04 §0. DECISIONS with the reason: 03 §2.1 step 1, §2.2. Branch per production, merge
when the author says complete, then the skill: 03 §1.1, §2.7. Merge and "what X taught" commits: 03 §2.7; 04 §2.2. The skill
loads for any video job even unnamed: 03 §1.5. Restate the brief, start branch and folder, ask only what cannot be decided:
03 §2.1 steps 1-2. "The skill always describes finished, accepted work": 03 §2.1 step 8. The D-Word's first brief and the
"Level 9-B Manager" row: 02 §1.

**4. Build your own.** The twelve steps: 03 §6. The contact sheet as "look at your work": 03 §2.1 step 5, §1.5. Seeded,
deterministic frames: 03 §2.1 step 4, §5.1. Quote first, nothing paid without a go: 03 §6 step 8; 01 §5 "Approval rules".
Q15's quote (62.5 credits) and "Go (Recommended)": 01 §5. The machine (4 cores, ~15 GB, no GPU): 03 §6 "Machine limits", §1.5.

**5. The Weight of Heaven: story.** Screenplay third draft (24 Nov) and Visual Bible by the author: 01 §1, timeline. Premise
and logline: 01 §0, §1 "Logline". 42 beats, "a beat is one change", 26 generations: 01 §1. 14:05 cut to 6:40: 01 §1. Q08's
two rounds (about $10.67) refused; "Remove what is not good"; "The screenplay may have them tripping, but remove that": 01 §1
"On set", §5 "Take lengths, retakes". "The screenplay is not law": 02 §1 (memory note); 01 §7 lesson 11.

**6. Look and camera.** "Light above, heavy below"; one accent per thing; palette: 01 §2 "The rule of the look". Villeneuve
for the camera, Cameron for the storytelling, method only; the crane example: 01 §2. Composition reels; one composition per
shot; a person in every shot or a reason: 01 §2 "Composition references". "Do this fit a Denis or dune film"; three critics,
~240 frames each; all said no; scores: 01 §2 "The critics' standard"; 03 §2.5. One light plan per scene; nobody looks into the
lens: 01 §2. The Q15 wide designed square on, judged by numbers, "just toy", "nothing is in front of anything", depth before
symmetry: 01 §2 "What made shots work or fail"; 01 §7 lesson 13.

**7. References.** References first, locations before characters and props: 01 §3 "The reference set". 64 images by group:
01 §3. Five rounds, round one the author's, later rounds kept attached: 01 §3 "How each kind was made". Casting stills, then
sheets from the approved still: 01 §3. One candidate: 01 §3; §5 "Approval rules". At most eight images: 01 §3 "References per
take". The model takes its light from the plate; free relight: 01 §2 "Light"; 01 §7 lesson 3. StillsLab's terms, frames kept
out of the repo: 01 §3 "Reference libraries". Whatever is attached comes back; crop: 01 §7 lesson 5; 01 §3 (sheet labels).

**8. The auteur prompt.** The template, its header rule, Voice DNA immutable, the sixteen sections: 01 §4. Q13C as sent (one
image, 5 s, right first time; FINAL STATE a picture): 01 §4 "One real prompt". Thirty prompts of drift; the author pasted the
template again: 01 §4 "How it was enforced". Check against the template section by section: 01 §7 lesson 2.

**9. Generating the takes.** Nothing generated before the author has seen it; the package; independent prompt review; one
take each; no 1080p: 01 §5 "Approval rules". Seedance on fal, $0.2205 a second at 480p: 01 §5 "Models and routes". "Exhausted
balance", "Now use higgsfield instead": 01 §5; 04 §5. "Next scene let's try using magi 2"; still first; about twice the
movement asked: 01 §5. Q03A with the block-out attached; "not cinematic"; "Only use image references": 01 §2, §5. Try the
untried thing alone ($1.10 against $4.63): 01 §7 lesson 7; 01 §5.

**10. Edit, grade, sound.** Every cut a script plus an edit list; 30 cuts: 01 §6 "How the cut was assembled". Paint-out and
cloud drift ("I love it"): 01 §6. Three looks, no reference still matched: 01 §6 "Grade". Model sound a guide; local Stable
Audio at the author's request; 25 effects; the 82 % hatch verdict: 01 §6 "Sound effects". Lyria song and string theme, rights
not checked: 01 §6 "Music"; §8. The Q15 wide, the pause, "We will continue weight of Heaven later", cut v32 at 5:15 of 6:40:
01 §0. Edit before paying for a pickup: 01 §7 lesson 10.

**11. The D-Word: story.** Premise, the author's treatment and screenplay, the sheets sent on 1 Dec: 02 §0, §1. "Laugh at
Stan before understanding him"; Hell stays bright: 02 §1 "The idea". Stan becomes the boss on 1 Dec, and the author's reason:
02 §1. Proposed lines and what happens if refused; L01-L04 never approved, wordless chatter: 02 §1 "How proposed lines were
approved", "The voice bible".

**12. A 2D look, and the references.** "2D terms, not 3D or camera words"; the 2D template, same sections, same order; framing
by what fills the frame: 02 §2 "2D cel animation, and 2D words only"; 04 §2.2 (`4739ed3e`). One painted light plan: 02 §2.
StillsLab: eight galleries and their counts (2,765 frames looked at), picks with a purpose (Fantastic Mr. Fox frame 17): 02 §2.
FrameThrower connected, "i have flame throwers connected", Hozuki's Coolheadedness: 02 §2; 03 §3.3. Study only, never
attached: 02 §2. Last frames become references (E07 from take 9): 02 §2 "Reference images".

**13. Takes in CapCut.** The author generated the fourteen takes in CapCut on free credits from Claude's packages; 1280x720,
30.04 s: 02 §3 "Who generated what". One 30 s generation with its own cuts, a scene plays whole: 02 §1 "The take plan". What
a package holds, filter-risk notes: 02 §3 "What a package holds". Take 5: all eight lines word for word: 02 Appendix.

**14. The free clean-up.** Watermark: inpainting, then un-blending: 02 §4 "Watermark". The cel pass, the author's request,
strict twos, ink pass: 02 §4 "The cel pass". Flat two-tone shading dropped, eye whites turned blue: 02 §4. The faults: 02 §4
"Fix scripts", "Typical faults found". Checks per cut with Whisper and the sheets: 02 §3 "How a take was checked". Paid only
where free could not, after the author's go: 02 §4 "When free fixes were not enough". 36 tools, 9,417 lines: 02 §4.

**15. Sound for the D-Word.** "Generate new song with gemini lyria"; lyrics approved; about $0.08; big-band swing; "Group
shout!" sung and cut: 02 §5 "The intro theme". Stings in Python MIDI through fluidsynth, the theme's key and tempo; after the
last word; none in take 4: 02 §5 "The stings". The score made the TWELVE way, free sampled instruments, the hook in C minor at
64 BPM, cue A, "No swells": 02 §5 "The score", "TWELVE, the model". The author's note on final v1; the music leads; lines kept
full: 02 §5 "Mixing". The PA voice, free: 02 §5 "The announcer's PA voice".

**16. The voice experiment.** Every fact: 02 §6 (why, what was done, 42 lines, 17.76 credits, measured not listened, the
author's answer, final v4). Send a test line first: 02 §6 (memory note).

**17. How Claude listens and makes sound.** earshot, free (MIT), on CPU; match, rank, find; the car door; ranking takes;
finding a window: 03 §4.3; 03 §3.2. The church bells heard as a doorbell: 04 §4 (House Ealdholt). Stable Audio 3.0 Small on
CPU; texture, source, space; negation ignored; tiny foley from CC0 recordings: 03 §4.4. Lyria, about $0.08 a cue, any key,
retuned: 03 §4.6. Kokoro, Gemini, ElevenLabs: 03 §4.7; this video's narrator: `design/DECISIONS.md`. Demucs and Whisper:
03 §4.8, §4.9. Loudness targets: 03 §4.10. "Robotic" voices, quiet score missed: 03 §4.3. "Claude cannot hear; earshot and
measurements are how it listens, and the author's ears decide": 03 §4.

**18. Skills, agents and reviews.** 20 commits changed the skill: 04 §2.2. Agent teams on owned files, an orchestrator, snapshot
commits: 03 §2.6. Fresh reviewers, picture alone first, fixed rubric, at most five fixes, lower score counts, stop after two
flat rounds: 03 §2.5. Seven Days of No: 7.2, 7.0, 7.4, shipped with what was short said plainly, signed off: 03 §2.5. Claude's
notes of the author's rules: 02 §1 and §6 (memory notes).

**19. Where it falls short.** Voices measured better, rejected: 02 §6. The toy wide passed the numbers: 01 §2; 01 §7 lesson 13.
Q08's two rounds, about $10.67: 01 §5. fal's balance, the Gemini cap: 01 §5 "Costs in total"; 01 §0 timeline. The skill
forks across branches; 274 lessons not folded in: 04 §2.2. On hold: 01 §0.

**20. Cost, and what we'd keep.** The Weight of Heaven's spend: 01 §5 "Costs in total". The D-Word's spend: 02 §8. The rules:
01 §5 "Approval rules"; 01 §7 lessons 1, 10; 02 §6; 03 §2.1 step 8.

**21. End card.** `design/OUTLINE.md` row 21.

## Notes and things to confirm

1. **Money.** The outline's "about $102 of video" is the whole fal spend ($102.45 from listed prices; job logs $101.57), which
   includes about $10.89 of reference stills (01 §5). The voice says "about a hundred and two dollars of generation"; the
   receipt on screen splits it.
2. **Length.** The outline's header says about 2,300 words; its chapter budgets add up to 2,725; the brief asks for
   2,400-2,600. This script follows the brief. With the pauses the brief set, the video runs about 18 minutes, not 15.
3. **Two research files disagree.** 03 §1.4 calls The Weight of Heaven "~14 min" and the D-Word "in progress". 01 (its
   DECISIONS rows, commit `d0f65c0f`) and 02 (commit `72640274`, final v4) are newer and cite commits, so they are followed:
   a 6:40 plan cut to 5:15, and a finished D-Word.
4. **A judgement.** "Some scenes work" (C01_05) rests on the author's own praise: the council "so damn good", Q03A t2 "I love
   shot 3", the cloud "I love it" (01 §2, §5, §6).
5. **From memory, not the repo.** Claude's notes between sessions (C18_09) and "send a test line first" (C16_09) come from
   Claude's memory notes, as research/02 marks them.
6. **FrameThrower.** The files call it "the FrameThrower connector"; the author wrote "i have flame throwers connected". The
   phrase "the references plugin" is in no file (03 §3.3, 04 §7), so it is not used.
7. **Strong language in clips.** The cold open has "Jesus Christ. That's depressing.", and chapter 13 plays take 5 to
   "Fuck you both." The narration itself is clean. The author decides whether those clips keep their sound.
8. **Left out to save words**, all sourced if the author wants them back: the pending one-generation voice package V01
   (200.24 credits quoted, waiting for a go, 02 §6); the choir; TWELVE beyond its score method; the Dawn Hunt documentary
   and Codex; the two Claude models (Fable 5.2 signed most Weight of Heaven commits, 04 §3); Google Drive uploads.
9. **Screen times not checked by eye here:** the yard montage (C05_11), the hall (C06_08), take 1's chatter (C11_09), take 5's
   cut 2 (C12_04). The D-Word times marked as checked in 02 §9 were pulled as frames there.
