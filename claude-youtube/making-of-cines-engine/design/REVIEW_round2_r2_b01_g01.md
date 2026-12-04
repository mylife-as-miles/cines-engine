# Review, round 2: B01 and G01 (reviewer r2_b01_g01)

Chapters: **B01** "A documentary built in Blender" (The Prize That Became a Prison; narration C22; 897.24 to 993.50 s) and
**G01** "A game trailer in code" (Crownfall; narration C23; 993.50 to 1087.00 s), and the joins C16→B01, B01→G01, G01→C17.

## Scores

| # | Rubric | B01 | G01 |
|---|---|---|---|
| 1 | Beat clarity, picture alone | 7 | 7 |
| 2 | Sync to the words | 8 | 8 |
| 3 | The picture adds to the words | 8 | 8 |
| 4 | Characters and acting | 7 | 6 |
| 5 | Staging and composition | 6 | 6 |
| 6 | Motion | 7 | 7 |
| 7 | Phone text | 6 | 6 |
| 8 | Pacing | 7 | 7 |
| 9 | Tone | 8 | 8 |
| 10 | Polish | 7 | 7 |
| | **Mean** | **7.1** | **7.0** |

Neither chapter passes yet (bar: mean 7.5, nothing under 6). Nothing scores under 6. The gap is mostly staging (empty
half-frames, a small first shot, the hero placed on a prop), small unlit terminal text and two beats where the picture says
something other than the voice. The material is strong: real prompts, real numbers, real code. Every fact on screen that I
checked is correct (see "Facts on screen" below).

