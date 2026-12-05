# How We Make Films with Claude: added chapter 24, "Animated shorts made in code"

An added chapter for the explainer by Osita Miles (they/them), made with Claude. The author asked for it on 4 December 2026, during the build: "Now I will also add to this how Claude Film like One Too Many, Autopilot, Long distance was made ... I want to teach people how my cines engine work and even how to make their own". 269 spoken words in 21 lines. Narrator: Gemini TTS, voice Leda, like the rest. The lines for the voice are in `audio/vo/script_C24.json`. Every spoken fact comes from `research/07_claude_film.md` (the SOURCES list maps each claim to its section), and each was checked again on `origin/main` itself with `git show` and `git log` (see "Fact check" at the end).

**Where it plays.** After the game-trailer chapter (`design/SCRIPT_C23.md`), before the series chapter (`design/SCRIPT_C25.md`), then chapters 26, 27 and 17 (How Claude listens and makes sound). The number 24 is the chapter's id, not its place in the running order.

**How to read it.** As in `design/SCRIPT.md`. Each spoken line has its id, the same id as in `audio/vo/script_C24.json`. *(slow)* marks a line read at speed 0.92. Under each line, SCREEN says what we see and where the real material lives, for the edit. Paths are not text to print.

**Short names in the SCREEN notes.**

- `OTM/`, `AP/`, `LD/` = `claude-film/one-too-many/`, `claude-film/autopilot/`, `claude-film/long-distance/` on `origin/main`. Read a file with `git show origin/main:<path>`.
- `K/` = the handbook's film page, `.claude/skills/cines-engine/references/claude-film.md` on `origin/main`.
- `X/` = the stills the research rendered for free from the films' own code: `/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/extra/`. A scratch folder that a reboot can clear; `research/07` §6.2 says how to render them again.

