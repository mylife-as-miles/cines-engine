# Review, round 2: C11–C16 (The D-Word), reviewer r2_c11_c16

Scope: C11 "The D-Word: the story" (563.08–612.02), C12 "A 2D look, and the references" (612.02–675.24), C13 "Takes in CapCut" (675.24–718.92), C14 "The free clean-up" (718.92–784.58), C15 "Sound for the D-Word" (784.58–848.84), C16 "The voice experiment" (848.84–897.24).

Evidence files are in `out/review2/r2_c11_c16/`. Frames are named `cNN_<global s>.png`, grids `gNNx.jpg`, phone views (480 px wide) `p12.png` and `p_misc.png`. Clip source frames are in `src/`.

## Scores

Rubric columns: 1 beat clarity · 2 sync · 3 picture adds · 4 characters · 5 staging · 6 motion · 7 phone text · 8 pacing · 9 tone · 10 polish

| Ch | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | Mean | Pass? |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C11 | 8 | 8 | 8 | 7 | 7 | 8 | 7 | 8 | 8 | 6 | **7.5** | just: mean 7.5, nothing under 6 |
| C12 | 8 | 8 | 8 | 7 | 7 | 7 | 7 | 7 | 8 | 7 | **7.4** | no (mean) |
| C13 | 7 | 7 | 7 | 7 | 6 | 7 | 6 | 7 | 8 | 7 | **6.9** | no (mean) |
| C14 | 8 | 8 | 8 | 6 | 7 | 7 | 7 | 6 | 8 | 7 | **7.2** | no (mean) |
| C15 | 7 | 8 | 6 | 6 | 6 | 7 | 6 | 7 | 8 | 7 | **6.8** | no (mean) |
| C16 | 8 | 8 | 8 | 7 | 6 | 7 | 7 | 8 | 8 | 6 | **7.3** | no (mean) |

No chapter has a score under 6. All six are close to the bar. What holds them under it is a handful of concrete things: the sound chapter is silent, one face on Claude's laptop, phone text at 30–42 px, overlaps, and a few blank or rushed beats. They are not structural. The writing, the facts and the mechanisms are strong:
- the un-blend sum for the CapCut mark
- the 12-a-second drawing strip
- the lanes and the 14 dB dip
- the PA spectrum
- E06 against E07
- the meters beside the headphones that were never played

The author's rules hold everywhere except C14 745 (below):
- The author's decisions land on the chair or come from a cursor tap: C11 YES, C13 button.
- The quoted messages are the author's real words, slips included: "i have flame throwers connected", "Redraw both wides: 31.5", "Go with these lyrics", "Go, 20 credits", "This new voices are bad... Pls I prefer the old".
- No frames from other people's films: StillsLab and FrameThrower appear as title lists only.
- The Weight of Heaven song is not used.

## Clips with their own sound (audio:true), checked against audio/vo/words.json

| Ch | Clip | Span (global) | Narration around it | In a pause? | Picture against the voice |
|---|---|---|---|---|---|
| C11 | c_chatter (src 45.61) | 605.80–606.35 | "chatter." ends ~605.55; "Copy" starts ~606.40 | yes | Matches: Piper laughing in take 1's wordless chatter. Problems: only 0.55 s long, and one frame of the next source shot flashes at the end (see C11-1). |
| C13 | c_fyb (src 175.66) | 712.71–713.46 | "each." ends ~712.67; "Copy" starts ~713.60 | yes, ~0.15 s of air after | Matches: Stan, "Fuck you both." The cut lands the instant the line ends (C13-4). |
| C15 | c_shout (src 20.8) | 799.95–800.84 | "cut." ends ~799.90; "The" starts ~801.0 | yes | Matches: the title art, "The D-Word!". It is a 0.89 s slice of continuous big-band music with hard edges. |
| C16 | c_vnew (line src 12.70–13.80) | 876.26–877.41 | "reference." ends ~876.22; the VO is digital silence 877.3–878.6 | yes | Matches: the new voice of L41. |
| C16 | c_vold (src 10.60–11.50) | 877.53–878.53 | "Nobody" starts ~878.8 | yes | Matches: the old voice of L41, back to back with the new. |
| C16 | c_vold (again) | 889.99–891.00 | "fix." ends ~889.88; "Copy" starts 891.00 | yes, but only ~0.09 s of air | Partly wrong: the voice is on "went back to its own voices, and kept every picture fix", and the picture replays the comparison reel's L41 a third time instead of final v4 (C16-1). |

