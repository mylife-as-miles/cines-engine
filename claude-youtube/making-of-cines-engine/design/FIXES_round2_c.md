# Round 2 fixes: chapters C11 to C16 (The D-Word), team member C

Fixer for C11–C16 (`film/seq/C11_dw_story.js` … `C16_voices.js`, `film/mk_c.js`, `tools/media/c.sh`). Every finding was
checked against a frame of my own (`out/fix_c/`, full size and at 480 px wide) and against its source before it was
fixed. Times are global seconds on the current clock (unchanged since round 1: C11 starts 563.08, C16 ends 895.69).
Strips: `out/strip_C11.jpg` … `out/strip_C16.jpg` (no warnings, no missing anchors, no placeholders). Nothing paid or
generated; the new stills are ffmpeg and Pillow crops of the films' own files (commands in `tools/media/c.sh`, "round 2").

## Sound beats moved into the voice's pauses (measured by the sound member)

| Beat | Before | Now (out/inserts.json) | Note |
| --- | --- | --- | --- |
| C11 take 1's chatter | 605.601 | 605.801–606.351, sound on | `T.chatterOn = Wend('wordless chatter') + 0.24`; srcIn moved by the same amount, the picture runs on unbroken |
| C13 "Fuck you both." | 712.52 | silent picture 712.52–712.71, then sound 712.71–713.37 (src 175.66) | The line is 175.64–176.32 with a soft tail to 176.38 (measured here); the pause is 712.69–713.34. It cannot fit whole: the last 0.03 s of "both" and the clip's 25 ms fade sit under the start of "Copy". Starting later or ending earlier cuts a word. A narration change (0.1 s more air after "once each.") would clear it |
| C16 new voice | 875.965 | 876.095–877.215 (src 12.71) | the line is reel 12.72–13.84: 876.105–877.225, inside the pause |
| C16 old voice | 888.215 | 888.345–889.455 (src 10.58) | the line is reel 10.60–11.54: 888.365–889.305; the sound ends before "Copy" (889.47) |

## Standards (round 2), applied

- **The author's acts are never the hero's.** C11: L47's YES lands on the author's black chair (`MK.chair` stamp, OSITA
  MILES on its back), then the card turns APPROVED; the hero watches the chair and nods after. C13: on "Osita did" the
  author's cursor (`MK.cursorTap`) comes from the chair and presses the button; the hero only looks (terminal, button,
  chair). C16: "Go, 20 credits" is the author's line in Claude Code and a tick lands on the chair; the hero looks (no
  thumb). "The new voices were bad" is the author's line in Claude Code; the hero winces at the new voice, hand to mouth
  (no refusal). All `thumbs_up`, `no`, `clap` and shut-eyed `happy` uses are gone from C11–C16.
- **The terminal.** The author's own typed words are `>` rows (`{who: 'author'}`): "we will use 2D terms…", "i have
  flame throwers connected", "try to make T01 more hand drawing like cel…", "Redraw both wides: 31.5", "Generate new song
  with gemini lyria", "Go with these lyrics", "the background voice or effect outshadowed the music…", "Go, 20 credits",
  "This new voices are bad... Pls I prefer the old". The "Osita" name line is gone; the OSITA-headed quote notes became
  these Claude Code rows. Claude's acts are `•` (C13 "package"); C14's folder is three `$` commands with their real
  output. Trimmed quotes end in "…".
- **Screens.** Every moving clip plays on the dark-bezel monitor (C11's two full-frame clips, the four screens, the
  noodles, the chatter; C12 pen; C13 take 5 and "Fuck you both."; C14 T01 and the paid wides; C15 intro, "The D-Word!",
  silence, cue A, the PA; C16 new voice, final v4, old voice). Stills are cream prints (`MKC.still` 'photo' frame now
  #F3E3C8).
- **One studio beat a chapter** (`MK.studio`: shelf with the thumbnails, the handbook and the film can, the desk, the
  author's chair, the hero at the studio's place): C11 the title art on Claude's laptop with the chapter card; C12 the
  camera swapped for the light box on the desk; C13 the button on the desk; C14 the flat-shading try on Claude's laptop;
  C15 the author's ask on the laptop with the chapter card; C16 the Copy-this beat (L41, OLD beside NEW, GO waiting by
  the chair).
- **Faces.** `MKC.MOODS` gives the hero open-eyed faces (smile, keen, wry, doubt, wince, oops, sober); each shot picks
  one for its moment.

## Findings, chapter by chapter (round-1 reviews: r_c11_c16, r_facts, r_whole)

### C11
1. High, YES by the hero (600.57). **Verified** (frame 600.9: thumbs-up, shut-eyed grin). Fixed as above (chair).
2. Plate unreadable (592.73–596.75). **Verified** (STAN about 24 px, MANAGER 12 px at full size). The sheet now pushes to
   4.2× on the plate (image px 990–1065 × 218–267) by "authority" (plate about 250 px wide), ringed, then pulls back to
   the bare corner on "he has no life".
