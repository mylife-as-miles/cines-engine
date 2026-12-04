# Fixes, round 2: chapters C17 to C21 (owner D)

Files changed: `film/seq/C17_listen.js` to `C21_end.js`, `film/mk_d.js`, `tools/media/d.sh` (media in `out/media/d/`).
Times are global seconds on the current clock (C17 1085.45, C18 1158.65, C19 1207.26, C20 1244.19, C21 1276.09 to 1290.04).
The round-1 review used the old clock, so its times are 189.76 s earlier. Before fixing each finding I looked at my own frame
and at the cited source. Strips: `out/fix_d/strip_C17.jpg` to `strip_C21.jpg` (one frame a second). Phone checks:
`out/fix_d/small_C17.jpg` to `small_C21.jpg` (480 px wide). Working frames are in `out/fix_d/`. `tools/strip.js` gives zero
warnings for all five chapters. Edge clearance was measured on every fixed frame by finding the nearest dark ink to each
edge. In every chapter, all layout elements are at least 60 px from the edges. Only set pieces come closer: the room's rails
and floor seams, the floor shadow, and a frame caught mid-wipe.

## The standards (round 2), kept

- **One studio.** The studio is `MKD.studio` (wrapping `MK.studio`) in C17 (open and close), C18 (open and sign-off),
  C19 (open), C20 (the receipt) and C21 (open). It has one shelf with the thumbnails and the can, the desk, the laptop, the
  author's chair and the hero at the standard place. In C20 only, the chair moves to x 1712 at s 0.74 (through
  `chairOpts`) so the receipt has room.
- **One book.** It is 0 to 20 changes over C18's log, 9 pages at C19 (the main branch's book), 9 to 12 on "teach the
  handbook" in C20 (`MK.bookGrow`) and 12 in C21.
- **One can.** The can is B's, on the shelf, and pauses on it at the end of C19.
- **One title.** C21 uses A's `MK.titleLockup`, scaled to end by x = 640.
- **The author's acts land on the chair:**
  - C17: the headphones go to the chair on "The author's ears decide".
  - C18: the chair takes the sign-off tick and the stop note.
  - C19: the author's "no" is a NO stamp on the chair, with the headphones on the seat.
  - C20: the chair with the headphones is one of the keepsakes.
  - C21: the screenplay settles on the chair.
  - The hero only watches, points and reacts.
