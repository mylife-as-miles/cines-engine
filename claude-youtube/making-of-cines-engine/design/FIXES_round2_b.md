# Fixes, round 2: chapters C05 to C10 (owner B)

Files changed: `film/seq/C05_woh_story.js` to `C10_edit.js`, `film/mk_b.js`, `tools/media/b.sh` (new media in `out/media/b/`).
Times are global seconds on the current clock (C05 starts at 216.46, as in the round-1 reviews). Every finding was checked
on a frame or strip of my own and against its source before it was fixed. Strips: `out/strip_C05.jpg` to `out/strip_C10.jpg`;
working frames in `out/fix_b/`. No warnings, no placeholders, no missing media in any of the six.

## The standards (round 2), applied

- **The author's acts land on the chair or a cursor; the hero watches and reacts.** C05 249.66: the note "Remove what is not
  good." slides in from the black chair, the two takes fall into the bin by themselves, the hero winces and shrugs. C06 323.96:
  on "Osita said it looked like a toy" a note drops onto the author's chair beside the table; the hero shrugs. C08 447.65: the
  template slides back from the chair onto the desk; the author's message is typed; the hero puts a hand to his mouth.
  C09 470.04: `MK.cursorTap` rises from the chair and taps "Go (Recommended)"; the hero clasps his hands. C09 506.50: the
  author's words "Only use image references." land from the chair, a cursor drags the block-out into the bin; the hero watches.
  No cross-armed hero, no hand on Go, no wave at the bin. The chair is `MK.chair` (black) through `MKB.authorChair`; it carries
  OSITA MILES only in C05 (the screenplay shot and the note), where the film teaches whose chair it is. C06's two directors keep
  B's teal and orange chairs.
- **Terminal speakers.** Claude's steps are `•`: "into beats", "into shots" (C05), "design the wide" (C06), "read StillsLab"
  (C07). `>` is used once, for the author's own message (C08, `{who: 'author'}`). File contents and service answers (Q13C as
  sent, the cut script, fal's refusal, the ear model) are plain rows.
- **Near-black slates: one beat a chapter, two in C09.** C05: the two refused rounds. C06: the toy wide (two shots). C07: no
  actors (the spotlight). C08: Q13C as sent. C09: the fal meter running out; the block-out and its copy. C10: the toy wide that
  paused the film. Everything else moved to the chapter's background. Every moving clip now plays on the dark-bezel monitor
  (`MKB.monitor`); stills stay B's white-bordered prints.
- **The studio, one beat a chapter** (`MK.studio`: shelf with the book, desk, chair, hero at the standard place). C05 227.30
  the screenplay and the bible fan out on the studio desk beside the author's chair (the chapter-card shot could not take it: the
  card "The Weight of Heaven: the story" is about 1,500 px wide and covers the shelf); C06 262.96 the bible's page on the laptop,
  its heading enlarged on the wall, the card top right; C07 370.10 the flat green reference on the laptop; C08 447.65 Claude's
  terminal on the laptop and the template back from the chair; C09 457.50 the sealed package on the desk, the card top right;
  C10 554.88 the reel goes into `MK.filmCan` on the desk, the lid closes (CUT 32 · 5:15) and the can goes up onto the shelf,
  where it sits from then on.
