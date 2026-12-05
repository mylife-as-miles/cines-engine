# Fixes, round 3: C11–C16 (fixer c11_c16)

Source: design/REVIEW_round2_r2_c11_c16.md, plus whole-film notes #6 (chapter cards), #7 (chip case) and #11 (OSITA MILES only in C05 and C17's opening).

Files changed:
- film/seq/C11_dw_story.js, C12_dw_look.js, C13_capcut.js, C14_cleanup.js, C15_dw_sound.js, C16_voices.js
- film/mk_c.js
- tools/media/c.sh (and its posters in out/media/c/)

Nothing was committed. Nothing under audio/vo/ was touched. Backups of the originals and all scratch work are in out/fix3/c11_c16/.

The round was stopped by main before every frame was re-checked; see "Left for a later round" at the end.

## Checks run (final state)

**Media**
- `bash tools/media/c.sh` ran once: 113 files in out/media/c, the data block written, no errors.

**Strips**
- `node tools/strip.js C11..C16 1 out/fix3/c11_c16/strip_C1N.jpg` ran for all six chapters.
- None reports placeholders, warnings or console errors.
- C12 was rendered again after its last edit.

**Sound clips**
- `node tools/inserts.js`: 56 inserts, 12 with sound.
- No clip has narration inside it.
- Three clips are under the 0.25 s gap: c_chatter, c_fyb and c_shout. Main will widen those narration pauses. The good lines were not shortened to chase them.

**Frames viewed, full size and/or at 480 px**
- C15 grid, plus 785.6, 803.5, 811.5, 822.1, 836.9 and 852.8.
- C11 grid at 480, plus 564.5, 578.5, 587 and 603.5.
- C12 grid at 480, plus 663 and 668.
- C14 at 741.8.
- C16 at 884 and 908.5.

## Sound clips (global span from out/inserts.json; gaps measured against film/vo_env.js)

| clip | srcIn (s) | length (s) | global span (s) | line or cue | gap before / after (s) |
|---|---|---|---|---|---|
| c_chatter (C11) | 45.530 | 0.550 | 605.801–606.351 | take 1's wordless chatter, ending at src 46.08 | 0.20 / 0.07 |
| c_fyb (C13) | 175.560 | 0.860 | 712.720–713.580 | L26 Stan "Fuck you both." (final 175.58–176.43) | 0.01 / 0.02 |
| c_shout (C15) | 20.800 | 0.845 | 799.995–800.840 | the intro's "The D-Word!" group shout | 0.06 / 0.18 |
| c_k05sting (C15, new) | 175.520 | 5.133 | 809.597–814.730 | L26 (175.58–176.43), then the laugh (176.75–178.3), then the muted-trumpet sting (178.36 on); fade 0.35 s out | 0.26 / 0.33 |
| c_cuea (C15, new) | 274.250 | 4.337 | 833.452–837.790 | cue A on solo piano (no line); fade 0.4 s out | 0.31 / 0.44 |
| c_pa (C15, new sound) | 116.340 | 3.720 | 852.252–855.972 | L15 announcer "We sincerely apologize for the continued survival of humanity." (116.44–119.99) | 0.40 / 0.57 |
| c_vnew (C16) | 12.640 | 1.150 | 889.223–890.373 | L41 Stan "Anything that needs doing?", new voice (reel 12.65–13.78) | 0.26 / (c_vold follows) |
| c_vold (C16) | 10.570 | 0.970 | 890.403–891.373 | L41, old voice (reel 10.58–11.53) | (c_vnew before) / 0.25 |
| c_l62 (C16, new) | 440.450 | 0.620 | 902.935–903.555 | L62 Stan "I don't know." (final 440.50–440.99) | 0.33 / 0.26 |

