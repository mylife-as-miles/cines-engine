# Fixes, round 3: chapter B01 "A documentary built in Blender" (fixer b01)

Files changed: `film/seq/B01_blender.js` and `film/mk_e.js` (only B01 calls MKE today; every MKE signature still works).

All times below are global seconds on the current clock. B01 runs 910.04 to 1006.29 (96.26 s, 23 shots). Commit f0356321 added
12.8 s to C15, so the review's times (B01 from 897.24) are 12.8 s earlier than these. Every time in the file is a word anchor
(`W()`, `Wend()`), so the shift needed no hand edits. I checked each new time against `audio/vo/words.json`.

Working frames are in `out/fix3/b01/` (each at full size, with a `_p.png` copy at 480 px wide). Phone check:
`out/fix3/b01/phone_all.png`. The strip is `out/fix3/b01/strip_B01.jpg` (one frame a second). The final strip has no warnings
and no placeholders. An earlier run showed two "missing media" lines for G01's f_title_hold and f_tapestry. They came from
G01's media list, not B01, and were gone on the last run.

`node tools/inserts.js` lists no clips inside B01. B01 has none, so no clip with sound moved.

## Review r2_b01_g01

### B01-1 (medium): the RECONSTRUCTION tag (now 932.8 to 935.3): confirmed, fixed
- **Seen:** the lettered tag sat on the statues' frame for about 2 s: a disclosure label, and the word the voice was saying.
- **Fix:** as the coordinator asked, the tag is drawn blank and keeps its drift and its flick.
  - `MKE.tag` with no label now draws the same shape: a 500 px bar with a teal end block and no text.
  - No word is ever on the documentary's frame.

### B01-2 (medium): the first shot too small (now 910.04 to 914.0): confirmed, fixed
- **Fix:** the shot now opens already in on the doors, at zoom 1.9 centred at x 1000 (the round-2 version opened at 0.86).
  - The AI Film door, its two posters and the hero are about 2.2 times their round-2 size.
  - The push into the Claude Blender door starts from there.
- **Why 1.9 and not the review's 2.2:** the chapter card is now the film's default size and place (whole-film finding 6).
  - At 1.9 the card sits over the sign band and the window's calm room.
  - It does not cover the closing door or its posters.
  - Four doors (Claude YouTube to Claude Blender) stay in view, so the beat "other kinds of film" still reads.
- **Checked:** 910.2 to 913.4 at 0.2 s steps, and the card at 480 px.

### B01-3 (medium): text too small on a phone: confirmed, fixed
- **Step 1 (922.4 to 926.3):** the shell is at `px: 46`.
  - The render command's row lights once it has typed, at `T.runs + 0.95`. This uses a new `lit` option on `MKE.shell` rows: an orange band over all the row's wrapped lines.
- **Step 7 header (961.1 to 963.35):** the date and request number stay 40 px mono, and "to CLAUDE" is 64 px on a yellow band.
  - The band lights on "built".
  - The box is sized from the measured text, centred at x 960, and stays 60 px or more clear of the edges.
- **Step 7 names:** the three title bars are blank. "Claude Code", "Codex" and "Claude Code" are 48 px plates under each desk, between its legs.
- **Chart (966.0 to 970.5):** `MKE.chart`'s axis numbers went from 44 to 48 px. The chart's other labels were already 48 px or more.
- **Checked:** every one of these at 480 px (`s1_926.0_p.png`, `s7_phone.png`, `phone_all.png`).

### B01-4 (medium): half-empty frames: confirmed, fixed
- **Step 5 (948.21):** the `.py` module card comes in on "in code" (949.17) instead of after "module" (950.23), so the right side fills within 1 s of the cut.
  - Its chips land on their words: `stages/<set>.py` on "one module", `build(cast=True)` 0.4 s later, and `CAMERAS = { … }` on "cameras" (951.77).
  - In round 2 the CAMERAS chip came 0.8 s before its word.
