# How We Make Films with Claude: added chapter 23, "A game trailer in code"

An added chapter for the explainer by Osita Miles (they/them), made with Claude. The author asked for it on 3 December 2026, during the build: "Also add and explain how to make blender YouTube like the prize that became the prison, and game trailer like crownfall". This is the game half. 232 spoken words in 20 lines. Narrator: Gemini TTS, voice Leda, like the rest. Every fact comes from `research/06_crownfall_game.md` (the SOURCES list maps each claim to its section). On 3 December 2026 every spoken claim was checked again against the files and commits on `origin/main` themselves; note 13 lists what that check changed.

**Where it plays.** After the D-Word chapters (11 to 16) and the Blender chapter (`design/SCRIPT_C22.md`), and before chapter 17 (How Claude listens and makes sound). The number 23 is the chapter's id, not its place in the running order.

**How to read it.** As in `design/SCRIPT.md`. Each spoken line has its id, the same id as in `audio/vo/script_C23.json`. *(slow)* marks a line at speed 0.92. Under each line, SCREEN says what we see. Paths say where the real material lives, for the edit. They are not text to print.

**Where the pictures come from.** No frame of the game films is committed to the repository (only the two sky panoramas are). The pictures named below were rendered for free from the code on `origin/main` and sit in a scratch folder, written `$X` in the notes:

`/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/extra/crownfall`

A reboot can clear that folder. The commands that rebuild it are in `research/06_crownfall_game.md` §6.2. Paths that start `tools/`, `film/`, `narration/` or `audio/` are inside `claude-game/crownfall-intro/` on `origin/main`, unless the note names the Ealdholt folder.

**Rules the screen keeps in this chapter.**

- No picture of the game's 3D village. The model is private and licensed, no frame of it is in the repository, and none goes to any generating service. The film shot inside the game is shown as its title layer, a diagram and typed commands.
- No still or cut of the House Ealdholt trailer. None is in the repository, and none is re-created.
- No map is shown: not the author's reference maps, and not the ink map traced from them (removed in round 3). The painted world map that Scene 2 uses on main is kept off screen too: the pictures named below are from outside Scene 2, except one frame of the shipped cut's Scene 2, which draws four roundels in code.
- Not shown: the prologue's pictures (parked work), the credits cards that name other people and tools, any line from inside the Ealdholt tools that carries a local folder name.
- Clips play picture only, so the narration never rides over another voice, and no music from the film plays. The one exception is the author's to choose (note 9).
- As everywhere in the film: no source credits, citation tags or file names as captions. Commands typed in a terminal and code on a screen are real screens, so they stay.

---

## 23. A game trailer in code

*Plays after the Blender chapter, before chapter 17 · 232 words · about 1.6 min*