Removed: the third replay of c_vold (C16's old oldBeat shot). L62 takes its place.

## Findings

### C15

**C15-1 (high): the sound chapter plays almost none of the film's sound. Confirmed and fixed.**

The three new narration pauses now carry real sound:

- **P1, 809.60–814.98.** A new shot plays take 5 with its own sound (c_k05sting).
  - Chips: "take 5, its own sound".
  - Lit chips follow the sound as it plays: "Fuck you both.", "the laugh", "the muted-trumpet sting".
  - Under them, the line and sting lanes run with a red playhead.
  - The sting tail holds on the c_k05sting_end poster.
- **P2, 833.45–837.79.** c_cuea plays cue A's piano.
  - The CUE A lane is lit and its playhead runs.
  - "the hook, on piano" appears with the A1 hook roll, its notes showing as they sound.
- **P3, 852.25–855.97.** The announcer's L15 plays (c_pa audio, picture held on c_pa_l15, then c_pa_end).
  - The band bars follow the L15 envelope (mk_c.js DATA pa.l15, 25 Hz).
  - A lit chip reads "L15 · the announcer".

**C15-2 (medium): TWELVE is a plain black card. Confirmed and fixed.**
- The black card is replaced by two folders: d-word/tools, and twelve/tools ("Osita's earlier film").
- The score_render.py file card moves from twelve/tools into d-word/tools on "twelve", then gets a tick.

**C15-3 (medium): phone text. Confirmed and fixed.**
- Terminals are at 48 px.
- The wah-wah code is wrapped to 5 lines at 44 px, with the line that matters lit.
- The notes code is at 44 px with A1 lit.
- Labels, lane names and chips are at 48 px, in sentence case.

**C15-4 (low): the code panel's edges. Fixed.** The terminal and roll now sit at x 80, w 1000, inside the 60 px margin.

**C15-5 (low): the cut in the waveform never closes. Fixed.** The gap closes from bar + 0.3 to cutEnd, then a dashed join line shows.

**Also in C15**
- Default chapter card.
- No name on the chair.
- The shelf is shortened (no book or can) in the card shot, so the card no longer covers it. This follows C09's way.

### C14

**C14-1 (high): a smiling face on the laptop. Confirmed and fixed.**
- The shot is now the cream print of Stan with the flat shading tried afterwards, marked DROPPED.
- Beside it, Claude Code runs `$ python tools/toon_shade.py`. The output reads "└ faces: flat patches" and "└ eye whites: blue", and Claude answers "● Not used."
- The laptop and studio are gone from this shot.

**C14-2 (medium): six before/after pairs at about 2 s each. Confirmed and fixed.**
- The counter and the name fault are now one two-row frame (k11 enlarged and ringed).
- The separate name shot is removed, so each pair holds longer.

**C14-3 (medium): the second-check card sits empty. Confirmed and fixed.** Its rows show dimmed from the start and light on their words.

**C14-4 (medium): text under the phone floor. Confirmed and fixed.**
- The tools terminal is 44 px and scrolls the last 9 lines; the output is in MK.TERM.out.
- The counts are 60 px chips.
- Labels are 48 px; "Raw take" / "Cel pass" are 52 px.
- The ledger "credits" label is 48 px, and the author line is 48 px.

**C14-5 (low): the eight-frame strip runs to the edges. Fixed.** The strip is rescaled and now clears about 56–60 px.

**Also in C14**
- Sentence-case chips ("Fixed in code · $0", "Redrawn · paid", "Before" / "After").
- Default chapter card.

### C13

**C13-1 (medium): the eight dots don't sync to anything. Confirmed and fixed.**
- The dots are replaced by a page, "Take 5: the eight lines, as heard in the take".
- Each row shows WHO: "line" with its time in the take (0:04, 0:06, 0:16, 0:17, 0:18, 0:20, 0:22, 0:25).
- Each row is ticked in order, and a chip reads "n of 8, in order".
- This is the "show what the line count measures" ask.

**C13-2 (medium): the filter-risk shot is crowded into one corner. Confirmed and fixed.**
- The title is "Filter risk", with a warning icon.
- Two prints sit side by side: "Fuck you both." · take 5 (c_fyb still), and the finger · take 2 (dw_finger).
- The hero is removed from this shot.

**C13-3 (medium): phone text. Confirmed and fixed.**
- Terminals are 44–48 px.
- Package and list titles are 48–52 px.
- Chips are sentence case ("take 5", "CapCut · free credits", "One generation", "10 cuts").

**C13-4 (low): "Fuck you both." is cut the instant it ends. Fixed.**
- The clip now ends at src 176.42, against the line's end at 176.43.
- The picture then holds on the c_fyb_end poster.
- The gap to the narration is main's widening.

**Also in C13**
- Default chapter card.
- No name on the chair.
- Shortened shelf in the card shot.

### C12

**C12-1 (medium): phone text. Confirmed and fixed.**
- The author line is 48 px.
- The StillsLab rows are 50 px, with 48 px subs.
- The Inspiration rows are 48 px. The NEVER ATTACHED stamp moved off the third row.
- The "@n" chips are 44 px.
- The board labels E01 / E03 / E06 are now 44 px chips, in place of MK.cork's small labels.
- "The mark" / "Clean" / "take 9 · last frame" / "E07 · …" are 48 px.
- Titles and chips are in sentence case ("Light box", "Live action", "2D cel", "Key · the ceiling", …).
- Kept upper case: the SWAP headings, [LAYOUT] / [CAM] and NEVER ATTACHED, which are names, tags or stamps.

**C12-2 (low): the Fox note arrives empty. Fixed.** The body shows at 30% from the start and fills on "grin".

**C12-3 (low): the Copy card repeats the narration. Not changed.** The Copy card is a shared device, so this is the team's call.

**Also in C12**
- The study wipe is now a cut: the orange wipe goes only into chapter cards.
- Default chapter card.

### C11

**C11-1 (medium): the chatter clip is a blip and ends on a stray frame. Confirmed and fixed.**
- The chatter now ends at src 46.08: audio from 45.53, picture from 41.52.
- So it ends on the take's own last frame of the chatter.
- The gaps (0.20 / 0.07) are left for main's widening.

**C11-2 (medium): the YES stamp lands on the name plate. Fixed.** The chair carries no name, so the YES stamp sits clear.

**C11-3 (low): the grid's empty start and tight bottom. Fixed.** The four screens are 760×428 with a margin, and the dashed placeholders are removed.

**C11-4 (low): text under the phone floor. Fixed.**
- The treatment note head is 48 px; UPPER MANAGEMENT is 52 px.
- Name chips are MK.nameChip at 48 px; the fan numbers are 48 px.
- The L01–L04 line text is raised from 46 to 48 px.

**C11-5 (low): the name plate floats above the uprights. Rejected as moot.** It is MK.chair's (shared) drawing, and no chair in C11–C16 carries the name now.

**Also in C11**
- Default chapter card.
- Shortened shelf in the card shot.

### C16

**C16-1 (medium): the old voice plays a third time. Confirmed and fixed.** The third replay is gone. In its pause, final v4 plays Stan's L62 "I don't know." with its own voice (c_l62, then the c_l62_end hold), under a lit chip.

**C16-2 (medium): the comparison gives the verdict before the author. Confirmed and fixed.**
- The pair's chips are neutral ("The new voice · L41" / "The old voice · L41"), and so are the T.did chips ("Old voice" / "New voice").
- They turn green and red only after the author's note lands on the chair.
- The chair's own stamp says OLD.

**C16-3 (medium): speaker icons sit on Stan's face. Fixed.** The icons moved to the stills' top-right corners.

**C16-4 (medium): the Copy card covers the chair and the desk. Fixed.**
- The chair moves to x 1660 at scale 0.72, with no name.
- "Go?" is now sentence case.
- The Old / New chips are 48 px.
- The card still overlaps the chair's legs a little; the seat, back and props stay clear.

**C16-5 (low): the lanes and the number grid. Fixed.**
- Lane labels are 48 px and the grid is 44 px.
- "42 re-spoken · 15 kept".
- The meter titles are in sentence case.

**Also in C16**
- Default chapter card.
- "take n" labels are 48 px.

### Whole-film notes for these chapters

- **#6 Chapter cards.** All six use STAGE.chapterCard's default size and place.
- **#7 Chips.** Other chips are in sentence case; names use MK.nameChip.
- **#11 OSITA MILES.** It is removed from every chair in C11–C16.

## Needed in shared files (not edited)

- **MK.cork.** Item labels draw at about 30 px. C12 now passes no labels and draws its own chips; others may want the default raised to 44 px.
- **MK.clipFrame.** Its label default is 34 px, and the MK.chip default px is below 48. Raising both to 48 would fix phone text everywhere.
- **MK.STUDIO.shelf.** The comment says it is "clear of the chapter cards at the top right", but the cards are now centred at x 960. With the book and the can, the shelf runs under the card's left end. Either shorten the default shelf or note C09's `{ x: 64, w: 360 }` card-shot layout as the standard.
- **mk_c.js MKC.clip.** It gained `hold`: a poster key held after the last entry ends. The per-entry `poster` key also works. Worth a line in FILM.md or BUILD.md.
- **C16's T.next.** It resolves to 1099.8 (FILM.W 'mostly' after T.copy finds a later word). This is harmless, because the copy card ends with the sequence, but the anchor is wrong.
- **Narration pauses.** Main has offered to widen them around c_chatter (605.8–606.35), c_fyb (712.72–713.58) and c_shout (800.0–800.84).

## Left for a later round

- Not every changed frame was re-viewed at both full size and 480 px. Main stopped the round. Not re-viewed:
  - C13's first shot, its filter-risk shot and its lines page;
  - C14's terminal scroll and its merged counter/name frame.
- The strips are clean, but those frames want a look at 1:1.
- C12-3 (the Copy-card wording) is open for the team.
- In P1 (C15), the last 0.49 s of the take shows the film's own cut to Piper in the kitchen. The sting runs over that cut in the source (cut at 180.19). This is left as the film's own edit.
