# Review, round 1: the whole film as one (r_whole)

Reviewer: independent, first viewing, picture only. Date: 3 to 4 December 2026, 23:59 to 00:30 UTC.

**Verdict: not yet a pass as one piece.** Each owner's chapters are clear and well made on their own. Joined together
they show four hands: two different studios, two different stand-ins for the author, three kinds of screen and three
meanings for the terminal prompt. And a stretch in the middle has no picture yet: 196 s when I began, 94 s since the
Blender chapter landed at 00:20.

**Times** are on the current narration clock (re-timed at 23:55 on 3 December: 21:30 in all, with the two added
chapters spoken between C16 and C17). The existing strips were made before that, so their printed times from C17 on are
189 s early; I relabelled them. Format: `m:ss (global seconds)`.

## Scores (one set, the 22 built sequences judged as one film)

| # | Rubric item | Score | Why |
| ---: | --- | ---: | --- |
| 1 | Beat clarity, picture alone | 8 | Real sheets, prompts, takes and before/after pairs carry most beats with the sound off. The document runs (C03, C04, C08) need the voice. |
| 2 | Sync to the words | 8 | Every change sits on a word anchor. Late: the D-Word receipt's last line (21:00). Early: stars beside chapters that have no Copy-this. |
| 3 | The picture adds to the words | 8.5 | The film's best quality: it shows the real thing nearly every time. A few icon rows only decorate (C04 2:43, C20 21:01). |
| 4 | Characters and acting | 6.5 | The hero plays the author in B and C and a bystander beside the author's chair in D. Long single poses (C02, 20 s). A tear in C19. |
| 5 | Staging and composition | 7 | Mostly balanced. C20 leaves the lower half empty for 31 s; chapter cards land on empty frames (C16, C18, C20). |
| 6 | Motion | 7.5 | Nothing is frozen in the built chapters (a push or a build every second). Clips could only be judged as posters. |
| 7 | Phone text | 7 | Titles, chips and Copy-this cards (46 px) read. Document and terminal bodies are small; the lit line usually saves them. The list pull-back (1:10) does not read. |
| 8 | Pacing | 7 | Brisk, 3 to 7 s a shot. Fatigue from terminals and document cards in C03 to C04 and C17; C08 holds one layout for 31 s. |
| 9 | Tone | 8.5 | Warm, honest, wry (the toy key, the flame throwers). Two things to check with the author: their typed slips shown verbatim, and the crying hero. |
| 10 | Polish | 6.5 | No placeholder art, no grey boxes, no warnings. But the style changes at every owner join (findings 2 to 6). |
| | **Mean** | **7.45** | Bar: 7.5, nothing under 6. Just under the bar. |

The unbuilt stretch (finding 1) and the new B01 are not in these scores. With the hole, motion, pacing and polish
would be 3, 4 and 4, and the film fails outright. Once G01 exists and findings 2 to 6 are fixed, I would expect a pass.

## Findings, most damaging first

### 1. HIGH. A promised chapter has no picture: one shot is held for 100 s
- **Where:** B01 into C17, 16:25 to 18:05.4 (985.3 to 1085.4). Until 00:20 it was C16 into C17, 14:49.5 to 18:05.4.
- **Problem:** when I began, neither added chapter was built and C16's last shot (the L41 line card, the OLD and NEW
  speakers, the GO button, the Copy-this card) stayed up for 195.9 s. `film/seq/B01_blender.js` landed at 00:20 and now
  fills 14:55.7 to 16:31. `G01_game` is still missing, so B01's last shot (the hero at the studio desk under its
  Copy-this card) is held for 100 s while the voice tells the whole game-trailer chapter (C23, 16:31.9 to 18:04.5).
  Chapter 2 promises both chapters (1:00).
- **Fix:** build G01 (owner F), then review B01, G01 and their three joins (C16 to B01, B01 to G01, G01 to C17) in the
  next round. In every sequence, end the last shot and its Copy-this card at the chapter's own last word, not at the
  next sequence's first word, so an unbuilt chapter shows as an obvious hole and not as a frozen card.
- **B01 at a first, coarse look (one frame every 3 s, not reviewed):** it opens on A's building and closes in A's
  studio room, writes Claude's commands with D's bullet, and uses D's black chair for the author. Those are the same
  standards this review proposes below.