- **C23_01** The same engine also makes films for games.  
  SCREEN: ($X in these notes is the scratch folder /tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/extra/crownfall: pictures rendered for free from the code on origin/main; a reboot can clear it; research/06 section 6.2 has the commands that rebuild it.) (Round 3: the building is gone, so this chapter does not open on chapter 22's shot.) It opens inside a game drawn in code in the kit's flat style: a castle on a hill at dusk, a health bar and a minimap, panning slowly; on "films for games" a viewfinder closes on it and a record dot blinks. The chapter card at its usual size.
- **C23_02** Crownfall is Osita's game. Its films get their picture two ways.  
  SCREEN: The title holds: $X/frames/intro_233.5s.png (CROWNFALL / AETHELGARD and its tagline). Then two empty panels open side by side, drawn in the kit, no words: on the left a camera viewfinder round a small game window, on the right a pen nib over a blank canvas.
- **C23_03** One film is shot inside the game itself.  
  SCREEN: The left panel. That film's own title layer over a dark ground, in order: $X/ealdholt_title/title-25.6_on_dark.png (gold leaves gathering), title-26.8_on_dark.png (the arms, the first letters striking), title-27.4_on_dark.png, title-28.2_on_dark.png (HOUSE EALDHOLT, MY LEGACY). Rendered from origin/main:claude-game/crownfall-ealdholt-opening/tools/title.html; it needs no game file. Counters: 900 frames, 30 fps, 30 s. Where the game's picture would be (the village model is private and licensed, and no frame of it is in the repository), round 3 shows a game drawn in code in the kit's flat style on a monitor, never the village itself: a small film camera is lowered into its window on a cable and starts recording, and the title layer comes in as an inset.
- **C23_04** A hook sets the camera and the clock, and the game draws every frame.  
  SCREEN: A loop drawn in the kit, four boxes lighting in turn: clock( ), pose( ), wait for the game to draw, take the frame. A counter runs 1 to 900. Under it the quick-look commands are typed: node tools/shoot.mjs --out out/look --step 5, then node tools/sheet.mjs out/look out/look.jpg --cols 8 --w 320 (origin/main:claude-game/crownfall-ealdholt-opening/tools/). Type the commands only: show no line from inside shoot.mjs (a local path with a user folder name is hard-coded there), and do not draw the camera's path (its moves are borrowed and credited; see the notes).
- **C23_05** The one true trailer was wanted fast.  
  SCREEN: An empty trailer slate drawn in the kit, a clock with fast hands beside it, and one number: 75 s. (The House Ealdholt trailer, November 2026. It has no folder, still or cut in the repository, on any branch. Its only record is the handbook: origin/main:.claude/skills/cines-engine/references/claude-game.md section 6, and one line each in SKILL.md and references/sound.md.)
- **C23_06** With no graphics card, Claude's machine drew about one and a half frames a second.  
  SCREEN: The small machine from chapter 4, its graphics slot empty. A loading bar: 174 MB, about 3 minutes. Then a frame counter crawling at 1.5 fps, a screenshot icon timing out, and a sum: about 1,800 frames for 75 s. A terminal shows the flags: --use-angle=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist.
- **C23_07** So what shipped was a trailer made of stills.  
  SCREEN: The slate fills with pale blank frames that drift in slow zooms under a frosted pane with a padlock (round 3; the film's padlock card, as chapter 7's): the shape of a stills trailer, with no pictures in it. No still of that trailer is in the repository, so none is shown and none is re-created.
- **C23_08** Osita then asked for real moving footage. Neither trailer is in our repository, so you won't see one here.  
  SCREEN: A note card slides to the empty director's chair: a strip of film, drawn, moving. Then the Claude Game folder list as it stands on origin/main (claude-game/README.md): crownfall-intro, crownfall-prologue, crownfall-arena-skies, crownfall-credits, crownfall-ealdholt-opening. No trailer folder among them.
- **C23_09** The other way draws the picture in code: the game's four-minute opening film.  
  SCREEN: The right panel opens to full frame: the opening film, moving. $X/clip/intro_88-94_firstborn_crf24.mp4 (6 s, silent: the convoy, the shadow, the First-Born), then stills: $X/frames/intro_014.0s.png (the Hollow King in a gold triptych), $X/frames/intro_147.0s.png (the living chess board). A length bar: 4:01. Keep to frames outside Scene 2 here: on main, Scene 2 carries the author's painted world map, and the cut the game ships (commit e0b131f4) draws four roundels there instead ($X/frames/shipped_e0b131f_intro_041.5s.png).
- **C23_10** First, write the script as data, every line numbered.  
  SCREEN: origin/main:claude-game/crownfall-intro/narration/script.json scrolls: 50 lines, each with id, scene, text. L01 "Every kingdom remembers the Hollow King." Then L09, where a say field respells a name for the voice: "Kwind Oh-Nine".
- **C23_11** Voice it with Kokoro, a free local voice. Tighten the words while it costs nothing.  
  SCREEN: A terminal: python tools/narrate_kokoro.py <kokoro-v1.0.onnx> <voices-v1.0.bin> --voice bm_lewis --speed 1.1 --set working. Takes land as waveforms, one per line (narration/working/lines.json). A length bar shrinks from 5:07, the full text read at speed 1.0 (narration/working-long/placement.json), to 3:49 (narration/working/placement.json); two line cards, L03 and L39, are struck out. Do not credit the whole drop to the words: the 3:49 cut is also read quicker (speed 1.1) and has shorter gaps, pre-rolls and tails (commits f1a089be and 00e144de).
- **C23_12** A tool reads each take's length and writes the timeline. No line's time is typed by hand.  
  SCREEN: A terminal: node tools/build_timeline.js working. The takes drop onto a ruler and become blocks: studio card, seven scenes, YEAR 33, title. Three files come out: film/timeline.js, narration/working/cues.vtt, narration/working/placement.json. (The voice tool wrote each take's length into narration/working/lines.json; build_timeline.js reads it. The card lengths and the gaps are constants typed in that tool, 8.6 s, 0.32 s, 5.4 s and 15 s: show the lines being placed, not the cards being measured.)
- **C23_13** Claude draws on a web canvas: one file per scene, every beat tied to a narration line.  
  SCREEN: $X/demos/intro_kit_demo.png (the kit's pieces: coast, mountains, trees, a nib stroke, gold leaf, figures, a rider, shields, banners), then a browser canvas that fills under a pen nib with Scene 3's tapestry, built from those same pieces (the film at 79.5 s). No map is shown (round 3). Seven file tabs, film/scenes/s1.js to s7.js. In s4.js the call K.cue('L19') lights; a thread runs from it to line L19 on the ruler and on to that line's picture, $X/frames/intro_092.0s.png (a First-Born over a burning village in snow).
- **C23_14** Next, a paid ElevenLabs voice called George reads the final narration.  
  SCREEN: A terminal: python tools/narrate_elevenlabs.py <voice_id> --model eleven_v4 --tempo 1.06. One line card goes out with its neighbours clipped to it: the two lines before, the one after. No key is in the picture: it stays in the locked box outside the building (chapter 4).
- **C23_15** *(slow)* Rebuild the timeline, and the whole film re-times itself.  
  SCREEN: A terminal: node tools/build_timeline.js final. Every block on the ruler slides to its new place at once; the total rolls from 3:49 to 4:01 (narration/working/placement.json, narration/final/placement.json); the thread from K.cue('L19') stretches and holds, and its picture moves with it. (Checked in those two files, not in research/06: line L19 moves from 85.3 s to 90.7 s.)
- **C23_16** The music is Osita's own, from the game's soundtrack.  
  SCREEN: Mix lanes from tools/mix.py: the voice on top, the music under it, dipping 19 dB under each spoken line; lines closer than 1.4 s share one dip. The two tracks named under the lane: Cyning Slieht, then La Fêlure Demeure (audio/cyning-slieht.mp3, audio/la-felure-demure.mp3; "Music by Osita Miles, from the Crownfall soundtrack" in the README). A loudness meter: -16 LUFS. Draw no instrument and no composer at work: the second file carries the tag "made with suno", and the game's credits list Suno as the music tool beside "Composed by Osita Miles" (origin/main:claude-game/crownfall-credits/film/data.js and credits/credits-data.json).
- **C23_17** Claude made thirty-three sound effects. Osita found them too many, and too loud.  
  SCREEN: Thirty-three coloured waveforms, E01 to E33, crowd the effects lane (audio/sfx_sa/plan.json). Their levels against the voice (audio/sfx_plan.json) run from -13 to -4 dB, and one stands taller than the voice: the title boom at +2. An ear-model tally: 32 of 33 passed (audio/sfx_sa/check.json). Then they all fall away.
- **C23_18** The game ships the earlier cut, with eight sounds written in code.  
  SCREEN: Eight small waveforms are left in the lane: pen, tear, crack, shatter, boom, wind, fire, swell (tools/sfx.py: numpy, seed 3311; audio/sfx/*.wav; the boom is used twice). They were there first: the eight were written at commit cbdd15cd, the cut the author chose is e0b131f4, and the thirty-three came after it (135efaaf, mixed in at 660d4de0). So show the eight as the lane that was already there, not as new sounds.
- **C23_19** Last, a browser with no window renders every frame.  
  SCREEN: First the look, as the handbook asks. A terminal: node tools/frame.js 147 out/a.png, then node tools/strip.js 140 185 3 out/s6.png 4 --scene 6; the sheet lands: $X/strips/intro_s6_strip.png (sixteen frames of Scene 6). Then node tools/export.js out/crownfall-intro.mp4 --workers 4: four worker bars fill as frames stream from a windowless browser (Playwright Chromium on film/headless.html) into ffmpeg; a counter runs to 5,794 frames, and the mix is joined on. The film's title lands: $X/frames/intro_233.5s.png.
- **C23_20** *(slow)* Copy this: voice first. Tie every picture to a spoken line, never to a time.  
  SCREEN: The pin icon from chapter 2. One narration line and its picture, joined by the thread; the line slides along the ruler and the picture follows. No words.

---

## Word count and length

| # | Chapter | Words | Lines | Speech | With pauses |
| ---: | --- | ---: | ---: | ---: | ---: |
| 23 | A game trailer in code | 232 | 20 | 1:27 | 1:35 |

- **232 spoken words, 20 lines.** Counted the way `design/SCRIPT.md` counts: words split on spaces. The brief allows 190 to 240.
- Speech is estimated at 2.7 words a second, with the two slow lines at 0.92. The pauses in `script_C23.json` add 8.5 s.
- The longest sentence is 17 words. No line carries more than two sentences.
- The real clock comes from the Leda render. Time the words with Whisper after it, as for the other chapters.

## PRONUNCIATION

Names and words a TTS voice may get wrong. No line needs a `say` respelling. Listen for the rows marked "check" in the first render of this chapter.

| Word | Should sound like | Sent as | Sure? |
| --- | --- | --- | --- |
| Osita | oh-SEE-tah (the author's pick, `design/DECISIONS.md`) | Osita | Yes, as in the rest of the script |
| Crownfall | CROWN-fall, one word | Crownfall | Check it is not split into "crown fall" with a gap |
| Kokoro | KOH-koh-roh | Kokoro | Check. Chapter 17 sends it the same way |
| ElevenLabs | eleven labs | ElevenLabs | Yes. Heard right in chapter 17 (`audio/vo/WORDS_DIFF.md`) |
| George | JORJ | George | Yes |
| re-times | ree-TIMES | re-times | Check it is not read "ret-imes". Whisper may write "re -times" |
| stills | STILZ | stills | Check "a trailer made of stills" is not heard as "steals" or "still". The word now ends its line, so nothing follows the s |
| four-minute | four minute | four-minute | Yes |
| canvas | KAN-vus | canvas | Yes |

Kept out of the voice, so the narrator never meets them (they are on screen only): Ealdholt, Aethelgard, Project EON, three.js, SwiftShader, Playwright, Chromium, ffmpeg, numpy, Stable Audio, earshot, LUFS, decibel figures, `bm_lewis`, `eleven_v4`, `K.cue`, the track titles "Cyning Slieht" and "La Fêlure Demeure", Suno, first-bloom, commit ids and file names.

## SOURCES

Claim → section of `research/06_crownfall_game.md` (written "06"), then the file or commit on `origin/main` where the fact-check read it. Paths are inside `claude-game/crownfall-intro/` unless they say otherwise; "game ref" is `.claude/skills/cines-engine/references/claude-game.md`.

| Line | Claim | Source | Checked in |
| --- | --- | --- | --- |
| C23_01 | The engine also makes films for games: five game productions on main | 06 §0, §1.1 | `claude-game/README.md` (five folders) |
| C23_02 | Crownfall is the author's game | 06 header, §1.4, §2.9 | `README.md`: "a Project EON game by Osita Miles" |
| C23_02 | Two ways: four productions drawn in code, one shot inside the game | 06 §0, §7 step 2 | game ref §0, the "Picture made by" column |
| C23_03 | One film is shot inside the game's own village: 30 s, 900 frames | 06 §1.2, §1.4, §2.7 | `claude-game/crownfall-ealdholt-opening/README.md` |
| C23_04 | A hook sets the clock (`clock`) and the camera (`pose`); the game draws; then a screenshot | 06 §2.7 | `claude-game/crownfall-ealdholt-opening/tools/shoot.mjs` lines 137 to 151 |
| C23_05 | Only one piece is strictly a trailer; it "was wanted fast" | 06 §1.1, §3 row 10 | game ref §6; no path named "trailer" on any branch |
| C23_06 | No graphics card, the cloud machine, about 1.5 frames a second | 06 §2.7 "Without a GPU" | game ref §6; `references/environment.md` line 9 |
| C23_07 | "A stills trailer ... shipped in time" | 06 §3 row 10, §4 | game ref §6; `SKILL.md` line 44 |
| C23_08 | "The author then asked for real moving footage" | 06 §3 row 10 | game ref §6 |
| C23_08 | No trailer file of either kind in the repository | 06 §1.1, §5, §6.3 | `git ls-tree -r` on every branch: no trailer folder, still or cut |
| C23_09 | The opening film is drawn in code on a canvas and runs 4:01 | 06 §1.1, §1.2, §2.4 | `README.md`; `film/timeline.js` total 241.398 |
| C23_10 | The script is data, an id on every line | 06 §2.3 step 1, §7 step 3 | `narration/script.json`: 50 lines, L01 to L50 |
| C23_11 | Kokoro, free and local, is the working voice; tighten the text while it costs nothing | 06 §2.3 step 2, §3 row 3, §7 step 4 | `tools/narrate_kokoro.py`; commits `f1a089be`, `00e144de` |
| C23_12 | A tool reads each take's length and writes the timeline; every line's start and end is computed | 06 §2.3 step 3, §7 step 5 | `tools/build_timeline.js` (it reads `lines.json`, writes `film/timeline.js`: "Do not edit by hand") |
| C23_13 | Canvas; one file per scene; every beat keyed to a narration line; the commits are Claude's | 06 §2.2, §2.4, §7 step 6 | `LOOK.md` lines 29 and 113; 40 `K.cue` calls in `film/scenes/`; `git log origin/crownfall-intro` |
| C23_14 | George, ElevenLabs, the paid final narration | 06 §2.3 step 4, §0 | `README.md` Sources; `narration/final/lines.json` |
| C23_15 | Rebuild the timeline; "a new voice re-times the whole film"; 3:49 became 4:01 | 06 §2.3 step 5, §2.2 | `README.md`; the two `placement.json` totals; commit `fd70c9f5` |
| C23_16 | "Music by Osita Miles, from the Crownfall soundtrack" | 06 §2.9 | `README.md` Sources; `tools/mix.py` line 1; game ref §5 ("the creator's own tracks") |
| C23_17 | 33 Stable Audio effects, made by Claude; the author found them "too many and too loud" | 06 §2.1, §2.10, §3 row 1 | `audio/sfx_sa/plan.json`; commit `135efaaf` (author: Claude); `claude-game/crownfall-prologue/audio/sfx_plan.json` note |
| C23_18 | The game ships the earlier cut, with 8 sounds made in code | 06 §0, §2.10, §3 row 1 | `README.md` "In the game"; `git show e0b131f4:films/crownfall-intro/tools/mix.py`; `tools/sfx.py` |
| C23_19 | A headless browser draws each frame and ffmpeg joins them; this is the last step | 06 §2.6, §7 step 12 | `tools/film.js`, `tools/export.js`; game ref §5 steps 4 to 8 |
| C23_20 | Voice first; never hard-code seconds; "a new voice re-times the film" | 06 §2.2, §7 steps 4, 5, 6 and 8 | `LOOK.md` line 29 |

Screen-only numbers: 900 frames, 30 fps (06 §1.2); 174 MB, about 3 minutes, 1,800 frames for 75 s, the flags (06 §2.7); 0.6 s crossfades (06 §4); 50 lines, L09's `say` (06 §2.3); L03 and L39 cut, speed 1.0 and 1.1 (06 §2.3); 8.6 s, 0.32 s, 5.4 s, 15 s (06 §2.3 step 3); 5,794 frames (06 §6.2; `export.js` rounds 241.398 × 24); 19 dB, 1.4 s, −16 LUFS (06 §2.11); levels −13 to −4 dB and +2, 32 of 33 passed, the eight sounds and seed 3311 (06 §2.10; `audio/sfx_plan.json`).

## Notes and things to confirm

1. **The word "trailer".** None of the five Crownfall folders is called a trailer (06 §1.1). The chapter title uses the author's word. The voice says "films" and "the opening film", and keeps "the one true trailer" for the House Ealdholt trailer.
2. **The first line.** Chapter 22 plays first, and C22_01 already says "Those were two films. The same engine makes other kinds of film." So C23_01 does not say it again: it is "The same engine also makes films for games." If the game chapter ever plays straight after the D-Word chapters, use the first draft instead: "Our two films came from video models. The same engine makes other kinds of film." (15 words; the chapter is then 239 words), and close the AI Film door in place of the two doors of chapter 22.
3. **Unfinished, said plainly.** A stills trailer shipped and the author asked for moving footage. No file of either is in this repository, on any branch, and nothing records whether a moving trailer was made. C23_08 says only that the repository holds neither.
4. **"Claude made thirty-three sound effects."** Confirmed in the commits: `91dfddb5`, `135efaaf` and `660d4de0` on `origin/crownfall-intro` are authored by Claude ("all 33 designed sounds from Stable Audio, checked with earshot").
5. **"Crownfall is Osita's game."** The research calls the author "the creator". The intro's README on `origin/main` says "a Project EON game by Osita Miles" (checked in the file).
6. **How the in-game film was shot.** The research only infers that it was shot on the author's own machine with a graphics card. The voice does not say so.
7. **Borrowed camera moves.** The in-game film's camera moves are credited to another project, and its README says the permission "should be confirmed before the film ships" (06 §2.8). So the screen draws no camera path and names no other project.
8. **Which cut the frames show.** `origin/main` is not the cut the game ships. Scene 2 and the mix changed after commit `e0b131f4` (06 §6.3). The pictures named here are from outside Scene 2, except `shipped_e0b131f_intro_041.5s.png` (C23_09), which is the shipped cut's Scene 2: four roundels drawn in code. So the painted world map is never on screen. The contact sheet in C23_19 is Scene 6, all drawn in code.
9. **Sound, if the author wants to hear it.** Both mixes carry the game's music and the George narration. The mix on main is the one with 33 effects (`claude-game/crownfall-intro/audio/intro-mix.m4a`). The shipped mix is `git show e0b131f4:films/crownfall-intro/audio/intro-mix.m4a`. A few seconds of each under C23_17 and C23_18 would let the viewer hear the difference. The author decides, and should first read note 14.
10. **Details read from the files, not from research/06.** `K.cue('L19')` is called in `film/scenes/s4.js` (C23_13). Line L19 runs from 90.7 s to 93.4 s in the final timeline, so the frame at 92.0 s is its picture (C23_13). L19 sat at 85.3 s with the working voice and moved to 90.7 s with the final one (C23_15). `node tools/frame.js 147 out/a.png` and `node tools/strip.js 140 185 3 out/s6.png 4 --scene 6` were run again from the code on `origin/main`: they gave `$X/frames/intro_147.0s.png` and `$X/strips/intro_s6_strip.png` byte for byte (C23_19). All are on screen only.
11. **Speed.** The two slow lines carry speed 0.92, as slow lines do in `script.json`. The Gemini tool does not read the field.
12. **Left out to save words**, all sourced in 06: the prologue (nine voices, pictures parked), the credits, the two skies (same code, same bytes), the music cue picked from four seeds by its loudness shape, the map traced from the author's map, the 720p game cut and its checksums, the first in-game cut that looked like another film. The six bell takes and "never ask for no music" are already in chapter 17.
13. **What the fact-check changed (3 December 2026).**
    - **The order.** The full render was the step before the final voice. The handbook's order is scenes, final voice, rebuild, music, effects, mix, then the master (game ref §5, steps 4 to 8), `export.js` joins the finished mix onto the picture, and 5,794 frames is the count of the 4:01 film (the 3:49 working cut is 5,505). The render is now the last step, C23_19. The final voice, the rebuild, the music and the two effects lines each moved up one id, with their screens.
    - **C23_12.** "Nobody types a time by hand" was too wide: the card lengths and gaps are typed in `build_timeline.js`, and `tools/game_cut.sh` hard-codes its join times (06 §2.12). The line now claims only what the tool does: no line's time is typed. And the tool reads each take's length (the voice tool measured it).
    - **C23_18.** The eight code-made sounds are the earlier cut, written before the thirty-three. The line now says "the earlier cut".
    - **C23_07 and C23_14**, for the voice: "stills shipped" put two hissing sounds together, and "reads the final" ended on an adjective.
    - **Screens.** The 5:07 to 3:49 drop is not the words alone (C23_11). One sound, not "some", stands taller than the voice (C23_17). The trailer has three mentions in the handbook, not one (C23_05). The folder list follows the README's order (C23_08). The contact sheet is Scene 6, not Scene 2 (C23_19).
14. **How the music was made: the author's call.** The line says what the repository says: the music is by Osita Miles, from the Crownfall soundtrack. One of the two files, `audio/la-felure-demure.mp3`, carries the tag "made with suno", and the game's credits list Suno as the music tool beside "Composed by Osita Miles". So the screen shows no composer at work. Before any of that music plays in this video (note 9), the author should confirm that their plan with that tool allows it on YouTube.
