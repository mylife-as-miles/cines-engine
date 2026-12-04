# Round-3 fixes: C00 to C04 (fixer c00_c04)

Review: `design/REVIEW_round2_r2_c00_c04.md`. The coordinator's notes (commit f0356321) and the matching parts of
`design/REVIEW_round2_r2_whole.md` (findings 1, 3, 4, 6 and 14) are covered at the end.

Files edited:
- `film/seq/C00_cold.js` to `C04_recipe.js`
- `film/mk_a.js`
- `tools/media/a.sh`

I did not change the narration clock or audio/vo/. No clip with its own sound moved.

## Findings

### Medium

**C03-1 · the author's answer arrives from nowhere: confirmed, fixed.**
- The author's chair (MK.chair, s 0.42) now stands at 1640, 1012 under the question.
- At "decide" + 0.25 s, MK.cursorTap rises from the top of the chair and taps "Mixed". The option lights on the tap.
- The click cue moved to the tap time.
- The question uses 48 px for both the question and its options (new `MKA.question` option `o.optPx`; the default stays 44 for other callers).

**C03-2 · the typed brief is only half the author's: confirmed, fixed.**
- Both terminals (T.use and T.restates) show the brief as ONE author row with '\n' breaks, so every line is in the author's yellow:
  - 'We will be working on\nD Word: Employee\nof Eternity'
  - 'We will be working on D Word:\nEmployee of Eternity'

**C04-1 · the recipe loses its spine after step 6: confirmed, fixed.**
- The clipboard (`board()`) is now on screen in every step, 1 to 12, with the step's big lit number. This number now shows in slim mode too (`MKA.clipboard`).
- Two shots carry no board, by design:
  - "looks" is a 2.3 s sub-beat of step 4 (the sheet lands on the desk), and the room needs the frame.
  - "machine" is not a step.
- The closing "Copy this" recap is the same board, opened out to two columns.

**C04-2 · step 5 is an empty frame: confirmed, fixed.**
- The ten icons are now 1.12× size, in two rows along one dashed path that draws itself in order.
- Each icon lights on its word ("decide", "look", "build", "check").
- A look board (cream, orange edge) holds the D-Word's frames on the right.
- The hero watches from the middle.

**C01-1 · a black block snaps over the film on "can't": confirmed, fixed.**
- The sheet's ground now fades in with the build (new `MKA.sheet` option `o.ground`; `whatClaudeGets` passes `ground: k`).