No clip plays under a spoken word.

## Findings, most damaging first (at most five per chapter)

### High

**C15-1 (high) · 800.84–848.84, worst at 805.0, 824.3–829, 839.8–843.6 · the sound chapter plays almost none of the D-Word's sound.**

Problem:
- The only D-Word audio the viewer hears in "Sound for the D-Word" is the 0.89 s "The D-Word!" slice at 799.95.
- These are only shown as waveforms, piano rolls, speaker icons and a spectrum, under narration and the making-of's own generic bed:
  - the wah-wah sting ("a free synthesizer plays it" at 805; the speaker icon pulses in silence)
  - the muted-trumpet sting
  - cue A on solo piano ("its level stays low")
  - the announcer narrowed to a small speaker's band
- The viewer is told the sting is wry, cue A is lonely, and the PA sounds like office speakers, and has to take it on trust. This is the one chapter where hearing it is the point, so it loses most of its "picture adds" value.

Fix:
- Open short narration pauses, re-timing the VO the way C16 did for its pair:
  - about 1.8 s after "plays it", to play the rendered wah-wah sting over the piano roll in `film/seq/C15_dw_sound.js`, shot `T.stings`
  - about 1.5 s after the PA line, to play the announcer's take with its own sound (audio:true) on shot `T.pa`, 839.79
- Carry cue A (`D-WORD_score_cueA.mp3`) as the music bed under 824.32–833.3 instead of the generic bed. The D-Word's own music is allowed; only The Weight of Heaven's song is banned.

Evidence: `c15_805.00.png`, `crop_805.png`, `g15c.jpg` (827.8 cue A shown as a waveform only), `c15_842.80.png`; out/inserts.json has a single audio:true entry in C15.

**C14-1 (high) · 745.21–749.89 · Claude's laptop shows a big smiling face.**

Problem:
- In the studio, where the laptop is Claude, the flat-shading test face fills the whole laptop screen (scale 0.72). It smiles at the hero, then breaks into patches.
- With the sound off, and even with it on, this reads as Claude's face. The author's rule is that Claude is a terminal or laptop, never a face.

Fix, in `film/seq/C14_cleanup.js` line 176 (`laptop: { screen: … face(…, 0.72 …) }`), either:
- move the face off Claude's screen onto a paper sheet or easel on the desk, or onto the monitor; or
- put it inside an image window with a file tab (e.g. `face_flat_try.png`), at about 0.4 scale, with a terminal strip under it, so it reads as a picture Claude is showing.
- Better still, use a real D-Word face crop.

Evidence: `g14g.jpg` (`c14_745.60.png`, `c14_746.60.png`).

### Medium

**C16-1 (medium) · 889.99–891.00 · the old-voice clip plays a third time, under the wrong idea.**

Problem:
- The voice says the film "went back to its own voices, and kept every picture fix".
- The picture replays the comparison reel's L41 (c_vold), which the viewer has already heard twice, instead of the finished film.
- There are only ~0.09 s between the clip and "Copy".

Fix: in `film/seq/C16_voices.js`, shot at `T.oldBeat`, play final v4's own line: L62 "I don't know." from K14 19.96–20.45, about final 440.5–441.0, 0.49 s, fitting the pause. Or show "Has anyone ever retired from here?" from v4 with its sound. Add ~0.2 s of air before "Copy".

Evidence: out/inserts.json (C16 entries), words.json, `c16_889.20.png`, `c16_890.50.png`.

**C14-2 (medium) · 753.97–767.64 · six before/after pairs at about 2 s each.**

Problem: the first fault, take 3, the SOUL INTAKE counter, "Stanni" then "Stan", and Karen each get ~1.9–3.6 s. The counter (761.21–763.12) and "Stanni" (763.12–765.40) are gone before the eye can compare before with after.

Fix in `film/seq/C14_cleanup.js`: merge the counter and the name into one split frame shown together (~4 s), or show the before half from the start with the after wiping across it, so each pair needs only one look.

Evidence: `c14_758.80.png`–`c14_766.60.png`, `g14d.jpg`, `g14e.jpg`.

**C14-3 (medium) · 767.64–771.0 · the "TAKE 8 · SECOND CHECK" card sits empty for ~3.3 s.**

Problem: the card arrives with no rows. The viewer stares at a blank panel while the voice is already explaining the check.

