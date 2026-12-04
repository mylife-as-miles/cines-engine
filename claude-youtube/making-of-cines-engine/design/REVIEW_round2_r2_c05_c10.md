# Review, round 2: C05–C10 (The Weight of Heaven), reviewer r2_c05_c10

Scope: C05 the story (216.46–262.96), C06 look and camera (262.96–336.53), C07 references (336.53–399.17), C08 the auteur prompt (399.17–457.50), C09 generating the takes (457.50–517.09), C10 edit, grade and sound (517.09–563.08). The Weight of Heaven clips are picture only. Where a clip plays, the strip shows its poster, which is expected and not a fault.

Evidence frames are in `out/review2/r2_c05_c10/` (`f_<global s>.png`, full 1920x1080). Strips are in `out/strips_r2/strip_<ID>.jpg`.

## Scores

Columns: (1) beat clarity, (2) sync, (3) adds, (4) characters, (5) staging, (6) motion, (7) phone text, (8) pacing, (9) tone, (10) polish.

| Chapter | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | Mean | Pass? |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C05 the story | 8 | 8 | 8 | **5** | 7 | 8 | 7 | 8 | 8 | 7 | **7.4** | no (a 5; mean under 7.5) |
| C06 look and camera | 7 | 8 | 8 | 7 | 6 | 7 | 7 | 7 | 8 | 6 | **7.1** | no (mean) |
| C07 references | 8 | 7 | 8 | 6 | 6 | 7 | 7 | 7 | 8 | 7 | **7.1** | no (mean) |
| C08 the auteur prompt | 8 | 8 | 9 | 7 | 7 | 8 | 7 | 8 | 8 | 7 | **7.7** | yes |
| C09 generating the takes | 8 | 8 | 8 | 8 | 6 | 8 | 7 | 8 | 8 | 7 | **7.6** | yes |
| C10 edit, grade and sound | 6 | 8 | 7 | 7 | 6 | 8 | 7 | 8 | 8 | 6 | **7.1** | no (mean) |

Across the six chapters, the real material is strong: the clips are synced to their words, the money figures and meters are checked and correct ($0.2205/s, $1.164/s at 1080p, ≈ $91.56, ≈ 267 cr, $1.10 against $4.63, 22 pass / 3 fail), and the chapter-ending copy cards land. What holds the chapters back falls into three groups:

- The author's decisions don't land on the chair: the timeline cut in C05, REFUSED in C05, APPROVED in C07, and notes that float above the seat.
- Some frames are half empty: the lower halves in C07 and C09, and the bare package frame in C09.
- Some comparisons don't read: the three grade looks in C10, the toy beat in C06, and the Q14 reason box in C06.

## Findings, most damaging first (all chapters)

The IDs say where each one sits in its chapter's list below.

1. **C05-1 high**: the hero's finger cuts the film to 6:40.
2. **C07-1 high**: APPROVED is stamped with no chair.
3. **C10-1 high**: the three grade looks can't be told apart.
4. **C10-2 medium**: the ear-model terminal quotes the prompt as the verdict, and the tally shows for less than a second.
5. **C06-1 medium**: the toy beat doesn't read as a toy, and things overlap.
6. **C07-2 medium**: the hero holds the casting list, and the spotlight sits empty for 4.5 s.
7. **C10-3 medium**: the grade chips print the narration, and one reads as a disclosure label.
8. **C05-2 medium**: REFUSED floats with no chair.
9. **C09-1 medium**: the package opens on a bare band.
10. **C06-2 medium**: the Q14 "written reason" can't be read.
11. **C08-1 medium**: VOICE DNA shows grey bars instead of the paragraph.
12. **C10-4 medium**: the closing can is tiny, and the hero points at the chair.
13. **C07-3 medium**: empty lower halves.
14. Then the low findings below, plus one shared helper issue (S-1).

---

## C05: The Weight of Heaven, the story (216.46–262.96)

