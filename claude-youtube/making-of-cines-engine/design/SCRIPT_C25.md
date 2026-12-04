# How We Make Films with Claude: added chapter 25, "A narrated story series"

An added chapter for the explainer by Osita Miles (they/them), made with Claude. The author asked for it on 4 December 2026, during the build: "how Beyond the ordinary videos was made... Follow everything in their commits... I want to teach people how my cines engine work and even how to make their own". 209 spoken words in 16 lines. Narrator: Gemini TTS, voice Leda, like the rest. The lines for the voice are in `audio/vo/script_C25.json`. Every spoken fact comes from `research/08_youtube_series.md` (the SOURCES list maps each claim to its section), and each was checked again on `origin/main` itself with `git show`, `git log` and `git diff` (see "Fact check" at the end).

**Where it plays.** After the shorts chapter (`design/SCRIPT_C24.md`), before the motion-graphics chapter (`design/SCRIPT_C26.md`), then chapter 27 and chapter 17 (How Claude listens and makes sound). The number 25 is the chapter's id, not its place in the running order.

**How to read it.** As in `design/SCRIPT.md`. Each spoken line has its id, the same id as in `audio/vo/script_C25.json`. *(slow)* marks a line read at speed 0.92. Under each line, SCREEN says what we see and where the real material lives, for the edit. Paths are not text to print.

**Short names in the SCREEN notes.**

- `7D/`, `FB/`, `YC/`, `IT/` = `claude-youtube/seven-days-of-no/`, `claude-youtube/firstborn/`, `claude-youtube/youve-changed/`, `claude-youtube/i-told-one-person/` on `origin/main`. Read a file with `git show origin/main:<path>`.
- `K/` = the handbook's YouTube page, `.claude/skills/cines-engine/references/claude-youtube.md` on `origin/main`.
- `X/` = `/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/extra/youtube-series/`, stills the research rendered for free from the videos' code. A scratch folder that a reboot can clear; `research/08` §6.2 says how to render them again.

