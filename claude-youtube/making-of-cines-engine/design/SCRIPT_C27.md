# How We Make Films with Claude: added chapter 27, "Teach Claude a style from a video"

An added chapter for the explainer by Osita Miles (they/them), made with Claude. The author asked for it on 4 December 2026, during the build: "And also how you can give a video to Claude for it to learn how to create the style of the video". 196 spoken words in 18 lines. Narrator: Gemini TTS, voice Leda, like the rest. The lines for the voice are in `audio/vo/script_C27.json`. Every spoken fact comes from `research/09_style_from_video.md` (the SOURCES list maps each claim to its section), and each was checked again in the repository itself with `git show` (see "Fact check" at the end).

**Where it plays.** After the motion-graphics chapter (`design/SCRIPT_C26.md`), directly before chapter 17 (How Claude listens and makes sound). Its last line hands over to chapter 17. The number 27 is the chapter's id, not its place in the running order.

**How to read it.** As in `design/SCRIPT.md`. Each spoken line has its id, the same id as in `audio/vo/script_C27.json`. *(slow)* marks a line read at speed 0.92. Under each line, SCREEN says what we see and where the real material lives, for the edit. Paths are not text to print.

**Short names in the SCREEN notes.**

- `7D/` = `claude-youtube/seven-days-of-no/` on `origin/main`.
- `P/` = `claude-youtube/prize-that-became-a-prison/` on the branch `origin/ccr-1ecbd2a4-3qp65v` (not merged). Read with `git show`; never check it out.
- `O/` = `ai-film/my-name-is-oren/` on the branch `origin/ccr-a1ca9fd6-0m96vq` (tip `5311d647`, 1 Dec; not merged).
- `X/` = `/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/extra/youtube-series/`, stills the research rendered for free from the series' code. A scratch folder that a reboot can clear.

