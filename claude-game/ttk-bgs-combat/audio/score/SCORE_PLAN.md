# BGS fight: the score plan

Original music for the BGS fight in Project TTK, written as note lists in code (`tools/score/score_compose.py`) and
played through a sampler built from free recorded instruments (`tools/score/score_bank.py`, `score_render.py`,
`score_dsp.py`, adapted from *TWELVE*). The method is *TWELVE*'s and *THE D-WORD*'s: no generated music, every note
written here, the room and the hybrid hits made in code, every cue checked by earshot and by measurement.

## The clock

- **Tempo 128.571 BPM.** The intro's beat is 28 ticks at 60 Hz (`introBeat` in `storm/intro.mjs`), so one beat is
  0.4667 s, 22,400 samples at 48 kHz; a 4/4 bar is 112 ticks, 1.8667 s.
- Every cue is placed on the game's own 60 Hz frames. The intro cue is composed from `introPhases`, `introCues` and
  `introFrames` **read from the code at render time** (`tools/score/game_timing.mjs` imports the modules and prints
  JSON), so a re-timed intro rebuilds the cue. The ultimates are composed from each script's `end`, `impact`, capture
  frame, stages and voice lines, read the same way from `arsenal-curriculum-cinema.mjs` and
  `arsenal-curriculum-data.mjs`.
- Each ultimate's beat grid is **anchored on its impact frame** and counted backwards, so the impact is always a
  downbeat: Tome of Oblivion beats fall on frames 5, 33, 61 ... 173; The Final Examination on 20, 48, 76, 104, 132;
  The Theory of Everything on 14, 42, 70, 98, 126, 154.

## The material

### BGS: "The Lecture" (scholarly and cheeky, turning heroic)

Scale degrees in D: **1 5 | 4 3 2 3 | #4 5 | 8**. A thesis (the rising fifth), an argument (a tidy turn), a wink (the
chromatic G# leaning on A) and the conclusion (the octave, "Q.E.D.").

- **Lecture form** (one bar, staccato): D5 A5 | G5 F5 E5 F5 (sixteenths) | G#5 A5 | D6 (accented). Pizzicato violins,
  piano and glockenspiel, light and dry: a professor's neat flourish on the board.
- **Heroic form** (two bars, augmented): D (dotted crotchet) A | G F E F | G# A (held) | D (held). Horns in
  unison in their third octave (the VSCO horn has no recordings between C4 and D5), cellos an octave above them,
  trumpets and violins an octave above that, trombones beneath. Harmony **Dm - Bb - A - D(m)**: the G# becomes a
  heroic appoggiatura onto the dominant, the E over Bb a Lydian brightness.