3. Line cards cut mid-word (601.79). **Verified** ("shows u…"). Cards hold two lines, cut at a whole word with "…"
   (`MKC.lineCard`); L02 is now the whole line "Don't you dare. Don't you dare jam on me." (F9); each card is struck
   through as it greys.
4. Shut-eyed grin while looking; pointing at nothing; head touching the lineup (578.9). **Verified.** Open-eyed faces
   throughout; at 578.9 the hero stands looking up at the lineup; the lineup is 50 px higher and the hero 40 px right.
5. Org chart swap late, cards the wrong size. **Verified.** The swap starts on "Osita made" (590.69), 0.5 s; the chip
   rides in with it; a card in the row is 210 px at the row's y, at the top 260 px.
- Also: the fan alone for 1.5 s (L47 now arrives 0.4 s after "A line"; the fan is narrower and its numbers read);
  "Hell stays bright" over the darkest picture (the noodles clip now starts at 350.3: the corridor on "And Hell stays
  bright", Stan alone exactly on "Stan is lonely", the noodles on "fun"; cuts measured at 351.79 and 354.33); F9 the
  treatment quote ends in "…".
- Whole review: the two full-frame clips are on the monitor; the chapter opens in the studio.

### C12
1. Flame throwers typed 2.8 s early; clap with shut eyes. **Verified.** "FRAMETHROWER · CONNECTED" lands on "connected";
   the author's line types at 25 characters a second from "words," so "flame throwers" completes on "flamethrowers"; the
   hero is wry, then smiles, eyes open, no clap.
2. Light box reads as a ♀ sign. **Verified.** Redrawn: lit glass with a glow, a peg bar, a sheet with a bouncing ball in
   two onion-skinned poses; named "LIGHT BOX" (48 px) for about 1.2 s.
3. The "watermark gone" disc nobody reads. **Verified.** A loupe on the empty cork (r 170, white rim, a line to a box on
   the frame's corner) shows take 9's corner at 4× of the pinned frame with "CapCut AI", then the same corner from E07,
   clean, on "becomes"; chips THE MARK then CLEAN.
4. [CAM] struck before it is read. **Verified.** It comes in greyed on "is described"; each text line is struck through
   its middle on "lens".
5. The note alone, the grin 80 px. **Verified.** The D-Word frame comes in dimmed 0.3 s after "each pick" and pushes from
   1.15 to 3.2 on Stan's face on "grin"; the note's heading is up at "each pick", its sentence on "grin".
- Also: "demons running Hell as a bureaucracy" now appears on "bureaucracy"; FIRST-FRAME ANCHOR clears its page (50 px);
  rings clipped inside their photos; the study table and the reference row clear of the edges; the pick shot and the
  cork board clear of the edges (pushes 1.02 about the centre).
- Whole review: C11 to C12 now joins with the orange wipe (the pen clip starts 0.42 s in, after the wipe, poster made at
  the clip's new start); the "Osita" name line is gone.

### C13
1. High, the hero presses the button. **Verified** (his arm 150 px above the button). The author's cursor presses it,
   from the chair, as above.
2. Playhead runs to the chapter's end. **Verified** (cut 3 of 10 on "whole"). It now runs to `T.pkg - 0.3`: all ten cuts
   pass and it reaches 30 s on "whole".
3. Blank fault page 3.5 s early; green ticks on faults. **Verified.** The page slides in at "and names" − 0.2; each fault
   is marked with a red marker as it is named.
4. 20 s of paper; lines shown twice. **Verified.** Take 5 now plays on the monitor as the picture (1220 × 686) with eight
   numbered dots lighting in order and a count; the filter risk is one page with two short rows ("Fuck you both." TAKE
   5, the finger TAKE 2) and the hero reacting.
5. @Image chips on the edges. **Verified.** Thumbnails 320 × 160 on a 180 px pitch, each chip inside its top-left corner,
   the seventh centred, its bottom at 780.
- Also: the package now flies on "from Claude's packages"; "Fuck you both." is on the monitor and longer (0.85 s); F8:
  take 3's two faults (Karen twice, the Stan-Gary mix) now move into take 4's [NEGATIVE] lines that carry them ("a
  character drawn twice in one layout", "Stan with glasses, teal horn tips, a tail…", checked in `K04_some-peace.md`).

### C14
1. High, faults that cannot be seen. **Verified** (90 px rings, 28 px "Stanni", two still counters, Karen invisible).
   Each pair is now enlarged on its fault and titled with it in plain words (STAN CHEERS WITH THE OTHERS · KAREN, DRAWN
   TWICE · STAN MIXED WITH GARY · A COUNTDOWN COUNTING UP · STAN'S NAME TYPED WRONG · KAREN DISSOLVING AS SHE GOES);
   AFTER arrives by the pair's midpoint. The counter steps through take 3's real digits (024, 028, 028, 045, 045, 088,
   094 counting up) against the fix (024 … 003 down), with arrows. Karen loops drawings 680–686 of the take (dissolving)
   against the fix before its cel pass (`K08_fixed.mp4`: she stays whole), where the difference is (measured: x 219–318,
   y 224–535 of the frame).
2. RAW and INKED look the same. **Verified.** One face close up (about 3×) with a wipe crossing raw → inked → raw →
   inked, and beside it the re-inked lines alone in dark brown over the lightened raw (made in `c.sh`). T01: on the
   monitor; checked only as a poster (the clip is laid in later).
3. "drawn here: no frame was kept" (also r_facts F4, r_whole 9). **Verified.** Removed; DROPPED lands at "blue" + 0.25.
4. Ring on the collar, not the mark. **Verified.** The ring is on "CapCut AI" (centre 0.205, 0.14 of the corner).
5. Credit figures 38 px; the check page early. **Verified.** 45 and 31.5 at 72 px bold with "credits" at 40 px; the
   check rows appear on "against its sheet", "by Whisper" and 0.5 s after.
- Also: F7, `ls tools/` named files out of order and skipped some: the terminal now shows three real commands and their
  output (`ls tools/*.py | wc -l` 36, `ls tools/fix_*.py` all 13 in two columns, `cat tools/*.py | wc -l` 9417, all
  checked here); the twos open in the middle of the frame; the hero no longer points shut-eyed; edges cleared (terminal,
  T01, the check shot, the grid).
- Whole review 9: file names under pictures replaced by what they are ("FIXED IN CODE · $0", "REDRAWN · PAID",
  "FILLED IN: A SMEAR", "THE MARK TAKEN OUT"); file names stay only inside real windows.

### C15
1. The ring on a lane thinner than MUSIC. **Verified.** Music and the takes' own sound now share one lane: in final v1
   the takes' sound (orange) stands over the music (purple); after shape_bed it dips 14 dB between lines and the music
   comes up; the author's words come on "Osita said".
2. Stan's lane runs on under the sting. **Verified.** The lane is full to the end of the line (26.3 s), the rest at 22 %.
3. SOMEWHERE TO BE on "No swells". **Verified.** Dropped; on "No swells" a flat dashed ceiling runs over cue A with the
   chip NO SWELLS.
4. Instrument cards rushed; the scored hook finishing on the cut. **Verified.** Cards from "notes" + 1.0, 0.25 s apart;
   the purple roll completes on "minor key" and holds.
5. TWELVE's art at 40 %; the tool chip late. **Verified.** Full strength; the arrow draws on "the method" with the chip
   (ITS SCORE TOOL, no file name) riding on it.
- Also: edges cleared (lyric sheet gone from the opener, FLUIDSYNTH, the cards, MUSIC +4 dB, the spectrum panel);
  `shape_bed.py` and `pa_voice.py` chips replaced by "IN CODE · $0" and "A SMALL SPEAKER, IN CODE · $0".

### C16
1. High, thumbs-up and "no" by the hero. **Verified.** Fixed as above (chair tick; wince).
2. Old and new 12 s apart. **Verified, not fixed here: rejected for this round.** Back to back needs about 1.4 s more
   narration after "closer to its reference." (the pause is 1.2 s, the two lines 2.06 s). That is the narration's clock,
   shared. Both beats now use one framing (the same monitor, "THE NEW VOICE · L41" / "THE OLD VOICE · L41") so they read
   as a pair; the old voice remains the script's own beat before "Copy this".
3. Ticks on top of "cel v2". **Verified.** The labels are gone ("PICTURE FIXES: KEPT", take numbers and ticks);
   `MKC.page` also moves a ticked row's sub left of its tick.
4. Empty opening and copy frames. **Verified.** Take 1 arrives 0.2 s in; L41 0.2 s after "Copy".
5. Two waveform styles. **Verified.** Every lane is resampled to one bar count (`MKC.wave` o.n).
- Also: the headphones and NOT PLAYED moved clear of the meters; the hero at the studio's size; "42 RE-SPOKEN · 15 KEPT"
  clear of the bottom.

## Rejected or left to others

- C16 #2 (back to back): needs narration time, as above.
- r_c11_c16 S1 (the Copy-this card: 46 px, its place, the sentence printed): `MK.copyCard` is shared (`film/mk.js`).
- r_c11_c16 S3 and r_whole 15 (the author's typed slips shown verbatim): the author's call; they stay verbatim.
- r_c11_c16 C12 note on "FANTASTIC MR. FOX · FRAME 17" and "Cuts 4-5 · Fantastic Mr. Fox 17, 11, 296": kept (the
  script's SCREEN notes ask for them; naming text, no frames).
- C13 "Fuck you both.": 0.03 s under "Copy" (see the table): cannot be cleared without cutting the word or 0.1 s more
  narration air.