**C05-1 · high · 239.3–244.9: the hero cuts the film.**

- **Problem:** The narration says "Osita cut it to six minutes forty" (242.3–243.5). On screen, the teal hero stands inside the timeline bar and points, and the bar's end shrinks onto his finger. A viewer reads this as "you" cutting the film, which is the author's act. It breaks the hero rule exactly where the narration names the author.
- **Also:** "14:05" fades out on "cut" (242.3), and "6:40" only arrives about 1 s later, on "forty". For that second the bar has no label.
- **Fix:** In `film/seq/C05_woh_story.js`, the timeline shot (line 120):
  - Move the hero clear of the bar (x about 1650) with pose 'look' and no finger anchor.
  - Put `MKB.authorChair` at the bar's left. Have `MK.cursorTap` grab the bar's end at "cut" and drag it to 6:40 by "forty".
  - Keep "14:05" visible, struck through, until "6:40" lands. Then cross-fade.
- **Evidence:** f_242.6.png; strip_C05 rows at 239–244.

**C05-2 · medium · 248.2–249.7: REFUSED floats.**

- **Problem:** `STAGE.stamp(c, 1300, 820, … 'REFUSED')` (line 140) lands on the dark slate, not on the chair, so nobody's decision is shown. In a film about AI generation, "REFUSED" also reads as a model or content refusal, while the narration says the takes "came back wrong".
- **Fix:** In the rounds shot, draw `MKB.authorChair` small at the bottom-left and land the stamp on it (`MK.chair` `o.stamp`). Use the word "WRONG" or "NOT GOOD", which echoes the note that follows.
- **Evidence:** f_248.6.png.

**C05-3 · low · 250.1–252.7: the note floats above the chair.**

- **Problem:** The note "Remove what is not good." is drawn at (300,330), about 600 px above the chair at (300,1000). It reads as a floating caption, not a note landing on the seat.
- **Fix:** In the note shot (line 142), pass it as the chair's `o.note`, or translate it to the chair's seat card.
- **Evidence:** f_251.6.png.

**C05-4 · low · 231–237: small, unlit terminal lines.**

- **Problem:** The beats terminal lines ("42 beats", "8 movements") are about 36 px and unlit. On a phone, the count that matters is the hardest text to read.
- **Fix:** In the beats shot (line 77), raise the terminal to px 48, or light the "42 beats" line (yellow box, enlarged).
- **Evidence:** strip_C05 at 231–237.

**C05-5 · low · 223–227: "brings it down" isn't shown.**

- **Problem:** The admiral beat shows only her face (sheet, then cut). The picture never shows her bringing the city down, so the verb that drives the story is only heard.
- **Fix:** In the admiral shot (line 55), add a second clip moment or a down-arrow over the underside still on the words "brings it down".
- **Evidence:** strip_C05 at 223–227.

## C06: Look and camera (262.96–336.53)

**C06-1 · medium · 321.8–326.9: the toy beat.**

- **Problem:** On "Osita said it looked like a toy", three things go wrong:
  - The frame shrinks onto a brown table and reads as a TV or framed photo on a desk, not a model or toy (f_325.8).
  - The falling ticks cross the hero while he fades in greyed (f_324.6).
  - At 323.9 the author's chair fades in at (210,1030), and its back canvas sits over the bottom-left of the still like a grey box (f_323.9).
- **Fix:** In `film/seq/C06_look.js`, the measure shot (line 206):
  - Set the chair further left or lower so it never touches the still's rect.
  - Drop the ticks to the right, past x 1500 and away from the hero, or fade them in place.
  - Sell "toy" with a miniature look: tilt-shift blur bands top and bottom on the shrinking still, or a tiny model set on a turntable instead of a framed picture.
- **Evidence:** f_323.9.png, f_324.6.png, f_325.8.png.

**C06-2 · medium · 294–298: the Q14 reason can't be read.**

