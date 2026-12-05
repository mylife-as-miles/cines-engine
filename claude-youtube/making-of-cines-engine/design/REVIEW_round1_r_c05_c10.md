# Review, round 1: chapters C05 to C10 (The Weight of Heaven)

Reviewer label `r_c05_c10`. Independent: I had not seen this work and did not make it. Nothing in `film/`, `kit/`, `tools/`,
`audio/` or `design/` was edited except this file. Scratch renders are in `out/review/r_c05_c10/`.

**The clock.** All times are global seconds on the narration clock as it stood on 3 December at 23:12
(`audio/vo/words.json`; C05 starts at 216.46 s). The strips already in `out/strip_C05.jpg` to `strip_C10.jpg` were made
before that re-time and are 3.19 s early, so I rendered fresh ones. Each fix also names its word anchor, in case the
narration moves again.

**Verdict.** Three of the six chapters pass (mean 7.5 or more, nothing under 6): C05, C07, C09. Three do not: C06 (7.10),
C08 (7.10) and C10 (7.45). No score is under 6. The six together average 7.46.

## Scores

Rubric: 1 beat clarity with the sound off · 2 sync to the words · 3 the picture adds to the words · 4 characters and acting ·
5 staging and composition · 6 motion · 7 phone text · 8 pacing · 9 tone · 10 polish.

| Chapter | Span (s) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | Mean | Bar |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C05 the story | 216.46–262.96 | 8 | 8 | 8 | 6.5 | 7 | 8 | 7.5 | 7.5 | 8.5 | 7.5 | **7.65** | passes |
| C06 look and camera | 262.96–336.53 | 6.5 | 6.5 | 8 | 7.5 | 6.5 | 7.5 | 7.5 | 6.5 | 8 | 6.5 | **7.10** | fails |
| C07 references | 336.53–399.17 | 7.5 | 8 | 8.5 | 7 | 6.5 | 8 | 7.5 | 8 | 8.5 | 6.5 | **7.60** | passes |
| C08 the auteur prompt | 399.17–457.50 | 7.5 | 7.5 | 8 | 6 | 6.5 | 7.5 | 6.5 | 6.5 | 8 | 7 | **7.10** | fails |
| C09 generating the takes | 457.50–517.09 | 8 | 8.5 | 8.5 | 7 | 7 | 8.5 | 7.5 | 8 | 8.5 | 7 | **7.85** | passes |
| C10 edit, grade, sound | 517.09–563.08 | 6.5 | 8 | 7.5 | 7 | 7 | 8 | 7 | 7.5 | 9 | 7 | **7.45** | fails (by 0.05) |