- **Reviewer faces.** C06's three critics are `MK.REVIEWERS`; C09's one reviewer is `MK.REVIEWERS[1]` (see the note below).
- **Acting.** The shut-eyed `happy` is gone from all six chapters. The hero now looks surprised, hopeful, proud, worried,
  confused, firm, polite, with pointing, a shrug, hands clasped, a hand to the chest (C08's FINAL STATE, on "feeling") and a hand
  to the mouth (C08, "are you still using my prompt?").

## Review r_c05_c10

### C05

1. **B06 card (233.3).** Verified: 1.4 s for 15 words, half-hidden cards beside it. Two lines now ("B06 · THE BARGE LETS GO",
   "THE TURN: the weight is added."), the grid dims to 30 % under the card, and the card holds to "one paid generation"
   (236.56), 3.2 s. So the picture still moves on "Then into shots", the terminal types `• into shots` on that word.
2. **Shut-eyed grin (216.46).** Verified. Surprised, then hopeful, eyes open, looking up at the screen; `happy` replaced across
   C05 to C10 (see above).
3. **The note (249.66).** Verified; fixed as the reviewer asked (the note from the chair, the takes fall, the hero watches).
4. **The timeline (242.3).** Verified. The bar now runs at hand height (y 632 to 752) behind the hero, who stands at x 1000 and
   points on "cut"; the bar's end lands at his fingertip on "forty". "about 140 shots" sits under the bar and fills the lower
   left. Rejected the label "140 shots → 66": 66 is not in the record (only 14:05, about 140 shots and 6:40 are), so it is not
   shown.
5. **Small and doubled text.** Verified. No chip under the screen in the card shot; chips at 48 px; price tags now size to
   their two lines, the second at 50 px (about 47 px at the tag's scale).

### C06

1. **"Borrow the method" (278.42).** Verified: the cross landed on "the method". Now a dashed arrow runs from each chair to a
   notebook between them, ticked, THE METHOD; on "never copy a frame" an empty frame comes in captioned A FRAME and the cross
   lands on it on "frame".
2. **The twelve compositions (288.36).** Verified (0.7 s complete). They hold to "and every shot has a person" (294.06); the
   six that Q14 uses (symmetry, leading lines, depth, over the shoulder, frame in a frame, silhouette) light on "names one
   composition" and the rest dim; the Q14 board comes in on 294.06 with its chips on, as a print on the chapter's background.
3. **The toy (324.46).** Verified. The shrink runs from "Osita said" (323.96) and lands on "toy" (325.16); the cut to the
   plan view is on "in front" (327.18).
4. **The crane (285.16).** Verified (1.6 s late). The load lands on the thud, at "real" + 0.2 (286.14); slack rope and dust
   after.
5. **Edges and overlaps.** Verified. Chip "DEPTH" inside its panel; the vast-frame push is 1.06 about the centre and the chair
   is at y 990; the thumbs-down sit on the card headers; the disclaimer chip is gone.
- Also noted by the reviewer, all verified and fixed: the heading strip now enlarges on "four words" (265.02), not at 263.66
  (the page's own small heading is on the laptop from the start); THE STANDARD's panels fill on "one light" and "nobody looks"
  (two empty dashed panels with faint icons wait under the title); the heading crop is re-cut above the page's rule
  (`b.sh`), so no line is sliced; the scores read "4.5/10".

### C07

1. **The relight (373.84).** Verified (storm grey, the wipe changes little). The shot now frames the lower half of the
   reference (the wall and the grass, where the green is), the wipe stops at 55 % with a hard divider and holds through "for
   free"; RELIT fades in on the relit half, BEFORE stays on the other. The film's board was not used: its captions are its own
   small print.
2. **"It became a sheet" (357.6).** Verified. Casting still from x 200 (stamp centre 420), her sheet at y 400 with its chip at
   y 950, the sheets behind at 0.85 from x 1000.
3. **"=" reads as an 8.** Verified. `MKB.equals`: two separate bars, each with the kit's ink line (C07, C08, C09).
4. **The corkboard.** Verified. Counts at 48 px; props in six columns inside the cork; the board from y 196, its frame 60 px
   clear with a 1.02 push; the card above it.
5. **The bell's labels.** Verified. Each chip now covers its printed label exactly; as a chip falls, the sheet's own grey is
   left where the label was; the sheet is 0.93 its size so the card no longer touches it.
- Also: "about 230 Villeneuve frames" (r_facts F6) is gone from the terminal: `• read StillsLab / for study / Villeneuve's pages`.

### C08

1. **Seven shots of one layout (404.87 to 431.50).** Verified. The template stays at left as the anchor; the stage beside it
   shows the thing each section controls: the five things every line names (PEOPLE, PLACES, OBJECTS, LIGHT, SOUND, from the
   rule); SCENE INTENT beside Q13C's first frame; GLOBAL LOCKS on Serath's sheet with pins (CHARACTER IDENTITY, WARDROBE) and
   prints of the hall (LOCATION) and the shard (PROPS AND STATE); VOICE DNA beside her face, the paragraph flying into five
   prompt cards; SHOT-BY-SHOT as Q13C's 5 s strip, a tag a lane, a playhead, [STATE OUT] lit at its end; FINAL STATE with the
   hero's hand to his chest. The watcher is gone; the hero is in at s 0.6 where he acts.
2. **The pasted template (447.65).** Verified. Typing starts on "are you still" (450.51) at 26 characters a second and ends with
   the voice; Claude's answer is cut from this shot (the side-by-side check that follows is the answer); the template comes from
   the author's chair; the hero reacts. Rejected: rewording the message to the voice's words. It is the author's own typed
   message, shown as typed ("Are you still using this my prompt!?"); whether to show it verbatim is the author's call (r_whole
   15 asks the same).
3. **Too much to read.** Verified. SCENE INTENT: the first clause at 56 px beside the frame it describes. VOICE DNA: two lines
   at 48 px and grey bars, then the block flies into each of the five cards on "pasted unchanged".
4. **Sizes.** Verified. The lit row is enlarged to 46 px on its own band (`MKB.template`); the closing check is one list in two
   columns of eight at 40 px with a tick for each file; the Q13C terminal is 34 px.
5. **The 30 counter.** Verified. Cards 210 px wide, the counter at x 1710.
- Whole-review 12 (push in on VOICE DNA and FINAL STATE): a camera push on the template would carry it past the frame edge, so
  instead the lit heading lifts off its row and flies to the stage at 64 px (SCENE INTENT, GLOBAL LOCKS, VOICE DNA ·
  IMMUTABLE, FINAL STATE), and the FINAL STATE shot pushes to 1.04.
- r_facts F9: the heading reads "THEMATIC / SYMBOLIC / STRUCTURAL LOGIC" as in the file; Q13C's title keeps "THE TREATY HOUSE,".

### C09

1. **1080p twice (465.84, 480.14).** Verified. The package's settings are now "5 s", "21:9", "one take" (Q14A's own, without the
   1080p chip); the greyed frame is captioned "1080p · $1.164 a second" (Seedance on fal, `research/01` §5). Rejected: swapping
   in a Seedance package. The package beat is Q14's (its animatic, board and prompt), and its quote "12.5 credits" is real; it
   reads as a price before Higgsfield is named, and the plug shot names it 25 s later.
2. **Go and the bin.** Verified; fixed with the chair and cursor (above). The hero stays through the package shot (461.30).
3. **The envelope's lettering; the "=".** Verified. The name on a white sticker in the lower third; screens 820 wide with a 120 px
   gap; the equals sign as two bars.
4. **Numbers.** Verified. The fal meter is "fal · the 25 takes" and stops on "≈ $91.56" (the $102.45 fal total less the $10.89
   of reference stills, the film's DECISIONS "Spend so far"; r_facts F2). The Higgsfield meter, "quoted in all", settles on
   "≈ 267 cr" before the cut (r_facts F5). Tag second lines about 47 px; only the price is struck.
5. **The reviewer's card.** Verified, and the card was wrong in kind: it showed Q09's review after the Q14 package. It now shows
   Q14's own independent review (`prompts/Q14.md`): "Send after changes.", 10 FINDINGS (52 px), and it stays on, small, beside
   the Go dialog.

### C10

1. **Frozen and drifting look the same (526.29).** Verified: I measured it again, the drift is 2 to 4 px a second (about 16 px
   over the clip), invisible at 860 px. Now: a new crop (`b.sh`: the cloud bank behind the tower, 2.4 times its size) of both
   clips, side by side on monitors, so the cloud moves against the still tower, and each is labelled with the record's
   measured drift: FROZEN · 0 px a second, DRIFTING · +4 px a second (`edit/film_v15.md`). Rejected the ×8 loop: at ×8 the
   4.1 s clip is a half-second loop that jumps back each time. The recap uses the painted-out pair, as suggested.
2. **The grade (529.27).** Verified. A second of the board, then one frame (her seal) in three bands, one look each, named at
   56 px (ORISON WHITE, BELL IRON, ILLUMINATED VELLUM, from `grade/board/`); BUILT IN CODE; NO OTHER FILM'S FRAMES with a
   cross. The MATCHED column is no longer on screen.
3. **The shelf and the terminal.** Verified. The can goes onto the studio shelf (`MK.studio`, `MK.filmCan`), the hero at the
   studio's place; the cut stack steps 12 px and the terminal starts at x 1110.
4. **The ear model (542.12).** Verified (the lid is Q14's, not one of the 25). The 25 tiles each take their own verdict from
   the manifest (22 pass, 3 fail); the bell landing is lit and its verdict typed at 80 characters a second: "An enormous bronze
   bell weighing many tons dropping onto a massive oak beam …", 98 % pass.
5. **"STABLE AUDIO · LOCAL · FREE" early.** Verified; it comes in on "Stable Audio".
- r_facts F9: the cut script reads as written ("…playing whole; …", "…the film already has."), shot rows end in "…".

### Copy-this cards (the reviewer's note: four of six say the voice's sentence)

New, shorter takeaways: C05 "The screenplay is not law: cut on paper, not in paid takes."; C07 "Attach only what the shot
needs: crop to that one thing."; C08 "Tick each section in both files, every time."; C10 "An edit is free. Another take is not."
C06 and C09 unchanged.

## Review r_facts (findings on C05 to C10)

F2 fixed (≈ $91.56, "the 25 takes"). F4 (C06 part) fixed (the chip is gone). F5 fixed (≈ 267 cr). F6 fixed (no count in C07's
terminal). F9 fixed for C08 and C10. F11 fixed (C05's card reads "The Weight of Heaven: the story"). F12 fixed (thumbs on the
headers). The small type it measured: "quoted" now about 45 px, the two C09 tag lines and "relit in code" and "two rounds"
about 47 px.

## Review r_whole (findings that concern B)

2 fixed (chair and cursor, above). 3 fixed (speakers). 6 fixed (monitors, one or two dark beats). 7c fixed (card title).
9 fixed (C06's disclaimer). 12 handled as described under C08. 4 done (a studio beat a chapter). 14 partly (C06's critics and
C09's reviewer use `MK.REVIEWERS`). 11 is C19's; its recaps could reuse `MKB.plan` (the toy wide), `MKB.meter` and `MKB.tag`.

## Media (`tools/media/b.sh`)

- `out/media/b/cloud_before_bank.mp4`, `cloud_after_bank.mp4` and their first frames: the cloud bank behind the tower,
  `crop=220:270:370:60,scale=520:638`, picture only.
- `out/media/b/bible-02_title.jpg` re-cut to 860×155 (above the page's rule).
- The grade cells are read in place from the film's committed `grade/board/`.

## For the shared files (not edited)

- `design/BUILD.md` has no "Standards (round 2)" section yet; I followed the standards in `film/mk.js`'s header.
- `MK.REVIEWERS[0]` (`heroine`) wears the hero's teal hoodie, so as a reviewer she reads as "you". I used her only among C06's
  three critics; a different first face would help.
- Long chapter titles at `STAGE.chapterCard` scale 0.6 run about 1,500 px wide and cannot sit top right in the studio.
- `out/inserts.json` and `out/cuesheet.json` are derived and now stale for C05 to C10 (new clip sources and rects, new cue
  times); I did not run `tools/inserts.js`, which rewrites the shared file.
- The author's typed message in C08 is shown verbatim, slips included; please confirm with the author.