- **Problem:** The "written reason" for shot 2 is a gold rectangle drawn around the board's own text (line 140), which is about 22 px at 1080p and unreadable on a phone. The ellipse on shot 1 rings what looks like an empty plain, because the figure is tiny at that scale.
- **Fix:** In the person shot (line 133), lift the boxed reason out as an enlarged chip (48 px or more) with a leader line to shot 2. Make sure each ring encloses a visible figure: enlarge the board or zoom it 1.3x on the circled frame.
- **Evidence:** f_296.6.png.

**C06-3 · low · 263–266: the hero points at the chair.**

- **Problem:** In the opening studio shot, the hero points straight across into the author's chair, not at the enlarged heading or the laptop, so the gesture looks aimed at the author. The same pose recurs at C07 370–373 and C10 559.
- **Fix:** In the open shot (line 59), aim the point up at the heading (look [1,-0.7] with the arm raised), or use 'look' only. Apply the same fix in the C07 and C10 studio shots.
- **Evidence:** f_265.9.png, f_559.0.png.

**C06-4 · low · about 303–308: the critics stand still.**

- **Problem:** The three critics stand for about 5 s with static score cards before the thumbs come down on "no". The thumbs are small icons.
- **Fix:** In the critics shot (line 152), stagger the score chips on each critic's line, and make the thumbs bigger (about 2x) with a small drop.
- **Evidence:** strip_C06 at 303–309.

**C06-5 · low · about 309–314: the hero plays an actor.**

- **Problem:** In the "nobody looks into the lens" diagram, the hero figure is used as the film's actor. The hero is "you", the viewer's stand-in, not a cast member.
- **Fix:** In the rules shot (line 172), use a neutral kit extra or a silhouette for the actor.
- **Evidence:** strip_C06 at 309–314.

## C07: References (336.53–399.17)

**C07-1 · high · 355.9–358.6: APPROVED with no chair.**

- **Problem:** On "Once Osita approved the face", `STAGE.stamp(… 'APPROVED' …)` (line 112) slams onto the casting photo. No chair is in frame, so the author's decision has no source. This breaks the "decisions land on the chair" grammar the other chapters follow.
- **Fix:** In `film/seq/C07_refs.js`, the approved shot (line 106): draw `MKB.authorChair` at the bottom-left and stamp the chair (`o.stamp {text:'APPROVED'}`). Then slide the sheet in from the chair, or add the chair and fly the stamp from it to the photo.
- **Evidence:** f_357.6.png.

**C07-2 · medium · 349.0–355.9: the hero holds the casting list.**

- **Problem:** In the spotlight shot, the hero holds a clipboard (pose 'hold_clipboard', line 104), so he reads as the casting director, which is the author's role. The empty mark under the spotlight also holds for about 4.5 s: the casting still only arrives on "person" (353.2), not on "cast" (351.8).
- **Fix:** Change the hero to pose 'look' or 'think', with no clipboard. Bring the casting still in on "cast". Optionally put the clipboard on the author's chair instead.
- **Evidence:** f_351.0.png.

**C07-3 · medium · 359–366 and 374–377: empty lower halves.**

- **Problem:** The bell candidates (two pairs at the top, one fading) and the reference-beside-take shot leave the bottom 40–45% of the frame empty. The frames look unfinished.
- **Fix:** In the one shot (line 116) and the flat shot (line 142), centre the pair vertically and scale it up about 1.25x. Or put the hero or the "1 CANDIDATE PER IMAGE" chip in the lower band.
- **Evidence:** f_364.6.png; strip_C07 at 374–377.

**C07-4 · low · 377.5: the relit "BEFORE" doesn't match.**

- **Problem:** The relit wipe's "BEFORE" is a crop (CROP [0.06,0.5,0.7,0.5]) of the flat reference. It doesn't match the full valley frame the viewer saw a second earlier, so it is unclear it is the same picture being relit.
- **Fix:** In the relit shot (line 150), use the same full framing as the previous shot, then wipe.
- **Evidence:** strip_C07 at 376–379.