**Rules the screen keeps in this chapter** (from `research/08` §6 and the author's rules for the whole video).

- **The narrator.** The voice of these four videos is a real recording, not a generated voice. Say nothing, on screen or in the voice, about whose voice it is or its gender. The files disagree (note 3). Show the recordings as waveforms only; play none of them under this narration.
- **Beyond the Ordinary** is Osita's own name for the series. No file in the repository uses it. It may appear once as a title card, because the author named it.
- **The Seven Days of No references** (`7D/design/refs/`, 12 stills and `ref_video_sheet.jpg`) are not shown. The stills carry Google generative-AI Content Credentials, and the sheet is frames of the reference animatic. If the edit needs them, show `MK.withheld` (the frosted padlock card) with "12 stills · 1 animatic".
- Everything else here is Osita's own, drawn in code: thumbnails, style frames, sheets, the kit's code. Safe to show.
- Agents are small Claude Code windows, never faces. The author is never drawn: Osita's choices land on the empty director's chair (`MK.chair`) or as a cursor tap. Text on screen is 48 px or more.
- As everywhere in the film: no source credits, citation tags or file paths as captions. A video's title or a tool's name is naming text and may be printed.

---

## 25. A narrated story series

*Plays after the shorts chapter, before the motion-graphics chapter · 209 words · about 1.4 min*

- **C25_01** Osita also makes a narrated cartoon series, and calls it Beyond the Ordinary.  
  SCREEN: The row of six door icons; the Claude YouTube door lights. A title card: Beyond the Ordinary (naming text, the author's own name for the series).
- **C25_02** Four videos so far: Seven Days of No, Firstborn in an African Home, You've Changed, and I Told One Person.  
  SCREEN: The four thumbnails land in a row as each title is spoken: `7D/thumbs/thumb_a.jpg` (9 MISSED CALLS), `FB/thumbs/thumb_a.jpg` (CARRYING EVERYONE), `YC/thumbs/thumb_a.jpg` (THE ATM WENT OFFLINE), `IT/thumbs/thumb_a.jpg` (I AM A VAULT). Their lengths under them: 3:45 · 6:50 · 4:39 · 3:35. (Two things share a name: chapter 23 shows "the First-Born", a scene of Crownfall's opening film, as G01's clip `f_firstborn.mp4`. It has nothing to do with this video; do not reuse that clip or its stills here.)
- **C25_03** Each starts from a narration recording Osita sends: a real voice, not a generated one.  
  SCREEN: A sound file drops into a Claude Code terminal (an audio icon, no name, no face). It opens as a long waveform, the full length of one video. A chip: recorded · not generated.
- **C25_04** It is final, and it sets every timing.  
  SCREEN: A padlock closes on the waveform (nothing will be re-recorded or re-timed). A clock face rides along it: the waveform is the clock.
- **C25_05** Whisper, a free transcription model, runs locally and gives every word its time.  
  SCREEN: Typed in the terminal: `python3 tools/whisper_words.py` (the folder's own tool; Whisper small.en, run in overlapping windows, as `IT/tools/vo_edit.py` describes). Words pop out of the waveform as small tags, each on its own tick. Not chapter 17's word strip of `IT/audio/vo/words.json`: draw the tags in the kit.
- **C25_06** Every shot and every sound is pinned to a word, so a re-cut retimes itself.  
  SCREEN: Two real code lines from `IT/film/FILM.md` (lines 23 to 24): `const T = { card: W('Monday'), boss: W('your boss'), ... }` and `S.cue('footsteps', W('walks'), { n: 4 });`. A shot block and a sound icon hang from the word tags "Monday" and "walks". Then the waveform is cut and slid: the blocks slide with their words.
- **C25_07** The look was rebuilt in code from references Osita sent. We'll come back to how.  
  SCREEN: `MK.withheld` card, "12 stills · 1 animatic" (the references are not shown). Beside it, the code-drawn style frame `7D/frames/SF1_office.png` (the hoodie hero in his office, the boss walking past with a clipboard). A small arrow points forward: chapter 27.
- **C25_08** The engine came from the short films. Between videos, only its title and length changed.  
  SCREEN: The first line of `IT/film/engine.js`, cropped: "film engine ... ported from Long Distance's, itself from Autopilot's and One Too Many's". Then four copies of the file side by side, each 346 lines, with a diff bar between the first and the last: two lines change (the title comment and `TOTAL`). Chip: 346 lines.
- **C25_09** Each video copies the last one's kits, and adds to them.  
  SCREEN: Four kit drawers, one per video, each copied from the one before and taller. Counters run across them: expressions 15 → 23 → 28 → 32 · poses 18 → 31 → 42 → 45 · set drawings 29 → 56 → 89 → 108 (counted in `kit/pov.js` and `kit/sets.js` of each folder, research/08 §3.5).
- **C25_10** Old drawings must still render the same, pixel for pixel.  
  SCREEN: `YC/frames/SHEET_cameos.jpg` (the cameo casting sheet of the series' faces). An older sheet laid over a re-render of it, a diff overlay that stays black: 0 pixels changed (the colour-aware pixel diff added in commit 44ad09fb).
- **C25_11** The first video's commits ran over sixteen hours. Each later one, under two and a half.  
  SCREEN: Four commit strips on a time ruler: Seven Days 28 Nov 14:01 → 29 Nov 06:18 (34 commits) · Firstborn 17:55 → 20:24 (30) · You've Changed 13:38 → 15:53 (22) · I Told One Person 15:54 → 18:20 (23). Only the strips and their spans; the commit counts are small.
- **C25_12** This explainer runs on that series' engine, with its kits copied.  
  SCREEN: Pull back: the frame we are watching is drawn with the hoodie hero's kit (this video's own `film/engine.js` and `kit/`). The cursor taps the corner: a small label "kits copied from I Told One Person" fades in and out.
- **C25_13** To make your own: record the narration first, and time every word.  
  SCREEN: The handbook (`MK.book`) opens at its YouTube page (K/). Rows tick: record · time every word.
- **C25_14** Build the look as a kit, and check a style frame before going on.  
  SCREEN: Next rows tick: kit · style frame. Beside the page, `7D/frames/SF1_office.png` again, small, with a tick from the empty director's chair.
- **C25_15** Pin every shot to a word.  
  SCREEN: The row "W('word')" ticks. Below it, a packing list ticks off in one sweep (what each video shipped with, `publish/` in each folder): captions · chapters · titles · description · pinned comment · three thumbnails.
- **C25_16** *(slow)* Copy this: copy the kit, add to it, and check every old drawing still matches.  
  SCREEN: `MK.copyCard`: "Copy the kit. Add. Re-check old sheets." over the four kit drawers.

---

## Length

Estimated the way `design/SCRIPT.md` does: 2.7 spoken words a second (a line at speed 0.92 takes longer), plus the pauses in `script_C25.json` (0.25 s within a thought, 0.5 s between thoughts, 1.0 s on the last line).

| # | Chapter | Words | Lines | Speech | With pauses |
| ---: | --- | ---: | ---: | ---: | ---: |
| 25 | A narrated story series | 209 | 16 | 1:18 | 1:25 |

At Leda's measured pace (2.46 words a second) it runs nearer 1:32. If it must be shorter, cut C25_12 first (this explainer's own kits), then C25_10. That leaves 188 words.

## PRONUNCIATION

No line carries a "say" yet. Listen for these first.

| Word | Should sound like | Fed to Gemini as | Sure? |
| --- | --- | --- | --- |
| Osita | oh-SEE-tah | Osita | Yes |
| Beyond the Ordinary | as written | Beyond the Ordinary | Yes |
| Firstborn in an African Home | as written | Firstborn in an African Home | Yes |
| You've Changed | as written | You've Changed | Yes |
| Whisper | WISS-per | Whisper | Yes: heard right in chapter 17 |
| re-cut | REE-cut | re-cut | Check |
| series' | SEER-eez | series' | Yes |

Numbers are written as words (four, sixteen, two and a half). Whisper may hear "4", "16", "2.5". Anchor shots on the heard spelling, as `audio/vo/WORDS_DIFF.md` does.

Kept out of the voice: whose voice the recordings are, Lyria, the review scores, the kit counts, the engine's line count, the commit times.

## SOURCES

Claim → section of `research/08_youtube_series.md`, then the file on `origin/main` it was checked against.

- **C25_01.** A narrated cartoon series: §1. "Beyond the Ordinary" is in no file, commit or branch: §1.1, §5. The author's own name, from the request of 4 December.
- **C25_02.** The four titles and lengths: §1.2; each folder's `README.md`.
- **C25_03, C25_04.** No voice generated; "the author's recording ... is final and sets every timing": §0, §2.2; each video's `design/brief.md`.
- **C25_05.** Whisper small.en, run locally, word times: §2.2, §7 step 2; K/.
- **C25_06.** "Anchor every shot and sound cue to a word ... so a re-cut retimes the video": §2.5; K/. The `W('Monday')` lines: `IT/film/FILM.md` lines 23 to 27; `IT/film/engine.js` line 85.
- **C25_07.** The look from Osita's 12 stills and a 45 s animatic, rebuilt in code: §2.3; `7D/design/DECISIONS.md` (Look).
- **C25_08.** `film/engine.js` is 346 lines in all four (§3.5). Its first line: "ported from Long Distance's, itself from Autopilot's and One Too Many's". `git diff` between the four copies (measured for this check): only the title comment and the `TOTAL` length line differ.
- **C25_09, C25_10.** "A later video copies the kits and adds to them, never breaking them: old sheets must still render pixel-identical": §3.5; K/. The counts: §3.5. The pixel diff: commit 44ad09fb.
- **C25_11.** First and last commit touching each folder (`git log origin/main -- <folder>`, measured for this check): Seven Days 28 Nov 14:01 to 29 Nov 06:18; Firstborn 28 Nov 17:55 to 20:24; You've Changed 30 Nov 13:38 to 15:53; I Told One Person 30 Nov 15:54 to 18:20. §1.3 has the dates.
- **C25_12.** This explainer's look: "The Claude YouTube series' flat-cartoon kits and engine, copied from `claude-youtube/i-told-one-person`": `design/DECISIONS.md` (Look). Its `film/engine.js` differs from the series' only in how it works out the video's length.
- **C25_13 to C25_16.** The make-your-own steps: §7 steps 1, 2, 4, 6, 10. Packaging: §2.9 (each `publish/` folder: captions `.srt` and `.vtt`, `chapters.txt`, `titles.md`, `description.md`, `pinned_comment.md`; three thumbnails in `thumbs/`).

## Notes and things to confirm

1. **The clock.** 209 words, a little over the 200 asked for. Cuts under Length.
2. **Speed.** C25_16 carries speed 0.92. The Gemini tool does not read the field.
3. **Whose voice. The files disagree, so the script says neither.** `FB/design/brief.md` says "The narrator (a woman, off screen)"; `7D/audio/CREDITS.md` says "Narration: the author, Osita Miles. His own recording", which also uses the wrong pronoun for Osita (they/them); the lead may want that file corrected on its own branch, not here. The script says only that it is a real recording, sent by Osita, not generated. Ask the author before anything more is said.
4. **The engine did change, a little.** Research 08 says "The engine never changed". A `git diff` shows two changed lines in each later copy (the title comment and the length). The voice says "only its title and length changed".
5. **"Under two and a half hours"** is the span from a folder's first commit to its last. It is not a measure of working time: the sessions may have started before the first commit. The first video's sixteen hours include three review rounds that failed (chapter 18 says so: C18_07).
6. **Who wrote the words** of the four narrations is not recorded (§5). The script does not say.
7. **"We'll come back to how"** points to chapter 27 (`design/SCRIPT_C27.md`). If chapter 27 is cut, change C25_07 to "The look was rebuilt in code from references Osita sent." and drop the forward arrow.
8. **Not repeated from chapter 17:** the `IT/audio/vo/words.json` word strip and Whisper's command line appear there. C25_05 draws its own tags.
9. **Left out to save words**, all in `research/08`: the team of agents and who owns which files (§2.6), the sound (Lyria beds in one key, effects 12 to 15 dB under the voice, −14 LUFS: §2.7), the reviews (Seven Days never reached 7.5 and Osita signed it off; the other three passed at 7.7 or 7.8: §2.8), no Shorts made (§2.10), and the "Skill: what … taught" commits (§2.9).

## Fact check (4 December 2026)

A second pass read the cited files on `origin/main`, ran `git log` on each folder and `git diff` between the four `film/engine.js` files and this explainer's own, and looked at the four `thumb_a.jpg` files, `7D/frames/SF1_office.png` and `YC/frames/SHEET_cameos.jpg`.

- **Held as written:** the four titles; the recording as final and the clock; Whisper small.en; the `W('Monday')` lines in `IT/film/FILM.md`; the word-anchor rule and the pixel-identical rule in K/; 12 stills and a 45 s animatic (`7D/design/DECISIONS.md`); the kit counts; 346 lines in each engine; the engine's first line naming the three shorts; this explainer's kits copied from I Told One Person.
- **Changed from the draft:** "about two and a half hours each" became "The first video's commits ran over sixteen hours. Each later one, under two and a half." (Seven Days spans 16 h 17 min; the other three 2 h 15 to 2 h 29.) "The engine never changed" became "only its title and length changed". "A free speech model" became "a free transcription model" (heard aloud, "free speech" means something else). The recording line no longer says it is Osita's own voice.