**C01-2 · the two "camera pulls back" cuts jump: confirmed, fixed.**
- At 40.70, T.gave starts at the exact camera of the shot before (its zoom × the push's 1.05) and opens out to the room. The hero moves in screen space, so nothing jumps.
- At 44.42, T.how starts at the window's own scale and position (z0 = 1.03/k).
- The window's room (desk, screen, hero) is drawn at the cut and fades out (an even-odd mask around the window) over 0.5 s. The facade no longer pops in at the top.

**C02-1 · 26 seconds of text and nothing of the films: confirmed, fixed.**
- The board moved left and is now 1100 px wide. All text is 48 px.
- Real pictures of the films land beside it, each on its word: the D-Word (two-shot), the Weight of Heaven fleet, Stan typing, the handbook, the documentary, the game, and the headphones ("earshot").
- The hero looks up at each print as it lands.
- The final beat is a cut to the contents card (two columns, 48 px). C17's long title wraps at its best word break.

**C02-2 · the stars read as ratings: confirmed, fixed.**
- There is one small mark per chapter, and only on chapters that really end on a Copy-this card.
- The mark (`MKA.copyMark`) is a small copy of the card's orange tile and star, as the whole-film review's finding 14 asks.
- The marks drop in on "one thing".
- On "copying", a legend appears under column 1: the mark plus "copy this" in orange, 48 px.

### Low

**C01-3 · the laptop sits in the margin (also C04 161–163): confirmed, fixed.**
- `MKA.DESK` has a new layout: laptop cx 1600, sheet x 370, phones 1040, book 1265. The laptop sits inside the frame with 60 px clear.
- C01's push into the laptop now maps the laptop screen to a fixed rectangle (`lapCam()`), so the hero no longer drifts.

**C01-4 · the tick reads as a chevron: confirmed, fixed.**
- The tick now lands on "finished" and draws from +0.1 to +0.3 s.

**C01-5 · the "one film-maker" beat is faint: confirmed, fixed.**
- `MKA.openingRoom` has a stronger glow cone on the chair, and the chair lifts slightly on the beat.

**C03-3 · lopsided frame: confirmed, fixed.**
- The decision card is now centred at 200, with a 48 px title and 48 px quotes.
- The next-session terminal fills the right at 1020, 530, 820×400, 44 px.

**C03-4 · the starter command can't be read on a phone: confirmed, fixed.**
- The terminal is full width at 42 px. The command and its arguments are lit once typed.
- The output uses the '└' mark and wraps.
- Since that review: the grey "not in git" label beside out/ (about 30 px) is removed; the grey out/ row says enough.

**C03-5 · "TWELVE parked" is noise: confirmed, fixed.** The line is dropped. The restate terminal was laid out again so that it is not half empty.

**C04-3 · the recap is file paths: confirmed, fixed.**
- Each of the twelve steps now has its own drawn glyph (`stepGlyph`): folder, teach, tabs, mini sheet, look, build, sound, lockbox, decisions, check, three windows, merge.
- These glyphs show on the clipboard and in the two-column recap (`MKA.clipboard` options `o.glyph` / `o.glyphR`).
- The recap card is now 1780 wide at 48 px.

**C04-4 · the dim chair is see-through: confirmed, fixed in my files.**
- In step 10 the chair is drawn through `MKA.ghost` with a wall-coloured wash. The ghost draws the chair onto an offscreen canvas, then washes it toward the wall colour with `source-atop`.
- The chair now reads as solid and dim, with no dado rail through it.
- A shared fix is still wanted (see below).

**C00-1 · the live-action film undersells itself: confirmed, fixed without moving any sound clip.**
- The cathedral cut now plays the camera's tilt up past the raised arms to the bell: cut v32, 13.10 to 14.75 s, inside its shot (12.96 to 16.25). The tilt is a real move.
- The still behind the clip is now `out/media/a/c00_bell.jpg`; `tools/media/a.sh` makes it, and the old c00_run.jpg is removed.
- The fleet cut is kept as it was. It stays picture only, with its made sound.
- I did not take the review's suggestion to lengthen the cut by trimming the "depressing" and finger clips. Those clips play their own sound, and the brief says C00's sound clips stay exactly where they are.

## Also seen

- **C03 85–91, the film stills on dark monitors: fixed.**
  - They are now cream prints (MK cream frame, ink edge), the house standard for stills.
  - They stand to the right of the building at 1411, 118 and 1411, 432, 380×214. They no longer cover the studio window or the roof.
- **C04 157.9 / 160.5, the contact sheet's output line has no '└' mark: fixed.**
- **C04 170–172.9, the FILM.renderAt chip repeats the lit line: fixed.**
  - The chip is gone. In its place is a print of Autopilot's real frames (A1 counter, A2 mirror, A3 door), with a playhead scrubbing a timeline under it; the print swaps frames as the playhead moves.
  - The frames come from `origin/main:claude-film/autopilot/frames/`, cropped to 16:9 by `tools/media/a.sh`.
- **C03 108.5–114.2, "Skill: what Firstborn ... taught": rejected.**
  - The full commit title does not fit the commit row at a legible size.
  - The ellipsis is an honest shortening of a real commit message, not an edit of its meaning.
- **C03 / C04 shelf thumbnails ("ARE YOU THERE?", "MISSED CALLS"): rejected.**
  - They are the three films' own real thumbnails.
  - Name chips at 48 px do not fit under 5 thumbnails on the shelf.
  - The merges' names are on the branch board in the same chapter.
- **C01 29.65–34.29, "14 takes on free credits" next to "174 Higgsfield credits": rejected.**
  - Both are true (research/02 §8) and refer to different tools (CapCut's free credits; Higgsfield's paid ones).
  - The narration names each tool. Adding a label would add text, not clarity.

## The coordinator's notes and the whole-film review

- **Agents and reviewers are windows.**
  - C04 steps 10 and 11 use MK.reviewer / MK.agent (Claude Code windows: violet bars for reviewers, role chips for agents), animated with `o.work`.
  - `expr` and `look` are removed from those calls, and "faces" in the comments and shot names now says "windows". (`MK.agentFaces` is still the shared list name in mk.js; C04 uses it only for who/role data.)
  - No agent or reviewer is a `c.fig` anywhere in C00 to C04.
- **Wipes only into chapter cards.**
  - Every in-chapter wipe in C01, C03 and C04 is now a cut. This includes C04's step 10, and C01's T.osita, T.wrote, T.first and T.second.
  - The only wipes left are the chapter openings: C02 T.first, C03 T.start, C04 T.want.
- **Chapter cards.** C02 to C04 call `STAGE.chapterCard` with the default size and place (scale 0.62, x 960; only the height changes with the layout: C03 sets y 400 for its sky and C04 sets y 230 over its clipboard), which the whole-film review names as the standard. Titles are above 64 px.
- **Not shown.** There is no grey hatching in C00 to C04, and none of these chapters needs a padlock card.
- **C02's marks match the Copy-this card** (whole-film finding 14), as described above.
- **C04 does not quite end on its card** (whole-film finding 14): after the recap card, the shelf shot (213.4 to 216.4) keeps the Copy-this strip on screen at the bottom. The chapter still ends with the card visible.

## What I checked

- **Strips:** `node tools/strip.js C00..C04 1 out/fix3/c00_c04/strip_C0x.jpg`, all five.
  - There are no FILM warnings and no placeholders.
  - The only console warnings are other owners' missing c_/f_ media.
- **Changed frames at full size** (out/fix3/c00_c04/c01a, c02a, c03a, c04a):
  - C01 cut blends at 0.05 to 0.2 s steps around 40.66 to 40.72 and 44.38 to 44.80;
  - the C02 prints and card;
  - C03 85 to 94 and 127.9 to 129.3 (the tap);
  - every C04 step.
- **Phone check:** the main changed frames at 480 px wide (`out/fix3/c00_c04/phone/phone.jpg`). Titles, step numbers, lit code lines, the question and the 48 px lists all read.
- **Other callers of MKA helpers**, one frame each:
  - B01 912.5 (building), 921.8 (non-slim clipboard, unchanged look) and 956.0 (machine);
  - G01 1026.0 (machine);
  - C19 1226.5 and 1228.5 (sheet).
  - All are unchanged, apart from the new DESK layout where they use it.
- **Media:** `bash -n tools/media/a.sh` passes. I ran the new lines; `out/media/a/c00_bell.jpg` and `c04_ap_A1_counter/A2_mirror/A3_door.jpg` exist.

## Needed from shared files (not edited)

- **film/mk.js, `MK.chair` `o.dim`:** dim by compositing an opaque, wall-washed chair instead of lowering globalAlpha. `MKA.ghost` in mk_a.js is a working model. Then C04 can drop its workaround.
- **C19 (owner D):** `MKA.sheet` now takes `o.ground`. C19's bare sheet ground still snaps in; passing `ground: k` would fade it in.
- **audio/sound_map.json, made_sound[0]:** its "why" text still cites cut v32 at 5.6 s. The clip now plays 13.10 to 14.75. The bell and air sound still fit the tilt, and matching by source range still works. The text should be updated by whoever owns the map.
- **Media other owners make:** C02's prints use `out/media/e/e_two_shot.jpg` (tools/media/e.sh) and `out/media/f/f_chess.jpg` (tools/media/f.sh). Those scripts must keep making them.
