# Review, round 2: C00–C04 (reviewer r2_c00_c04)

An independent review of the cold open, the hook, "What you'll get", "What cines-engine is" and "Build your own" (0.00–216.46 s).
I had not seen these chapters before. I did not read the round 1 reviews or the round 2 fix notes. Scratch files are in
`out/review2/r2_c00_c04/` (frames `f/f_<global s>.png`, grids `g*.jpg`, motion strips `m_*.jpg`, source frames `src/`).

## Scores

1 beat clarity (picture alone) · 2 sync · 3 picture adds · 4 characters · 5 staging · 6 motion · 7 phone text · 8 pacing · 9 tone · 10 polish

| Seq | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | Mean | Pass (mean ≥ 7.5, nothing under 6) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C00 cold open | 7 | 9 | 8 | 8 | 8 | 8 | 9 | 8 | 9 | 8 | **8.2** | yes |
| C01 the hook | 8 | 8 | 9 | 7 | 7 | 7 | 8 | 8 | 9 | 7 | **7.8** | yes |
| C02 what you'll get | 7 | 9 | 6 | 7 | 7 | 7 | 8 | 7 | 8 | 8 | **7.4** | no (mean) |
| C03 what cines-engine is | 8 | 8 | 9 | 7 | 7 | 8 | 7 | 8 | 8 | 7 | **7.7** | yes |
| C04 build your own | 7 | 8 | 8 | 7 | 6 | 8 | 7 | 7 | 8 | 7 | **7.3** | no (mean) |

**The cold open's hook.** It works on picture alone. Frame 0 is an odd, funny wide shot: a horned office manager, a lava lamp, a
skull. Stan's finger is up at 0.9–1.8 s (I checked the source: the finger is in frame at 83.1–83.5 s of the D-Word, inside the
clip's 82.10–84.70 s window). Then a stark black-and-white cathedral, the kitchen line, the fleet, Stan's close-up, and the
title at 9.75 s. The jump between a 2D cartoon and a photoreal wide asks "what are these two films?", which is the right
question. Its weak side is that The Weight of Heaven gets two near-static cuts of 1.65 s and 1.5 s, while the D-Word gets
6.6 s and both ends (finding C00-1).

**The clips with sound in `out/inserts.json` match the strip.** In C00, the three D-Word clips with their own sound sit at
0.00–2.60 (the finger), 4.25–7.05 ("Jesus Christ. That's depressing.") and 8.55–9.75 ("I don't know."). The strip shows the
D-Word at 0–2, 5–7 and 9 s. Both Weight of Heaven clips (2.60–4.25 and 7.05–8.55) are `audio: false` and letterboxed
2.30:1, and the strip shows them at 3–4 and 8 s. All clip sound ends at 9.75 s, before the first word at 11.95 s. The three
clips in C01 (26.85–28.53 council, 34.33–35.50 last hold, 35.50–37.54 laptop) are all `audio: false`, and their rects match
the drawn monitors and laptop screen. Every spoken line in C00 starts and ends between words (source frames in `src/`).

## Findings, most damaging first

Severity counts: **high 0 · medium 8 · low 10**.

### Medium

**C03-1 · 128.49–129.65 s · the author's answer arrives from nowhere (author's rule).** On "decide." the question card
"The voices' accent?" picks **Mixed** with only a ripple. There is no cursor and no chair in frame. The voice says Claude
"asks only what it can't decide" and never says the author answered. So the picture invents an answer, and it lands outside
the rule that the author's decisions come from or land on their chair (a cursor tap).
*Fix:* `film/seq/C03_engine.js`, last terminal shot (`MKA.question(..., pick: t > T.decide ? 1 : null, tap: ...)`). Either
leave the question open (`pick: null`, no tap): the beat is that Claude *asks*. Or bring `MK.chair` into the frame
bottom-right and pick through `MK.cursorTap` at `T.decide`. *Evidence:* `m_pick.jpg` (128.30–129.65 s at 0.15 s),
`f/f_129.30.png`.

**C03-2 · 122.65–129.65 s · the author's typed brief is only half the author's.** "> We will be working on" is yellow, but
"D Word: Employee of Eternity" is drawn as plain white lines. The terminal convention says the author typed only the first
half. *Fix:* `C03_engine.js` lines 216 and 224: pass one author row with line breaks, e.g.
`{ who: 'author', text: 'We will be working on\nD Word: Employee\nof Eternity' }` (MK.term keeps the speaker's colour on the
`\n` lines), not three strings. *Evidence:* `f/f_123.80.png`, `f/f_126.50.png`, `f/f_129.30.png`.

