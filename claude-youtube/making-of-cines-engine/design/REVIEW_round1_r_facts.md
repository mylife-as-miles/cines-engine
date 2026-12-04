# Review, round 1: facts on screen (reviewer `r_facts`)

*How We Make Films with Claude*, build of 3–4 December 2026 (sequences C00–C21 on the current narration clock, 1,290 s).
An independent check of every number, name, date, price, count, file name, command and quoted sentence drawn on screen,
against `research/01–04`, the files those notes cite, and the spoken line at that moment. I had not seen the work before
and did not make it. No rubric scores were asked of this reviewer.

## Verdict

The facts are in good shape. Of about 2,000 distinct strings drawn on screen, I found **no wrong number, date, price or
commit hash**. What needs fixing is one money figure attached to the wrong thing, one folder listing that names a file the
folder does not have, two disclaimer labels the author's standing rule does not allow, and a handful of trimmed quotes.
The one serious problem is not a fact: the two new chapters have narration and no picture yet.

No frame from anyone else's film, no illustrator-signed picture, no source credit or citation tag, no drawing of the
author, and no use of The Weight of Heaven's song or string theme were found (details under "The author's rules").

## Per chapter

| Seq | Chapter | Result |
| --- | --- | --- |
| C00 | Cold open | Clean. Title only; both Weight of Heaven inserts are picture only. |
| C01 | The hook | Clean. 36 takes, 489 s, $102, 267 credits quoted; 14 takes, 174 credits, 8:44; title page and logline word for word. One nit (F9). |
| C02 | What you'll get | Clean. The 18 chapter times match the clock to the second (the list is computed, and moved with the two new chapters). One nit (F11). |
| C03 | What cines-engine is | One medium (F3), nits (F9, F10). Hashes, dates, the 73 lines, the skill description and the DECISIONS entries all check. |
| C04 | Build your own | Clean. Script lengths 62, 53, 45; the contact-sheet output line; `git show cf8ede1a --stat`; Q15's 62.5 in four steps and "Go, 6 s (Recommended)"; 7.2, 7.0, 7.4. |
| C05 | The Weight of Heaven: the story | Clean. 42 beats in rows of 7, 4, 4, 7, 6, 5, 4, 5; Q01–Q26; 14:05, about 140 shots, 6:40; $10.67; the screenplay passage word for word. One nit (F11). |
| C06 | Look and camera | Clean on numbers (five hex colours; 4.5 / 5 / 4.5 and 5 / 4 / 3.5). One label (F4), one nit (F6), one layout note (F12). |
| C07 | References | Clean. 13, 20, 6, 12, 7, 6; rounds 2–5; $3.60; at most 8. One nit (F6). |
| C08 | The auteur prompt | Clean. Sixteen headings; Q13C as sent; Serath's voice paragraph is in Q10, Q11, Q12A, Q12B, Q13B; the 30 prompts from Q05 count to 30. One nit (F9). |
| C09 | Generating the takes | One medium (F2), one low (F5). The refusal text, the 12.5 credits, 992 × 432, $1.10 and $4.63 check. |
| C10 | Edit, grade and sound | Clean. 30 cuts; three looks; 25 effects; 82 %; 5:15 of 6:40. One nit (F9). |
| C11 | The D-Word: the story | Clean. The hierarchy, L47, L01–L04, L55 and its fallback check. Nits (F9). |
| C12 | A 2D look, and the references | Clean. The eight gallery counts add to 2,765; heading swaps match the 2D template; the titles and the take 5 table check. |
| C13 | Takes in CapCut | Clean. 1280 × 720, 24 fps, 30.04 s; ten cuts; the eight lines; the choices, faults and filter notes word for word. One nit (F8). |
| C14 | The free clean-up | One label (F4), one nit (F7). 36 tools, 13 fix scripts, 9,417 lines; the take times; 45 and 31.5 credits check. |
| C15 | Sound for the D-Word | Clean. Lyrics as sent; the wah-wah notes and the score's note lists are the real code; C minor, 64 BPM; −14 dB; +4 dB; 380 Hz–3.6 kHz. |
| C16 | The voice experiment | Clean to 895.7 s (858.84; the seven reference takes; 57 cards, 42 re-spoken, 15 kept; 42 of 42; 0.86 → 0.90; L41). Then F1. |
| C17 | How Claude listens and makes sound | Clean. Every earshot figure, the six bell takes, the Stable Audio command, the Lyria request, the five key shifts and the loudness targets check. |
| C18 | Skills, agents and reviews | Clean. The 20 commits and dates; the first review's nine scores; the still-short list. One nit (F7). |
| C19 | Where it falls short | Clean. 24 stills; −15.3 LUFS, LRA 13.9 (measured again here); the four line counts; 274. |
| C20 | Cost, and what we'd keep | Clean. Both receipts; the six Higgsfield items add to 174.26. |
| C21 | End card | Clean. |