- **Step 7 (958.99):** the three mailboxes come in at `T.claude + 0.6`, staggered by 0.15 s, so the lower half is full from 959.6.
  - "three mailboxes · append only" follows at +1.05, and "OpenAI's coding agent" lands on its word under Codex.
  - The header now comes out of `codex.md` on "OpenAI's coding agent" (961.1) rather than 0.74 s before the cut, so it has about 2 s on screen.
  - On "built", `claude.md` and the right-hand window take it.
  - The terminals are 500 by 300 and moved clear of the step clipboard. They could not get wider: three must fit beside the clipboard with 60 px margins. The empty lower half was the problem, and the early mailboxes fix it.
  - Bug fixed: in round 2 the "claude.md takes the request" glow started at `T.built + 1.5`, after the shot had already ended at `T.fresh`. It never showed.
  - The page_flip sound now plays when the header leaves (`T.openai + 0.55`).
- **Step 11 (993.46):** the receipt starts printing at `T.those + 0.4`, while the rented card slides in.
  - It prints the three runs to `k` 0.56 by `T.rented + 0.8`.
  - The rule and the 496.62 total print on "just under" (995.74 to 996.34).
  - A second `receipt` sound was added at the first print.
- **Desk (945.1 to 948.2):** the loose parts fill the centre.
  - `MKE.checkDesk` is at scale 1.65 at (900, 905), with the floor line at 760.
  - Its parts fall more tightly: the box at dx -60, and the post falls back across the belt.
  - The queue post (`MKE.queuePost`, new `o.flip`) stands at the right.
  - The "check-in desk" chip drops to its place.
  - The hero is at x 150.

### B01-5 (medium): "OSITA MILES" on the chair: confirmed, fixed (the name is now nowhere in B01)
- **Lettering:** the chair helper never passes a name. BUILD.md keeps the lettering for C05 and C17's opening.
  - The coordinator allowed one appearance at the first chair, but the cards beside the chair already say "the author", so none is needed.
  - `MKE.authorChair` is unlettered too, and B01 no longer calls it.
- **Step 8 (970.51 to 975.29):** the quick, hard-to-see turn of the chair is gone. The ruling now lands on the chair.
  - The DECISIONS.md card's tail comes from the chair.
  - On "still pictures" (973.46) a note drops onto the seat, with a yellow ring pulse.
  - The note holds to the end of the shot, more than the half second the review asked for.
  - The `chairs` sound marks it.
- **Checked:** at 972.0 and 974.0 full size and at 480 px. The strip shows no lettered chair anywhere in B01.

### B01-6 (low): the "960 × 540" chip on the graded frame (now 924.3 to 926.3): confirmed, fixed with the review's second option
- **Fix:** the chip is now "a test frame", on the frame's top edge. It stands before an empty dashed outline until the frame arrives.
  - The frame is the graded check-in still at 800 × 450.
  - `shoot.py` writes a raw `out.png` and a graded `out_graded.png`, so the honest claim is "a test frame", not a promise of its look.
- **The better option needs a shared file:** `tools/media/e.sh` (not mine) could pull `frames/raw/checkin_hall/wide.png` from the film's branch (origin/ccr-1ecbd2a4-3qp65v). It would arrive as `out/media/e/e_checkin_raw.png`, the true noisy 960 × 540 preview.
  - With that file in place, the frame could switch to it in one line.

### B01-7 (low): the "22 good" chip before the tally (now 944.3): confirmed, fixed
- **Fix:** dropped. The handbags shot ends on "26 props" and the price line, and the next shot gives the full tally.

### B01-8 (low): "every sign is left blank" as a caption (now 936.9 to 938.4): confirmed, fixed
- **Fix:** the chip is gone. Three cream outline pulses land on three blank panels in the street frame, one every 0.22 s from "label".
- With the sound off, the picture shows the blank signs.

### Joins
- **C16 to B01 (910.04):** clean, as the review found. It is the film's orange wipe into B01's chapter card, which is now the default card.
- **B01 to G01 (1006.29):** the review files both notes under G01 (G01-3, G01-8). Nothing on B01's side changed: the copy card ends on "still", and G01 owns its opening.

## The coordinator's update (commit f0356321)

1. **Clock:** handled as described at the top.
   - All anchors moved with the words.
   - `node tools/inserts.js` was run, and B01 has no clips.
   - narrate_gemini.py and film.js sync were not run.