**C04-1 · 163.3–210.4 s · the recipe loses its spine after step 6.** The clipboard of twelve numbered lines is the chapter's
only structure. It shows in steps 1–4 (137.9–156.8) and step 6 (169.9–172.9), and nowhere in steps 5 and 7–12. The voice
never says a number. With the sound off, the viewer can't tell that the plugs are step 8 or the reviewers step 10, and the
two-column recap at 210 s comes out of nowhere.
*Fix:* `film/seq/C04_recipe.js`: call `board(c, n)` in shots `s5` (4), `seed` (5), `s7` (6), `s8` (7), `quote` (8), `s10`
(9), `s11` (10) and `s12` (11). Keep each shot's content right of x ≈ 260, as steps 1–4 already do. *Evidence:* clipboard
present in `f/f_153.50.png`, `f/f_171.00.png`; absent in `f/f_164.50.png`, `f_174.00`, `f_178.80`, `f_181.50`, `f_186.50`,
`f_191.50`, `f_195.50`, `f_201.00`.

**C04-2 · 163.31–167.15 s · step 5 is an empty frame.** For about 4 s the picture is a thin row of ten unlabelled 140 px icons
along the top and the hero bottom-left, gesturing at an empty wall (his eyeline goes right, not up at the icons). About 70 %
of the frame is bare cream wall. The Autopilot board then appears for 1.5 s and goes.
*Fix:* `C04_recipe.js` shot `s5`: bring the icon row down into the middle band at about 170 px (or two rows of five). Add the
clipboard (C04-1). Have the hero look up at the icon lit on each word (`look` toward it) instead of explaining into empty
space. Hold the Autopilot board centred under the eye icon. *Evidence:* `f/f_164.50.png`, `f/f_166.80.png`,
`f/f_168.20.png`, `phone.png` (tile f_164.50).

**C01-1 · 37.60–38.40 s · a black block snaps over the film on "can't".** At 37.60, with the build at k = 0, the contact
sheet's dark ground is already drawn at full opacity over the top three quarters of the laptop screen. Only a strip of the
film (lava lamp, nameplate, skull) shows under it. It reads as a dropped video frame, right on the chapter's key line.
*Fix:* `film/seq/C01_hook.js`, `whatClaudeGets()`: `MKA.sheet(..., { tiles: 12 * k, bare: true })` paints its ground whatever
k is. Fade that ground with k (`globalAlpha *= k`), or draw the tiles straight over the film still so the film is replaced
tile by tile. *Evidence:* `m_grid.jpg` (37.50–38.55 s at 0.1 s), `f/f_38.00.png`.

**C01-2 · 40.70 s and 44.42 s · the two "camera pulls back" cuts jump.** At 40.70 the cut-in matches the laptop within about
60 px, but the hero, standing in front of the desk a frame earlier, vanishes. The desk also changes from the big desk's
front to the bench. At 44.42 the content of the building's window does not register with the frame before: the hero, the
sheet and the book jump up about 130 px. The laptop's screen also swaps from the contact sheet plus waveform to a Claude
Code terminal, while the eye and ear glyphs carry on. Both moves are designed to read as one continuous pull-back, and
instead they pop.
*Fix:* `C01_hook.js`. Shot `T.gave`: run the pull-back on the `bigDesk` layout itself (the camera, plus the hero moving and
the laptop shrinking), or place `deskScene`'s hero where `bigDesk`'s would sit at the start zoom. Shot `T.how`: pass
`screen: (gg, r) => whatClaudeGets(gg, r, 1, 1)` to the window's `MKA.deskScene`, and set the start camera so the window's
content is 1:1 with the last frame of the shot before. *Evidence:* `f/f_40.66.png` against `f/f_40.74.png`; `f/f_44.38.png`
against `f/f_44.46.png` (`g5.jpg`).