Severity counts: B01 0 high, 5 medium, 3 low. G01 1 high, 3 medium, 4 low. Joins: 1 low note. (The B01→G01 join is filed
as G01 #3 and #8.)

---

## B01 "A documentary built in Blender" (897.24 to 993.50)

### B01-1 · medium · 919.99 to 922.5 · a "RECONSTRUCTION" tag drifts onto the film's frame
- **What the viewer feels:** with the sound off, a caption tag lettered RECONSTRUCTION slides up to the lower corner of the
  statues' two-shot and sits there for about two seconds before it is flicked off. Read alone, it is a disclosure label
  stuck on the documentary's frame: the exact thing the author's rules keep off the screen and the line says the film does
  not need ("reads as reconstruction without a label"). It also prints the word the voice is saying at that moment.
- **Fix:** `film/seq/B01_blender.js`, shot at `T.chose` (line 219): draw the tag with no text (an empty caption tag or a
  blank lower-third bar, the same shape) and keep the drift and the flick. The idea "the picture wears no label" survives;
  no label word is ever on the frame. Or drop the tag and let the blank street signs (line 221) carry the beat.
- **Evidence:** out/review2/r2_b01_g01/f_922.0.png, p_922.0.png; strip_B01 cells 920 to 923.

### B01-2 · medium · 897.24 to 901.2 · the first shot is too small to read
- **What the viewer feels:** the chapter opens on the whole building. The AI Film door that closes on the two posters is
  about 58 px wide and the hero is at s 0.25; on a phone the beat "those were two films" is a wide shot of tiny doors, then a
  fast push. The first thing the chapter asks the viewer to notice is the smallest thing on screen.
- **Fix:** `film/seq/B01_blender.js` line 123: start the camera already in on doors 4 and 5 (zoom about 2.2, centred
  between D4 and D5) instead of zoom 0.86 on the whole front, so the closing door and its two posters fill a third of the
  frame; keep the push into D5 from there.
- **Evidence:** out/review2/r2_b01_g01/j1.jpg (897.2 to 898.7), j0.jpg (900.6 to 902.0).

### B01-3 · medium · 909.6 to 913.5, 950.6 to 953, 953.2 to 957.7 · text too small on a phone
- **What the viewer feels:** at 480 px wide the step 1 shell (`pip install bpy==5.3.0` and the long render command, px 40,
  no lit row), the mailbox header `### 2026-11-27 03:10 UTC · REQUEST C3 · to CLAUDE · critique` (px 40 mono) and the chart's
  axis numbers (about 32 px) are grey smudges. The terminals' title bars ("Claude Code", "Codex") are about 22 px.
- **Fix:** `film/seq/B01_blender.js` line 178: `px: 46` and light the render command row once it finishes typing (it is the
  line the voice is on at `T.runs`). Lines 331 to 333: `px: 48`, or keep 40 and enlarge "to CLAUDE" to 64 px as the lit
  part. `MKE.chart` (film/mk_e.js line 384): axis labels at 48 px. The three terminal names at step 7 (line 315) as 48 px
  chips under each desk rather than in the title bars.
- **Evidence:** out/review2/r2_b01_g01/p_913.4.png, phone_grid.png; strip_B01 cells 950 to 957.

### B01-4 · medium · 935.3 to 937, 946.2 to 949, 980.7 to 983, 932.4 to 935.2 · half-empty frames
- **What the viewer feels:** step 5 opens with the four-camera board on the left and the right 40% empty (wall) for about
  two seconds; step 7 opens with three small terminals across the top and the lower half empty for about three seconds;
  step 11 opens with the rented GPU on the left and the right half empty until the receipt rises; the desk-falls-apart shot
  has small parts low on the frame and an empty middle.
- **Fix:** `film/seq/B01_blender.js`: step 5 (line 276 on) bring the `.py` module card and its chips in at `T.rooms + 0.3`,
  not after the board; step 7 (line 312 on) the three mailboxes in at `T.claude + 0.6` and the terminals larger (they carry
  no lines); step 11 the receipt (line 463) from `T.those + 0.4`, sliding up as the GPU lands; line 266
  `MKE.checkDesk(g, 820, 880, 1.22, k)` to about scale 1.6 and y 780 so the loose parts fill the centre.
- **Evidence:** out/review2/r2_b01_g01/f_936.2.png, f_947.2.png, f_933.6.png; strip_B01 cells 981 to 983.

### B01-5 · medium · 926 to 930, 958 to 962, 963 to 968 · the chair is lettered "OSITA MILES" in this chapter
- **What the viewer feels:** the name on the chair is the C05 introduction and the C17 reminder; here it is a third and
  fourth "who is this" label on the same chair in one chapter, and it reads as a caption. At step 8 the chair (MKE.authorChair)
  shows the name on its back and its turn to face us is so quick and small that the decision does not seem to land on it.
- **Fix:** `film/seq/B01_blender.js` line 63: drop `{ name: 'OSITA MILES' }` from the `chair` helper (BUILD.md, Standards
  round 2: the name only at C05 and C17's opening). Line 375: use `MK.chair` with no name, drop the DECISIONS.md card on its
  seat with `o.note`, and hold it half a second.
- **Evidence:** strip_B01 cells 926 to 930 and 958 to 968; film/mk_e.js lines 355 to 363.

### B01-6 · low · 911.5 to 913.5 · the "960 × 540" chip sits on the graded final frame
- **What the viewer feels:** the preview command makes a raw, noisy 960 × 540 frame at low samples; the picture shown under
  the chip is the clean graded still (e_checkin_wide). A viewer who looks will think the preview looks finished.
- **Fix:** `film/seq/B01_blender.js` line 183: show the raw check-in frame (the one used at step 6, before the grade) at
  960 × 540, or change the chip to "a test frame".
- **Evidence:** strip_B01 cells 911 to 913; HANDOFF command form in research/05.

### B01-7 · low · 932.4 · the "22 good" chip, then the full tally again a second later
- **What the viewer feels:** a "22 good" chip pops over the handbags at `T.single + 0.3`, then the next shot lays out
  22 good / 2 usable with care / 2 misses. The first chip steals the second shot's point.
- **Fix:** `film/seq/B01_blender.js` line 259: drop it; let the handbags shot end on "26 props" and the price line.
- **Evidence:** strip_B01 cells 931 to 934.

### B01-8 · low · 924 to 925.6 · "every sign is left blank" lands as a caption
- **What the viewer feels:** the blank street (a good image) gets a chip that describes what is already plain, on the word
  "label". With the sound off the street's blank panels say it.
- **Fix:** `film/seq/B01_blender.js` line 221: replace with a short pointer to one blank panel (a cream outline pulse) or
  move the chip to the rule's source: "no text inside the 3D".
- **Evidence:** strip_B01 cells 923 to 925.

Not counted: the copy card at 986.9 sets the narration's closing advice as a card; that is the film-wide "Copy this"
device and reads well.

---

## G01 "A game trailer in code" (993.50 to 1087.00)

### G01-1 · high · 1001.2 to 1004.1 · "one film is shot inside the game": the picture shows a drawn title
- **What the viewer feels:** the voice says one film is shot inside the game itself. The screen shows a title layer card
  (gold leaves, HOUSE EALDHOLT) that covers about 80% of the grey "inside the game" placeholder, with the chip
  "ITS TITLE LAYER · drawn in code". Sound off, the beat reads as "another thing drawn in code", the opposite of the line,
  and the previous beat was the four productions drawn in code. The placeholder is almost hidden.
- **Fix:** `film/seq/G01_game.js`, shot at `T.one` (lines 193 to 206): make the game window the main picture: a large
  window frame with the hatched placeholder, a small camera icon inside, and the chip "the village: private" (lower case);
  bring the title layer in as an inset composited over the bottom third of that window at `T.inside + 0.4` (a film shot in
  the game, with its title laid over it); chip "its title layer" without "drawn in code". Counters (900 frames, 30 fps,
  30 s) stay.
- **Evidence:** out/review2/r2_b01_g01/f_1001.9.png, p_1001.9.png; SCRIPT_C23.md C23_03.

### G01-2 · medium · 1049.45 to 1053.5 · the hero stands on top of the ruler; then the red thread runs through him
- **What the viewer feels:** in the s1 to s7 tabs shot the hero (s 0.34) is placed on the voice ruler as if standing on a
  shelf in a near-empty frame; when the red thread from L19 runs to the picture it crosses his body. He looks pasted in.
- **Fix:** `film/seq/G01_game.js` line 440: put him on the floor at the right, `{ x: 1730, y: 1044, s: 0.5 }`, pointing up
  at `K.cue('L19')`; bring the tabs and the s4.js code in at `T.file` instead of after it so the frame is not empty.
- **Evidence:** out/review2/r2_b01_g01/f_1049.6.png, f_1052.7.png.

### G01-3 · medium · 993.5 to 995.0 · join B01→G01: the chapter card rides over the building and its sign
- **What the viewer feels:** the card is pinned at y 330 while the camera tilts down from the sky; it ends over the studio
  window, stacked against the "cines-engine" sign (994.35). B01 put its card high and small (y 150, scale 0.5) over the
  same building, so the two chapters open differently on the same shot.
- **Fix:** `film/seq/G01_game.js` line 167: `{ x: 960, y: 150, scale: 0.5 }` as in B01, or show the card after the tilt
  settles (`T.a + 0.9` to `T.a + 2.6`).
- **Evidence:** out/review2/r2_b01_g01/j2.jpg (993.3 to 994.8).

### G01-4 · medium · 1004.1 to 1008.9, 1011.6 to 1015.8, 1034.7, 1053.6, 1075.4 · terminal text too small on a phone
- **What the viewer feels:** the hook commands (px 36), the launch flags (px 34), the Kokoro and ElevenLabs commands
  (px 36) and the render commands (px 36) have no lit row; the terminal titles ("a quick look first: every fifth frame",
  "launch flags") are about 22 px. At 480 px wide only the shape of the commands reads.
- **Fix:** `film/seq/G01_game.js` lines 233, 253, 352, 449, 558: `px: 44` or more and light the row the voice is on (the
  `--step 5` row; `--use-angle=swiftshader`; `--voice bm_lewis`; `<voice_id>`; the four workers row). Move the two terminal
  titles out of the title bar into 48 px chips above the terminal.
- **Evidence:** out/review2/r2_b01_g01/p_1007.9.png, p_1014.9.png, phone_grid.png.

### G01-5 · low · 999.01 · visible jump from the title clip to the title still
- **What the viewer feels:** the clip (srcIn 0.3, two seconds) ends while the title is still building (AETHELGARD faint);
  the next shot opens on the finished title with its tagline. The picture jumps forward.
- **Fix:** `film/seq/G01_game.js` line 171: `srcIn` about 2.0 so the clip ends on the full title, or open the next shot on
  a still taken at the clip's last frame.
- **Evidence:** out/review2/r2_b01_g01/clips.jpg.

### G01-6 · low · 1047.4 to 1049.4 · "THE MAP, IN INK" (traced from the author's map)
- **What the viewer feels:** nothing wrong to a viewer; this is a rule check. The brief says G01 shows no private game
  assets or maps. research/06 §6.3 clears this traced sheet, so I flag it for the author's confirmation rather than call it
  a fault.
- **Fix:** if the author has any doubt, `film/seq/G01_game.js` line 412: show only THE KIT sheet (f_kit) larger.
- **Evidence:** strip_G01 cells 1047 to 1049.

### G01-7 · low · 1066.4 to 1071 · "ear model: 32 of 33 passed" before the film explains the ear model
- **What the viewer feels:** C17, the next chapter, introduces earshot; here the chip names an "ear model" the viewer has not
  met.
- **Fix:** `film/seq/G01_game.js` line 521: "32 of 33 passed the listening check", or leave the number to the voice.
- **Evidence:** strip_G01 cells 1067 to 1070.

### G01-8 · low · 993.5 to 997.1 · two chapters in a row open on the same building wide
- **What the viewer feels:** B01 and G01 both open on the whole building and push to a door, with "the same engine..."
  lines; the second time it feels like a repeat.
- **Fix:** `film/seq/G01_game.js` lines 162 to 164: drop the sky tilt and start on the doors (the B01 start suggested in
  B01-2 then differs from G01's in framing and timing).
- **Evidence:** j1.jpg and j2.jpg side by side.

---

## Joins

- **C16→B01 (897.24):** clean. C16 ends on its copy card; B01 opens with a wipe to the building and its own chapter card
  high and small. No card over a card. The weak point is the small first shot (B01-2).
- **B01→G01 (993.50):** B01's copy card wipes to the same building wide, with G01's chapter card over the studio window and
  sign: see G01-3 and G01-8.
- **G01→C17 (1087.00):** clean wipe. Low note: G01's last frame holds about 0.7 s after its copy card fades before the wipe;
  a cut at the fade would be tighter. Content order: "ear model" appears in G01 before C17 explains earshot (G01-7).
- **Evidence:** out/review2/r2_b01_g01/C16_last.jpg, C17_first.jpg, j0.jpg to j3.jpg.

## Facts on screen

All checked numbers, names, dates, prices, counts, file names, commands and quotes are correct against research/05 and /06
and, where cited, the files on their branches (`git show origin/ccr-1ecbd2a4-3qp65v:...` for the documentary,
`origin/main` for Crownfall):

- **B01:** Blender 5.3 / `bpy==5.3.0`, about 300 MB; animatic v3.7, 14:49, 186 shots; tip 47a49e82, 30 Nov, not merged; the
  corridor module head, `def build(cast=True):`, the camera line; 64 Python files, 47,906 lines; Tripo prompt 9 verbatim
  with hd / v3.1 / PBR / delight / 20,000 faces, 30 credits; 26 props, 830 reference credits, 22 good / 2 usable with care /
  2 misses; the eight scores 7,7,6,7,7,7,7,8 (mean 7.0), the 7.5 bar and "nothing under 6"; the chart's means, 7.0 on
  27 Nov, 5.75 on 28 Nov; the DECISIONS.md line of 28 November 2026; the REFERENCE_DECISION.md quote and 14 of 16;
  Cycles, CPU, 1280 × 720, 64 samples; the mailbox header; the GPU receipt 120.41 / 257.52 (16 shots, 2,500 frames) /
  118.69 (17 shots, 2,726 frames) / 496.62 and the 300 to 500 ceiling. One nuance only: the "960 × 540" chip's picture
  (B01-6).
- **G01:** script.json 50 lines, L09's say text; Kokoro command and bm_lewis at 1.1; L03 and L39 cut; 5:07 → 3:49 → 4:01;
  L19 at 85.3 s → 90.7 s; the s4.js line with `K.cue('L19')`; ElevenLabs command; 174 MB, about 3 min, 1.5 frames a second,
  the three flags, the screenshot timeout, about 1,800 frames for 75 s, 0.6 s crossfades, shipped in time; 19 dB, 1.4 s,
  −16 LUFS; 33 effects, +2 dB, −13 to −4 dB, 32 of 33; seed 3311 and `def pen(d=3.9):`; 5,794 frames, four workers.
- **Rules:** B01 shows no real names, photos or archival media (the statue sheets e_lineup, e_sheet_airport and
  e_board_checkin carry no text or names). Both G01 clips are `audio: false` in out/inserts.json, so Crownfall's music never
  plays. No game picture of the village appears (grey placeholder).

## What I looked at, and what I did not

- **Looked at:** both sequence files in full; SCRIPT_C22.md, SCRIPT_C23.md, BUILD.md (Standards round 2), the film/mk.js
  header, research/05 and /06; strip_B01, strip_G01 and their logs, the ends of C16 and the start of C17; full frames and
  480 px phone copies at 913.4, 922.0, 933.6, 936.2, 947.2, 990.5, 1001.9, 1007.9, 1014.9, 1044.6, 1049.6, 1052.7; the three
  joins at 0.1 to 0.25 s steps; the title clip at three source times against its still; the inserts for both chapters; the
  facts above in the cited files.
- **Did not:** listen to the sound mix; play the laid-in video clips themselves (posters only, as expected); check motion
  at 0.1 s steps outside the joins; read any round 1 review or round 2 fixes file.