## Findings

Times are global seconds on the narration clock.

### High

**F1. C16, 895.7–1085.4 s (14:55–18:05). The two new chapters have no picture.** The narration of the Blender
documentary chapter and the Crownfall chapter (lines C22_01–C23_20, 190 s) plays over the last shot of the voice chapter,
held frozen: the card "L41 · Anything that needs doing?", OLD, NEW, "GO ?" and the Copy-this card "Send one test line,
beside the old one, before you pay." The engine reports "sequence not built yet: B01_blender" and "G01_game". This is
work in progress, not a fault of C16, but no render should go out before those two sequences exist. When they do, their
on-screen facts need the same check against `research/05` and `06` (I did not check those notes).

### Medium

**F2. C09, 480.5–489.5 s. The fal meter gives the takes the whole fal bill.** Under "25 takes on fal", a meter labelled
"fal · Seedance" with "$0.2205 a second at 480p" stops at **$102.45**. That is everything spent on fal, including about
$10.89 of reference stills made on Seedream and Nano Banana (`research/01` §5 "Costs in total"; the film's
`design/DECISIONS.md` row "Spend so far"). The takes alone come to about $91.56. Chapter 20's receipt says so itself
("fal · generation ≈ $102.45 / of it, references $10.89"), so the two chapters disagree on what the takes cost.
*Fix:* stop the meter at about $91.56, or keep $102.45 and relabel the meter "fal · stills and takes" without "Seedance".