Fix: in `film/seq/C14_cleanup.js` (shot `T.checked`), draw the rows dimmed from the shot's start and light each one on its word.

Evidence: `c14_767.55.png`, `c14_769.50.png`.

**C14-4 (medium) · 718.92–724.1, 774.28–779.3, 739.2–745 · text under the phone floor.**

Problem:
- The tools-folder terminal is 34 px (line 108, `px: 34`), and no line is lit or enlarged.
- The author's "Redraw both wides: 31.5" is 40 px (line 231).
- The RAW and INKED chips are 40 px (line 167).

Fix: raise the terminal to 44 px and enlarge the three answers (36 tools / 13 fix scripts / 9,417 lines) as chips. Set the author's message to 48 px, and the chips to 44–48 px.

Evidence: `c14_723.50.png`, `c14_778.00.png`, `p_misc.png`.

**C13-1 (medium) · 707.65–712.52 · the eight dots don't sync to anything.**

Problem:
- The dots ("word for word, in order, once each") light one by one while the muted clip on the monitor (K05 10–15 s) shows only the forced laugh.
- No line is spoken in that span, so the dots count lines the viewer cannot see or hear. The beat says "the package was obeyed", but the picture shows no lines.

Fix in `film/seq/C13_capcut.js`: either
- set the clip's srcIn so the monitor covers the span where the eight lines are delivered, lighting dot n on line n's mouth; or
- drop the clip and light the dots against the eight line cards from the previous shot, ticking each card.

Evidence: `c13_710.60.png`, `src/` frames for c_k05.

**C13-2 (medium) · 703.53–707.65 · the filter-risk shot is crowded into one corner.**

Problem: the flags sit in the top-left, with the right and bottom half of the frame empty. It reads as unfinished.

Fix in `film/seq/C13_capcut.js` (shot at `T.filter`/703.53): either
- centre the two flagged items side by side, the strong word on take 5 and the finger on take 2, each with its frame; or
- bring the hero in at right raising the eyebrow, at full scale.

Evidence: `c13_703.20.png`, `c13_705.60.png`, `g13b.jpg`.

**C13-3 (medium) · 676.5, 682.6, 692–697 · phone text.**

Problem:
- The studio laptop's terminal is 30 px: "package for take 5", line 69.
- The K01–K14 chips are 34 px (line 83).
- The "@Image n" chips are 34 px (line 122).
- At 480 px wide the laptop text is a smear.

Fix: laptop terminal at 44 px with one line ("package for take 5"); chips at 44 px, or drop the K-numbers and keep one chip on the take that matters.

Evidence: `p_misc.png` (c13_676.50), `c13_682.60.png`, `c13_696.80.png`.

**C11-1 (medium) · 605.80–606.35 · the chatter clip is a blip, and it ends on a stray frame.**

Problem:
- Take 1's chatter plays for 0.55 s, so it reads as a glitch more than a sound the viewer is meant to notice.
- The source cuts at 46.10, so about one frame of the next source shot (Stan, Karen and another walking) flashes at ~606.30–606.33.

Fix in `film/seq/C11_dw_story.js` (shot at 601.79, clip c_chatter): set the clip's end to src 46.08, so the overlay ends at ~606.27. Then either open the pause to ~1.2 s (re-time "Copy") and start the clip earlier in the source (e.g. src 44.9), or make it audio:false.

Evidence: out/inserts.json, `src/07_C11_c_chatter_*.jpg`, `src/08_C11_c_chatter_*.jpg`, `c11_606.20.png`.

**C11-2 (medium) · 601.4 · the author's YES stamp lands on top of the chair's name plate.**

Problem: the stamp is drawn at 0.9 opacity over "OSITA MILES", so the name shows through and pokes out at both ends ("O…ES"). It looks like a misregistration on the one beat where the author's decision lands.

Fix, either:
- in shared `MK.chair` (`film/mk.js`, around lines 395–450), fade the name plate under an active stamp, or make the stamp fully opaque and 40 px wider than the plate; or
- in `C11_dw_story.js`, offset the stamp onto the seat back, below the plate.

Evidence: `c11_601.40.png`, `crop_601.png`.

**C16-2 (medium) · 876.26–878.53 · the comparison gives the verdict before the author, then the voice contradicts it.**

Problem:
- The pair plays back to back, so the viewer has just listened to both. Then the voice says "Nobody had listened" (878.8).
- The chips already judge the voices: NEW in red, OLD in green, ahead of the author's "This new voices are bad".