- **Chips.** Names of things are upper case (OSITA MILES, HOUSE EALDHOLT, SEVEN DAYS OF NO, ROUND 1, OREN, THE PRIZE THAT
  BECAME A PRISON, the agents' roles). Descriptions, numbers, branch names and earshot keep their case.
- **Wipes.** All are the default orange. C19's purple wipe is gone.
- **The shut-eyed `happy` face** now appears only during an act: a wave, a laugh, a thumbs-up, the clap. Everywhere else
  the hero has open eyes (`MKC.MOODS`). Three places changed for this:
  - C17 1133: pointing at the live narration.
  - C17 1157: after "decide".
  - C18 1172: once the wave at the reviewer ends.

## Review r_c17_c21

### C17 How Claude listens and makes sound

1. **Things jammed against the frame edge: verified, fixed.** Every layout now sits inside x 120 to 1800 and y 90 to 1000
   after its push. Pushes are capped at 1.02 to 1.03.
   - The ear and the "$0.08" card moved in.
   - The key chip moved up.
   - The doctor terminal is at (900, 100).
   - The heroes are at y 1000 or higher.
   - The closest frames now measure 66 px on the left (1090) and 60 px at the bottom (the hero's soles, 1090 and 1157).
2. **The prompt's three words are too small: verified, fixed.** The tags are 52 px (`labelPx: 52`) with room between the
   lines. The chips in the opening are 48 px.
3. **The earshot tag rides onto the author's chair: verified, fixed.** The tag fades as the headphones lift. On the chair
   they are the author's headphones, without a label.
4. **Rank and find are too much in 4.6 s: verified, fixed.** They are now two shots:
   - Rank: four takes against one description. V10c 6.7 lights, and the other three dim on the word.
   - Find: the window from 11.0 s to 36.5 s in M06b's 62 s, and only that chip.
   - The grey quoted lines are gone. "z +4.9" is gone from the find card.
5. **The separator beat is half empty: verified, fixed.** The three rows are drawn large and centred. "The take" splits
   down into voice and background. The rows then tighten upward as the Whisper strip arrives.

The review saw and left two things, and I left them too:
- The meter needle covers −18, but "−18 LUFS" is printed beneath it.
- Lyria's "Purely instrumental: no vocals" is the real request. Whether it reads as a contradiction is the author's call.
- The Whisper strip's second ticks ("1 s", "2 s") are 34 px. They are scale labels, not lines, and the words above them are
  52 px.

From the whole review: C17 now ends on a Copy-this card, "Claude measures. Your ears decide." (`MK.copyCard`). Two commands
(Stable Audio and Lyria) now appear whole, as results, and are no longer typed.

### C18 Skills, agents and reviews

1. **"Twenty" is heard before the count gets there: verified, fixed.** The log is up under the chapter card from T.a + 0.35.
   The count lands on 20 by "times" (1160.83) and pops. The first commit lights gold on "born" and holds to the cut.
2. **"The lower score counts" does not say "score": verified, fixed.** Both cards carry the same ten-step ruler with a level
   on it and no numbers, because no real pair was recorded. The 7.5 pass line crosses both cards. The lower card counts, and
   that reviewer turns firm. The raised arms no longer cover the faces (`hold_card` at chest height).
3. **One film's picture with another film's scores: verified, fixed.** The contact sheet is now Seven Days of No: 24 frames
   rendered by that film's own engine from origin/main, locally, with nothing generated (`d.sh`, `d_sdon_contact.jpg`). The
   rubric is that film's first round. The two 6s are neutral, because 6 is not under 6.
4. **Two quiet, under-filled frames: verified, fixed.**
   - The table keeps its first size.
   - The orchestrator's window docks top left (120, 90).
   - The notebook is large and centred, with thicker pen strokes (`o.pen`). It slides aside as the screenplay arrives.
5. **Small collisions: verified, fixed.**
   - 7.4 sits inside its bar's top with an outline, clear of the dashed line.
   - The fresh reviewer is `MK.REVIEWERS` (not teal). She holds the blank card at her chest, clear of the "?" board.
   - The Seven Days of No chart cuts on "Seven" (`T.seven = W('Seven Days')`).

From the whole review (15): C18's card sits over the log, which is already running, so the frame is not empty.

### C19 Where it falls short

1. **The hero is cut at the knees, and a cross lands on his head: verified, fixed.** Every hero is at y 1000, at s 0.52 or
   more, with pushes of 1.02 at most. The close-up at the end is the exception: it is the can on the shelf, with no figure.
   - In the Q08 shot the hero stands at x 1680, clear of the round chips.
   - The rounds are marked by C05's REFUSED stamp, not by crosses.
   - The laptop is at x 1500, and the ticks start at x 1320.
2. **The ear with a cross reads as "the ear model failed": verified, fixed.** The author's "no" is now a NO stamp on the
   author's chair, with the headphones on the seat. These are the symbols C17 ends on.
3. **"You watch, Claude measures" shows two stills: verified, fixed.** The monitor plays the cold open's own clip
   (`a_dw_final` from 82.9 s, picture only, the finger beat). The laptop turns the film into A's 12-tile contact sheet and the
   mix's waveform. The chips read "12 stills" and "−15.3 LUFS · LRA 13.9".
4. **A grey, crying hero: verified, fixed.** The hero is drawn after `MKD.dim`, so only the room dims. There are no tears
   anywhere. His faces are wince, oops, doubt and wry, with a shrug and a laugh.
5. **"274" is said while the counter shows 3: verified, fixed.** The count settles by "Heaven". The cross lands on
   "aren't", and the settled frame holds 1.54 s.

From the whole review:
- **(11) The recaps redraw the beats they recall: verified, fixed.** Each recap now reuses its owner's layout, smaller and
  veiled:
  - C16's two bars: `MKC.page` / `MKC.meter`, 42 of 42, 0.86 → 0.90.
  - C06's model on its table: `MKB.photo` of Q15A, with `MKB.ticks` using C06's own rows.
  - C05's two Q08 rounds on `MKB.monitor`, with C05's REFUSED stamp and the "≈ $10.67 · two rounds" tag.
  - C09's fal meter (≈ $91.56, stopped on "out") and its terminal: HTTP 403, "User is locked. Reason: Exhausted balance."
  - The toy key is kept as the one new joke.
- **(15)** The opening is wry, not grey and crying. The wipe is orange.

### C20 Cost, and what we'd keep

C20 is restaged in the studio, as the whole review's finding 10 asks.

1. **The receipts are pressed against three edges: verified, fixed with one receipt instead of two.** A printer on the
   studio wall, cabled to the laptop, prints the bill at eye level beside the hero.
   - The Weight of Heaven's bill prints first. On "The D-Word" it is torn off and pinned up small, top right.
   - The D-Word's bill then prints item by item.
   - The new helper is `MKD.till`: the paper unrolls row by row, a row coming out is clipped to the paper, and the right
     column is measured so the left keeps its size.
   - Clearance in the shot: L ≥ 67, R ≥ 68, T ≥ 79, B ≥ 62.
2. **Half the frame is empty, and the hero is wedged: verified, fixed.** The studio fills the frame. The hero is s 0.62 at
   x 1592, at least 25 px clear of the paper. They react: keen, wry at "on hold", a laugh at the eight cents.
   - Not taken: the review's "row height 88, text 58". Nine D-Word rows must fit under the printer at eye level. The rows
     are 50 px, and the sub-rows 48 px. Every sum is kept. They are grouped as the voice says them: test 20; intro and title
     card 60; redraws, takes 2 and 3, 76.5 (take 3's wides were asked for as a redraw, research/02 l.314); re-voicing 17.76.
3. **Two icons do not say their rule.**
   - The $0 tag hangs on the bracket: taken.
   - **The struck-out "Aa" is rejected.** The rule is "image references only", which forbids video references, not words. A
     struck-out "Aa" would say "no text". The photograph (the real cathedral reference, with a paperclip) now has a film
     strip beside it, struck out in red.
4. **The icon row drifts left and the shoes are cut: verified, fixed.**
   - The slots are 260, 610, 960, 1310 and 1660.
   - The shelf is at y 470, so the hero's head is clear of it.
   - The hero is at y 1000, s 0.58.
   - The push is 1.02 about (960, 540).
   - Clearance: L ≥ 81, B ≥ 70.
5. **Two seconds of five empty plates: verified, fixed.** There are no plates. The shelf is a set and is there from the
   wipe. The hero turns to the first slot on "keep". The GO card drops on "nothing paid". Each keepsake arrives on its word:
   - picture on "Image", film strip on "only";
   - bracket on "Free", $0 on "fixes";
   - chair on "author's", headphones on "ear";
   - the book on "teach", growing 9 → 12 on "handbook".

From the whole review (10): the last line, "29 hours · finished", prints on "music" + 0.5 and holds 1.55 s to the cut. From
(15): C20's chapter card now sits at the top (1180, 190).

### C21 End card

1. **The eyes are shut from the first frame to the last: verified, fixed.** The hero has an open-eyed smile
   (`MKC.MOODS.smile`). They look at the chair on "stories" and the book on "handbook", with a nod on each. Their eyes close
   only in the waves. In the opening shot, the wave on "Thanks" now faces left. Facing right, the raised hand came within
   34 px of the right edge; it is now 103 px away.
2. **The end card is close to still for eight seconds: verified, fixed.**
   - The push is now linear, 1.0 → 1.03 about (640, 720). It was outCubic, so all of its motion came in the first second.
     About x = 640, nothing in the left third moves past that line.
   - A first wave at +1.0 s.
   - A second, smaller wave at +3.8 s.
   - A glance right toward the end-screen elements, from +5.6 to +7.2 s.
   - A nod at +7.7 s.
3. **The small studio's ground line starts 40 px from the edge: no longer applies.** The standards replaced the line with
   `MK.room`'s floor, a set that runs edge to edge like every studio shot. The small studio itself now starts under the
   title's left edge: the chair at x 192, about 92 px from the edge. The book is at x 384 and the hero at x 548.

From the whole review (13): the lock-up is A's, scaled to end by x = 640. I measured the left group's rightmost ink at 638 px
in every end-card frame, waves included. The right two-thirds stay a calm wall. Opening shot push: 1.04 about (960, 600)
became 1.012 about (960, 1012). Before, the desk leg was 48 px from the left and the floor and feet 46 px from the bottom.

## Media (`tools/media/d.sh`, `out/media/d/`)

- **Added:** `d_sdon_contact.jpg`. Seven Days of No is code on origin/main, so its own engine renders 24 frames evenly
  through it (6 × 4), locally, with nothing generated.
- **Removed from the script and from `out/media/d/`:** the stills C19 no longer uses (`d_dw_contact`, `d_q15a`, four
  `d_q08*`, `d_wf_voices_ba`). The recaps now use the owners' own media.

## Helpers (`film/mk_d.js`)

- `MKD.till(g, x, y, w, rows, o)`: new. `MKD.receipt` is unchanged, because B01 uses it.
- `MKD.notebook`: takes `o.pen` (stroke weight).
- The agent's files label is 44 px.

## Needed from the shared files, or from others

- **The orchestrator:** rerun `node tools/inserts.js`. C19 now has three clip inserts:
  - `a_dw_final`: 1210.24 to 1214.70, srcIn 82.9.
  - `b_q08a_t1`: 1222.36 to 1226.84, srcIn 1.0.
  - `b_q08b_t2`: 1222.36 to 1226.84, srcIn 0.2.
  - All three are picture only.
- **C19 depends on media and clips that C00, C01, C05 and C06 register:** `a_c00_finger`, `a_sheet`, `b_q15a`,
  `b_q08a_in`, `b_q08b` and the clip keys above, plus `MKB.*` and `MKC.*` helpers. Renaming any of these breaks C19.
- **C02's star list (A)** reads Copy-this cards from the code. C17 now earns a star, and C19 and C20 have none. Nothing
  needs to change unless the list is hand-edited.