**C07-5 · low · 396–399: a chip overlaps the crop.**

- **Problem:** On the copy card, the "WHAT THE TAKE GETS" chip overlaps the edge of the bell crop.
- **Fix:** In the copy shot (line 176), move the chip 30–40 px clear of the crop's frame.
- **Evidence:** strip_C07 at 396–399.

## C08: The auteur prompt (399.17–457.50)

**C08-1 · medium · 417.9–423.7: VOICE DNA is grey bars.**

- **Problem:** The beat is "Serath's paragraph, pasted unchanged into five prompts", but the card shows one and a half lines ("The high speech of Orison: a soft, unplaced Received…") and then three grey placeholder bars. The thing being praised as immutable is never shown, and the bars read as missing content.
- **Fix:** In `film/seq/C08_prompt.js`, the voice shot (line 103):
  - Typeset the real paragraph at 40–44 px, with the line that matters lit, or use a scroll.
  - Then show it landing unchanged in five prompt cards, each with the same highlighted paragraph.
- **Evidence:** f_420.5.png.

**C08-2 · low · 428.0–431.5: margin breaches.**

- **Problem:** In the FINAL STATE shot, the hero's raised hand reaches x ≈ 1915, past the 60 px margin, and the raised arm reads as a wave, not as "a hand to the chest". The template panel also starts at x ≈ 40.
- **Fix:** In the last shot (line 140), set the hero x 1700 → 1620. In the 'hand_chest' pose, lower or hide the free arm. Move the panel to x 60 or more.
- **Evidence:** f_431.3.png.

**C08-3 · low · 440.3–443: an empty lower half.**

- **Problem:** In the last-section shot, the enlarged section and the last frame sit high, and the bottom half is empty until "a picture / a feeling" arrives.
- **Fix:** In the look shot (line 161), bring the picture/feeling pair in on "the last section", or centre the pair.
- **Evidence:** strip_C08 at 440–443.

**C08-4 · low · 404.9–410.6: the panel nearly prints the narration.**

- **Problem:** The "NEVER GENERIC" panel quotes the template header almost word for word as it is spoken. It is the real document, but the beat reads as narration printed on screen.
- **Fix:** In the first shot (line 69), show the header small and light only the five named things as icons or chips (who, what, where, light, move).
- **Evidence:** strip_C08 at 405–410.

## C09: Generating the takes (457.50–517.09)

**C09-1 · medium · 461.3–463.3: the package opens on a bare band.**

- **Problem:** The studio, shelf and chair vanish on the cut, and the open envelope sits on a plain brown band (`desk(g)`, line 40). For about 2 s the frame is nearly empty before the contents fan out. The script's SCREEN note is "a sealed envelope on the desk".
- **Fix:** In `film/seq/C09_takes.js`, the pack shot (line 58): draw `MK.studio(c, {desk:true, chair:true, shelf:true})` as in the open shot. Fan the contents out on the first word ("storyboard", 462.6) instead of later.
- **Evidence:** f_461.8.png.

**C09-2 · low · 467.5–474: grey bars on the review card.**

- **Problem:** The verdict ("Send after changes.") and "10 FINDINGS" are real, but the three grey bars stand in for the findings, and the chip overhangs the card's right border.
- **Fix:** In `review()` (line 31), replace the bars with two or three real findings in short form from prompts/Q14.md ("What the independent review changed") at 40 px or more. Move the chip inside the border.
- **Evidence:** f_468.8.png.

**C09-3 · low · 485–489: "Exhausted balance" is small.**

- **Problem:** The terminal line "HTTP 403 / User is locked. Reason: / Exhausted balance." is at px 38 and unlit. It is the punchline of the beat.
- **Fix:** In the early shot (line 108), light "Exhausted balance." (box plus 48 px), or add it as a red chip over the meter.
- **Evidence:** f_486.0.png.