Fix in `film/seq/C16_voices.js` (line 132 colours): give NEW and OLD the same neutral colour until `T.did`, and turn them red and green only on the author's answer. Optionally move the pair to after the author's answer, so "Nobody had listened" stays true when it is said.

Evidence: `c16_876.80.png`, `c16_878.10.png`, words.json.

**C16-3 (medium) · 880.66–885.8 (seen at 883.8) · speaker icons sit on Stan's face.**

Problem: the white speaker icons on the OLD and NEW stills (`MKC.icon('speaker')` at x+210) cover Stan's face on both.

Fix in `film/seq/C16_voices.js`: move the icon to the still's top-right corner (x+380, y+30), or under the still beside its chip.

Evidence: `c16_883.80.png`.

**C16-4 (medium) · 894.8 · the Copy-this card covers the author's chair and the desk.**

Problem: the card covers the seat, the legs and the desk front, so the closing studio shot loses its chair and go-button beat.

Fix in `film/seq/C16_voices.js` (shot at 891.07): lift the desk props, or slide the chair right, so everything sits above y 800 under the card, as BUILD.md's Copy-card rule says. Or shorten the card.

Evidence: `c16_894.80.png`, `crop_894.png`.

**C15-2 (medium) · 813.28–817.26 · TWELVE is a plain black card in a half-empty frame.**

Problem: "TWELVE / Osita's earlier film" is a black box with an arrow to the D-Word title, in the top half. The bottom half is empty for 4 s, and it shows nothing of the score tool it names.

