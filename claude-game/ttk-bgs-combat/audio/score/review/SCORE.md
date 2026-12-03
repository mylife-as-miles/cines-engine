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
| `intro.wav` / `intro.flac` | the intro's frame 0, or any frame (`play(frame)`: a rematch starts on VERSUS, frame 336) | INTRO_LEN | BGS's cards (D Dorian): a hit on each cut, the lecture in pizzicato, piano and glockenspiel, kept light under his line "I assume you have prepared adequately?". REQUIRED READING: a piano glissando (the page turn) onto a G minor stab as the book is thrown. The rival's cards (D Phrygian): his motif twice, its A and Eb landing on his point and his beckon, snare on every gesture, a D pedal grinding under the Eb. The face-off: his Bb Bb falls to A as BGS's G# rises to A, both on the "glasses" cut; then the lift (timpani roll, string tremolo, snare roll, cymbal swell, riser). VERSUS (Bb): the hit, and BGS's motif in trumpets, horns, violins and cellos; the VS pulse gets its own hit. ROUND (A): the wink G# onto A, held under a snare roll. FIGHT (D minor): the button, the motif's D on top, 2 dB over the VERSUS and ROUND hits (the biggest hit of the intro), then 3 s of ring that the stage theme enters under. |
| `fight.wav` / `fight.flac` | a skipped intro, or no intro: the round's first frame | FIGHT_LEN | the same FIGHT button on its own, from its first sample |
| `loop.wav` / `stage-theme.ogg` (+ `.mp3`) | 1.5 beats after the FIGHT hit, from half a beat before its end (its own pickup), so bar 1 lands two beats after FIGHT | 59.733 s (2,867,200 samples), loops | A (bars 1-8): taiko and low strings groove 3+3+2, a half-time snare; the lecture in pizzicato (bar 2) and spiccato (bar 6); horns sigh Bb - A. B (9-16): BGS's heroic motif in low horns and cellos, then with trumpets; the strings argue (the lecture, then its answer on A with D# as the wink). C (17-24): the rival's motif in trombones and tuba, Eb over D, BGS's wink answering. D (25-32): tutti, the motif in trumpets, horns, cellos and violins, the lecture in trumpets; a turnaround on A into bar 1. Mastered 4 dB under the other cues (-20 LUFS), its low end shelved down 2.5 dB under 110 Hz (the impacts own it), +3 dB of air over 6.5 kHz, and a 2 dB dip around 2.5 kHz to leave the voice room. |
| `tome-of-oblivion.wav` / `.flac` | the cinematic's frame 0 | TOME_LEN | D minor, heavy. A low gavel (frame 5) under "Class is now in session."; the pulse at the "frame" stage (33); the motif dark in low horns and cellos, its turn over Bb as the camera orbits (89); the fall (timpani roll, tremolo, snare roll, swell, riser) into the impact on frame 173: D minor tutti, gong, sub hit; it rings (no rhythm) through the hit stop and "Moving on." |
| `the-final-examination.wav` / `.flac` | frame 0 | EXAM_LEN | G minor (iv), stern. An exam bell at frame 0; "You may begin." (18); a woodblock clock in crotchets (20), quavers (48), semiquavers (76), sextuplets (104, the grading) over G - Eb - D; the impact on 132 in G minor tutti under "Unfortunately, you have failed."; then the lecture's wink and conclusion in G, light and dry: the cheek. |
| `the-theory-of-everything.wav` / `.flac` | frame 0 | THEORY_LEN | D Lydian. Glockenspiel and piano arpeggios with the G# in them (suspension); a pulse at the framework (42); the motif in its cosmic form in horns and cellos; the equation as spiccato semiquavers climbing the Lydian scale (112); the lift; a breath at convergence (148: everything stops); the release on 154: D major tutti with the G# on top, held through "Proof complete.", a falling glockenspiel sparkle (proof). |
| `victory.wav` / `victory.flac` | the victory act's frame (BGS wins) | VICTORY_LEN | a timpani pickup into his landing (frame 30, the first downbeat); the motif resolved in the brass, D - G - E - A, the G# now a leading note; D major on his reading (frame 114), held. |
| `defeat.wav` / `defeat.flac` | the round's end when the rival wins (or a draw) | DEFEAT_LEN | deflated, not comic, and soft throughout (the soft sample layers are the darker ones; no gong, no fanfare). The rival's motif has the last word, quietly, in cellos and basses with one trombone, a thin Eb above the D; then BGS's motif comes back tired on a solo horn, half as fast again (85.7 BPM), D A G F E over a falling lament bass D C Bb A, and stops on E over A minor: the argument with no conclusion. A very quiet low D minor and a soft timpani stroke close it. |

`score_reel.wav`: all of the above in that order, 1.5 s apart.

## How it is played in the game

- `storm/intro-sound.mjs` plays the intro cue through the shared mixer's music bus at the intro's frame. Until the file
  has loaded, or if the intro has been re-timed since the cue was written (the manifest's signature of `introCues`
  differs), the first intro's coded percussion plays instead; a late file takes over on the next cut. When the intro
  finishes after the FIGHT hit its tail rings into the round; a skip cuts it.
- `storm/score.mjs` (`createScore(window)`, one `update(ctx)` a frame from the viewer) starts the stage theme on the
  intro's beat (or the FIGHT button then the theme after a skip), stops it for an ultimate and plays the ultimate's
  cue from the scene's frame (kept on the scene's clock until just before the impact, never moved after it), fades a
  whiffed ultimate, brings the theme back at the start of its next section on the ultimate's grid, cuts it on the
  knockout (an ultimate's impact is left to ring), plays victory (from the act's frame) or defeat, fades out on pause
  and resumes on the bar. All from the round gate, the sparring phase, the cinema scene and the victory act; no wall
  clock.
- `storm/score-manifest.mjs` is generated: files, lengths, the loop's sample count (the decoded buffer is trimmed to
  it, so the loop point is sample-exact), the MP3 twin's encoder delay, each cue's clock.

## Re-scoring after a re-timed intro or ultimate

```
python -I tools/score/score_compose.py            # reads the game's code (tools/score/game_timing.mjs)
flock .../audio.lock .../venv/bin/python -I tools/score/score_make.py   # renders, masters, installs, manifest
flock .../audio.lock /root/leonxlnx/earshot/.venv/bin/python -I tools/score/score_check.py   # earshot
```
