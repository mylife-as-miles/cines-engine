# Review, round 2: C17 to C21 (reviewer r2_c17_c21)

An independent review of C17 (how Claude listens and makes sound), C18 (skills, agents and reviews), C19 (where it
falls short), C20 (cost, and what we'd keep) and C21 (the end card and its end screen). I had not seen the work before. I did
not read the round-1 reviews or the round-2 fix notes.

## Scores

Rubric: (1) beat clarity, picture alone; (2) sync to the words; (3) the picture adds to the words; (4) characters and acting;
(5) staging and composition; (6) motion; (7) phone text; (8) pacing; (9) tone; (10) polish. Pass: mean 7.5 or more, nothing
under 6.

| Chapter | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | Mean | Pass? |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| C17 How Claude listens and makes sound | 8 | 8 | 9 | 7 | 8 | 8 | 8 | 7 | 8 | 8 | **7.9** | pass |
| C18 Skills, agents and reviews | 7 | 8 | 8 | 6 | 7 | 8 | 8 | 7 | 8 | 7 | **7.4** | fail (mean) |
| C19 Where it falls short | 8 | 8 | 9 | 7 | 7 | 8 | 8 | 8 | 8 | 8 | **7.9** | pass |
| C20 Cost, and what we'd keep | 8 | 9 | 8 | 6 | 7 | 7 | 9 | 7 | 8 | 8 | **7.7** | pass |
| C21 End card | 7 | 8 | 7 | 8 | 7 | 7 | 6 | 8 | 9 | 7 | **7.4** | fail (mean) |

What works, briefly: these chapters show the real thing nearly everywhere (earshot's real verdicts and z-scores, the real
Stable Audio and Lyria requests, the five beds' real shifts, this narration's own word times, the real fal and Gemini
refusals, the skill's 20 real commits, the real branch line counts, both real bills). Sync to the words is tight; the
receipts in C20 print line by line on their words. C19 is honest without being sour. C21's right two-thirds are calm and
empty for YouTube's end-screen elements, as asked, for about 9 s after "watching".

## C20: facts on screen checked

Every sum and price on screen in C20, against research/01 (§5 "Costs in total"), research/02 (the numbers table) and the
narration (C20_02, C20_03). All correct; nothing to fix.

| On screen | Source | Check |
| --- | --- | --- |
| THE WEIGHT OF HEAVEN · fal · generation ≈ $102.45 | 01: "about $102.45 (job logs $101.57)" | ✓; voice "about a hundred and two dollars of generation" ✓ |
| of it, references $10.89 | 01: "References about $10.89" | ✓ (C19's "fal · the 25 takes ≈ $91.56" = 102.45 − 10.89 ✓; 25 takes Q01–Q12B ✓) |
| Lyria · 2 pieces $0.08 each | 01: song demo and string theme, each "listed $0.08" | ✓ |
| Higgsfield (quoted) ≈ 267 cr | 01: 117 + 85 + 62.5 + 2.5 = 267 "quoted in all" | ✓; voice "plus Higgsfield credits" ✓ |
| six days · on hold | 01: 25 Nov to 30 Nov, on hold since 30 Nov | ✓ |
| THE D-WORD · CapCut free credits | 02: "the author's free credits" | ✓; voice ✓ |
| Higgsfield 174.26 cr | 02: 174.26 (1,015.34 → 841.08) | ✓ |
| test 20 | 02: T01 test 20 | ✓ |
| intro, title card 60 | 02: intro 50 + title card 10 | ✓ |
| redraws, takes 2 and 3 76.5 | 02: take 2 redraws 45 + take 3 wides 31.5 | ✓ |
| re-voicing 17.76 | 02: Seed Audio re-voicing 17.76 | ✓; 20 + 60 + 76.5 + 17.76 = 174.26 ✓ |
| Lyria · the theme ≈ $0.08 | 02: "about USD 0.08" | ✓; voice "eight cents of music" ✓ |
| 29 hours · finished | 02: 1 Dec 15:26 → v4 2 Dec 20:45, "about 29 h 20 min" | ✓ |

Also checked in passing (all correct): C17's "strong (z +4.1; would rank #1 among 322)", "no match z −0.5", V10c 6.7 and old
3.4, the M06b window 11.0 s + 25.5 s = 36.5 s (`claude-film/one-too-many/audio/score/windows.json`), the bells' "a doorbell
100%" (`claude-game/crownfall-ealdholt-opening/audio/sfx_sa/check.json`), −18.9 LUFS / −2.1 dBTP / LRA 12.3 LU, earshot MIT;
C18's 20 commits and the Seven Days of No rubric (mean of the shown scores 65/9 = 7.2 ✓), 7.2 / 7.0 / 7.4; C19's 42 of 42
and 0.86 → 0.90, $10.67, 29 Nov "Exhausted balance", 28 Nov HTTP 429, 4,224 / 4,213 / 4,898 / 4,065 lines, 274 lessons.

## Findings, by chapter, most damaging first (at most five each)

### C18 Skills, agents and reviews

1. **High (a rule question for the author).** 1164.50–1174.14, 1174.14–1177.42 and 1183.21–1185.35. The agents and the
   reviewers are drawn as people: six kit faces round the table, a woman in a headwrap who "walks in" as the fresh reviewer,
   two people holding up score cards. The voice says "a team of agents", "Reviewers are fresh agents": the agents and
   reviewers are Claude. The author's rule is that Claude is a terminal window or a laptop and never a face. A viewer with the
   sound off sees a human team and human reviewers, which misstates how the work is reviewed. (BUILD.md allows kit faces for
   agents and reviewers. That conflicts with the author's rule as I was given it, so ask the author before keeping it.)
   Fix, in `film/seq/C18_agents.js` (and `MK.agentFaces` / `MK.REVIEWERS` in `film/mk.js`): draw each agent as a small
   Claude Code window (`MK.term`, titled "Claude Code · sound" and so on, its folder beside it) round the table. Draw the
   fresh reviewer as a new, empty Claude Code window sliding in, its history blank, the "?" inside it. Show the two
   reviewers' scores on two such windows. Evidence: `strip_C18.jpg` 1166–1177; `g_1171.60.png`, `f_1175.30.png`,
   `f_1183.70.png`.
2. **Medium.** 1183.21–1185.35. "The lower score counts" does not show with the sound off. The two cards have no numbers
   and nothing is circled (the SCREEN note asks for "the lower one is circled"). The cards float beside the reviewers'
   hands rather than in them. The green card only dims at about 1184.4, and the shot lasts 2.1 s. Fix: in the "two
   reviewers" shot, draw the pass line at "The" (1183.21). Put a red ring round the orange (lower) card on "lower"
   (1183.59) and dim the green one on "counts". Use the `hold_card` pose so the cards sit in their hands. If scores are
   wanted, use `MK.reviewer`'s `o.score` chips, but only with a real pair from a review file, never invented numbers.
   Evidence: `m_lower.jpg` (0.2 s steps), `f_1184.60.png`.
3. **Medium.** 1174.14–1177.42. "The work, under a cloth" renders as a flat lilac pillow shape with no frame, folds or
   stand. For about 1 s, until the "?" arrives at 1176.1, it reads as placeholder art or a missing image. Fix: in the
   fresh-reviewer shot (`MKD.card(g, 760, 260, …)` plus the lilac path), let the dark frame show at a corner and give it
   legs or an easel below. Add two fold lines to the cloth. Or show the Seven Days of No print turned face to the wall,
   with the "?" on its back. Evidence: `f_1175.30.png`.
4. **Low.** 1202.2 and 1205.4–1208.8. The Copy card ("Two flat rounds? Stop. Say what's short.") arrives on "this:",
   before the chart has drawn round 2 and about 3 s before the voice says "stop". It gives away the beat and prints the
   line nearly as spoken. The STOP sign then covers round 4's dot and the corner of the red box. Fix: start
   `MK.copyCard` at `T.tell`, not at `W('Copy this')`, and move the STOP sign up and right (about x 1000, y 150), clear of
   the points. Evidence: `strip_C18.jpg` 1202–1208, `g_1206.90.png`.
5. **Low.** 1164.5–1174.1. The agents' role chips are 44 px (`MK.agent(…, { px: 44 })`, `C18_agents.js` line 68), under
   the 48 px floor. Raise them to 48. Evidence: `g_1171.60.png`.

### C21 End card

1. **Medium.** 1282.41–1291.58. The end card's text is under the phone floor. `MK.titleLockup` is scaled to fit by x = 640
   (`ts` ≈ 0.45), so the title letters are about 59 px (titles should be 64 or more) and the "cines-engine" chip is about
   25 px, which cannot be read at 480 px wide. This is the last frame a viewer sees. Fix, in `film/seq/C21_end.js`: call
   the lock-up with `{ chip: false }` and draw "cines-engine" as its own chip at 48 px under the byline. Then either set
   the title in three lines (HOW WE MAKE / FILMS WITH / CLAUDE) at s 0.6 or more, or start it at x 60 so s 0.5 fits.
   Evidence: `f_1287.00.png`; `phone480.png` (bottom left).
2. **Medium.** 1282.5–1282.9. The 0.6 s fade into the end card dissolves two layouts of the same objects. For about 0.4 s
   there are two heroes, two books and two chairs, and the title lies over the laptop. Fix: replace `in: { type: 'fade',
   dur: 0.6 }` with a match move. Scale the studio down onto the end card's small studio (chair, book, hero) and then bring
   in the title, or make a straight cut at the end of "watching". (The memory note says the author prefers match cuts to
   dissolves.) Evidence: `f_1282.70.png`, `m_end.jpg` (0.1 s steps).
3. **Low.** 1277.64–1282.41. The "screenplay" that settles on the chair for "Osita tells the stories" is a blank white card
   with three grey lines. With the sound off it reads as a note. Fix: in the `onChair` drawing, letter it "SCREENPLAY" as
   C18's prop is, at 48 px or more, or use The Weight of Heaven's title page ("Written by Osita Miles") from C01.
   Evidence: `g_1279.60.png`.
4. **Low.** 1277.64–1282.41. The headphones are on the chair from C17's end through C20, are missing from it in C21's
   studio shot, and are back in the end card. Fix: hang them on the chair's back in the studio shot (`onChair`), with the
   screenplay on the seat. Evidence: `g_1279.60.png` against `f_1252.90.png` and `f_1287.00.png`.
5. **Low.** 1277.64–1282.41. The laptop is a large black, empty screen while the voice says "Claude keeps the handbook". Fix:
   give `laptopScreen` one Claude line (an orange bullet and "handbook: 12 pages", or the book's star) as the book lands.
   Evidence: `g_1279.60.png`.

### C19 Where it falls short

1. **Medium (author's rule).** 1228.39–1230.01. The REFUSED stamp floats in empty space beside the price tag. The refusal is
   the author's decision, and four seconds earlier the voice-experiment NO lands on the chair (1218.8), as the rule asks.
   The tag's string also hangs from nothing. Fix, in the Q08 shot of `film/seq/C19_short.js`: put the dimmed author's chair
   (`MK.chair`) right of the monitors and stamp REFUSED on its back (`o.stamp: { text: 'REFUSED', k }`). Hang the tag from
   the monitor stand. Evidence: `g_1229.00.png`.
2. **Medium.** 1235.34–1239.64. "Drifted apart across branches": the four books on the far right are almost the same
   thickness, and they sit about 800 px from the branches they belong to. The drift (4,065 to 4,898 lines) cannot be seen.
   "OREN" alone means nothing to a viewer. Fix: put each book at the end of its branch line and set its thickness from its
   line count, exaggerated so Oren's is clearly thickest and the Dawn Hunt one thinnest. Name the branch "MY NAME IS OREN".
   Evidence: `g_1237.80.png`.
3. **Low.** 1243.20–1245.74. In the closing close-up of the can, the "ARE YOU THERE?" thumbnail is cut by the left edge, and
   the laptop's title bar, with a large "Claude Code", fills the bottom quarter and competes with the title chip. The shot
   also comes in by a dissolve. Fix: centre the push on the can at a smaller scale (about 1.8) so the shelf ends inside the
   frame and the laptop drops out of shot. Come in by a cut. Evidence: `f_1244.80.png`.
4. **Low.** 1216.25–1220.39. The upper-case card headers ("WORDS READ BACK (WHISPER)", "SPEAKER MATCH, MEDIAN") break the
   chip rule (descriptions keep their case) and differ from every other card in C17–C20. Set them in lower case. Evidence:
   `strip_C19.jpg` 1216–1219.

### C20 Cost, and what we'd keep

1. **Medium.** 1252.7–1253.4. The Weight of Heaven's bill is complete for about 0.7 s, then it is torn off and shrunk to a
   pinned copy that cannot be read on a phone. Its honest last line, "six days · on hold", flashes past. The SCREEN note
   asks for "two receipts print". Fix, in `film/seq/C20_cost.js`: hold the first bill until about "free cap" (1255.1). Then
   pin it at a readable scale (0.6 or more) over the laptop's left half while the D-Word bill prints beside it, so the two
   bills can be compared at the end. Evidence: `m_bill.jpg` (0.25 s steps), `f_1252.90.png`.
2. **Medium.** 1245.74–1262.48. The hero stands in front of the author's chair and covers its leg and the headphones. For
   16.7 s the laptop is a black slab and the "cable" to the printer is not drawn. Fix: move the chair to about x 1800 and
   the hero to about x 1540 so they do not overlap. On the laptop screen, show the ledger lines lighting as each prints,
   which is the link to the printer. Evidence: `f_1252.90.png`, `f_1261.90.png`.
3. **Low.** 1245.74–1277.64. The hero hardly acts for 32 s: they stand, with one laugh at "cents". Add reactions: brows up
   at "$102", relief at "free credits", and an eyeline to each shelf item as it lands in the second shot. Evidence:
   `strip_C20.jpg`.
4. **Low.** 1264.3. The GO card simply appears on the shelf. Elsewhere in the film the author's Go is a cursor tap
   (`MK.cursorTap`). Tap the card on "go." (1265.27) so the rule visibly comes from the author. Evidence: `strip_C20.jpg`
   1264–1266.

### C17 How Claude listens and makes sound

1. **Medium.** 1097.62–1099.12. The rank shot ("four takes of one line", a quote and four bars) is on screen for 1.5 s
   before "find" slides over it, too short to read with the sound off. Fix: make rank and find one split frame from
   `T.ranks` to `T.bells`, with the rank card left and the find card right, so the ranking stays while the window is found.
   Evidence: `strip_C17.jpg` 1098–1099, `h_1098.80.png`.
2. **Medium (honesty).** 1115.54–1119.48. The "no music" close-up puts a music note into "the take": the same car-door
   waveform that got "strong, z +4.1" two shots earlier, from the real prompt that says "no music". A careful viewer sees
   a fault drawn onto a take that really passed. Fix: present this as what can happen. Strike "no music" in the prompt and
   swap in what you want (for example "dry, a single thunk"), and draw the stray music on a separate ghost take, or drop
   the note from the real waveform. Evidence: `strip_C17.jpg` 1116–1119, research/03 §4 ("no music" can bring music in;
   the car door passed).
3. **Low.** 1128.42–1131.36. The five-bed table shows T2's "+3" highlighted from the cut, about 2 s before "measures it and
   shifts it", so the answer comes before the question. Fix: reveal the rows on `T.measures` and light T2's "+3" on
   `T.shifts`. Evidence: `strip_C17.jpg` 1129–1132, `g_1131.60.png`.
4. **Low.** 1156.0. The Copy card ("Claude measures. Your ears decide.") arrives on "Claude measures", 1.6 s before "The
   author's ears decide", and prints the narration's line nearly word for word. Fix: start the card at `T.decideEnd`, or
   word it as an action the voice does not say ("Measure with earshot; decide by ear"). Evidence: `m_rule.jpg`,
   `f_1158.60.png`.
5. **Low.** 1093.64–1153.98. The same device (a card on the left, the hero standing or pointing on the right) repeats in
   about ten shots running. Give the hero two or three reactions that carry meaning: a wince at "doorbell", headphones on
   at the three voices, hands to the ears at the loudness meters. Evidence: `strip_C17.jpg`.

## Overall order (most damaging first)

1. C18 1164.5–1185.35, high: the agents and reviewers are drawn as people while the voice says "agents" (a rule question).
2. C21 1282.41–1291.58, medium: end-card title about 59 px and its chip about 25 px, below the phone floor on the last frame.
3. C19 1228.4, medium: REFUSED floats instead of landing on the author's chair.
4. C20 1252.7–1253.4, medium: The Weight of Heaven's bill is complete for 0.7 s; "on hold" flashes past.
5. C18 1183.21–1185.35, medium: "the lower score counts" is not shown (no circle, no numbers, the cards float).
6. C21 1282.5–1282.9, medium: the dissolve into the end card doubles the hero, book and chair.
7. C18 1174.14–1177.42, medium: the lilac "cloth" reads as placeholder art.
8. C19 1235.34–1239.64, medium: the four branch books look the same; the drift is not visible.
9. C17 1097.62–1099.12, medium: the rank shot is 1.5 s.
10. C17 1115.54–1119.48, medium: music drawn into a take that passed.
11. C20 1245.74–1262.48, medium: the hero covers the author's chair; the laptop is dead for 16.7 s.
12. Then the lows, as listed in each chapter.

Counts: 1 high, 10 medium, 12 low (23 findings).

## What I looked at, and what I did not

Looked at: `out/strips_r2/strip_C17…C21.jpg` and their logs, cut into readable tiles; full-size frames at 1098.8,
1110.6, 1125.0, 1131.6, 1142.6, 1158.6, 1163.8, 1171.6, 1175.3, 1183.7, 1184.6, 1186.0, 1192.6, 1196.8, 1206.9, 1229.0,
1234.2, 1237.8, 1244.8, 1252.9, 1261.9, 1263.6, 1275.4, 1276.2, 1277.5, 1279.6, 1282.7 and 1287.0. Motion strips:
1153.9–1158.9 at 0.25 s, 1282.2–1283.6 at 0.1 s, 1251.5–1254.5 at 0.25 s and 1183.2–1185.4 at 0.2 s. A 480 px phone sheet
of nine frames. All of them are in `out/review2/r2_c17_c21/`. I read the words (SCRIPT.md §17–21, `audio/vo/script.json`,
`audio/vo/words.json`), BUILD.md (the team note and "Standards (round 2)"), the head of `film/mk.js`, the sources of
C17/C18/C21 and parts of C19/C20, `out/inserts.json` for this span (three picture-only inserts in C19: the D-Word finger
and Q08's two rounds, all `audio: false`), and research/01–04 and 06 for the facts. The posters on the dark monitors are
expected, not faults.

Not done: I did not hear the mix or the effect cues, and I did not see the real clips laid in (posters only). I did not
read the round-1 reviews or the round-2 fixes, as asked. I did not check every 0.1 s of every shot, only the moments named
above.