**C09-4 · low · 489.7–499.8: sparse frames.**

- **Problem:** The Higgsfield plug frame is a few small objects on a large field. The MAGI-2 frame leaves its bottom ~45% empty under the asked/got bars.
- **Fix:** In the moved shot (line 120), scale the plug and meter group up about 1.3x and centre it. In the animates shot (line 130), drop the asked/got bars into the lower band.
- **Evidence:** strip_C09 at 490–499.

**C09-5 · low · 494.8: the approval tick isn't on the chair.**

- **Problem:** The approved still's green tick appears on the still, not on the chair.
- **Fix:** In the animates shot (line 130), draw the tick on a small `MKB.authorChair`, or drop the tick (the approval was shown earlier).
- **Evidence:** strip_C09 at 494–496.

## C10: Edit, grade and sound (517.09–563.08)

**C10-1 · high · 529.3–534.7: the three looks can't be told apart.**

- **Problem:** "The grade is three looks." The seal frame is split into three vertical thirds, and each third comes from a different look file (3_seal__3_orison / 4_belliron / 5_vellum). Each band shows a different part of the picture, and the three looks are close in tone, so a viewer sees one frame with faint seams, not three grades. This is the chapter's one comparison, and it doesn't read.
- **Fix:** In `film/seq/C10_edit.js`, the grade shot (line 71), use either of two layouts:
  - The same crop three times side by side, each with its look name chip (ORISON WHITE · BELL IRON · ILLUMINATED VELLUM).
  - One full frame that wipes look to look on "three looks".
  Pick the look-board row with the strongest contrast between looks.
- **Evidence:** f_533.6.png.

**C10-2 · medium · 542.1–545.4: the verdict quote and the tally are wrong or too brief.**

- **Problem:** The terminal titled "the ear model" types "the bell landing:" followed by "An enormous bronze bell weighing many tons dropping onto a massive oak beam …", then "98 % pass" (line 112). That quote is the Stable Audio prompt (sfx check.json `prompt`), not what the ear model heard; the check described it as "a colossal weight landing", against alternatives such as "a wooden crate dropped". So the screen misstates how the check works.
  - The ticks also start on "an ear model" (543.9), and the "22 PASS · 3 FAIL" chip fades in at 544.8–545.1. That leaves it on screen for about 0.4 s before the wipe at 545.4: the tally can't be read.
- **Fix:**
  - Type "asked for: an enormous bronze bell …", then "heard as: a colossal weight landing · 98 %".
  - Start the ticks on "checked" (543.3) and the chip by 544.2.
  - Or hold the shot 1 s into the next line.
- **Evidence:** f_544.8.png; audio/sfx/v9/check.json.

**C10-3 · medium · 531.1–534.7: the grade chips print the narration.**

- **Problem:** The chips "BUILT IN CODE" and "NO OTHER FILM'S FRAMES" with a cross icon (lines 83–84) print the narration ("built in code. No other film's frames were matched."), and the second reads as a disclosure label. The cross icon is cramped against the chip's left end.
- **Fix:**
  - Drop both chips.
  - Show "built in code" instead: a small terminal or code strip with the look's curve parameters beside the frames, or the look file names (`orison.cube`-style naming text).
  - Let the voice carry "no other film's frames".
- **Evidence:** f_533.6.png.

**C10-4 · medium · 554.9–559.3: the closing can is tiny.**

- **Problem:** The chapter's closing object, the can of cut 32 put on the shelf "to continue later", lands at scale 0.2: about 110x40 px, with its label at about 16 px, high on the shelf. On a phone it is barely visible. The hero also points straight across at the chair (see C06-3).
- **Fix:**
  - In the later shot (line 130), push in on the shelf as the can lands (push to 1.25x at the shelf).
  - Or put the can on the shelf at scale 0.4 or more, with a "CUT 32 · 5:15" label at 48 px or more.
  - Have the hero look up at the shelf instead of pointing at the chair.