**C02-1 · 47.89–74.10 s · 26 seconds of text and nothing of the films.** The chapter is one long text board. The lists are
legible (54 px rows), but with the sound off nothing tells the viewer that a live-action film, a cartoon, a documentary and a
game are coming. The posters exist and are used one shot earlier.
*Fix:* `film/seq/C02_overview.js`: give each `GROUPS` entry an image (`a_poster_woh`, `a_poster_dw`, and a still or thumb from
the B01 and G01 media) and pin it as a cream print beside the lit group as it lights. Narrow the board (`BW` 1380 → about
1060) so the print fits between it and the hero, and have the hero turn to it. *Evidence:* `f/f_53.50.png`,
`f/f_58.00.png`, `f/f_62.50.png`, `f/f_67.50.png`.

**C02-2 · 72.45–74.10 s · the stars read as ratings.** On "worth copying", the stars land in rows: THE WEIGHT OF HEAVEN ★★★★★★,
THE D-WORD ★★★★★★, THE ENGINE ★★, CHECKS, LIMITS, COST ★★. A row of stars beside a name is read everywhere as a score, so
the picture says the films outrank the engine. It is a count of Copy-this cards, and nothing ties it to the orange card the
viewer meets at 130 s.
*Fix:* `C02_overview.js`, shot `T.each`: replace `MKA.star` with a miniature of `MK.copyCard`'s orange tile (the square with
the star), so it matches the card that ends those chapters. Or draw one tile per header with its count ("× 6"). *Evidence:*
`f/f_72.80.png`.

### Low

**C01-3 · 41.6–44.42 s (also C04 161.0–163.3) · the laptop sits in the margin.** The laptop at the end of `MKA.deskScene`
drifts to 25 px from the right edge as the slow push finishes (C04: about 50 px), short of the 60 px clear zone. The book and
the laptop also touch.
*Fix:* `film/mk_a.js` `MKA.deskScene`: move the desk group about 60 px left or scale the laptop to about 0.92. *Evidence:*
`crop_lap.png` (from `f_44.38`), `f/f_162.50.png`.

**C01-4 · 34.65–35.50 s · the tick reads as a chevron.** The green circle's tick is drawn from "finished" + 0.1 to + 0.45 s.
For most of its life it is a half-drawn "V" (a down-arrow), and the full tick shows for only about 0.4 s before the cut.
*Fix:* `C01_hook.js`, shot `T.finished`: start the tick on "It's" (34.33) and draw it in 0.2 s, so it holds whole for about
0.8 s. *Evidence:* `f/f_34.95.png` (V), `f/f_35.30.png` (whole).

**C01-5 · 13.37–14.99 s · the "one film-maker" beat is faint.** The hero points at the small director's chair, lit by a pale
floor glow. At 480 px the light barely registers, and this is the viewer's first meeting with the author's chair.
*Fix:* `MKA.openingRoom` `chairGlow`: a stronger cone of light from above, plus a small lift or scale on the chair as it
lights. *Evidence:* `f/f_13.60.png`, `phone.png`.

**C03-3 · 98.29–101.63 s · lopsided frame.** The decision card and the next-session terminal fill the left 60 %, and the right
40 % is empty pink. *Fix:* `C03_engine.js`, shot "with its reason": shift the card to x ≈ 200 and set the terminal at about
x 1060, y 470 with its full width in frame. Or bring the hero in on the right, reading it. *Evidence:* `f/f_100.80.png`.

**C03-4 · 90.84–94.48 s · the starter command can't be read on a phone.** "python3 .claude/skills/cines-engine/scripts/
new_production.py <studio> <slug> "<Title>"" is the point of the shot, but it is set at 36 px mono and not lit. At 480 px it
is about 9 px. *Fix:* `C03_engine.js` line 136: light the command row or set it at 44 px (and let it wrap). *Evidence:*
`f/f_93.80.png`, `phone.png`.

**C03-5 · 125–129.6 s · "TWELVE parked" is noise.** Claude's restatement includes "TWELVE parked; The Weight of Heaven waits
until after this film." TWELVE is never named in the video. The line is true (it is in ai-film/d-word/design/DECISIONS.md),
but it costs the viewer a moment. *Fix:* `C03_engine.js` line 224: drop that row or dim it. *Evidence:* `f/f_126.50.png`.