- **Victory form**: the lecture rhythm in brass, in D major, harmonised D - G - E - A - D, so the wink (G#) becomes
  a real leading note and the argument is finally proved.
- **Defeat form**: slow, minor, solo horn: D A G F E, and it stops on E (the argument with no conclusion).
- **Cosmic form** (The Theory of Everything): in D Lydian the wink G# is the scale's own #4, so the cheeky note
  becomes the colour of enlightenment.

### The rival: "The Challenger" (blunt, Phrygian)

**Bb Bb A - Eb!** (b6 b6 5 - b2) over a D pedal: two hammered quavers, a sighing fall, a jab a semitone above the
tonic. Trombones, tuba, double basses and timpani, staccato marcato. It descends where BGS's motif rises, and its
Eb grinds against his D.

## Key map

| Cue | Key | Why |
| --- | --- | --- |
| Intro: the player's entrance | D Dorian (B natural), D major on the card | bright; the same music for every pairing, so no fighter's own motif |
| Intro: the opponent's entrance | D Phrygian (Eb over a D pedal), D minor on the card | the answer: the challenger's semitone |
| Intro: VERSUS / ROUND / FIGHT | Bb (VI) - A (V) - **D** | the epic VI-V-i cadence, FIGHT lands on the home note |
| Stage theme (loop) | D minor (Dorian in the lecture bars) | home; the cadences stay inside it so it loops |
| Tome of Oblivion | D minor, heavy | a gavel of a book: the home key at its darkest |
| The Final Examination | G minor (iv) | the stern subdominant; ends with the lecture tag (cheek) |
| The Theory of Everything | D Lydian / major | enlightenment; impact on a D major tutti with the G# on top |
| Victory | D major | the motif resolved |
| Defeat | D minor, ending on a low D minor chord | deflated, dignified |
| FIGHT button (skip path) | D | the same hit as the intro's FIGHT |

Everything shares D so that any cue can hand back to the stage theme without a clash.

## The arc

1. **Intro (20.77 s + a tail; re-scored 14 Dec for the two entrances)**: twelve beats for the player and twelve for
   the opponent, each an arrival (a hit, then tension: a pulse and a low line that climbs to the insert), an insert on
   the dominant with an accent on the detail, a hero shot (the big hit and a three-note call that lands on the
   gesture) and a card (the boom, the name's hit a beat later, a tail that hands over); the opponent's is the same
   idea answered in D Phrygian, lower and darker. Then the two leading notes against each other at the face-off, the
   exchange (a question, a reply, the climb for the demonstration, one dry hit on the drop and silence for the
   punchline), a one-beat lift into VERSUS, a hit on VERSUS and its pulse, a hit on ROUND with a dominant held under
   a snare roll, the big button on FIGHT. A hit on every cut.
2. **The round**: the stage theme, 32 bars (59.73 s) at the same tempo in D minor, energetic but kept out of the
   voice's band: drums and a low string ostinato carry it; melody comes in short phrases with gaps.
3. **Ultimates**: each replaces the stage theme for its length, rises into its impact frame and releases with it.
   The stage theme comes back on its own grid afterwards.
4. **The result**: the theme stops on the knockout (a stop-down, so the KO hit has the air), then victory (the motif
   resolved in brass) or defeat (the motif deflated). A time-up goes straight to the result.

## Cues

| Cue | Length | Starts | Shape |
| --- | --- | --- | --- |
| `intro` | 24.2 s | the intro's first frame (or `play(frame)`, e.g. the versus card on a rematch) | above |
| `fight` | about 3 s | a skipped intro (or no intro): the round-start button | one tutti hit on D and its ring |
| `loop` | 59.733 s, 2,867,200 samples | 1.5 beats after the FIGHT hit, from 0.5 beat before its end (its own pickup) | groove and lecture / heroic / rival / tutti, 8 bars each |
| `tome-of-oblivion` | to frame 222 + a tail | the cinema's frame 0 | low summons, the orbit in horns over Bb, the fall (rolls and swell), D minor tutti on 173, ring |
| `the-final-examination` | to frame 162 + a tail | frame 0 | an exam bell, a ticking clock that speeds up, G minor tutti on 132, the lecture tag |
| `the-theory-of-everything` | to frame 192 + a tail | frame 0 | Lydian arpeggios, the equation in spiccato, a breath at 148, D major tutti on 154 |
| `victory` | about 6 s | the round's end when BGS wins (the victory act's frame 0) | a pickup, a hit on his landing (frame 28), the motif in brass, D major held |
| `defeat` | about 8.6 s | the round's end when the rival wins (or a draw) | the rival's motif, quiet, in the low strings; BGS's on a tired solo horn over a lament bass (D C Bb A), stopping on E; a low D minor, soft throughout |

## The orchestra and the room

Recorded instruments (sources and licences in `audio/score/bank/CREDITS.md`): violin, viola and cello sections
(spiccato, pizzicato, sustain, tremolo), solo double bass (spiccato, pizzicato) and an arco contrabass, horns,
trombones, trumpets and tuba (sustain and staccato), timpani (hits and rolls), concert bass drum, a giant hand drum,
tenor drum, crash and suspended cymbals (hits and swells), gong, snare, glockenspiel, woodblock, Salamander grand
piano. Made in code: an ensemble "taiko" (layered low drums), sub hits, a noise-and-tone riser, reverse swells.

**One room for everything**: a bright concert hall (about 2.1 s, open top end), image-source early reflections plus
an octave-banded tail; drums get small sends, brass and strings larger ones.

## Levels and delivery

- 48 kHz. Intro, ultimates, stings: about -16 LUFS integrated; the loop about -20 LUFS; true peak at most -1.5 dBTP.
- FLAC for the intro, ultimates and stings; the loop as Ogg Opus with an MP3 twin (it is over 2 MB as FLAC), with the
  loop length in samples recorded so the player trims the decoded buffer to it.
- All through the shared mixer's `music` bus, which sits at -9 dB and ducks 9 dB under a voice.

## Checks

earshot (one Python process, under the audio lock): `describe`, `match "energetic orchestral fighting game music with
big drums and brass"` against alternatives, `measure` (LUFS, true peak, tempo, key); tuning by
`librosa.estimate_tuning` in cents; each cue's loudness envelope drawn against the picture's frames (cuts, impact).
