# Review round 2: r2_whole (the whole film as one)

Reviewer label: r2_whole. Scope: all 24 sequences (C00 to C21, with B01 and G01 between C16 and C17), judged as one film: whether the six owners' work is consistent, the joins, variety and fatigue, C02's promise, the first 30 s and last 20 s, the honest thread, and clip sound.
Evidence is under `out/review2/r2_whole/`. Times are global seconds.

## Scores (seq ALL)

| seq | beat clarity | sync | picture adds | characters | staging | motion | phone text | pacing | tone | polish | mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ALL | 7.5 | 7.5 | 8 | 6.5 | 7 | 7.5 | 7 | 6.5 | 8.5 | 6.5 | **7.25** |

**Verdict: fail on the mean.** 7.25 is under the 7.5 bar. No score is under 6.

What holds the scores down:

- **Characters (6.5):** Claude's agents and reviewers are drawn as people in four chapters (finding 1).
- **Pacing (6.5):** 4.4 minutes of process walkthroughs run back to back (B01, G01, C17), and the orange wipe is overused (findings 2 and 4).
- **Polish (6.5):** G01's hatched grey placeholders, and objects that change between owners (findings 3 and 6 to 11).

What lifts them:

- **Tone (8.5):** honest and warm.
- **Picture adds (8):** real prompts, sheets, logs and takes stand behind almost every claim.

## Findings, most damaging first

Severity counts: **3 high, 6 medium, 6 low.**

### 1. HIGH: Claude's agents and reviewers are drawn as people (C04, C06, B01, C18)

