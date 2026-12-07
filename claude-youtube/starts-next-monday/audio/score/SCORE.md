# The score: POV: Your Entire Life Starts Next Monday

The music is composed in code, note by note, on the narration's clock. It does not use Lyria or any other paid request. The author asked for it: "Pls generate it's own music.... Just the way it was done in twelve and D word".

## Rebuild

From the production folder:

```
/home/user/leonxlnx/earshot/.venv/bin/python -I tools/score_compose.py   # -> audio/score/score_events.json, score_gm.json; prints "checks: all clear"
/home/user/leonxlnx/earshot/.venv/bin/python -I tools/score_build.py     # -> out/score.wav, out/score_stems/*.flac; prints "render checks: all clear"
uv run tools/build_mix.py                                                 # folds it into out/mix.wav (see audio/README.md)
```

`score_build.py` runs `score_compose.py` itself. Re-time the voice (`audio/vo/words.json`, `out/vo/narration.wav`) and the score follows: nothing is a typed time.

## How it is made

**The tools**
- `tools/score_compose.py` writes the score as data.
- `tools/score_render.py` and `tools/score_dsp.py` are TWELVE's sampler.
  - Copied from `ai-film/twelve/tools/`.
  - TWELVE's sample bank is read in place (`ai-film/twelve/audio/score/bank/`).
  - `--float` added, so the renderer's own trim does not stack with the master.