**Rules the screen keeps in this chapter** (from `research/07` §6.3 and the author's rules for the whole video).

- One Too Many: never frames 09 to 12 (`OTM/frames/F09_the_oven.jpg` to `F12_the_kitchen_erupts.jpg`). They are violent, and they also sit on `OTM/frames/SHEET_negative_space.jpg`, so that sheet is not shown either.
- Autopilot is about a child's death. Keep the tone respectful. No door frames (`AP/frames/A3_door.jpg`, `B3_door.jpg`, `C3_door.jpg`), so not `AP/frames/BOARD_looks.jpg` either (its third column is the door), and nothing from sequences Q11 and Q12.
- Long Distance has a twist. Never show its source prose (`LD/design/source_*.txt`), its README's first paragraph, its cast row in `LD/design/DECISIONS.md`, or the third column of `LD/frames/BOARD_looks.jpg` ("The screen between them"). Nothing on screen may say what the girlfriend is.
- No frames from other people's films. No paid generation: every picture here is committed or rendered from the films' own code.
- Agents and reviewers are small Claude Code windows, never faces. The author is never drawn: Osita's choices land on the empty director's chair (`MK.chair`) or as a cursor tap. Text on screen is 48 px or more.
- As everywhere in the film: no source credits, citation tags or file paths as captions. A film's title or a tool's name is naming text and may be printed.

---

## 24. Animated shorts made in code

*Plays after the game-trailer chapter, before the series chapter · 269 words · about 1.8 min*

- **C24_01** Three of Osita's short films are drawn entirely in code: One Too Many, Autopilot and Long Distance.  
  SCREEN: The small row of six door icons (chapter 3's building, shrunk to a strip, no exterior wide). The Claude Film door lights and opens on three title cards in a row, each with one frame under it: One Too Many over `OTM/frames/F05_seven_hands.jpg` (top-down card table, silhouette hands, blue cards), Autopilot over `AP/frames/C1_counter.jpg` (a phone and a chrome kettle seen through a window), Long Distance over `X/long-distance/frames/long_distance_Q01_9s_pillow.png` (he lies by the glowing phone on the pillow). Titles are naming text.
- **C24_02** Each starts from Osita's screenplay. It goes in word for word, and a tool numbers every line.  
  SCREEN: A screenplay page (drawn, not a real page: the real text of Long Distance must not be shown) drops into a Claude Code terminal. Typed: `python3 tools/parse_script.py`. Out comes a column of ids, each lighting in turn: S01 · A001 · L001 · L002 (the scheme in K/ line 19: S scenes, A action, L dialogue).
- **C24_03** Claude never changes a word. A cut is Osita's call.  
  SCREEN: One id in the column is struck through by a cursor tap from the empty director's chair. Claude's window beside it holds still, with no edit. (Autopilot's last line was cut by the author after a review: `AP/design/DECISIONS.md`. Do not show which line.)
- **C24_04** Then three rival looks draw the same three moments.  
  SCREEN: `OTM/frames/BOARD_three_looks.jpg`, slow push: three looks across, the same three moments down (cold open, seven hands, hand circle). Its title strip "ONE TOO MANY · THREE LOOKS" is naming text and may stay.
- **C24_05** For One Too Many, three independent judges scored them. Negative Space won, and Osita chose it.  
  SCREEN: Three small Claude Code windows (the judges) each drop a score card under a column of the board. Counters roll: 125.5 · 113 · 107 (`OTM/README.md`). The Negative Space column lifts; the empty director's chair gets a tick.
- **C24_06** For Autopilot, Osita chose Through Glass: every shot is framed through a pane.  
  SCREEN: `AP/frames/C1_counter.jpg` fills the frame; a thin drawn outline traces the window glass in front of the phone and kettle. Name chip: Through Glass. Then, small, the rendered mirror still `X/autopilot/frames/autopilot_Q05_40.4s_mirror.png` (the rear-view mirror): the outline traces the mirror's edge. No door frame.
- **C24_07** Voices come early, because each take's length sets the timing.  
  SCREEN: A timeline drawn in the kit: a row of voice takes as waveform blocks, each a different length; beat markers and subtitle bars snap to their ends. No numbers.
- **C24_08** For Long Distance, five voices auditioned for each role. Osita cast both by ear.  
  SCREEN: Two rows of five waveforms, him and her (`LD/audio/audition/him_1..5.mp3`, `her_1..5.mp3`; chapter 17 shows the him row too, so show both rows here, side by side). Under each row: 4 Gemini · 1 ElevenLabs (`LD/audio/audition/audition.json`). A cursor tap lights reel 3 in both rows; the chair ticks. Do not show the cast row of `LD/design/DECISIONS.md` (it gives the twist away).
- **C24_09** In One Too Many, the friends speak in moving type. Only the dispatcher speaks aloud.  
  SCREEN: `OTM/frames/F05_seven_hands.jpg` again, the red line "Who's that for?" pulsing where it sits. Then a single waveform on a phone-call strip: the dispatcher (9 lines, `OTM/README.md`).
- **C24_10** Autopilot voices a father and a radio. A small child's lines stay as type.  
  SCREEN: Two waveforms, one marked by a small father icon, one by a small radio icon (drawn in the kit, no faces). Below them a subtitle bar with no waveform: a short line of type in yellow. Use a neutral word or a blank bar, not one of the film's lines.
- **C24_11** A generated child's voice would more likely sound wrong than moving.  
  SCREEN: The empty waveform slot under the type stays empty; it fades. Hold on calm. Nothing from the film's ending.
- **C24_12** Long Distance voices everyone, with no narrator.  
  SCREEN: The two Long Distance rows from C24_08 come back, the chosen reels lit. A narrator slot beside them is drawn and greyed out.
- **C24_13** A spoken subtitle stays up for its take, plus about a third of a second.  
  SCREEN: A take as a waveform block; a subtitle bar under it, the same length plus a short extension. Chip: take + 0.35 s (K/ line 275).
- **C24_14** In Long Distance, the mouths follow each take, twelve times a second.  
  SCREEN: A waveform from `LD/audio/audition/him_3.mp3` with a row of twelve dots a second above it; a drawn mouth shape (a simple kit mouth, not the film's character) opens and closes on the dots. Chip: 12 a second (commit fa19cf03).
- **C24_15** Independent reviewers watched three rough cuts. The third still got: not ready to lock.  
  SCREEN: Three film cans in a row, 9:08 · 8:45 · 8:43 (`LD/design/REVIEW_cut1.md` to `REVIEW_cut3.md`). Two small Claude Code windows (reviewers) beside each. On the third, a stamp: NOT READY TO LOCK. Do not show the reviews' text: it talks about the twist.
- **C24_16** One more round of fixes, and the picture locked.  
  SCREEN: A short row of fix ticks (commit 9e2c0ec9, 24 Nov 13:24), then a padlock closes on a film strip (commit 88de17fc, 24 Nov 14:09: "mixed to the locked picture").
- **C24_17** It was mixed with no music. Three days later, Osita chose a sparse piano score.  
  SCREEN: A mixer strip with a music fader at zero; the line "No music." from the commit (88de17fc) as a one-line card. A calendar flips 24 to 27 Nov. Two small piano cues slide onto the timeline, both cut from one take (`LD/audio/score_plan.json`; commit c473e290: "a sparse score, chosen by the author (two cues from one Lyria take)"). The chair ticks.
- **C24_18** To make your own: the screenplay goes in word for word, every line numbered.  
  SCREEN: The handbook (`MK.book`) opens at its Claude Film page (K/). Its first row ticks: screenplay → S, A, L ids.
- **C24_19** Three looks of the same moments. Voices early, subtitles on the takes.  
  SCREEN: Two more rows tick on the open page: three looks · voices first. The OTM board and the waveform timeline flash small beside them.
- **C24_20** Review with fresh eyes, lock the picture, then mix the sound.  
  SCREEN: The last rows tick: fresh review · lock · mix. Beside the page, `LD/audio/score_plan.json` as a document, cropped to its cues list (show only the cue ids and times, not the "why" fields, which describe the film's story).
- **C24_21** *(slow)* Copy this: compare looks on the same moments, before you build a single scene.  
  SCREEN: `MK.copyCard`: "Same three moments, three looks" (the pin icon from chapter 2), over a small copy of the OTM board.

---

## Length

Estimated the way `design/SCRIPT.md` does: 2.7 spoken words a second (a line at speed 0.92 takes longer), plus the pauses in `script_C24.json` (0.25 s within a thought, 0.5 s between thoughts, 1.0 s on the last line).

| # | Chapter | Words | Lines | Speech | With pauses |
| ---: | --- | ---: | ---: | ---: | ---: |
| 24 | Animated shorts made in code | 269 | 21 | 1:40 | 1:48 |

At Leda's measured pace (2.46 words a second over chapters 1 to 21) it runs nearer 1:58. If it must be shorter, cut C24_12 first (Long Distance's casting stays on screen), then C24_13 (the subtitle hold). That leaves 247 words.

## PRONUNCIATION

No line carries a "say" yet. Listen for these first.

| Word | Should sound like | Fed to Gemini as | Sure? |
| --- | --- | --- | --- |
| Osita | oh-SEE-tah | Osita | Yes |
| One Too Many | as written | One Too Many | Yes |
| Autopilot | AW-toh-pie-lut | Autopilot | Yes |
| Negative Space | as written | Negative Space | Yes |
| Through Glass | as written | Through Glass | Yes. A name: listen that it is not read as "through the glass" |
| screenplay | SCREEN-play | screenplay | Yes |

Numbers are written as words (three, five, twelve, three). Whisper may hear "3", "5", "12". Anchor shots on the heard spelling, as `audio/vo/WORDS_DIFF.md` does.

Kept out of the voice: the scores (125.5, 113, 107), the cut lengths, the commit ids, Gemini and ElevenLabs (on screen only), Lyria, the film's characters' names, and anything about Long Distance's twist.

## SOURCES

Claim → section of `research/07_claude_film.md`, then the file on `origin/main` it was checked against.

- **C24_01.** Three films, all animated entirely in code: §0, §1.1. `OTM/README.md`, `AP/README.md`, `LD/README.md` ("animated entirely in code"). Screenplays by Osita: "Screenplay by Osita Miles" (`OTM/design/final_spec.json`), "Written by Osita Miles" (`AP/design/screenplay.txt`), "from the author's screenplay" (`LD/README.md`).
- **C24_02, C24_03.** Verbatim screenplay, `parse_script.py`, S/A/L ids, "Nothing on screen is ever retyped": §2.1, §7 step 2; K/ line 19. Cuts are the author's: §7 step 2; "After a review, the author cut" Autopilot's last line (`AP/design/DECISIONS.md`, Ending).
- **C24_04.** One brief, three looks, "the same three moments every look must draw, so the looks can be compared": §2.2; K/ line 21 (the looks-brief phase).
- **C24_05.** "Three looks were pitched and scored by three independent judges ... Negative Space won 125.5 to 113 ... and 107 ..., and the author chose it": §2.2; `OTM/README.md` line 19.
- **C24_06.** Look C, Through Glass, "Every shot is framed through a pane": §2.2; `AP/README.md` line 16, `AP/design/DECISIONS.md` (Look; the file opens "Settled with the author, Osita Miles").
- **C24_07.** "V.O. is voiced before the engine exists, because each take's length fixes subtitle holds and beat timing": §2.4; K/ (Voices early).
- **C24_08.** "Chosen by the author by ear from an audition of five voices per role": `LD/design/DECISIONS.md` (Cast). Four Gemini and one ElevenLabs voice per role, reel 3 chosen for both: §4; `LD/audio/audition/audition.json`.
- **C24_09.** The friends speak in kinetic type; the Dispatcher is the film's only spoken voice, 9 lines: §1.5; `OTM/README.md`.
- **C24_10, C24_11.** Daniel's voice-over (four British voices auditioned), the radio presenter voiced, "Her lines stay on screen as type: a synthetic four-year-old's voice is more likely to sound wrong than moving": §1.5, §2.4; `AP/design/DECISIONS.md` (Daniel's V.O., Radio presenter, Emily).
- **C24_12.** "No narration": `LD/design/DECISIONS.md` (Text). Every role voiced: §1.5.
- **C24_13.** "hold = take + 0.35 s (voiced)": §2.7; K/ line 275.
- **C24_14.** "mouth openness at 12 per second from each take; the phone's lines are never lip-synced": §2.7; commit fa19cf03 (24 Nov).
- **C24_15.** Three rough cuts, each reviewed by reviewers who "saw only the film and the screenplay"; cut 3: "The director's verdict was **not ready to lock**": §2.12; `LD/design/REVIEW_cut1.md` to `REVIEW_cut3.md`.
- **C24_16.** 9e2c0ec9 "Q09 to Q11 pre-lock fixes" (24 Nov 13:24), then 88de17fc "mixed to the locked picture" (24 Nov 14:09): §1.4, §2.12.
- **C24_17.** 88de17fc's body: "No music." c473e290 (27 Nov 08:29): "a sparse score, chosen by the author (two cues from one Lyria take)". `LD/design/DECISIONS.md` (Music): "One felt-piano motif heard twice ... the other choice was no music": §1.4, §2.9.
- **C24_18 to C24_21.** The make-your-own steps: §7 steps 2, 3, 5, 8, 11. Score after lock: §7 step 11 ("Rebuild the mix on the locked picture"); K/ line 341 (the score as a hook in `score_plan.json`).

## Notes and things to confirm

1. **The clock.** 269 words, near the 260 asked for. The cuts to make first are under Length.
2. **Speed.** C24_21 carries speed 0.92, as the slow lines of `script.json` do. The Gemini tool does not read the field.
3. **The handbook is wrong about the audition.** `K/` and research 03 say "five Gemini TTS voices per role". `LD/audio/audition/audition.json` has four Gemini and one ElevenLabs a role. The line says "five voices", which is true either way; the screen gives the split.
4. **Autopilot's review is not committed.** `AP/design/DECISIONS.md` says only "After a review". C24_03 leans on that row and shows no reviewer.
5. **One Too Many's making is not in git.** It arrived finished in one commit (`e77224e9`), so the judges' scores come from its README and `design/` files, not from a session we can see.
6. **Chapter 4 already flashes `AP/frames/BOARD_looks.jpg`** (C04_08), and that board's third column is the A3, B3 and C3 door frames that this chapter avoids. The lead may want C04_08 to show `OTM/frames/BOARD_three_looks.jpg` instead, or crop the Autopilot board to its first two columns.
7. **Chapter 17 also shows the Long Distance audition** (C17_11 labels `him_1..5.mp3` as "voice reels from the series"; they are a Claude Film's, not the series'). C24_08 shows both roles with the split, so the repeat earns its place. The lead may want C17_11 to show a series voice instead.
8. **Left out to save words**, all in `research/07`: the three looks' alt-looks (§2.2), the kit and `KIT.md` (§2.5), `FILM.renderAt(t)` (already in chapter 4), the YouTube cut of Autopilot (§2.13), the master's bitrate cap for grain (§2.10), the players (§2.14), and the times each film took (Autopilot's commits run about ten hours, from 25146e99 on 5 Nov 18:07 to 35955f6b on 6 Nov 04:21).

## Fact check (4 December 2026)

A second pass read the cited files on `origin/main` with `git show` and the commits with `git show -s`, not the research note, and looked at every picture named above (`OTM/frames/BOARD_three_looks.jpg`, `OTM/frames/F05_seven_hands.jpg`, `AP/frames/C1_counter.jpg`, `AP/frames/C2_mirror.jpg`, `LD/frames/BOARD_looks.jpg`, and the four stills in `X/`).

- **Held as written:** the three judges and the scores; "the author chose it"; Through Glass and its one-line doctrine; "Settled with the author"; the three screenplay credits; the verbatim parse and S/A/L ids; voices early; five voices a role, four Gemini and one ElevenLabs, reel 3 for both; the dispatcher's 9 lines; the child's lines as type and the reason, word for word; "No narration"; take + 0.35 s; twelve a second, and the phone never lip-synced; three rough cuts and "not ready to lock"; 9e2c0ec9 and 88de17fc on 24 Nov, "No music."; c473e290 on 27 Nov, felt piano, two cues from one take.
- **Changed from the draft:** "Osita wrote the screenplays" became "Each starts from Osita's screenplay" (all three credits checked). "Fresh reviewers" became "Independent reviewers" (the files' word). "Days later" became "Three days later" (24 to 27 Nov). "Twelve drawings a second" became "twelve times a second": the commit measures mouth openness twelve times a second; it does not say how many drawings.
- **Kept off screen after looking:** `AP/frames/BOARD_looks.jpg` (door column), the third column of `LD/frames/BOARD_looks.jpg`, `X/long-distance/frames/long_distance_Q06_53s_waterfall.png` (a close look at his kitchen and the photo strip on the fridge; kept off out of caution, so nothing hints at the twist), the text of every Long Distance review.