- **Evidence:** f_559.0.png.

**C10-5 · low · 542–545.4: margin and overlap in the ear-model shot.**

- **Problem:** The 25-tile grid starts at x ≈ 37, inside the 60 px margin. The "25" numeral (px 150) rises and fades under the incoming chip, so the two overlap as a ghost for a few frames.
- **Fix:** In the made shot (line 103), shift the grid right by 30 px, and fade the "25" out fully before the chip arrives.
- **Evidence:** f_544.8.png.

## Shared

**S-1 · low · every chapter with the chair (e.g. 250, 324, 470, 509): the chair back floats.**

- **Problem:** In `MK.chair` (film/mk.js, about line 422), the back canvas is drawn at seatY-260..seatY-162, but the back posts only rise to seatY-120. The canvas floats about 42 units above the posts, which shows clearly at larger chair scales.
- **Fix:** Run the posts to seatY-262, or move the canvas down to sit on them.
- **Evidence:** f_251.6.png, f_323.9.png.

## Count

- High: 3 (C05-1, C07-1, C10-1)
- Medium: 10 (C05-2, C06-1, C06-2, C07-2, C07-3, C08-1, C09-1, C10-2, C10-3, C10-4)
- Low: 17 (C05-3, C05-4, C05-5, C06-3, C06-4, C06-5, C07-4, C07-5, C08-2, C08-3, C08-4, C09-2, C09-3, C09-4, C09-5, C10-5, S-1)

## What I looked at

- **Strips:** out/strips_r2/strip_C05 to strip_C10 (1 fps) and their logs. I cut them into row tiles to read the frames at strip scale.
- **Full frames (1920x1080, rendered with tools/frame.js through a small batch script):**
  - C05: 242.6, 248.6, 251.6
  - C06: 265.9, 270.9, 296.6, 318.9, 323.9, 324.6, 325.8
  - C07: 351.0, 357.6, 364.6
  - C08: 420.5, 431.3
  - C09: 461.8, 468.8, 486.0
  - C10: 533.6, 544.8, 559.0
- **Source read:**
  - In full: film/seq/C05_woh_story.js, C07_refs.js, C09_takes.js and C10_edit.js.
  - In part: C06_look.js (the shot list, the Q14 and measure shots) and C08_prompt.js (the shot list and hero calls).
  - Also: MK.chair in film/mk.js, MKB.authorChair and other helpers in film/mk_b.js, and BUILD.md "Standards (round 2)".
- **Words and facts:**
  - The SCRIPT.md lines for C05–C10, and the word times in audio/vo/words.json at each key beat.
  - out/inserts.json.
  - research/01_weight_of_heaven.md.
  - The Weight of Heaven's sfx check.json, used to verify the ear-model claims and the 22/3 split (the fails are crows_burst, bell_ram_clang and applause_gloved_vast).
- **Facts I checked:** the meters and prices on screen ($0.2205/s, $1.164/s, ≈ $91.56, ≈ 267 cr, $1.10 against $4.63) and "Go (Recommended)".
- **Text sizes:** I measured them on full frames, not on strips. One apparent "too small" case, the C06 terminal at 318.9, turned out to be about 40 px with its key line lit, so I did not file it.

## What I did not do

- I heard no audio. The SFX cue timing and the rule that a clip with its own sound plays only in a pause were not checked by ear. These clips are picture only, so the sound rule did not apply here.
- I did not render motion at 0.1–0.2 s steps. Motion scores come from the 1 fps strips plus full frames at chosen moments. The C10-2 chip timing is worked out from the code and one frame.
- I did not open the actual video clips. Posters were taken as expected.
- I did not read the round-1 reviews or the round-2 fix notes, as the brief asks.