**F3. C03, 91.0–94.5 s. The folder named `ai-film/d-word/` lists a file it does not have.** The card is titled
`ai-film/d-word/` and lists `README.md`, `design/DECISIONS.md`, `tools/`, `audio/`, `out/`. The real folder holds
`STATUS.md`, `audio/`, `design/`, `edit/`, `prompts/`, `refs/`, `tools/`, `out/` and no `README.md`.
*Fix:* title the card `<studio>/<slug>/` (what `new_production.py` makes, and what the script's SCREEN note asked for),
or show a folder that has exactly these five, such as `claude-youtube/seven-days-of-no/`.

**F4. C14, 745.5–750.0 s, and C06, 306.5–310.0 s. Two disclaimer labels.** Under the kit-drawn face that shows the
failed flat shading: "drawn here: no frame was kept". Under the critics' grey placeholder frames: "his frames: never
shown here". The author's standing rule (26 November 2026, recorded in Claude's memory note on on-screen labels) rules
out tags of the "Reconstruction" kind as well as source credits; the narration is meant to carry that.
*Fix:* remove both. The drawing is plainly a drawing, and the grey tiles already read as withheld.

### Low

**F5. C09, 491.0–494.6 s. The Higgsfield meter never lands on a real number.** It runs up from 0 at 60 credits a second
and is cut at about 224 credits. Its code aims at 267, the film's total quoted, which had not been spent on 29 November
when the work moved. *Fix:* let it tick slowly from zero, or settle on a real figure before the cut (Q13's three takes
were quoted 117).

**F6. C06, 303–310 s, and C07, 382.0–385.5 s. Two counts of the same frames.** Each critic's card says "× 240"; a
minute later the StillsLab terminal says "about 230 Villeneuve frames". Both are in the record
(`edit/reviews/hall_v22_critics.md` line 3; `LESSONS.md` line 549), and both name the same four films, so on screen they
read as one thing counted twice. *Fix:* drop the count from the terminal ("> read StillsLab / for study / Villeneuve's
pages").

**F7. Two terminal commands would not print what is shown.**
- C18, 1160.5–1163.0 s: `git log --oneline -- .claude/skills/cines-engine` is followed by 20 dated lines from four
  branches. On this branch that command prints 5 lines and no dates; the 20 need `--all` and a date format.
  *Fix:* `git log --all --date=short …`, or drop the command and title the window "the handbook's 20 changes".
- C14, 719.0–724.0 s: `> ls tools/` prints `assemble_film.py`, `cel_look.py`, `clean_mark.py`, `fix_counter.py`, … and
  skips `assemble_intro.py`, `check_separation.py`, `clean_sheet_labels.py`, `final_fast.py`. *Fix:* `ls tools/fix_*.py`,
  or add a "…" line.

**F8. C13, 713.5–718.5 s. The fault note crosses from take 3's log to take 6's prompt.** The voice says "the last
take's mistakes into the next prompt". Take 4's prompt already carries those faults ("a character drawn twice in one
layout", "Stan with glasses, teal horn tips, a tail"). Of the three [NEGATIVE] lines shown for take 6, only "a character
drawn twice" comes from the three faults listed for take 3. *Fix:* pair take 3's log with take 4's prompt and show the
lines that match.

**F9. Quotations and file text trimmed without a mark.** None changes a fact; each is shown as the real words.
- C03, 98.5–102.0 s: "…I mistakenly positioned Karen above him." The sentence goes on "while developing Employee of
  Eternity."
- C11, 584.5–589.0 s: "Don't desaturate or turn Hell depressing. Keep the colours bright." The treatment goes on ", the
  others energetic, the background jokes happening."
- C11, 602.0–606.0 s: L02 reads "Don't you dare jam on…". The line is "Don't you dare. Don't you dare jam on me."
- C08, 399.5–457.0 s: the template heading reads "THEMATIC / SYMBOLIC LOGIC" (the file: "THEMATIC / SYMBOLIC /
  STRUCTURAL LOGIC"); at 431.5 s Q13C's title drops "THE TREATY HOUSE,".
- C10, 519.0–523.0 s: the cut script's first lines are reworded ("whole." for "playing whole; …", "the film has" for
  "the film already has").
- C01, 20.5–23.5 s: `def harmonic_fill(img, mask):` (the file: `(img, mask, iters=1500)`).
*Fix:* end a trimmed quote with "…", or use the exact text.

**F10. C03, 79.5–91.0 s. "1,803 commits · 5 Nov – 3 Dec" is a snapshot.** It is the count at 14:46 on 3 December
(`research/04`); all refs hold 1,825 now, and more by release. *Fix:* "1,800+", or leave it and accept the date.

**F11. Chapter names.** C05's chapter card (217–218 s) reads "The Weight of Heaven"; the list in C02 and
`publish/chapters.txt` call it "The Weight of Heaven: the story" (C11's card does read "The D-Word: the story"). In C02's
list the two new rows carry no times, where every other row does (14:55 and 16:31 on the current clock).

**F12. C06, from about 308 s. The thumbs-down cover the scores.** The three thumbs land on the HALL and YARD figures
of the first two cards, so the numbers the voice has just set up are hidden for the rest of the shot. *Fix:* land the
thumbs on the card headers.

## The author's rules

- **Other people's films:** none on screen. The critics' reference frames are grey tiles; the StillsLab shelf is blank
  frames; the Fantastic Mr. Fox note stands beside the D-Word's own frame; the FrameThrower card lists titles only. The
  Visual Bible page with numbered source notes (`out/media/b/bible-03.jpg`) exists in the media folder but no sequence
  draws it. No `*_study.jpg` and nothing from `style_test/` is registered.
- **Source credits and citation tags:** none. For the author's call: several chips name a script under a picture
  ("FILLED IN · remove_watermark.py", "PICTURE · clean_mark.py", "fix_k11.py", "toon_shade.py", "shape_bed.py",
  "pa_voice.py · FREE", "score_render.py"). The team note allows naming text; the script's own rules line says "no file
  names as captions". They name the tool that did the work, which is the subject, so I have not counted them as a breach.
- **The author is never drawn:** holds. Osita Miles appears as a name on the title page, on an empty director's chair,
  and as the label on quote cards. Where a quote card shows, the hero sometimes acts it (a thumbs-up at "Go, 20 credits",
  a shake of the head at "This new voices are bad"): that is the design's "you", not a portrait.
- **The Weight of Heaven's song:** not used. All 19 Weight of Heaven inserts have `audio: false`. The mix lays only that
  film's own made sound under the cold open (`stems_v9/bell.wav`, `air_above.wav`, `Q14_effects.wav`).
- **Small type that carries a fact** (other reviewers judge legibility; these sizes are measured): "quoted" under 12.5
  credits at 29 px (C09, 466.5 s); "the hand alone · 5 s" 34 px and "inside the scene's take" 32 px (C09, 511.5 s);
  "relit in code" 32 px (C07, 379.5 s); "two rounds" 34 px (C05, 247.0 s); the recipe's file list at 27 px (C04, 210.5 s).

## What I looked at

- Every string drawn with text, captured from the engine itself: a scratch tool rendered the film every 0.5 s from 0 to
  900 s and 1,085 to 1,290 s (every 5 s across the held stretch) and recorded each drawn string with its size, place and
  time. I read all of it, chapter by chapter, against the research notes and the spoken lines in `audio/vo/script.json`.
- The source files behind the figures: the two films' `DECISIONS.md`, `LESSONS.md`, `BEATS.md`, `screenplay.txt`,
  `prompts/` (Q13C, Q14, Q15, K02–K08, K13, I00), the sent prompts, the reviews, `VOICE_BIBLE.md`, the D-Word tools; the
  skill's files on this branch and on `origin/main`; `git log` and `git show` for every hash on screen; the Autopilot,
  One Too Many, House Ealdholt and Seven Days of No records on `origin/main`.
- Measured here, free and local: the D-Word final's loudness (−15.3 LUFS, LRA 13.9 LU, peak −1.3 dBFS) and the length of
  One Too Many's score take M06b (62.0 s).
- 48 frames at 960 px across all chapters, the strips of C00–C02, a sheet of the Weight of Heaven document stills, the
  list of all 338 registered stills (none missing) and all 47 video inserts with their sound flags.

## What I did not look at

- Text inside the real pictures beyond those sheets (reference sheets, boards, film frames) at full size in every shot.
- Motion, timing, staging, legibility and edge clearance, except where a fact was hidden or measured in passing.
- The mix by ear. I read the sound map and the insert flags only.
- The two new chapters' narration against `research/05` and `06`, and `publish/` (captions, description, titles).
- Lines under 0.5 s on screen could have slipped between my samples; the typing terminals were caught mid-word and at
  rest, so I do not expect any.

## Notes for the build

- `node tools/inserts.js <path>` ignores its argument: I ran it meaning to write into my scratch folder and it rewrote
  `out/inserts.json` from the current sequences (47 inserts, 8 with sound). That file is derived and git-ignored, and it
  now matches the current clock, but it was not mine to touch.
- `design/SCRIPT.md` still says the narrator is Kokoro `am_michael`, and its line C17_11 has Kokoro "reading this to you
  now". The spoken line and the screen ("Gemini · Leda · now") are right; only the document is behind.
- My scratch files are in `out/review/r_facts/`.