**C04-3 · 210.45–213.4 s · the recap is file paths.** The two-column recipe lists README.md + studios, SKILL.md, "SKILL.md:
the way", "SKILL.md: Keys", design/REVIEW_*.md and so on. With the sound off, the viewer can't map these back to the beats
they saw. *Fix:* `C04_recipe.js` shot `T.ifCopy` (`board(c, 11, { cols: 2 ... })`): put each step's icon from step 5's row
(or the beat's own glyph: plug, padlock, reviewer face) in front of its path. That keeps the script's "no step titles" rule
and makes the list readable. *Evidence:* `f/f_211.00.png`.

**C04-4 · 189.38–193.50 s · the dim chair is see-through.** `MK.chair`'s `dim` lowers `globalAlpha`, so the wall's dado rail
shows through the chair back and the crossed legs show through the seat. It looks like a glitch, not "waiting".
*Fix:* `film/mk.js` `MK.chair`: draw the chair opaque, then lay a wall-coloured veil clipped to its shape. Or render it to an
offscreen canvas and composite that once with alpha. *Evidence:* `crop_chair.png` (from `f_192.80`), `f/f_191.50.png`.

**C00-1 · 2.60–4.25 s and 7.05–8.55 s · the live-action film undersells itself.** Both Weight of Heaven cuts are near-still
wides. The source frames at 5.6, 6.4 and 7.2 s are almost identical, and the fleet barely moves in 1.5 s. Between two lively
cartoon clips they read as stills. The D-Word holds 6.6 s of the 9.75 s and both ends.
*Fix:* `film/seq/C00_cold.js`: choose a Weight of Heaven moment with visible motion (a camera move, figures walking; picture
only, its own made sound) for at least one of the two cuts. Give it 2 s by trimming the head of the "depressing" clip (it
starts 0.22 s before "Jesus") and the 0.8 s tail after the finger drops. *Evidence:* `src/woh_5.6.jpg`, `woh_6.4`, `woh_7.2`,
`woh_289.2`–`woh_290.7`; `out/strips_r2/strip_C00.jpg`.

## Also seen (below the five per chapter, for the owner's judgement)

- C03 85.1–90.8: both film stills (One Too Many's cast board, the D-Word) sit on dark-bezel monitors. The standard keeps dark
  monitors for moving clips and cream prints for stills. The monitors also cover the building's window, the hero's room
  included, and overhang the roof.
- C03 108.5–114.2: one commit reads "Skill: what Firstborn ... taught", and the ellipsis looks like an edit.
- C04 157.9 and 160.5: the contact sheet's output line has no `└` mark (terminal convention).
- C04 170–172.9: the big "FILM.renderAt(t)" chip repeats the line already lit in the window above.
- C03 and C04 shelves: the five thumbnails say "ARE YOU THERE?", "MISSED CALLS" and so on, while the merges named Long
  Distance, Seven Days of No and Firstborn. The viewer can't connect them.
- C01 29.65–34.29: "14 takes in CapCut on free credits" next to "174 Higgsfield credits" can read as a contradiction. Both are
  true (research/02 §8), but the panel does not say what the credits bought.

## What I looked at, and what I did not

- **Looked at:** the five `out/strips_r2/strip_C0*.jpg` and their logs; full-size frames at about 90 moments across 0–216 s,
  viewed in 2 × 2 grids and cropped where needed; a 480 px phone montage of the 12 most text-heavy frames; motion strips at
  0.1–0.2 s for 9.6–10.5, 37.5–38.6, 47.7–48.5, 73.9–74.7, 128.3–129.7, 134.6–135.4 and 146.9–148.9 s; source frames from the
  D-Word and The Weight of Heaven for every cold-open clip window (ffmpeg); `out/inserts.json`; `audio/vo/words.json`;
  `design/SCRIPT.md` §0–4; `design/BUILD.md` (including Standards round 2); the header of `film/mk.js`; the source of
  `C00_cold.js`, `C01_hook.js` and `C02_overview.js`, and the relevant parts of `C03_engine.js` and `C04_recipe.js`;
  research/01 and /02 for the C01 numbers; `ai-film/d-word/design/DECISIONS.md` for the brief and TWELVE.
- **Did not:** listen to anything. The mix in `out/mix/` (02:50) predates the latest sequence edits (04:24–04:40) and the
  current `inserts.json` (04:43). By ear, check: the hard cut at 9.75 s, where the D-Word's own music under "I don't know"
  (its music runs from 439 s in the source) stops as the title lands; and the cold open's made sound under the two Weight of
  Heaven cuts. I did not see the video laid in (only posters and source frames). I did not check every number against
  research beyond the C01 counters. I did not look at C05 onward.