**Rules the screen keeps in this chapter** (from `research/09` §6.3 and the author's rules for the whole video).

- **The reference video itself is never shown.** Not a frame of it, not its contact sheet (`7D/design/refs/ref_video_sheet.jpg`). Show the idea of a contact sheet with drawn blank frames, each with a time stamp. Show measurements as numbers. Show the look as it was rebuilt in code.
- **The Seven Days of No reference stills** (`7D/design/refs/01_expressions.jpg` to `12_cast.jpg`) are not shown. They carry Google generative-AI Content Credentials. Where the edit needs them, show `MK.withheld` (the frosted padlock card) with "12 stills · 1 animatic".
- No frames from other people's films: not the prize documentary's reference films (and they are not named), not the StillsLab or FrameThrower frames studied for Oren and The D-Word, not anything Oren's generator returned. A study's words may be quoted; its pictures may not be shown.
- Agents are small Claude Code windows, never faces. The author is never drawn: Osita's choices land on the empty director's chair (`MK.chair`) or as a cursor tap. Text on screen is 48 px or more.
- As everywhere in the film: no source credits, citation tags or file paths as captions. A tool's name is naming text and may be printed.

---

## 27. Teach Claude a style from a video

*Plays after the motion-graphics chapter, before chapter 17 · 196 words · about 1.3 min*

- **C27_01** Can you hand Claude a video and say: make it look like this?  
  SCREEN: Back at the desk from chapter 1. A video file (a grey card with a play triangle, no picture) slides toward a Claude Code window. Typed in it: "make it look like this".
- **C27_02** Send the file itself. From the cloud, a YouTube link fails.  
  SCREEN: A link chip marked YouTube flies at a small cloud machine and bounces off (YouTube blocks cloud servers: `P/design/REFERENCES.md`). A file card marked Drive (a direct download) goes in. No logos.
- **C27_03** Claude takes it apart and measures it.  
  SCREEN: The grey file card splits into three layers: a strip of blank frames, a waveform, a row of empty colour swatches.
- **C27_04** First, a page of frames, each stamped with its time.  
  SCREEN: Typed: `python3 contact_sheet.py video.mp4 sheet.jpg --n 16` (the handbook's script). A 4×4 grid of drawn blank frames builds, each stamped with its time (0:00, 0:03, 0:06 ...). No picture in any frame. This is the contact sheet from chapter 1's desk, shown as its idea.
- **C27_05** Then it counts the cuts, times the words, and samples the colours.  
  SCREEN: Counters on the three layers, real numbers from one of the Blender documentary's two references (unnamed, nothing of it shown): 334 shots · median shot 2.4 s · 163 words a minute. The second reference beside it, smaller: 198 shots · 1.8 s · 157. The swatches fill with colour as an eyedropper passes over the blank frames.
- **C27_06** Next, the style is written down in words, each claim pinned to a frame.  
  SCREEN: A written page drawn in the kit: short lines, each ending in a frame tag [04] [11] [16] that links back to a cell of the blank grid. Then one real line, as a document line: "What we borrow is grammar (pace, framing habits, labelling, palette logic), never shots, characters, text, music or footage." (`P/design/REFERENCES.md` line 3; that line only: the file's table names the reference films.)
- **C27_07** For Seven Days of No, Osita sent twelve stills and a forty-five-second animatic.  
  SCREEN: `MK.withheld`: "12 stills · 1 animatic", the frosted padlock card. The cursor taps it from the empty director's chair (Osita sent them). Nothing of them shows through the frost.
- **C27_08** The animatic became a page of sixteen frames. Its colours were sampled, and the look rebuilt in code.  
  SCREEN: A 4×4 grid of blank frames (the shape of the sheet, not its pictures). Then code from `7D/kit/pov.js`, three real lines: line 31 "palette (sampled from design/refs)", line 35 `hoodie: '#3A8594'` with a teal swatch, and line 620 "a run: long strides, a flight phase, arms pumping ... (the reference animatic's 0:26)". The teal swatch flows into the hoodie of the code-drawn hero: `X/frames/seven_days_w-photo.png` (the hero and a laughing stranger on an orange street).
- **C27_09** The references are targets. Nothing from them is in the picture.  
  SCREEN: The padlock card and the code-drawn frame side by side, a dotted line between them marked "target". The frame is redrawn from code in front of us, layer by layer (outline, flat fill, one shadow tone); the card stays locked.
- **C27_10** Frames from other people's films stay out of the repository, and never go to a generator.  
  SCREEN: A drawn image-generator box with an input slot. A frame card heads for it and stops at a barrier; it turns aside into a drawer marked "kept outside git". No real frame on the card: a blank with a film-strip edge.
- **C27_11** It can miss. Once, Claude kept a study's light but dropped what made those films special.  
  SCREEN: The AI Film door (Oren's film, on its branch). A written study page drawn in the kit; two of its lines, marked as the films' signatures, are struck out (lesson 72 in `O/LESSONS.md`: saturated colour, teal against orange). No frames from the study or from the film.
- **C27_12** It came back a pleasant golden-hour painting. Osita asked again.  
  SCREEN: A quote card: "a pleasant, natural golden-hour painting" over a soft warm gradient (drawn, not the generated picture). The cursor taps from the empty chair: a request card goes back.
- **C27_13** Numbers say what a style does, not why. Osita decides.  
  SCREEN: The counters from C27_05 dim. The empty director's chair turns toward the screen; its tick lands.
- **C27_14** To make your own: send the file, measure it, and write the style down.  
  SCREEN: The handbook (`MK.book`) opens at its research page. Rows tick: the file · the page of frames · the counts · the written style.
- **C27_15** Then build to that page, never to the frames.  
  SCREEN: The last row ticks: build in code. The written page from C27_06 slides onto the kit's drawing board; the blank grid slides away.
- **C27_16** *(slow)* Copy this: borrow the method, never the frame.  
  SCREEN: `MK.copyCard`: "Borrow the method, never the frame."
- **C27_17** That's how Claude watches.  
  SCREEN: Back at the desk from chapter 1: the contact sheet lies there and glows.
- **C27_18** Next, how it listens.  
  SCREEN: The glow passes to the headphones marked earshot. Into chapter 17.

---

## Length

Estimated the way `design/SCRIPT.md` does: 2.7 spoken words a second (a line at speed 0.92 takes longer), plus the pauses in `script_C27.json` (0.25 s within a thought, 0.5 s between thoughts, 1.0 s on the last line).

| # | Chapter | Words | Lines | Speech | With pauses |
| ---: | --- | ---: | ---: | ---: | ---: |
| 27 | Teach Claude a style from a video | 196 | 18 | 1:13 | 1:20 |

At Leda's measured pace (2.46 words a second) it runs nearer 1:26. If it must be shorter, cut C27_11 and C27_12 together first (the miss; C27_13 still holds), then C27_10. That leaves 157 words.

## PRONUNCIATION

No line carries a "say" yet. Listen for these first.

| Word | Should sound like | Fed to Gemini as | Sure? |
| --- | --- | --- | --- |
| animatic | an-ih-MAT-ik | animatic | **Check.** If it comes out wrong, add "say" with "animation" to C27_07 and C27_08 |
| golden-hour | as written | golden-hour | Yes |
| YouTube | as written | YouTube | Yes |
| Osita | oh-SEE-tah | Osita | Yes |

Numbers are written as words (twelve, forty-five, sixteen). Whisper may hear "12", "45-second", "16". Anchor shots on the heard spelling, as `audio/vo/WORDS_DIFF.md` does.

Kept out of the voice: the reference films' names and makers, Arcane and the Spider-Verse films, StillsLab, FrameThrower, Drive, the measured numbers (on screen only), Oren's name, and the generator's name.

## SOURCES

Claim → section of `research/09_style_from_video.md`, then the file it was checked against.

- **C27_01 to C27_03.** Claude does not watch a video the way a person does; it takes it apart and measures it: §0, §1.2, §1.3.
- **C27_02.** The video must reach the session as a file: §1.1. "The YouTube link the author first sent ... was not watched: YouTube blocks cloud servers"; "The author's copies came from their Drive": `P/design/REFERENCES.md` line 12. YouTube subtitles blocked from the container: `.claude/skills/cines-engine/references/research.md` line 38 (`origin/main`).
- **C27_04.** `contact_sheet.py`: "Each frame is labelled with its time" (`.claude/skills/cines-engine/scripts/contact_sheet.py` on `origin/main`); §3 step 3.
- **C27_05.** Shots, words a minute, colour: §3 steps 2 and 5. The numbers: `P/design/REFERENCES.md` lines 9, 10, 20 and 21 (334 and 198 shots; 163 and 157 words a minute; median shot 2.4 and 1.8 s); §2.2.
- **C27_06.** "Write the style down. In words, each claim pinned to a frame number or a timecode": §3 step 6. "What we borrow is grammar ...": `P/design/REFERENCES.md` line 3.
- **C27_07, C27_08.** 12 stills and a 45 s reference animatic: `7D/design/DECISIONS.md` (Look). The 16-frame sheet: `7D/design/refs/ref_video_sheet.jpg`; §2.1. The kit lines: `7D/kit/pov.js` lines 31, 35 and 620.
- **C27_09.** "The reference stills are style targets; nothing generated goes into the picture": `7D/design/DECISIONS.md` line 11; §2.1, §4. Every frame is drawn by Canvas 2D code: the same row.
- **C27_10.** "Frames from other films are never attached to a generation": `.claude/skills/cines-engine/references/ai-film.md` line 182 on `origin/ccr-a1ca9fd6-0m96vq`. The study frames "stay out of the repository and are never given to the generator": `O/design/STYLE_STUDY_environments.md` line 5. The prize frame board "is not committed (third-party frames)": `P/design/REFERENCES.md` line 12. §4.
- **C27_11, C27_12.** Lesson 72, `O/LESSONS.md` line 81: "my v2 kept the study's light plan but banned their signatures (saturated colour, teal against orange, flat colour-shapes of light) ... It came back as a pleasant, natural golden-hour painting, and the author re-sent the request." §2.4.
- **C27_13.** "Numbers say what a style does, not why it works"; Osita decides: §0, §1.3, §3 step 10.
- **C27_14 to C27_16.** The make-your-own steps: §3 steps 1, 2, 3, 6 and 8. "Borrow the method, never a frame": §0.
- **C27_17, C27_18.** The handover to chapter 17 (C17_01 opens "Mostly, Claude listens with earshot").

## Notes and things to confirm

1. **The clock.** 196 words, near the 190 asked for. Cuts under Length.
2. **Speed.** C27_16 carries speed 0.92. The Gemini tool does not read the field.
3. **Who made the 16-frame sheet** is not recorded. Its frame times match the handbook's `contact_sheet.py` exactly (§2.1), so the research says it was very likely made with that script. C27_08 says "The animatic became a page of sixteen frames" and does not say who made it.
4. **The Seven Days references are in the repository** (`7D/design/refs/`), while C27_10 says frames from other people's films stay out. Both hold: the references are Osita's own (how they were made is not recorded; the stills carry Google generative-AI credentials), not another film. They are not shown here either way.
5. **The later videos did not study a video again.** After Seven Days, the series copied the code (§5). That is why C25 says copying the kit keeps the look, and this chapter's only series case is the first video.
6. **The prize references** are named in `P/design/REFERENCES.md` and in chapter 22's notes; they stay unnamed here too. Chapter 22 already says Claude measured both. C27_05 shows only their numbers.
7. **"Once, Claude kept a study's light"**: lesson 72 is Claude's own lesson, written in the first person in `O/LESSONS.md`. The study was of 144 StillsLab frames of films the author named. None of those frames, and nothing the generator returned, is shown.
8. **Left out to save words**, all in `research/09`: the two Drive videos that gave only their words over the connector until they were downloaded directly (§1.1); TWELVE's grade from measurements (§2.3); The D-Word's StillsLab galleries (§2.5); The Weight of Heaven's reels and the style test that got "No not like this...." (§2.6); motion measured with 12 fps strips and frame differences (§3 step 4); MAGI-2 restyling the film's own first 30 seconds (§2.4).

## Fact check (4 December 2026)

A second pass read the cited files with `git show` on `origin/main` and on the two branches, and looked at `X/frames/seven_days_w-photo.png`. The reference stills and sheet were not opened for this pass; they are named only to keep them off screen.

- **Held as written:** YouTube blocked from the cloud and the Drive copies; `contact_sheet.py` labels each frame with its time; 334 and 198 shots, 163 and 157 words a minute, medians 2.4 and 1.8 s; "What we borrow is grammar ..."; 12 stills and a 45 s animatic; the 16-frame sheet; the three `pov.js` lines; "style targets; nothing generated goes into the picture"; "never attached to a generation" and "never given to the generator"; lesson 72's words.
- **Changed from the draft:** "a page of frames, each one numbered" became "each stamped with its time" (the script labels frames with their times). "Two reference documentaries came out at about two seconds a shot" left the voice for the screen (chapter 22 already covers measuring them). "One study left out what made its films distinctive" became "Claude kept a study's light but dropped what made those films special", which is what lesson 72 says happened: the study was right, the prompt built from it was not.