- **Where:** C04 191.0 (three reviewer faces under "pass 7.5") and 196.0 (six agents, each a human face with a teal role chip); C06 306.0 (the three critics LIGHT / FRAME / CUT as full-body people); B01 952.5 (CRITIC as a woman's face scoring 7.0); C18 1167.0 (the team round a table as six faces) and 1175.5 (a reviewer walks in).
- **What the viewer feels:** with the sound off, this says a team of people made and judged the films. That works against the film's honest thread: the author decides and Claude builds the tools. It also breaks the rule "Claude is a terminal window or laptop, never a face", in four chapters by three owners.
- **Cause:** it comes from the round-2 standard itself. BUILD.md names "D's badge faces with teal role chips" as the one cast, drawn by `MK.agentFaces` and `MK.REVIEWERS` in `film/mk.js`.
- **Fix:** change the helper once, not the chapters.
  - `MK.agentFaces` should draw each agent as a small Claude Code window: a title bar, the orange bullet, and one line of its job. Keep D's teal role chip under it. The chips stay the standard; the faces go.
  - `MK.reviewer` should become the same window with a score clipboard.
  - C06's critics at 306 are drawn in `film/seq/C06_*.js` itself, so swap them there too.
  - Amend the BUILD.md standard line so a later owner does not put the faces back.
- **Evidence:** `cmp_agents.jpg`, `f/a_191.00.png`, `f/a_196.00.png`, `f/a_952.50.png`, `f/a_1167.00.png`, `f/k_306.00.png`, `f/f_1175.50.png`.

### 2. HIGH: The back half sags (B01, G01, C17, 897 to 1160)

- **The problem:** three numbered process walkthroughs run back to back for 263 s:
  - B01 runs 96.3 s and is the longest chapter.
  - G01 runs 93.5 s and is the second longest.
  - C17 runs 73.2 s.
- **The aside is the longest part.** C02 files B01 and G01 under "ALSO MADE HERE", yet they are the film's two longest chapters.
- **The same picture repeats:**
  - B01 (898.6) and G01 (994.6) open on the same building exterior, with the same chapter card and the same cines-engine sign, about 96 s apart. C03 (74.5) opened the same way.
  - Each chapter uses its own step device: C04 a recipe clipboard, B01 a clipboard numbered 1 to 11, G01 a nine-dot progress bar with stage chips.
  - B01 and G01 add 10 orange wipes each (finding 4). The eye gets "next step" every 6 to 9 s for four minutes.
- **Fix:**
  1. Trim B01 and G01 to about 60 to 70 s each (`design/SCRIPT_C22.md` and `SCRIPT_C23.md`, then `film/seq/B01_blender.js` and `G01_*.js`). Keep only what differs from C04's recipe: for B01, the rented card and the icon strip; for G01, the code-drawn sound lane and the windowless export.
  2. Open G01 inside the game, on its own trailer frame (the 1026 panel), not on the building again. The building exterior stays C03's device; B01 may keep it.
  3. Use one step device for C04, B01 and G01: C04's recipe clipboard, with step numbers ticked off.
- **Evidence:** `cmp_building.jpg` (74.5 / 898.6 / 994.6), `st_grid2.jpg`, strips B01 and G01, `log_B01.txt`, `log_G01.txt`.

### 3. HIGH: Hatched grey placeholders read as missing media (G01, also B01 and C06)

- **Where:**
  - G01 1002.6: "inside the game" is a hatched grey rectangle.
  - G01 1015 to 1018: the trailer slate is a blank hatched card.
  - G01 1020 to 1021: the laptop screen is hatched grey.
  - B01 962 to 973: the reference strips and 16 boxes are flat grey.
  - C06 302: grey blanks beside the hall.
- **What the viewer feels:** G01's hatched grey looks like an unfinished render. It is exactly the "grey boxes (missing media)" fault, and it comes in the film's longest stretch.
- **Fix, in order of preference:**
  1. Show the real thing. G01's own trailer frames are the author's.
  2. Where something must be withheld, use one designed "not shown" motif. C07's frosted card with a padlock (385.6) is the standard. Make it a helper (`MK.withheld(c, x, y, w, h, label)` in `film/mk.js`) and use it in G01, B01 and C06 instead of hatching or flat grey.
- **Evidence:** `cmp_grey.jpg`, `f/g_1002.60.png`, `f/g_1017.50.png`, `f/g_1020.50.png`, `f/g_968.50.png`.

### 4. MEDIUM: Each owner cuts differently, and the orange wipe stops meaning "new chapter" (C03, C04, B01, G01, C17, C18; fades in B01, C19)

- **The count:** 91 orange wipes in 291 shots.

  | Chapters | Wipes |
  |---|---|
  | C11 to C16 | 1 each, at the chapter join; cuts inside |
  | B01 | 10 |
  | G01 | 10 |
  | C17 | 8 |
  | C18 | 7 (of 10 shots) |
  | C03 | 7 |
  | C04 | 8 |

  B01 also fades three times (901.2, 930.2, 975.1) and C19 fades once (1243.2).
- **What the viewer feels:** in the first two thirds the orange band means "new chapter". From 897 on it flashes every few seconds, so the real joins (993.9, 1087.0, 1160.2, 1208.8) look like any other shot change.
- **Fix:** C11 to C16 is the standard: wipe only into a chapter card.
  - Change `in:{type:'wipe'}` to `'cut'` (or `'slide'` for a move within one board) on every shot that is not a chapter opening, in `film/seq/C03_*.js`, `C04_*.js`, `B01_blender.js`, `G01_*.js`, `C17_listen.js` and `C18_agents.js`.
  - Make B01's three fades and C19's fade cuts.
  - Keep C21's fade into the end card (1282.4); it is the only fade with a reason.
- **Evidence:** the transition column of all `log_*.txt` files; `joins_0.jpg`, `joins_1.jpg`.

### 5. MEDIUM: Clips with their own sound are butted against the voice, and two are chopped (C11, C13, C15, C16)

All 9 audio inserts sit in narration pauses, so the rule holds and no clip plays under a word. Several, though, have no breath on one side, and two are cut from inside continuous sound.

| seq | insert (s) | gap before / after (ms) | note |
|---|---|---|---|
| C00 | 0–2.6, 4.25–7.05, 8.55–9.75 | before narration starts | fine |
| C11 | 605.80–606.35 | 50 / 80 | 0.55 s of chatter, loud at both cuts (−9 dB in, −13 dB out): a blip, not a line |
| C13 | 712.71–713.46 | 50 / 120 | "Fuck you both." intact; tight in |
| C15 | 799.95–800.84 | 50 / 170 | 0.89 s cut from running music (−13 to −15 dB at both edges, 25 ms fades): it chops |
| C16 | 876.26–877.41 (v3) | 50 / – | tight in |
| C16 | 877.53–878.53 (v2) | – / 300 | good |
| C16 | 889.99–891.00 (v2) | – / 0 | the next word starts on the clip's last sample |

**Fix:**

- Give every audio insert at least 250 ms of silence on each side. Shift the narration in the VO assembly or move the insert in its sequence; C16's 877.53 clip with 300 ms after is the standard.
- C11: play the whole wordless line (at least 1.5 s), or make it picture only.
- C15: add a per-insert fade field in `tools/build_mix.py` (150 to 250 ms instead of the fixed 25 ms) so the "D-Word!" sting lands on a phrase end and does not cut off mid-note.

Evidence: `out/inserts.json`, `audio/vo/words.json`, RMS read from `out/vo/narration.wav` and the clip sources (`vo.f32`, `means.npy`).

### 6. MEDIUM: The chapter card changes size and place at nearly every join; C17's title is under 64 px

| seq | card scale | position |
|---|---|---|
| C02 to C04, G01 | 0.62 (default) | centred |
| C05 to C16 | 0.6 | x alternates 960 / 1250 / 1360 |
| C19, C20 | 0.55 | — |
| B01, C18 | 0.5 | — |
| C17 | 0.42 | title about 58 px, under the 64 px floor |

- **What the viewer feels:** the one recurring label in the film jumps size and place at each chapter, and C17's is the hardest to read on a phone.
- **Fix:** remove the `scale` and `x` overrides in the `STAGE.chapterCard` calls in C05 to C21 and B01, so every card uses the default 0.62 at one place. C02 to C04 and G01 are the standard. Where an opening layout collides with the card, move the layout, not the card.
- **Evidence:** `cards.png`, `f/cc_crop_48.60.png`, `f/cc_crop_898.20.png`, `f/cc_crop_1088.00.png`, `f/cc_crop_1161.00.png`, `f/cc_crop_1210.00.png`.

### 7. MEDIUM: C11 to C16 put description chips in capitals; every other owner uses lower case

- **Where:**
  - `C12_dw_look.js:114` 'KEY · THE CEILING'
  - `C13_capcut.js:111` 'ONE GENERATION'
  - `C14_cleanup.js:190` 'STAN CHEERS WITH THE OTHERS'
  - `C15_dw_sound.js:140` 'NO STING' and `:198` 'IN CODE · $0'
  - `C16_voices.js:53` 'NOT PLAYED' and `:120` 'THE NEW VOICE · L41'
  - also "TAKES' SOUND −14 dB BETWEEN LINES" in C15
  - About 66 all-caps string literals in C11 to C16, against 1 in C17 and 3 in B01.
- **What the viewer feels:** six chapters shout their descriptions, then B01 and C17 whisper the same kind of chip. Capitals also read slower at phone size.
- **Fix:** retype the description strings in `film/seq/C11_*.js` to `C16_*.js` in lower case (sentence case for full sentences). Keep capitals only for names, through `MK.nameChip`. B01 and C17 are the standard, per the BUILD "Chips" rule.

### 8. MEDIUM: The handbook disappears from the studio shelf in owner D's chapters (C17, C19, C20, C21)

- **The problem:** `film/mk_d.js` `MKD.studio` passes no `book` option to `MK.studio`, so the studio shelf has no handbook in C17, C19, C20 and C21. It is there from C05 to C16 and in G01.
- **Why it matters:** this is the stretch where the handbook pays off. C19 shows it on four branches, the BUILD plan grows it from 9 to 12 pages at C20's end, and the closing idea is "every film makes the handbook better".
- **Fix:** in `MKD.studio`, pass `book: {pages: n}` through to `MK.studio`, following the BUILD growth plan: 9 at C19, 9 to 12 over C20's last shot, 12 at C21. The C05 to C16 `MK.studio` call is the standard.
- **Evidence:** `cmp_callbacks.jpg`, `f/f_1207.50.png`, `f/f_1252.00.png`, `f/f_1286.00.png`, `film/mk_d.js`.

### 9. MEDIUM: In C20 the hero stands in front of the author's chair, and the chapter is two long holds (1245.7 to 1277.6)

- **The block:** `C20_cost.js` puts the chair at `x 1712, s 0.74` and the hero at `x 1592, s 0.62`. For the whole bill (1245.7 to 1262.5, 17 s) the hero covers the chair: in the chapter about what the films cost, the person who paid is hidden behind "you".
- **The pacing:** C20 is 2 shots in 32 s (16.7 s and 15.2 s). Things move inside them, but the last 46 s of the film is only 4 shots.
- **Fix:**
  1. In `film/seq/C20_cost.js`, move the hero to about x 1380 so they look up at the bill from the left, and leave the chair clear at the right.
  2. Land the bill's total on the chair as a stamp, the author's decision.
  3. Split each of the two shots at its natural turn: the bill total, and the "what we'd keep" shelf.
- **Evidence:** `f/f_1252.00.png`, `f/f_1258.00.png`, `log_C20.txt`.

### 10. LOW: The laptop changes size between chapters (520 to 810 px)

- **The sizes:** in the same studio the laptop is 600 px wide by default (`MK.STUDIO`), 640 in C11, 520 in C13, 720 in C14, 700 in C15, and about 690 to 810 in C06 and C07.
- **Fix:** use `MK.STUDIO`'s 600×375 laptop in every studio wide, as C17 to C21 do. Use a bigger laptop only in a shot framed as a push-in.
- **Evidence:** `cmp_hero.jpg`, `cmp_term.jpg`.

### 11. LOW: The chair's "OSITA MILES" plate appears beyond the standard

- **The standard:** the plate shows at C05 and at C17's opening only.
- **Where else it shows:** on every studio shot in C11 to C16 (through `MKC.studio` and `authorChair`) and in B01 (its wrapper always adds the name).
- **Fix:** default `name:false` in `film/mk_c.js` `authorChair` and in B01's studio wrapper. C05 and C17 are the standard.

### 12. LOW: End card: the title is under 64 px, and the chair's prop changes at the fade (1282.4 to 1291.6)

- **What passes:** the right two thirds are calm and empty for YouTube's end-screen elements. The 9.2 s hold is right.
- **The text sizes:** the title lock-up's cap height is about 43 px (font about 55 to 60 px), and the cines-engine chip is about 22 px.
- **The prop:** C21's first shot has the screenplay on the chair; the end card has headphones.
- **Fix:**
  1. Set the end scale of `MK.titleLockup` so the title is at least 64 px while it still ends by x 640, by breaking it onto two lines.
  2. Raise the chip to 48 px.
  3. Keep one chair prop through C21 and the end card.
- **Evidence:** `last20.jpg`, `f/f_1286.00.png`.

### 13. LOW: C19's last shot pushes into the shelf until the laptop is cut by the bottom edge (1243 to 1245.7)

- **The problem:** the fade-and-push before C20's wipe ends with the laptop's lower bar clipped by the frame edge, under the 60 px margin. It is the only join where the outgoing frame looks cropped by accident.
- **Fix:** in `film/seq/C19_*.js`, stop the push about 15% earlier, or frame the can alone, and cut rather than fade (finding 4).
- **Evidence:** `joins_1.jpg`, `j/j_1245.35.png`.

### 14. LOW: C02's promise is honest, but its stars do not look like the cards they promise (47.9 to 74.1)

- **The times hold.** All the times on C02's board match the real starts within a second and run in play order, and `publish/chapters.txt` agrees.
- **The stars count correctly but differ in style:**
  - The stars are drawn pale yellow, without the orange tile of the Copy-this card they stand for.
  - The voice says "each step ends with one thing worth copying" while CHECKS shows 2 stars for 4 chapters. The picture is the honest one.
  - C04 and C06 do not quite end on their card: one more shot of about 3 s follows (213.4 and 332.2).
- **Fix:** in `film/seq/C02_overview.js`, draw each star as a small copy of the Copy-this card's orange tile. Optionally have the voice say "most steps"; that is the author's call.
- **Evidence:** `f/cc_crop_48.60.png`, `f/f_73.00.png`.

### 15. LOW: C14's terminal prints Claude's output in the author's yellow (around 723.5)

- **The problem:** the output list uses the yellow kept for '>', the author's typing. A viewer who has learnt the marks reads it as the author's words.
- **Fix:** in `film/seq/C14_cleanup.js`, draw output lines in the terminal's normal light grey and keep yellow only after '>'. The C17 terminal (`MK.term`) is the standard.
- **Evidence:** `f/t_723.50.png`, `cmp_term.jpg`.

## Answers by question

### (a) Consistency across owners

**Consistent:**

- The room, the floor, the wall line, the desk and the black chair's silhouette.
- The hero's model, hoodie and scale band.
- Fonts and the cream / teal / orange palette.
- The terminal's three marks ('$' grey-green, '>' yellow, the orange bullet) in C03, C08, C17 and C18. C14 is the exception (finding 15).
- The Copy-this card.
- The dark monitor for moving clips and the cream print for stills.
- The film can on the shelf from C10 on.
- The headphones as C17's prop.

**Inconsistent:**

| Object | Finding | Standard |
|---|---|---|
| Agents as faces | 1 | windows with D's teal chips |
| Chapter card | 6 | C02 to C04 / G01 default |
| Chip case | 7 | B01 / C17 |
| Handbook on the shelf | 8 | C05 to C16 |
| Laptop size | 10 | `MK.STUDIO` |
| Name plate | 11 | C05 / C17 |
| Transition grammar | 4 | C11 to C16 |
| "Not shown" treatment | 3 | C07 padlock card |

### (b) Joins

- All 23 joins are an orange wipe into a chapter card, with no card over card.
- **Clean:** C00 to C01 (11.95), C04 to C05 (216.5), C10 to C11, C16 to B01 (897.2), C17 to C18 (1160.2), C18 to C19 (1208.8), C20 to C21 (1277.6).
- **Weak:**
  - B01 to G01 (993.5): the same building opening twice (finding 2).
  - C19 to C20 (1245.7): a cropped push, then a fade, then a wipe (finding 13).
  - The back-half joins are lost among in-chapter wipes (finding 4).
- **Evidence:** `joins_0.jpg`, `joins_1.jpg`, `j/*.png`.

### (c) Variety and fatigue

- **No frozen frames:** nothing holds 6 s or more, apart from clip posters, which the inserts replace.
- **Overused:** the orange wipe (91), the numbered-steps device (C04, B01, G01, C17) and the building exterior opening (C03, B01, G01).
- **More than about 40 s alike:** 897 to 1160, where three step walkthroughs share one look (finding 2).
- **Well varied:** C05 to C16, where cuts, monitors, sheets, stamps and the chair alternate.

### (d) The promise

- **Times:** C02's listed times match the logs within a second, in order. C17 shows 18:06, which is its start 1086.998 rounded down.
- **Stars:** every starred chapter has a Copy-this card: C03 to C18 and B01, G01. C19 and C20 have none and get no star. Every card falls in the chapter's last 6 s; C04 and C06 add one short shot after it. See finding 14.

### (e) First 30 s and last 20 s

- **First 30 s: strong.**
  - Cold-open cuts every 1.5 to 3 s: the D-Word with its own sound, the WoH cathedral and fleet as picture only.
  - The title lands on the studio wall at 9.75.
  - Then posters, the screenplay, the working files and the council take.
  - It is a real hook that shows real material (`open30.jpg`).
- **Last 20 s:**
  - C20's second long hold, then C21 and the end card.
  - The end card's right two thirds are calm (pass).
  - The title and chip are under size, and the chair's prop changes (finding 12).
  - Evidence: `last20.jpg`.

### (f) The honest thread

- **The chair works.** Through the whole film the author's decisions come from or land on the chair: notes in C05 and C09, YES stamps in C11, the sign-off in C18, the note card in C18's copy shot. The author is never drawn.
- **Claude is mostly a tool:** a laptop and terminal building tools, scripts and sheets.
- **Two places weaken it:**
  - The agent and reviewer faces make Claude a crowd of people (finding 1).
  - C20 hides the chair during the bill (finding 9).
- **Smaller:** at C18 1174 the hero waves a reviewer in, a host's gesture that edges toward the author's role. Have the reviewer called by a cursor tap from the chair instead.
- **The hero holds the role.** Everywhere else the hero watches, points, winces and laughs, and never acts as the author.

### (g) Clip sound

- All 9 audio inserts in `out/inserts.json` fall in narration pauses, and none plays under a word.
- The C00 ones play before the narration begins.
- Gaps and chops are in finding 5's table.

## What I looked at, and what I did not

**Looked at:**

- All 24 contact sheets in `out/strips_r2/` and their logs.
- About 120 full-size frames rendered at chosen global times: joins at 0.3 to 0.6 s steps around every chapter start, the first 30 s, the last 20 s, every chapter card, and comparison sets of the studio, chair, laptop, terminal, hero, agents and grey areas. All are under `out/review2/r2_whole/`.
- The code:
  - `C02_overview.js` in full.
  - The `STAGE.chapterCard`, `copyCard`, `book`, chip and chair-name calls in every sequence.
  - The `film/mk.js` header and helpers, `mk_d.js` `MKD.studio`, and the wipe in `film/engine.js`.
- BUILD.md's "Standards (round 2)".
- `out/inserts.json`, checked against `audio/vo/words.json` and the RMS of `out/vo/narration.wav` and the clip edges.
- `publish/chapters.txt`.

**Did not:**

- Listen to the final mix or watch the composited video. I judged the clip-sound points from word times and RMS, not by ear.
- See the real video inserts, only their posters.
- Check every phone-text size in every chapter (only the shared objects: cards, chips, end card).
- Check facts against `research/`.
- Read `design/REVIEW_round1_*.md` or `design/FIXES_round2_*.md`, as instructed.