2. **Agents and reviewers:**
   - **The critic (963.35):** it is `MK.reviewer`, now a Claude Code window with a violet bar, 7.0 above it and CRITIC below. The `c.fig('coworker')` fallback is gone, and the only `c.fig` left in B01 is the hero.
   - **Spacing:** the window stays at x 410, and the score card moved 40 px right. At the push's end (965.9) the 48 px "did not make the frames" chip runs from x 76 to 704, 60 px or more from the edge, with a clear gap before the card.
     - This was measured on the rendered frame.
     - An earlier try at x 380 sat 46 px from the edge under the push.
   - **The step clipboard "7":** it stays top left, 60 px from the 7.0 chip, so the two don't read as one thing.
   - **Step 7's three windows:** they are `MK.term`, the Claude Code terminal, which the rules allow for Claude.
     - One of the three is Codex, which is not Claude, so `MK.agent` (a Claude Code window) would mislabel it.
     - The row stays three plain terminals, named by plates.
3. **Whole-film review:**
   - **Wipes (finding 4):**
     - The one orange wipe is the chapter opening.
     - Three moves within the recipe are slides: step 1, step 7 and step 11.
     - Every other shot is a cut: 19 cuts.
     - The three fades (the screening room, the handbags, and step 10) are cuts.
   - **Not shown (finding 3):** the material we may not show is now frosted under a padlock, never grey.
     - The two reference strips (step 9, from 975.9) unroll as frosted frames, and a padlock drops and shuts on each.
     - The sixteen sampled shots (980.76) are frosted cards, each with a small padlock in its corner. They keep their numbers, and fourteen take a green tick and a green edge.
     - The measured strip on the "Copy this" desk (999.68) has the same padlock.
     - `film/mk_e.js` adds the pieces:
       - `MKE.lock`, which is `MKB.padlock` when present.
       - `MKE.withheld`, which is `MKB.withheld` when present.
       - `MKE.frostCard`.
       - `MKE.filmStrip`'s `o.lock` / `o.shut` / `o.lockS`.
       - Each has a stand-in drawing, so B01 does not depend on another owner's uncommitted work.
     - No "not shown" words are on screen, because the padlock says it.
   - **Chapter card (finding 6):** `STAGE.chapterCard` is called with no scale or x override, so it is the default 0.62 card at the default place. Its title is above 64 px.
   - **Kept whole (finding 2):** B01 is not trimmed. The devices vary instead:
     - One wipe, three slides and cuts.
     - A recipe clipboard that ticks.
     - The shots mix real frames at their own size, code, a chart, a receipt, the studio and a top view.

## What I checked
- Every changed shot at full size and at 480 px:
  - opening 910.2 to 913.4
  - step 1 924.0 / 925.2 / 926.0
  - step 3 933.2 to 938.0
  - handbags 944.3
  - desk 946.2 / 947.6
  - step 5 948.6 to 952.3
  - step 7 959.3 to 963.2 at 0.5 s steps
  - critic 963.6 / 965.6 / 965.9
  - chart 967.5 / 969.6
  - step 8 972.0 / 974.0
  - step 9 977.0 to 980.4
  - samples 982.3 / 984.8
  - step 11 993.7 to 998.4
  - Copy this 1001.8 / 1004.0
- **Edges:** text and pictures are 60 px clear of the frame edges on every fixed frame. The closest is the step 7 header box: its left edge is at x 108, and its right edge is about 110 px from the frame edge.
  - A scan of the 60 px band on each flat-background shot's last, most pushed frame found nothing but set pieces: the studio floor, and step 11's outside wall.
- **Each beat lands on its word:**
  - the module card on "in code"
  - CAMERAS on "cameras"
  - OpenAI's chip on its words
  - the claude.md glow on "built"
  - the receipt's sum on "just under"
  - the chair's note on "still pictures"

## For shared files (not edited)
- `tools/media/e.sh`: pull the raw check-in frame for B01-6, as described above.
- `film/mk.js`:
  - The whole-film review asks for `MK.withheld(c, x, y, w, h, label)` as the film-wide "not shown" card. `MKB.withheld` in `film/mk_b.js` (uncommitted, owner B) already draws it, and `MKE.withheld` / `MKE.lock` call it when present. Promoting it to `MK.withheld` would let every chapter share it.
  - `MK.term` always draws its title at 30 px (`o.title || 'Claude Code'`). B01 passes `' '` for a blank bar. An `o.titlePx` option, or a way to pass no title, would help every chapter's phone reading.