- `tools/score_build.py` renders and masters the score.
  - The General MIDI band goes through fluidsynth with FluidR3_GM, one stem at a time, as in The D-Word.
  - A 0.8 s room (TWELVE's `room`) is added.
  - The sum is levelled to −20 LUFS, capped at −3 dBTP.

**Anchored to words**
- `on(phrase)` is where a phrase starts, snapped to the narration's own envelope (10 ms frames; breaths under 0.15 s ignored).
- `pause_after()` and `pause_before()` are the breaths around a phrase.
- Each section is a whole number of 4/4 bars fitted between two spoken anchors, with sixteen steps a bar and a light swing.
- Notes are humanised by seed: about 6 ms of timing jitter (8 ms for the sampler) and a little velocity.

**The key**
- All in E-flat major, with C minor as its relative.
- The effects library's pitched sounds are in the same key.

**The colour: warm, playful, light Afro-pop**
- A kalimba and marimba figure, shaker, congas and sticks.
- An acoustic bass that bounces or walks, pizzicato strings, and the upright piano's oom-pah.
- The calm brain is a clarinet, and a bassoon nods with him.
- The preparation trap's cheek is a muted trumpet.
- Monday you gets brass.
- From "So here is the fix" it steadies: a sincere piano pulse, then marimba and kalimba as the three steps build.
- It ends on its own E-flat chord on the end screen.

**Leads only in the breaths**
- Under words, the comp keeps to quiet velocities (General MIDI ≤ 80, sampler ≤ 0.45, MIDI 55–90).
- Clarinet, muted trumpet, brass, chimes and harp play only in the narrator's breaths.

## Sections

| Section | From → to (s) | Bars | BPM | What plays |
| --- | --- | --- | --- | --- |
| 1 setup | 0.00–21.67 | 10 | 110.8 | the Afro-pop groove in, the ARRIVALS chime on "why Monday never arrives", the brain's clarinet hello, a timer tick figure |
| 2 Monday you | 24.46–35.12 | 5 | 112.6 | a roll under "Let me introduce you", the brass ta-DAA, a "pah" for each achievement, ta-da-DAAA on "legend" held into the record scratch |
| 2 the preparations | 43.87–49.67 | 3 | 124.1 | after the herald ("like a president"): a regal bounce that grows, a roll under "Everything is ready", the big chord in the breath after it |
| 3 the morning | 54.25–59.63 | 2 | 89.2 | NOW ARRIVING; the bedroom before the alarm |
| 3 the calm brain | 59.63–75.78 | 6 | 89.2 | a slow, soft lullaby; the brain's clarinet (and bassoon) in each breath; the POSTPONED chime falls to the minor |
| 4 the subscribe vamp | 78.66–87.98 | 4 | 103.0 | light, back in on "If you have ever started" |
| 4 the preparation trap | 87.98–111.02 | 11 | 114.6 | busier, bouncy; muted-trumpet licks; wah-wah-wah-waaah after "feels like progress" (STARTED 0%) |
| 5 why you do it | 111.02–133.58 | 9 | 95.7 | the museum's hush, then the scruffy Tuesday and a sneaky pizzicato; the bodyguard's low slinky walk; NEVER ARRIVES left hanging |
| 5 tender | 133.58–137.60 | none | none | Fear in a nicer outfit: major chords, an eighth pulse, a celesta line |
| 6 the fix | 137.60–177.61 | 16 | 96.0 | steady and sincere; a rising vibraphone figure before "One", "Two" and "Three", each a step higher; a snare and timpani roll from "See," |
| 7 he arrives | 181.27–189.37 | 3 | 88.9 | ARRIVED: the warm piano theme |
| 7 the build | 191.08–195.66 | 2 | 104.8 | a horn breath after "Finally", building to the hero |
| 8 the hero and the close | 195.66–211.84 | 7 | 103.8 | the horn's hero phrase, the close, a kalimba arpeggio; the final E-flat chord lands at 211.84 s and rings out to 216.3 s |

## Stop-downs

The band stops dead, and the line lands in silence. No notes are written across a stop; notes that would ring into one are dropped.

| Stop | Cut → back (s) | The line it holds |
| --- | --- | --- |
| scratch | 35.12–38.23 | "There is only one problem. Monday you does not exist." The scratch stops the band. |
| except | 52.40–54.25 | "Except you." |
| stare | 56.83–59.63 | "You look at it. It looks at you." The clock's comic sting plays in the silence. |
| due | 75.75–78.66 | "Due to Monday." "Quick pause." is said into the same silence. |
| awkward | 125.09–126.93 | "That one can be awkward." The cricket plays in the silence. |
| nothing | 177.61–181.27 | "…nothing exploded." The braced roll cuts to nothing. |
| finally | 189.37–191.08 | "Finally," |

## Stings

**The ARRIVALS board's chime** (vibraphone and glockenspiel), on every flip:

| Flip | Chime |
| --- | --- |
| EXPECTED | E-flat5 G5 B-flat5, rising |
| NOW ARRIVING | B-flat4 E-flat5 G5 B-flat5 |
| POSTPONED | G5 E-flat5 C5, falling to the minor |
| NEVER ARRIVES | B-flat5 F5 D5, left hanging |
| ARRIVED | E-flat5 G5 B-flat5 E-flat6 |

**The IMAGINARY reveal**: a muted trumpet deflates, wah-waaah, on G4, then G-flat4 bending down. It plays in the breath after "Monday you does not exist."

**The cue sheet's fanfares and gags, played by the score.** The Engine's `fanfare_small`, `sad_trombone_short`, `tension_riser`, `hmm` and `pillow_nod` are silent in the sound map because the score plays them:
- the brass ta-DAA and the president's herald;
- the muted trumpet's wah-wah-wah-waaah;
- the braced snare and timpani roll;
- the bassoon's nod;
- the clarinet's nods.

## Checks

**`score_compose.py`** prints `checks: all clear` (2,566 General MIDI notes and 1,013 sampler notes). It checks:
- **Key:**
  - every non-diatonic note has a reason (a wah bend, or the C7 and G7 passing chords);
  - 99.3 % of note-time is diatonic (the floor is 97 %);
  - the final chord is E-flat major.
- **The end:** nothing sounds after the last 0.2 s, and the master lane is closed at the end.
- **The stop-downs:** all four the brief names exist ("Except you.", "Due to Monday.", "nothing exploded.", "Finally,"), and each holds its whole line in silence.
- **The voice band:** leads play only in breaths; under words the comp stays in MIDI 55–90 at quiet velocities.

**`score_build.py`** prints `render checks: all clear`. On the render, it checks:
- every stop-down is silent (−240 dBFS);
- the tail rings out;
- the key as heard: E-flat major, Krumhansl–Kessler correlation 0.91 (C minor 0.71);
- the voice band under speech sits 21.9 dB under the voice at its median and 12.5 dB at its worst 5 %. The check asks for 15 dB and 10 dB.
- `out/score.wav` runs 216.84 s at −23.1 LUFS and −3.0 dBTP.

## Listening (earshot)

**The score, before the mix**: every section was matched against what it must be and against a generic pad, a horror drone, a sad solo piano, hip hop, an epic trailer and a music box. These readings were fixed, then passed:

| Section | First heard as | Fix | Then |
| --- | --- | --- | --- |
| 5 tender | a sad, slow solo piano | major chords, an eighth pulse, a celesta line | 82 % |
| 7 he arrives | a music box | the kalimba taken out | 82 % |
| 7 the build | hip hop, or an epic trailer | no bass, a lighter swell | 66 % against 25 % |
| the end | epic | lighter | 82 % against 16 % |

The other sections came out at 76 % to over 99 %, and none was heard as a pad.

**In the mix** (`tools/listen_mix.py`, `out/mix_listen.json`), on the music stem:
- Sections 1, 3, 4 and 6 read as what they must be at 94–99.5 %.
- Section 2 at 70 %, section 5 at 89 %, section 8 at 90 %, and the end screen's final chord at 92 %.
- Section 7 ("he arrives") reads as "a pop song with vocals" on the ducked stem only (60 % against 34 %).
  - The duck under continuous speech prints the voice's rhythm on it.
  - On `out/score.wav` the same seconds read as warm, hopeful piano at 85 %.
- The full results are in `audio/README.md`.

## Credits

**Sampled instruments** (TWELVE's bank, `ai-film/twelve/audio/score/bank/CREDITS.md`):
- **Grand piano**: Salamander Grand Piano V3 by Alexander Holm, **CC-BY 3.0**. The bank uses velocity layers 4, 8 and 12, from npm `@audio-samples/piano-velocity4`, `-8` and `-12`.
- **Upright piano** and **cello section**: VSCO-2-CE (Versilian Studios Chamber Orchestra 2, Community Edition), **CC0 1.0**.
  - Recorded by Sam Gossner and Simon Dalzell.
  - Sample cutting by Elan Hickler (Soundemote).

**Not used**, though TWELVE's bank has them: the tonejs-instruments contrabass, organ and trumpet (CC-BY 3.0). The bass here is General MIDI acoustic bass.

**General MIDI instruments**:
- The soundfont is **FluidR3_GM** by Frank Wen, **MIT** licence, played by fluidsynth 2.3.
- The programs are marimba, kalimba, acoustic bass, pizzicato strings, clarinet, bassoon, muted trumpet, trumpet, trombone, French horn and brass section, vibraphone, glockenspiel, celesta, timpani, and the GM percussion kit (shaker, congas, sticks, snare, cymbal).

**The room**: TWELVE's `score_dsp.church_ir` ("room", 0.8 s), made in code.

**The music**: written for this video; no existing tune is quoted.