What is good across all six, in one line: the real material is there and it is the right material (the screenplay page
struck in red, the 64 references, the prompt beside its take, fal's own refusal, the real waveforms), every shot is on a
word anchor, nothing is frozen, and the tone is honest about what went wrong.

## The rules, checked

| Rule | C05–C10 |
| --- | --- |
| No frames from other people's films | Kept. The critics' frames are grey blanks, the StillsLab shelf is blank, Villeneuve and Cameron are chairs and diagrams |
| No illustrator-signed style pictures | Kept |
| No source credits or citation tags | No credits. Two tags to look at: "his frames: never shown here" (C06, 306.2–309.6) is a disclaimer tag, and "Q09 · 12 FINDINGS" (C09, 467.7–470.0) reads as a document reference |
| The author is never drawn | **At risk.** The hoodie figure performs the author's own acts on the very words that name them: C05 249.66 ("Osita's note: remove"), C06 324.5 ("Osita said it looked like a toy"), C08 447.65 ("Osita pasted the template back and asked"), C09 470.04 ("Osita says go") and 506.50 ("Osita: it's not cinematic"), C10 554.88. In C05 at 227.30 the author is an empty chair named OSITA MILES; twenty seconds later the figure is doing the author's part. A viewer will take the figure for Osita |
| The Weight of Heaven's song never used | Kept. Every clip is `audio: false`; the song and theme are drawn as silent sleeves |
| Phone text (titles 64, lines 48) | Mostly 46–52 px. Under it: template rows 31 px and the two-column check 30 px (C08), grade look names 32 px (C10), corkboard counts 36 px (C07), price-tag second lines 36 px (C05, C09, C10), chips at 38 px (C05, C06) |
| 60 px clear of the edges | Broken in C06 (290–298, 284–285), C07 (357.6–359.4), C08 (404.9–431.5, 447.7–452.4) |
| Something changes every 4–8 s | Kept. Measured: the longest drawn span with no local change is 3.75 s |
| The voice tells, the screen shows | Mostly. Four of the six "Copy this" cards are the spoken sentence nearly word for word (C05, C07, C08, C10) |

## C05 · The Weight of Heaven: the story (7.65, passes)

Behind the scores: the chain of beats reads with the sound off (the film, the underside, her sheet and her in the film, the
chair with the pages, 42 beats, 26 paid shots, 14:05 to 6:40, two rounds refused, the bin, the struck line). Sync is clean.
Acting is the weak score.

1. **Medium · 233.3–235.06 ("A beat is one change").** The B06 card is the only place the film says what a beat is, and its
   three lines (15 words) are fully visible for 1.4 s. It also lands on the grid with half-hidden cards sticking out
   beside and under it (B28, the tops of row VIII). *Fix:* keep two lines ("B06 · THE BARGE LETS GO" and "THE TURN: the
   weight is added."), dim the grid to 30 % while the card is up, and hold the card another second by moving the cut to
   the shots from `W('then into shots')` to `W('one paid generation')` (236.56).
2. **Medium · 216.46–219.24 (and 243.4–244.9, 354–355.9, 400–404.9, 471–473.9).** The figure's `happy` face is a wide grin
   with the eyes shut. As the first reaction to the cathedral opening of a solemn film it reads as laughing at it, and he
   cannot be "looking up" with his eyes closed. *Fix:* `expr: 'proud'` (open eyes, a smile) or neutral wherever he is
   looking at something; keep `happy` for a beat that is a win.
3. **Medium · 249.66–252.70 ("Osita's note: remove what is not good").** The figure raises a hand and the takes go in the
   bin: he is the author here. *Fix:* the note slides in as a card from the OSITA MILES chair with those words, the takes
   fall by themselves, and the figure watches.
4. **Low · 242.3–244.9.** On "Osita cut it to six minutes forty" the pointing arm is level and aims at empty space; the
   bar is 300 px above the hand, and the lower left of the frame is empty for 6.6 s. *Fix:* bring the bar down to
   y ≈ 470 so the arm meets its end, with "140 shots → 66" under it.
5. **Low · 216.5–218.5, 227.9–230.8, 247.5–249.7.** Small and doubled text: the chapter card and the chip under the screen
   both say THE WEIGHT OF HEAVEN; "SCREENPLAY · 3RD DRAFT" and "VISUAL BIBLE" are 38 px; "two rounds" on the price tag is
   36 px. *Fix:* no chip under the screen while the card is up; chips at 48 px; the tag's second line at 44 px.

## C06 · Look and camera (7.10, fails)

Behind the scores: the ideas are the best in the six chapters (the split frame, each colour with its owner, the plan view
with EMPTY, near/mid/far on the film's own frame). It fails on one beat that says the opposite of the line, two that are
gone before they can be read, and a run of edge and overlap faults. Also noted, below the five: the bible's title strip
shows "Light above, heavy below" from 263.66, 2.6 s before the voice gets to the four words (266.28); the two panels of
THE STANDARD arrive 1.8 s and 1.2 s before their lines; the strip's crop slices through a line of text at its bottom
edge; the critics' scores do not say "out of 10".

1. **High · 278.3–281.7 ("Borrow the method. Never copy a frame.").** An empty dashed frame is captioned "the method" and
   then gets a red cross. With the sound off it reads "the method: no". With it on, the picture contradicts the voice.
   *Fix:* on "borrow the method" a dashed arrow runs from each chair to a small notebook between them, "THE METHOD" with
   a tick; on "never copy a frame" the empty frame comes in captioned "A FRAME" and the cross lands on that.
2. **High · 288.36–290.38 ("Osita sent composition reels too").** The twelve composition diagrams, the chapter's best
   drawing, are complete for 0.7 s and then cut. Nobody can read twelve labels in that time. *Fix:* hold them through
   "Since then, every shot names one composition" (to about 293.4), light the five that Q14 uses on "names one
   composition", and cut to the Q14 board on `W('and every shot has a person')` (294.06) with its chips already on.
3. **Medium · 324.46–326.18 ("Osita said it looked like a toy").** The frame finishes shrinking onto the table at 325.86
   and the cut comes at 326.18: the finished joke is on screen for 0.3 s, and the word "toy" (325.16) falls mid-move.
   *Fix:* start the shrink on `W('osita said')` (323.96) so it lands on "toy", and cut to the plan view on "in front"
   (327.18) instead of "Nothing".
4. **Medium · 285.16–288.36 ("From the other, real weight").** The thud is cued at 286.14 and the voice finishes "weight"
   at about 286.9, but the crate touches down at about 287.8, when the voice is already on "Osita sent". Sound and
   picture are 1.6 s apart. *Fix:* lower the load over `T.weight` to `T.real + 0.2` so it lands on the thud; the slack
   rope and the dust fill the rest of the shot.
5. **Medium · 291.8–298.56, 284.0–285.16, 306.2–309.60.** Edges and overlaps. The "DEPTH · OVER THE SHOULDER" chip is cut
   by the right frame edge for nearly 7 s. At the end of the push on the vast-frame diagram its own frame runs off the
   right side and the little camera chair is cut by the bottom edge. The three thumbs-down cover the scores they judge.
   The chip "his frames: never shown here" sits on the middle critic's hair and is a disclaimer tag. *Fix:* shorten
   chip 3 to "DEPTH" inside its panel; push the diagram to 1.06 about the centre and lift the chair to y 980; put the
   thumbs on the card headers; delete the disclaimer chip (the grey blanks already say it).

## C07 · References (7.60, passes)

Behind the scores: the fullest "real thing" chapter, well paced (3.2 to 7.5 s a shot), clean sync. It loses points on one
frame with three edge faults and on the light beat. Also noted: the terminal says "about 230 Villeneuve frames" 75 s after
the critics' cards said "× 240"; both are true of different things, and the viewer cannot know that.

1. **Medium · 373.84–380.70 ("A flat green reference gave a flat green shot. So Claude relit…").** What is on screen is a
   dark storm-grey valley; the only green is a strip of grass. The wipe changes little at phone size, and once it has
   crossed the frame (about 380.0) the BEFORE chip is still on a picture that is now all "relit". *Fix:* frame the lower
   half of the reference and the take (the grass and the wall, where the green is); stop the wipe at about 55 % and hold
   both halves with a hard divider through "for free"; fade BEFORE as the wipe passes it. The film's own board
   `design/boards/Q03A_v2_light_before_after.jpg`, which the script asks for, would also do it.
2. **Medium · 357.6–359.42 ("it became a sheet").** Three edge faults in one frame: the APPROVED stamp is cut by the left
   edge, the "C01 · SERATH" chip is 10 px from the bottom, and the sheets behind run off the right edge. *Fix:* casting
   still no further left than x 160 (stamp centre 340), her sheet at y 400 with the chip at y 950, the back sheets
   scaled to 0.85 and starting at x 1000.
3. **Medium · 375.4–377.5 (also C08 440.9–444.7 and C09 503.7–506.5).** The "=" between two pictures is drawn so heavily
   outlined that its two bars fuse into a link; at phone size it reads as an 8. *Fix:* two separate bars, each with the
   kit's 4.6 px ink line.
4. **Low · 336.53–342.85.** The corkboard's counts are the information ("13 LOCATIONS", "20 PROPS") and they are 36 px;
   the right-hand prop and crowd thumbnails spill onto the board's wooden border; the band above the board is empty once
   the chapter card leaves. *Fix:* chips at 48 px; six columns of props, or a 138 px pitch; the board starts at y 210.
5. **Low · 394.0–396.3.** On the bell sheet the drawn label chips sit beside the sheet's own printed labels, so each view
   is labelled twice, slightly out of register, and the Copy-this card touches the sheet's bottom edge. *Fix:* cover each
   printed label exactly with its chip (or let the printed ones fall, cut out of the image), and stage the sheet 40 px
   higher or 0.93 its size.

## C08 · The auteur prompt (7.10, fails)

Behind the scores: the argument is sound and it is the real template, the real prompt and the real take; "FINAL STATE = the
last frame: a picture, not a feeling" is the clearest single frame in the six chapters. It fails as film: 27 s of one text
layout, the subject of the chapter set in the smallest type, and a hero who is a 336 px bystander.

1. **Medium · 404.87–431.50.** Seven shots in a row are the same frame: the document on the left, a text card on the
   right, hard cuts between. The lower right is empty throughout; the only figure is a small watcher in the corner whose
   feet are 15 px from the bottom edge and who disappears for the VOICE DNA shot. It plays as slides. *Fix:* give each
   section the thing it controls, in the empty space: SCENE INTENT, Q13C's first frame; GLOBAL LOCKS, Serath's sheet with
   four pins (identity, wardrobe, place, props); VOICE DNA, her portrait; SHOT-BY-SHOT, a 5 s time strip with the tags on
   it. Drop the watcher or bring him in at s 0.6, y 1010.
2. **Medium · 447.65–452.41 ("Then Osita pasted the template back and asked…").** The typed question is complete on screen
   at about 450.0, before the voice begins it (450.51), and Claude's answer types over the voice asking. The screen says
   "this my prompt!?" where the voice says "my prompt?". The folded-arms figure stands in for the author on the words that
   name them. The template leans on his elbow, 30 px from the right and bottom edges. *Fix:* type from
   `W('are you still')` at about 18 characters a second and start the answer after the question ends; use the wording the
   voice uses unless the author wants their message as written; put the OSITA MILES chair behind the dropped template and
   let the figure look on; template at x 940.
3. **Medium · 410.63–412.93 and 417.85–423.70.** Too much to read. SCENE INTENT shows 26 words for 2.3 s. VOICE DNA shows
   45 words at 40 px while five prompt cards also arrive. *Fix:* SCENE INTENT, the first clause at 56 px beside the frame
   it describes; VOICE DNA, two lines large and the rest as grey bars, then that block flies into each of the five cards
   on "pasted unchanged".
4. **Medium · 399.17–457.50.** The sixteen section names, the thing this chapter teaches, are 31 px in the template and
   30 px in the closing two-column check; the Q13C terminal is 30 px. The lit row is lit but not enlarged. *Fix:* draw the
   lit row at 44 px; in the check, 40 px rows in two columns of eight, or a scrolling list.
5. **Low · 444.67–447.65.** The "30" counter prints over the right-hand column of prompt cards (Q10 v1, Q12B). *Fix:* the
   counter at x 1760, or cards 200 px wide.

## C09 · Generating the takes (7.85, passes)

Behind the scores: the clearest chapter with the sound off (the envelope, what is in it, the verdict, Go, the draft
frame inside the 1080p one, the meter and the refusal, the plug, twice the movement, the block-out and its copy, the two
price tags) and the best motion.

1. **Medium · 465.84–480.14.** The package's settings say "1080p"; eight seconds later "1080p" is greyed and crossed as the
   resolution the author would not pay for. Both are true (MAGI-2 gives only 1080p; the Seedance drafts were 480p), but
   the screen contradicts itself, and the price is in "credits" before credits or Higgsfield have been mentioned.
   *Fix:* show a Seedance package here (480p, a price in dollars), or drop the 1080p chip; in the draft-size shot caption
   the grey frame "1080p · $1.16 a second" so it is plainly Seedance's.
2. **Medium · 470.04–473.92 and 506.50–511.24.** The figure taps Go on "Then Osita says go" and waves the block-out into
   the bin on "Osita: it's not cinematic". He also vanishes on the cut at 461.30 and is back at 470.04. *Fix:* the Go
   row is pressed by a cursor with the OSITA MILES chair beside the dialog; the figure watches, and stays through the
   package shot.
3. **Medium · 457.50–461.30 and 503.7–506.50.** "Q14 · THE PACKAGE" is printed across the envelope's flap lines and seal,
   so the lettering is struck through twice. The yellow "=" is wider than the gap and sits on both screens' bezels.
   *Fix:* the name on a white sticker in the envelope's lower third or as a chip under it; screens 820 px wide with a
   120 px gap.
4. **Medium · 511.24–517.09, 480.14–489.70, 490.8–494.80.** Numbers. The two price tags' second lines ("the hand alone ·
   5 s", "inside the scene's take") are 36 px and the second is struck through with its price. The meter marked
   "fal · Seedance", under "25 takes on fal", stops on $102.45; the research note gives that as the fal total and lists
   "references about $10.89" beside it, so check that it is the takes' sum. The Higgsfield meter is cut off at whatever it
   has reached (about 210 cr). *Fix:* second lines at 46 px, strike only the price; label the meter with what the figure
   is; run the credits meter to a recorded figure before the cut.
5. **Low · 467.48–470.04.** The reviewer's card has five lines for 2.56 s, and its chip says "Q09 · 12 FINDINGS" (36 px)
   when the package just opened was Q14. *Fix:* let the card stay on, small, beside the Go dialog; chip "12 FINDINGS"
   at 46 px.

## C10 · Edit, grade and sound (7.45, fails by 0.05)

Behind the scores: the best tone of the six (the silent sleeves, NOT CLEARED, the can on the shelf) and good sound
pictures (the take's waveform going grey, the 25 real waveforms). It fails because its two picture proofs cannot be seen.

1. **High · 526.29–529.27 and 559.30–563.08 ("a frozen cloud made to drift").** FROZEN and DRIFTING will look the same.
   I sampled both source clips: over 2.9 s the cloud area changes by 2.3 grey levels in one and 2.8 in the other; the
   only real motion in either is the woman turning her head. At 860 px wide for 3 s the fix is invisible, and the
   Copy-this recap then shows the same two frames as stills, which are identical. *Fix:* loop both at ×8 with a "× 8"
   chip (they are 4.1 s long), or lay a fixed marker line at the cloud's edge for it to cross; for the recap use the
   painted-out pair, where the change shows in a still.
2. **Medium · 529.27–534.71 ("The grade is three looks").** At phone size the board is 25 thumbnails that look alike; the
   look names are 32 px; a column headed MATCHED sits under a chip that says "no film matched". *Fix:* after a second of
   the board, one frame (the seal or the cup) full width in three vertical bands, each look named at 56 px; call the
   column EVENED and the chip "NO OTHER FILM'S FRAMES".
3. **Medium · 554.88–559.30 and 520.5–522.59.** The shelf's plank ends inside the figure's hip, as if he wore it. The top
   cut card ("film v32") runs under the terminal's lower-left corner. *Fix:* shelf from x 200 to 1450 on two brackets,
   figure at x 1700; a 12 px step in the stack, or the terminal at x 1130.
4. **Low · 542.12–545.40.** The ear model's verdict, "82 % pass", is the point and is up for about a second; the sound it
   judges, the gunport lid, is not one of the 25 waveforms beside it (those are cut v9's; the lid is Q14's). *Fix:* type
   at 80 characters a second, or start the terminal in the shot before; light one of the 25 and show its own verdict.
5. **Low · 537.58–540.40.** "STABLE AUDIO · LOCAL · FREE" is on from the first frame, 2.8 s before the voice says it.
   *Fix:* bring it in on `W('stable audio')`.

## What I looked at

- A fresh contact sheet of each chapter at one frame a second (353 frames), read as 32 pages with every tile at 480 px
  wide, which is also the phone test.
- 68 full-size frames, read at half size in groups of four, and full-size crops of the edge and overlap faults.
- A 480 px sheet of the twelve most text-heavy frames.
- The crane landing at 0.25 s steps.
- A frame-difference scan of the whole span at 0.25 s steps, for frozen stretches.
- Every sequence file C05–C10, `film/mk.js`, `film/mk_b.js` (text sizes), the script's lines and SCREEN notes, the word
  times, `design/BUILD.md`, `film/FILM.md`, `research/01`.
- Source clips: durations of all thirteen against their shots (all long enough), and sampled frames of the two cloud
  clips, Q14A and Q15A.

## What I did not look at

- The finished video. There is no render with the inserts laid in yet, so every clip was judged from its poster frame
  and, for three of them, sampled frames. Clip playback inside the screens is unchecked.
- Playback at speed. Motion is judged from stills at 1 s, 0.25 s in one place, and the difference scan.
- The sound. I did not listen; I only compared cue anchors with the picture.
- C00–C04 and C11 onward.

## Two things for whoever builds next

- `out/cuesheet.json` (23:10) is older than the re-timed words (23:12): its C05–C10 cues are 3.19 s early. It needs
  remaking before the mix.
- The "Copy this" card's text is 46 px in the shared helper (`film/mk.js`), 2 px under the rule, in every chapter.
