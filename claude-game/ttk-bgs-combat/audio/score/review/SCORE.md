# BGS fight: the score (review copy)

Original music for the BGS fight, written as notes in code (`tools/score/score_compose.py`) on the game's own 60 Hz
clock and played through a sampler built from free orchestral recordings (VSCO-2-CE, VCSL, Salamander Grand Piano,
tonejs-instruments; credits in `audio/score/bank/CREDITS.md` and the game's `sound/score/CREDITS.md`). No generated
music. The plan (material, key map, arc) is `audio/score/SCORE_PLAN.md`; levels and measurements are
`audio/score/levels.json`; earshot's verdicts are `audio/score/check.json` and the sheets in `review/sheets/`.

Tempo **128.571 BPM** everywhere: one beat is the intro's 28 ticks (0.4667 s), a bar 112 ticks (1.867 s). Everything
is in or around **D**, so any cue hands back to the stage theme without a clash.

## The two motifs

- **BGS, "The Lecture"**: D A | G F E F | G# A | D (scale degrees 1 5 | 4 3 2 3 | #4 5 | 8). A thesis (the fifth), a
  tidy argument (the turn), a wink (the chromatic G# leaning on A), the conclusion (the octave). Light and dry in
  pizzicato, piano and glockenspiel when he is being clever; augmented in the brass when he is being a hero; in D major
  for the victory (the G# finally a real leading note); in Lydian for The Theory of Everything (the wink becomes the
  scale's own #4); a solo horn that stops on E for the defeat.
- **The rival, "The Challenger"**: Bb Bb A - Eb! over a D pedal (b6 b6 5 - b2, Phrygian). Two hammered quavers, a
  sighing fall, a jab a semitone above the tonic. Trombones, tuba, double basses. It falls where BGS's rises.

## What plays when

| File (review / game) | When it starts | Length | What happens, and why |
| --- | --- | --- | --- |
| `intro.wav` / `intro.flac` | the intro's frame 0, or any frame (`play(frame)`: a rematch starts on VERSUS, frame 1092) | 24.17 s | Re-scored on 14 Dec for the intro with two entrances (1246 frames, FIGHT on 1204). The same music plays for every pairing, so the entrances carry no fighter's own motif. The player's entrance (beats 0-12, D Dorian, bright): the arrival is a hit, then tension (a violin tremolo that swells, cellos in eighths 3+3+2 over plucked basses, a soft taiko heartbeat) under a low line in horns and cellos that climbs D E F G to the insert; the insert (4) sits on the dominant, suspended, with an accent on the detail (5: woodblock, pizzicato, glockenspiel, horns) and a one-beat timpani and snare lift; the hero shot (6) is the big hit, with a three-note call D A D in trumpets and horns whose last note lands on the gesture (7, G major); a one-beat lift with a riser stops short of the card (9): the boom on D major, the name's hit a beat later (10), a tail whose major third sinks to the minor and hands over. The opponent's entrance (12-24, D Phrygian) answers it: the hybrid pulse (synth bass in sixteenths with the semitone above) for the cellos, trombones and tuba for the horns, a gong, the second arrival shot (14) a semitone up on E-flat, the line climbing D Eb F G, a tritone over the insert, a low hero hit with no trumpets or violins, the call bent to D A Eb, Eb over D on the gesture, D minor and more gong on the card. The face-off (24): the low Bb falls to A as the G# rises to A, both on the "eyes" cut (25), a glint on the snap, a one-beat lift. The exchange (26-39, silent subtitles): a question in horns and violins (D A B) over the cellos' pulse; the answer on the half beat (29.5) over the hybrid pulse, trombones and tuba A Eb D, the Eb on the snap; the demonstration (33): the entrances' climb four times as fast in both colours, an A major stab on its peak (34), a lift; the drop (35): one low dry hit, and 0.19 s later every instrument and its room is shut off. Only a woodblock on the punchline (36) is heard until a one-beat lift from silence into VERSUS. VERSUS (Bb), ROUND (A) and FIGHT (D minor) are as they were written: the hit and the score's motif in trumpets, horns, violins and cellos; the wink G# onto A held under a snare roll; the button, the motif's D on top, 2 dB over the VERSUS and ROUND hits and the two cards (the biggest hit of the intro), then 3 s of ring that the stage theme enters under. |
| `fight.wav` / `fight.flac` | a skipped intro, or no intro: the round's first frame | 3.40 s | the same FIGHT button on its own, from its first sample |
| `loop.wav` / `stage-theme.ogg` (+ `.mp3`) | 1.5 beats after the FIGHT hit, from half a beat before its end (its own pickup), so bar 1 lands two beats after FIGHT | 59.733 s (2,867,200 samples), loops | A (bars 1-8): taiko and low strings groove 3+3+2, a half-time snare; the lecture in pizzicato (bar 2) and spiccato (bar 6); horns sigh Bb - A. B (9-16): BGS's heroic motif in low horns and cellos, then with trumpets; the strings argue (the lecture, then its answer on A with D# as the wink). C (17-24): the rival's motif in trombones and tuba, Eb over D, BGS's wink answering. D (25-32): tutti, the motif in trumpets, horns, cellos and violins, the lecture in trumpets; a turnaround on A into bar 1. Mastered 4 dB under the other cues (-20 LUFS), its low end shelved down 2.5 dB under 110 Hz (the impacts own it), +3 dB of air over 6.5 kHz, and a 2 dB dip around 2.5 kHz to leave the voice room. |
| `tome-of-oblivion.wav` (review: both parts, the release after a 0.45 s hit stop) / `tome-of-oblivion.flac` + `tome-of-oblivion-release.flac` | part A: the cinematic's frame 0; the release: frame 181 (the floor), when the scene gets there | A 6.08 s, release 3.47 s | D minor, heavy. A swell and a soft gavel under "Class is now in session."; the pulse at the "frame" stage (33), the synth bass under the basses; the motif dark in low horns and cellos, its turn over Bb as the camera orbits (89); the fall (timpani roll, tremolo, snare roll, swell, riser, the bass in semiquavers) stops 0.11 s short of the impact, so the effect lands in a hole; the impact on frame 173 is low and short (taiko, bass drum, timpani, sub, a designed hit with no crack, low brass and strings detached) and the whole score drops 12 dB for 0.3 s after it; a low D fermata rings through the hit stop. The release (from the floor, 181): D minor blooms in brass and strings over a gong, under "Moving on." |
| `the-final-examination.wav` / `.flac` + `-release.flac` | A: frame 0; release: frame 140 | A 5.40 s, release 5.07 s | G minor (iv) throughout, stern. An exam bell (G Bb D) at frame 0; "You may begin." (18); a woodblock clock in crotchets (20), quavers (48), semiquavers (76), sextuplets (104, the grading) over Gm - Eb - D with a held B-flat above; a stop-down before the impact on 132 (G, low and short, then the 0.3 s hole); the release: Gm - Eb - Cm - D under "Unfortunately, you have failed.", then the lecture's wink (C# D) falling to B-flat and G over a G minor chord, light and dry: the cheek; it closes on a soft G minor. |
| `the-theory-of-everything.wav` / `.flac` + `-release.flac` | A: frame 0; release: frame 162 | A 5.77 s, release 3.67 s | D Lydian. Glockenspiel and piano arpeggios with the G# in them (suspension); a pulse at the framework (42); the motif in its cosmic form in horns and cellos; the equation as spiccato semiquavers climbing the Lydian scale (112); the lift; a breath at convergence (148: everything stops); the impact on 154 (low and short, then the hole); the release: D major tutti with the G# on top, held through "Proof complete.", a falling glockenspiel sparkle (proof). |
| `victory.wav` / `victory.flac` | the victory act's frame (BGS wins) | 5.97 s | a timpani pickup into his landing (frame 30, the first downbeat); the motif resolved in the brass, D - G - E - A, the G# now a leading note; D major on his reading (frame 114), held. |
| `defeat.wav` / `defeat.flac` | the round's end when the rival wins (or a draw) | 8.60 s | deflated, not comic, and soft throughout (the soft sample layers are the darker ones; no gong, no fanfare). The rival's motif has the last word, quietly, in cellos and basses with one trombone, a thin Eb above the D; then BGS's motif comes back tired on a solo horn, half as fast again (85.7 BPM), D A G F E over a falling lament bass D C Bb A, and stops on E over A minor: the argument with no conclusion. A very quiet low D minor and a soft timpani stroke close it. |

`score_reel.wav`: all of the above in that order, 1.5 s apart.

## Measured (render of 3 Dec, 10:38 UTC; `audio/score/levels.json`, `audio/score/check.json`)

| Cue | Length | Integrated | True peak | Tuning | Tempo, key (earshot `measure`) | earshot `match` (forced choice against alternatives) |
| --- | --- | --- | --- | --- | --- | --- |
| intro (render of 14 Dec) | 24.17 s | -16.1 LUFS | -1.5 dBTP | +2 c | not measured (earshot was not on the machine) | not run for this render |
| fight | 3.40 s | -16.1 | -1.5 | +2 c | (one hit) | "a huge orchestral hit with drums and brass": strong, >99% |
| loop | 59.73 s | -20.0 | -3.6 | -4 c | 129.2 BPM, D minor | the brief's words: strong, >99% |
| tome-of-oblivion | 6.48 s | -16.1 | -1.5 | -5 c | 126.0, D minor | the brief's words: strong, 99% |
| the-final-examination | 7.40 s | -16.1 | -1.5 | -6 c | 129.2, G (major 0.54 / minor 0.47: it ends on the wink in G) | the brief's words: strong, >99% |
| the-theory-of-everything | 6.37 s | -16.1 | -1.5 | -2 c | 126.0, D major (Lydian) | the brief's words: strong, >99% |
| victory | 5.97 s | -16.0 | -1.5 | -3 c | 126.0, D major | "a heroic victory theme": strong, 91% (vs sad / fanfare / ominous / comic / action) |
| defeat | 8.60 s | -16.0 | -2.4 | -5 c | slow, D minor | "a sad melancholy orchestral ending": strong, 55% (second "a heroic victory theme" 33%; comic <1%) |

Tempo 129.2 and 126.0 are the estimator's nearest bins to 128.57 (the beat grid across the loop point reads 128.6). The
stage theme's loop point: earshot's beats run straight across it (a downbeat at the seam), no silence, no clipping; the
step at the seam is inside the theme's normal sample-to-sample range (99th percentile); the Opus and MP3 decodes are
exactly 2,867,200 samples with the codec error at the ends no larger than in the middle.

Each cue's loudness against its picture (momentary loudness, onsets, the cuts, hits, stages and lines): 
`review/sheets/<cue>_shape.png` (`tools/score/score_shape.py`). The intro of 14 Dec: the nearest onset to each of its 18
cuts and booms is within 2 ms before to 5 ms after the frame and to each of its 19 snaps within 13 ms (`score_shape.py`);
every cut stands at least 15 dB over the 140 ms before it (30 ms windows; a measure made for this render, not
earshot's `event_prominence_db`: `score_check.py` and `score_sync.py` were not run on it and `check.json` still holds
the first intro). FIGHT is its loudest moment (2 dB over VERSUS, ROUND and the cards), each ultimate rises into its
impact and peaks within 0.2 s after it, then releases.

The first defeat (the rival's motif in loud trombones and tuba, a gong) read as "a triumphant brass fanfare" (95%), so it
was rewritten soft and in the strings, over a lament bass; the bank had no sustained flute (two long flute notes in the
theme fell back to staccato) and `score_compose.py` now refuses any instrument or note outside the bank.

## How it is played in the game

- `storm/intro-sound.mjs` plays the intro cue through the shared mixer's music bus at the intro's frame. Until the file
  has loaded, or if the intro has been re-timed since the cue was written (the manifest's signature of `introCues`
  differs), the first intro's coded percussion plays instead; a late file takes over on the next cut. When the intro
  finishes after the FIGHT hit its tail rings into the round; a skip cuts it.
- `storm/score.mjs` (`createScore(window)`, one `update(ctx)` a frame from the viewer) starts the stage theme on the
  intro's beat (or the FIGHT button then the theme after a skip), stops it for an ultimate and plays the ultimate's
  cue from the scene's frame (put back on the scene's clock after a stall of 8 frames or more, at most twice, never within 12 frames of the impact), then
  starts the ultimate's release file when the scene reaches the impact frame + 8 (after the hit stop, however long it
  stood: about 0.45 s with the camera's reactions on, none with them off), and books the theme's return from it; fades a
  whiffed ultimate, brings the theme back at the start of its next section on the ultimate's grid, cuts it on the
  knockout (an ultimate's impact is left to ring), plays victory (from the act's frame) or defeat, fades out on pause
  and resumes on the bar. All from the round gate, the sparring phase, the cinema scene and the victory act; no wall
  clock.
- `storm/score-manifest.mjs` is generated: files, lengths, the loop's sample count (the decoded buffer is trimmed to
  it, so the loop point is sample-exact), the MP3 twin's encoder delay, each cue's clock.

## Checked in Chromium (the runtime, not the renders)

`tools/score/score_browser.cjs OUT` (headless Chromium, no renderer, through the game's viewer server) decodes every
installed file with the browser's own decoders and drives `createScore()` and `createIntroSound()` through a round on
the real mixer, recording the music bus. Run of 3 Dec, 11:05 UTC (a 44.1 kHz context): every FLAC, the Opus and the MP3
decode (the loop comes back 2,634,239 samples for 2,634,240: the last one is held); intro from its first frame; a skip
at 3.2 s cuts it and the FIGHT button starts 30 ms later; bar 1 of the theme lands two beats after the button; the
Final Examination's cue replaces the theme, a 0.25 s stall of the picture at frame 60 puts it back on the picture once;
the theme returns at bar 9 on the cue's grid (moved by the stall's 0.25 s); the knockout leaves digital silence; the
victory plays. Every segment of the recording matches its review render (correlation 0.99 to 1.00 on windows with one
cue in them) at the scheduled time, within the recorder's own 17 ms latency (the recorder drops silent stretches, so the
victory, after the knockout's silence, was placed from the recording's timestamps: within 7 ms). The full viewer (picture and score together) was not run
in this round.

## Re-scoring after a re-timed intro or ultimate

```
python -I tools/score/score_compose.py            # reads the game's code (tools/score/game_timing.mjs)
flock .../audio.lock .../venv/bin/python -I tools/score/score_make.py   # renders, masters, installs, manifest
flock .../audio.lock /root/leonxlnx/earshot/.venv/bin/python -I tools/score/score_check.py   # earshot
flock .../audio.lock /root/leonxlnx/earshot/.venv/bin/python -I tools/score/score_sync.py --json OUT  # the review's measures
.../venv/bin/python -I tools/score/score_shape.py         # loudness against the picture (no lock)
```

`score_make.py` reads the hit stop from `storm/impact.mjs` (via `game_timing.mjs`), so a change to the ultimate's stop
length moves the release in the review renders; the game itself needs nothing re-rendered for it.