### 2. HIGH. The author has two stand-ins, and one of them is the hero
- **Where:** C05, C08, C09, C11, C13, C16 against C05 and C17 to C21.
- **Problem:** the rule is that the author is never drawn and the hero is "you". In B's and C's chapters the hero does
  the author's own acts while the voice names Osita: presses the button on "Osita did" (11:15, 675), lands the YES on
  line L47 (10:00, 600), taps "Go (Recommended)" (7:50, 470), bins the block-out on "Osita: it's not cinematic" (8:26,
  506), stands cross-armed while Osita's message is typed (7:28, 448), turns the new voice down (14:39, 879). In B's C05
  (3:47, 227) and all of D's chapters the author is an empty director's chair, named "OSITA MILES" in C05, and the hero
  stands beside it. In C06 (4:32, 272) the same chair drawing stands for Villeneuve and Cameron. Sound off, the hero
  reads as Osita for ten minutes, then as someone else from 18:05.
- **Fix:** D's convention becomes the standard. The author's decisions come from, or land on, the chair: the YES stamp,
  the Go tap (a cursor, not the hero's hand), the note, the sign-off. The hero only watches, points and reacts. The
  author's chair is D's black one everywhere (D and the new B01 already use it; black also keeps it apart from the
  hero's teal). B's C05 swaps its teal chair for it and keeps "OSITA MILES" on the back, which teaches the viewer whose
  chair it is; the name can return once at 18:05. B's teal and orange chairs stay for C06's two directors only. Move
  the chair into the shared `film/mk.js`.

### 3. MEDIUM. The terminal prompt means three different speakers
- **Where:** C03, C05, C06, C07, C08, C12, C13, C14, C17 to C19.
- **Problem:** `>` is the author typing in C03 (2:01, "We will be working on D Word"), C08 (7:28, "Are you still using
  this my prompt!?") and C12 (10:17, with a name line "Osita" that no other owner uses). The same `>` is Claude's own
  step in C05 (3:51 "into beats"), C06 (5:16 "design the wide / square on / radial balance"), C07 (6:21 "read
  StillsLab"), C13 (11:20 "package") and C14 (11:59 "ls tools/"). D writes Claude's actions with an orange bullet (18:09,
  20:28). At 5:16 the screen reads as if the user asked for the square-on wide; the story is the opposite (Claude designed
  it, Osita called it a toy).
- **Fix:** one convention in `MK.term`, D's and A's together: `>` only for words the author typed; an orange bullet for
  what Claude does; `$` for a shell command. B changes five lines, C changes two and drops the "Osita" name line (or
  every owner adds it: choose one).

### 4. MEDIUM. The studio is two different rooms, and absent for ten minutes
- **Where:** C00 to C04 against C17 to C21; C05 to C16.
- **Problem:** A's studio (0:10 to 3:36) is a cream panelled wall with a dado rail and a plank floor, a small laptop on
  a table. D's (18:05 to 21:30) is a flat orange wall with a floor line, a large laptop, a black-backed chair and a
  bracket shelf. B and C have no room: flat colour, sometimes a brown band (C08 7:28, C09 7:38, C12 10:18). The script's
  callbacks depend on one place: "the desk from chapter 1" (C04 2:41), "the headphones from chapter 1" (C17 18:05),
  "the film can from chapter 10" (C19 20:42). The film opens on one wall and ends on another.
- **Fix:** A's room is the standard (it is the first thing seen, under the title). `MKD.studio` draws its furniture on
  `MKA.studio(c)`; the end card uses the same wall as the opening title. B and C each stage one beat a chapter in the
  room (the chapter-card shot is the natural one: C09's envelope desk, C12's light-box desk, C13's button).

### 5. MEDIUM. The handbook, the shelf and the film can are redrawn by each owner
- **Where:** C01, C03, C04, C10 against C18 to C21.
- **Problem:** the handbook is the film's main symbol. In A it is an upright teal book with a star (0:41, 1:48, 2:10),
  and "the book on the shelf gets one page thicker" at 3:30 (210). In D it is a flat-lying book with cream pages (19:19,
  20:34, 21:12, the end card), and D's shelf carries three unlabelled coloured books as well. The closing image at
  21:12 (1272) does not match its set-up at 3:30. The can: B's is a large can on a bare plank labelled "CUT 32 · 5:15"
  (9:15, 555); D's is a small grey can that sits on the shelf from 18:05 and is named by a chip at 20:42. The shelf: A's
  holds the merged films' thumbnails (2:10); D's is a small bracket shelf.
- **Fix:** A's book (`MKA` book with the star) everywhere, growing thicker the same way at 3:30, 19:19 and 21:12. A's
  shelf with the thumbnails in D's studio; D's three plain books go. B's can with its label is the one on that shelf,
  and it appears there only after C10 has put it there.

### 6. MEDIUM. Real clips sit in three kinds of screen
- **Where:** C01, C03, C19 against C05 to C10, C12 to C16, and C11.
- **Problem:** A and D play clips in a thick dark monitor bezel (0:27, 1:25, 20:10). B and C use a thin cream frame;
  B puts it on a full-frame near-black slate (3:39, 4:05, 4:50, 5:15, 7:12, 8:00, 8:47 and more), so chapters C05 to
  C10 flip between pastel and near-black about twenty times and C10 is dark for about half of its 46 s. C11 plays clips
  full frame with no screen (9:26, 9:40) while C12 and C13 frame them.
- **Fix:** two rules in `MK.screen` / `MK.clipFrame`. A moving clip plays on the dark-bezel monitor on the chapter's
  background (A's version, which is also style frame A). A still, a sheet or a before/after pair is a cream-framed print
  (B's and C's version). Keep the dark slate for one or two beats a chapter where the clip is the whole point (the
  refused takes, the toy wide). C11 puts its two full-frame clips on the monitor, or the film keeps full frame for the
  cold open only.

### 7. MEDIUM. The chapter list does not quite match what follows
- **Where:** C02, 0:48 to 1:14 (47.9 to 74.1); C05 3:36.
- **What holds:** the order is right and all 18 printed times equal the real chapter starts.
- **Problems:** (a) the two added rows ("A documentary built in Blender", "A game trailer") have no times; (b) a star
  lands beside every row on "one thing worth copying", but C17, C19 and C20 have no Copy-this card; (c) C05's card
  reads "The Weight of Heaven" where the list says "The Weight of Heaven: the story" (C11's card does carry ": the
  story"); (d) the pull-back at 1:10 to 1:14 shrinks the list to about 23 px text; (e) the hero holds one pointing pose
  from 0:49 to 1:09.
- **Fix:** times on the two rows once B01 and G01 exist; stars only where a card exists, or give C17 a card on "Claude
  measures. The author's ears decide."; C05's card takes the list's title; stop the pull-back at a size where group
  headers still read (48 px) and let the rows go; change the hero's pose with each group.

### 8. MEDIUM. The video opens on silence
- **Where:** C00, 0:00 to 0:01.9, and 0:03.8 to 0:05.7.
- **Problem:** the first clip is The Weight of Heaven's cathedral, picture only, and by the sound plan the music bed does not start until
  0:10.4. The first two seconds of the video are silent, and a second silent hole follows Stan's finger. The script's
  order began on Stan's finger with its own sound, and used the raw takes (which have their own sound) for The Weight
  of Heaven.
- **Fix:** open on the D-Word finger. Use the raw takes with their own sound for the two Weight of Heaven inserts
  (`Q13C_t1.mp4`, `Q14_scene.mp4`, as the script says), never the cut that carries the song.

### 9. MEDIUM. Notes to the reviewer, and file names, as captions
- **Where:** C06 5:06 (306); C14 12:25 (745), 12:33 to 12:47; C15 13:53.
- **Problem:** the chip "his frames: never shown here" and the caption "drawn here: no frame was kept" are disclosure
  tags. The author's standing rule is no such tags on screen, and the script's own rule adds "no file names as
  captions". C puts file names under pictures as chips: `fix_k04.py`, `fix_counter.py`, `fix_k11.py`, `toon_shade.py`,
  `shape_bed.py`, `pa_voice.py`.
- **Fix:** remove both disclosure lines (the grey placeholders and the kit drawing already say it). Show a file name
  only inside a real window (a terminal title, a file list), as A does; under a picture use what it is ("fixed in code
  · $0").

### 10. MEDIUM. Chapter 20 is thinly staged, and its pay-off line is on for half a second
- **Where:** C20, 20:44 to 21:16 (1244 to 1276).
- **Problem:** the hero stands small at bottom centre for the whole 31 s under receipts and icons that hang at the top;
  the lower half is empty. The D-Word receipt's last line ("29 hours · finished") finishes printing at 21:00.4 and the
  shot cuts at 21:00.9. From 21:01 to 21:04 the frame holds five empty shadows and the hero. The hero's head overlaps
  the second receipt's edge.
- **Fix:** stage it in the studio (finding 4): receipts print from the laptop at eye level beside the hero, who reads
  them. Print the last line on "twenty-nine hours" or hold 1.5 s after it. Drop the empty shadows; let each icon arrive
  on its word.

### 11. MEDIUM. Chapter 19's recaps redraw the beats they recall
- **Where:** C19, 20:14 to 20:33 (1214 to 1233).
- **Problem:** the voice experiment, the toy wide, the Q08 rounds and the exhausted balance return in D's own drawing
  (new meters, a wind-up key, red crosses, a fuel gauge), not as B and C showed them (C16's two bars at 14:30, the
  model on a table at 5:23, the REFUSED stamp at 4:08, the fal meter and terminal at 8:08). The viewer has to work out
  that these are the same events.
- **Fix:** reuse the owners' helpers and layouts, smaller and dimmed, so each recap is recognised at once; keep the toy
  key as the one new joke.

### 12. LOW. Terminals and document cards wear thin in three places
- **Where:** C03 to C04 (1:31 to 3:24), C08 (6:40 to 7:11), C13 (11:32 to 11:47), C17 (18:05 to 19:05).
- **Problem:** A shows eight terminals and seven document cards in under two minutes, each with the hero pointing at a
  lit line. C08 holds one layout (the sixteen-heading list at left, a panel at right, a small still hero) for 31 s. C13
  is 15 s of paper pages with no figure in view. C17 types a command or a prompt in about half of its sixteen shots. No stretch passes 40 s, but
  these are where attention will drop.
- **Fix:** in C04 turn two steps into objects (step 2 as the book, step 9 as the reviewers already do). In C08 push in
  on the lit heading for VOICE DNA and FINAL STATE. In C17 let two commands be results only.

### 13. LOW. The title is two different lock-ups
- **Where:** C00 0:10.4; C21 21:20.9 (1280.9).
- **Problem:** the opening title is capitals on two lines with "WITH CLAUDE" in yellow and a cines-engine chip. The end
  card is mixed case, white, three lines, no chip. The end card's title also reaches x = 745, about 105 px into the
  right two-thirds.
- **Fix:** A's lock-up on the end card, scaled to end by x = 640.
- **What holds:** everything else on the end card is in the left third, the right side is a calm gradient for 9.2 s,
  and the frame keeps a slow drift.

### 14. LOW. The agents and reviewers are a different cast each time
- **Where:** C04 3:09 and 3:13 (189, 193); C06 5:03; C18 19:23 and 19:41 to 19:48.
- **Problem:** A's six agents stand in a row with coloured chips (Characters, Sets, Engine...). D's six are badge faces
  round a table with teal lower-case chips and other faces. The three reviewers holding 7.2, 7.0 and 7.4 appear twice
  (3:09 and 19:44) with different people.
- **Fix:** D's table and faces are the standard (it is their chapter); A's C04 beats use the same faces and chip
  colours, so 19:23 pays off 3:13.

### 15. LOW. Small things at the joins
- C16's chapter card sits on an empty frame for about 1.5 s (14:09, 849); C18's nearly so (19:19); C20's card is
  mid-frame where every other card is at the top.
- C17's card overlaps the film can on the shelf (18:06, 1087).
- C11 to C12 is a straight cut (10:12) where the other chapter joins wipe; the wipe bar is purple at C18 to C19 and
  orange elsewhere.
- Chip text is upper case in B and C, lower case in D, mixed in A. Choose one (upper case for names of things, as B).
- C19 opens on the hero grey and crying (20:09, 1209). A wry or rueful look fits the film's tone better.
- The author's typed messages are shown with their slips ("this my prompt", "This new voices are bad"). It is honest
  and it is the real thing; confirm with the author that they want them verbatim.

## The six questions

**(a) Consistency.** Shared and steady: the hero's drawing, the chapter ribbon (`STAGE.chapterCard`), the Copy-this
card (`MK.copyCard`, 1180 px wide, 46 px text, the same motion every time), the fonts, the teal and orange palette, the
orange wipe. Not steady: the studio, the chair, the book, the shelf and can, the screens, the terminal prompt, chip
case, the title lock-up, the agents' cast (findings 2 to 6, 13, 14).

| Object | A (C00 to C04) | B (C05 to C10) | C (C11 to C16) | D (C17 to C21) | Standard |
| --- | --- | --- | --- | --- | --- |
| Studio room | cream panelled wall, plank floor | none (flat colour) | none (flat colour, brown band) | flat orange wall, floor line | A's room, D's furniture |
| The author's chair | none | teal canvas, named; camera and book variants | none | black back, thin legs | D's, with B's name on it |
| The author is | their typed words | the chair (C05), and the hero's acts | the hero's acts, "Osita" name line | the chair | the chair (D) |
| Handbook | upright teal book, star | none | none | flat book, cream pages | A's |
| Shelf and can | plank with film thumbnails | bare plank, labelled can | none | bracket shelf, books, plain can | A's shelf, B's can |
| Clip screen | dark monitor bezel | cream frame on a dark slate | cream frame; full frame in C11 | dark monitor bezel | monitor for clips, cream frame for stills |
| Terminal prompt | `>` author, `$` shell | `>` author and Claude | `>` author (named) and Claude | bullet for Claude | `>` author, bullet Claude, `$` shell |
| Chips | mixed case | upper case | upper case | lower case | upper case |
| Title | capitals, yellow line, chip | | | mixed case, white | A's |

**(b) Joins.** All 21 joins between built chapters are clean: the Copy-this card fades in 0.3 s, a wipe or a cut, the
new chapter's first shot with its card. No repeated title and no card over a card. The one broken join is into C17
(finding 1). Small things are in finding 15.

**(c) Variety and fatigue.** No built stretch looks the same for 40 s. The nearest are C08's list (31 s), C04's
clipboard and terminal run and C17's typed commands (finding 12). Waveform lanes run for most of 13:26 to 14:29; the
two added chapters will separate them from C17's. The hero points a great deal in A and hardly acts in D.

**(d) The promise.** Order and times match (finding 7). Not delivered yet: the game trailer (finding 1), and
"each step ends with one thing worth copying" for C17, C19 and C20.

**(e) The first 30 s and the last 20.** The opening works: five real cuts, the title, two posters, the author's name
on a title page, hard numbers by 0:26, the twist at 0:36. Its one fault is the silent first two seconds (finding 8). The end works: the studio, the wave, the title held 9 s with the right side calm
(finding 13).

**(f) The honest thread.** The words keep it throughout, and so do most pictures: "Written by Osita Miles" at 0:16,
the author's own messages, the refusals, the receipts, the closing line. Two things blur it on screen: the hero doing
the author's acts (finding 2) and Claude's steps typed at the author's prompt (finding 3).

## What I looked at

- All 22 contact sheets (`out/strip_C00.jpg` to `strip_C21.jpg`, one frame a second), cut into 38 relabelled pages.
- My own renders on the current clock: six frames at each of the 21 joins (as they stood before B01 landed); two
  frames of each of the 19 chapter cards; each owner's studio, chair, shelf, book, can, screens, terminals and chips at
  full size (about 60 frames); the first 47 s (33 frames); the last 20 s (17 frames); the unbuilt stretch (10 frames,
  then 35 once B01 landed); the chapter list (11 frames); 32 frames at 480 px wide for phone reading.
- A scan of the sheets for stretches where almost nothing changes for six seconds: only clip posters, which is expected.
- `design/BUILD.md`, `design/OUTLINE.md`, `design/SCRIPT.md`, `audio/vo/script.json`, `audio/vo/words.json`, the shot
  list of every sequence, `out/inserts.json`, the music plan in `audio/sound_map.json`.
- Scratch files: `out/review/r_whole/` (`notes.txt`, `shots.json`, the sheets `s_*.jpg`).

## What I did not look at

- The sound: no narration, mix or clip audio was heard. Sync is judged from word anchors and the word under each frame.
- The real clips in motion: they render as still posters before the inserts are laid in.
- G01: not built. B01: it landed at 00:20, twenty minutes into this review; I saw it once at one frame every 3 s and
  did not review or score it.
- The facts on screen (another reviewer has them), and the other reviewers' round-1 files (kept unread, to stay
  independent).
- Motion at 0.1 s steps, except around the joins (0.2 to 0.5 s steps).

## Two notes for the build, outside the picture

- `out/cuesheet.json` (23:10, total 1097 s) and `out/mix/making_mix_nofx.wav` (23:19) were made before the narration
  was re-timed at 23:55. Everything after 14:55 in them is 189 s early.
- The existing strips for C16 to C21 print the old clock. Re-render them before the next round.