Fix in `film/seq/C15_dw_sound.js` (shot at 813.28): show `score_render.py` (or TWELVE's score_compose call) moving from a TWELVE folder into the D-Word folder, centred. Or use TWELVE's own title art, if it has one, and fill the lower half with the carried-over file.

Evidence: `c15_815.50.png`, `g15c.jpg`.

**C15-3 (medium) · 784.6–848.8 · phone text across the chapter.**

Problem:
- The lane labels DIALOGUE, MUSIC and TAKES' SOUND are 40 px (lines 42 and 47).
- The author's messages are 40 px: "Generate new song with gemini lyria" (line 73), and "the background voice or effect outshadowed the music…" at 831.8.
- The second-axis labels and the Hz chips are 40 px.
- The hook caption "Ron's on the phone, Chaz is laughing on his own" is 40 px grey on cream (823).
- Both code panels are 34 px with no lit line (lines 109 and 155).

Fix: labels and author lines at 48 px; light, and set at 44 px, the one code line that matters in each code panel (the `wahwah` notes; A1).

Evidence: `p_misc.png` (c15_823.00, c15_831.80), `c15_787.00.png`, `c15_805.00.png`, `c15_819.80.png`.

**C12-1 (medium) · 617–622, 645–651, 660.5–665 · phone text.**

Problem:
- The author's terminal line "we will use 2D terms…" is 42 px (line 64).
- The study-table rows ("Cuts 1-2 · Into the Spider-Verse 267" and the rest) and the StillsLab list are about 36–40 px.
- The "@1 C01"… chips are 40 px (line 162).
- At 480 px the chips and the study rows read only with effort.

Fix in `film/seq/C12_dw_look.js`: author line at 48 px; study rows at 44–48 px (three rows fit); chips at 44 px.

Evidence: `p12.png`, `c12_619.50.png`, `c12_662.50.png`.

### Low

**C15-4 (low) · 805.0 · the code panel's edges.**

Problem:
- In `make_stings_midi.py` the closing "]" runs over the terminal border.
- The terminal sits ~55 px from the right edge.
- The code is drawn in the author's yellow, which elsewhere means "typed by the author".

Fix in `film/seq/C15_dw_sound.js` line 109: wrap or shorten the long line, keep the panel 60 px in, and use the neutral code colour. Also at 823.0 the top note of the piano roll touches the roll's border: add 8 px of padding.

Evidence: `crop_805.png`, `c15_823.00.png`.

**C15-5 (low) · 799.8–800.84 · the cut in the waveform never closes.**

Problem: after the "(group shout)" bar is cut, the gap stays open, so the waveform reads as a song with a silence in it, not a join.

Fix in `film/seq/C15_dw_sound.js` (line ~99): slide the right half left to close the gap after the scissors.

Evidence: `c15_799.80.png`, `g15a.jpg`.

**C14-5 (low) · 741.8 · the eight-frame strip runs to 30 px from both edges.**

Fix in `film/seq/C14_cleanup.js` (shot `T.each`): scale the strip to x 60–1860.

Evidence: `c14_741.80.png`.

**C13-4 (low) · 713.46 · "Fuck you both." is cut the instant it ends.**

Problem: there are ~0.15 s of air, and the picture leaves the moment the last consonant does, so the joke doesn't land.

Fix: hold the clip about 0.3 s past the line (to src ~176.7) and push "Copy" back by the same amount.

Evidence: words.json, out/inserts.json.

**C12-2 (low) · 645.63–647.6 · the Fox note card arrives empty for ~2 s.**

Fix in `film/seq/C12_dw_look.js`: show its rows dimmed from the start.

Evidence: `c12_646.50.png`.

**C12-3 (low) · 670.77–675.24, and every Copy card in C11–C16 · the Copy-this card prints the narration's sentence nearly word for word.**

Example: "Match what was drawn, not what was planned."

Fix: the Copy card is the shared device, so this is the team's call. If it stays, shorten each card to its noun phrase (e.g. "MATCH WHAT WAS DRAWN") so the voice still carries the sentence.

Evidence: `c12_674.50.png`; the C13, C14, C15 and C16 Copy shots.

**C11-3 (low) · 569.3–576.3 · the 2×2 grid has an empty-looking start and a tight bottom margin.**

Problem: the four screens fill in turn, and until each fills its slot is a grey dashed box that reads as missing media (570.2). The bottom bezel sits ~40 px from the frame edge.

Fix in `film/seq/C11_dw_story.js`: no dashed placeholders (let each screen arrive into empty space), and scale the grid so it ends at y 1020.

Evidence: `c11_570.20.png`.

**C11-4 (low) · 576.4–580, 596.8–601 · text under the phone floor.**

Problem: the six faces' name chips are 40 px (line 119), and the line-card numbers are 40 px (line 146).

Fix: raise both to 48 px.

Evidence: `c11_578.60.png`, `c11_598.40.png`.

**C11-5 (low) · every studio shot (e.g. 563.6, 745.6, 787.0) · the chair's name plate floats above the uprights.**

Problem: the "OSITA MILES" plate floats above the uprights instead of being the chair's back canvas.

Fix in shared `MK.chair` / `MKC.authorChair` (`film/mk.js`, `film/mk_c.js`): draw the plate as the back canvas between the two posts.

Evidence: `g14g.jpg`, `g15a.jpg`, `c11_563.60.png`.

**C16-5 (low) · 869.8 and 865–870 · the voice and room lanes, and the number grid.**

Problem: the VOICE and ROOM lanes slide up to 33 px from the top edge. The 5–62 number grid is 34 px (line 113), which is a speckle at 480 px.

Fix: keep the lanes at y ≥ 60. Draw fewer, larger cells (44 px) or let the count chip carry the number.

Evidence: `c16_869.80.png`, `p_misc.png`.

## Counts

- High: 2 (C15-1, C14-1)
- Medium: 15. By chapter: C11 2, C12 1, C13 3, C14 3, C15 2, C16 4. (C16-5 is low.)
- Low: 10

## What I looked at, and what I did not

Looked at:
- The brief; `design/BUILD.md`; the header of `film/mk.js` and `MK.chair`; `film/mk_c.js` (studio, authorChair, DATA).
- All of `film/seq/C11_dw_story.js`, the first part of `C15_dw_sound.js`, the anchors and shots of `C16_voices.js`, and grep passes over C12–C16 for shots, clips and text sizes.
- The r2 strips and shot logs for C11–C16.
- About 120 full-size frames I rendered at the beats, plus grids of them.
- 480 px phone views (`p12.png`, `p_misc.png`).
- One motion strip at 0.1 s steps (Karen at the doorway, 765.6–767.0).
- The source frames of every clip in these chapters (`src/`), to check each poster against what plays.
- `out/inserts.json` against `audio/vo/words.json` for every audio:true insert, and the VO waveform in each pause, read as samples.

Did not:
- Listen to any audio, or watch the mixed final video with the clips laid in. The pause checks are from word times and the VO waveform data.
- Render motion at 0.1–0.2 s steps for transitions other than the Karen strip. Transitions were judged from 1 s strips and spot frames.
- Re-check the C11–C16 facts beyond the D-Word source files and the logs the shots quote.
- Read any round-1 review or round-2 fixes file, as the brief asks.
