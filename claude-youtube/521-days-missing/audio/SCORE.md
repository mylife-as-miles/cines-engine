# 521 Days Missing: score

Written 3 December 2026 by the sound session, from the script's Audio / cutting note for each chapter
(`design/script/SCRIPT.md`), `design/DECISIONS.md`, the house sound reference (`sound.md` 7) and the author's
standing taste.

**This is a working bed, not the film's score.** Every cue below was synthesised here, for free, in Python
(`audio/tools/score_synth.py`: sine partials, a felt-piano model, a synthetic room; no samples, no models, nothing
paid). It exists so that the first cut is not silent and so that the placements, levels, stop-downs and swells can be
judged against the picture. It is restrained, in tune (equal temperament at A = 440 by construction; the pad's three voices spread about 4
cents on purpose; the strongest spectral peaks of every cue measured within 7 cents of the scale at 0.125 Hz
resolution) and has no drums. It is not
the quality of a real score. A real score needs the author's go: see the last section.

| File | What it is |
| --- | --- |
| `audio/score/*.flac` | The twelve working cues (48 kHz, 24-bit, stereo, peak -3 dBFS). |
| `audio/score/placements.json` | Where each cue plays on the voice clock, its level, fades, loops and gain moves, and the six stop-downs. `audio/tools/mix.py` plays it. |
| `audio/tools/score_synth.py` | Remakes the cues: `<python with numpy> audio/tools/score_synth.py [cue ...]`. |

## The author's rules for music under talk

- Music comes in from nothing under the end of the shot before and rises slowly (every `fade_in` is 4 to 7 s, squared).
- It keeps going under the voice, well down while anyone speaks and a little up between lines, moving slowly so it
  never pumps: the last film's accepted numbers (the score raised 8.5 dB, ducked 16.5 dB under the voice, 0.8 s down,
  1.2 s up, lines closer than 0.8 s held as one duck). In the 0.45 s pauses between ordinary lines the duck does not
  lift (that would pump); the music rises in the holds, the head and between chapters.
- Never cut to the beat: no cue's entry or exit is tied to a picture cut; the pulses are slow (50 and 66 bpm) and soft.
- A stop-down (the music stopping for a beat) only where the script asks for one.

## Palette, key, motif

- **Palette**: a felt-muted piano (close, soft, few upper partials), a low held drone (C and G with a faint E-flat
  breathing in and out), a soft pad, a single fragile high tone with a slow vibrato. No drums, no risers, no hits, no
  choir. The only percussive sound is the felt of the piano.
- **Home key C minor.** Chapters 6 and 7 move to its relative major, **E-flat**, brighter but careful. The swell after
  the rescue opens from **A-flat to E-flat**. The ending is **A-flat** with a high C on top: warm, not triumphant.
- **The connection's motif**: four notes, up, up, and a step back, **C E-flat G F** (reaching out and not quite
  arriving). In E-flat it is E-flat G B-flat A-flat (chapter 6, where every second phrase ends on C, the doubt); in
  chapter 7 it rides on a quiet eighth-note pulse; in chapters 11-12 it is C E-flat G F over A-flat, on the piano.
- **The pulse**: a single subdued low C, 50 bpm, a felt note with a sine body under it. The cold open and the call
  (chapter 8) share it: the same sound for the same night.

## The cues

| Cue | File | Length | What it is |
| --- | --- | --- | --- |
| pulse | `pulse.flac` | 48 s loop | The low C pulse, 50 bpm, a faint C-G drone under it. |
| drone | `drone.flac` | 60 s loop | C2 and G2 held, an E-flat breathing in and out, dark air. |
| tick | `tick.flac` | 40 s loop | Sparse ticking texture: very short damped high felt notes (C6, G5, E-flat 6...) at uneven gaps of 1.3 to 2.6 s. Not a clock, not a countdown. |
| rhythm | `rhythm.flac` | 58.2 s loop | The faint steady rhythm: muted low C C G C quarters at 66 bpm over a slow C, A-flat, E-flat, B-flat bass. |
| high | `high.flac` | 50 s loop | The fragile high note: G5, near pure, slow vibrato and breath; an A-flat rubs in once. |
| cautious | `cautious.flac` | 60 s loop | The motif in E-flat major, sparse, over a held E-flat and B-flat. |
| forward | `forward.flac` | 53.3 s loop | Moving forward, grounded: eighth notes on the low piano under E-flat, B-flat/D, C minor, A-flat, the motif every two bars. 72 bpm. |
| handoff | `handoff.flac` | 7 s | One low octave B-flat, left to ring: one clean beat for a hand-off. |
| swell | `swell.flac` | 34 s | A-flat major opening to E-flat over 12 s, three high piano notes, then thinning. |
| neutral | `neutral.flac` | 64 s loop | The neutral documentary bed: C minor, A-flat, E-flat, B-flat, eight seconds each, no melody. |
| piano | `piano.flac` | 64 s loop | Gentle piano: slow broken chords A-flat, E-flat/G, F minor, C minor, the motif every four bars. |
| last | `last.flac` | 15.5 s | The last note: a low A-flat chord and a high C, left to decay (no fade). |

## The plan by chapter

Times are on the working clock (the scratch read laid end to end, plus the holds this plan asks the cut for, in
`audio/cues.json` "clock"): 13:07 with a 12 s tail for the last note. The edit will move them; the placements are
anchored on line ids, so they follow.

| Ch | Time | The script asks | Key, material | Enters | Stops down / exits |
| --- | --- | --- | --- | --- | --- |
| 01 The Call | 0:01-1:03 | "Muted room tone; a single subdued pulse under the first line. At 'Among Us', let the music drop out for one beat." | C minor: the pulse from nothing under 01.01 (5 s rise); the drone joins under 01.03 | 0.6 s before the first word | **One-beat drop at "Among Us" (01.02)**: all music out over 80 ms just before "Among", back from nothing over 2.5 s after the line. The pulse fades out after "...521 days earlier." |
| 02 The Day She Disappeared | 1:03-2:26 | "Sparse ticking texture; no thriller jump scare. Hold half a beat after 'Then she was gone.'" | C minor: the tick texture over the drone's tail; the drone returns under the canyon (02.06) | under the end of 01.07 | **The half beat after 02.07** ("...was gone."): the tick stops on "gone", nothing plays through the pause and a 0.5 s hold, the drone returns from nothing under 02.08. (The script's "Then she was gone" is not a line in the read; 02.07 is the line that ends on "gone".) |
| 03 A House in Oregon | 2:26-3:30 | "Lower music; leave space after each allegation. No sensational sound effect on references to abuse." | The drone alone, 4 dB lower again under 03.02-03.04 | carried over from 02 | No stop-down; the cut's holds (0.8 s after 03.02 and 03.03) are the space. Out after 03.07. |
| 04 The Search Did Not Stop | 3:30-4:32 | "Faint steady rhythm, not a timer countdown. Brief silence before 'But the search did not stop.'" | C minor: the muted low rhythm, from under "Still, the search had not stopped." (03.08) | 1.2 s before 03.08 | **The silence before 04.07's last sentence**: the rhythm stops at the full stop after "almost seventeen months", silence, and the next cue rises from nothing under "And a small opening in the isolation...". (The script's quoted line "But the search did not stop" is not in the read either; the other reading is a silence before 03.08, "Still, the search had not stopped.", the author's call.) |
| 05 The Phone With No Cell Service | 4:32-5:29 | "Introduce a fragile high note; soften at the Wi-Fi reveal." | The high G5 from the last sentence of 04.07; a low drone joins at 05.03 | 7 s rise | **Softens 6 dB at "But the device could connect to Wi-Fi."** (05.03), recovers 3 dB at 05.06. Out after "It was Among Us." |
| 06 The Stranger in Among Us | 5:29-6:47 | "Shift to a brighter, cautious motif; a held silence at the disclosure that she could not leave." | E-flat major: the motif, sparse | 1.5 s before 06.01 | **The held silence in 06.07**: the music goes out over 0.4 s at the end of "...could not leave." and stays out through the pause and a 1.5 s hold, the room 6 dB down; back from nothing over 3 s under 06.08. |
| 07 The Person Who Listened | 6:47-7:52 | "Music begins to move forward, but keep the mood grounded. One clean beat for each hand-off." | E-flat: the forward cue (a quiet eighth-note pulse) | 7 s rise from 07.01 | One low B-flat in each of the two 0.6 s holds after 07.01 (to a parent) and 07.02 (to the FBI). Out after "So investigators listened to a call." |
| 08 November First | 7:52-9:04 | "Reduce score to low room tone at the most sensitive allegations." | C minor: the cold open's pulse returns for the call | under 07.08 | **No music under 08.02-08.03** (what she described, the knife): the meeting room's air alone. The drone returns under "Think about what had changed." (08.04), the pulse at 08.06 to the recovery. |
| 09 The Rescue | 9:04-9:56 | "Music swells only after the line establishing safe recovery. No dramatized door breach." | The drone, level, through 09.01-09.05; then A-flat opening to E-flat | the swell at the end of 09.05 | **The swell only after 09.05** ("...found alive and brought to safety."): a 2 s hold, then 12 s of rise under 09.06-09.07, thinning into chapter 10. Nothing swells before it. |
| 10 What the Court Record Says | 9:56-11:09 | "Music returns to neutral documentary bed. Avoid a triumphant conviction cue." | The neutral chords, no melody | under the swell's tail | Out after 10.06. |
| 11 What the Game Did and Did Not Do | 11:09-12:05 | "Gentle piano begins; do not make the game itself sound like a superhero." | A-flat: the gentle piano, the motif small | 1 s before 11.01 | Carries into chapter 12. |
| 12 Day 521 | 12:05-12:55 (+12 s) | "Hold 1.5 seconds of silence before final two sentences. Let the final note decay naturally." | The piano to 12.05; then the last note | carried over | **1.5 s of silence before 12.06**: the piano stops clean at the end of 12.05 (0.12 s); 0.45 s pause and a 1.05 s hold; the last two sentences are spoken over the lake's air alone; **the last note** (A-flat chord, high C) sounds 0.3 s after "...ended with a rescue." and is left to decay over 15 s, no fade. |

Unscored on purpose: the beat at "Among Us", the half beat after 02.07, the breath before 04.07's last sentence, the
held silence after 06.07, 08.02-08.03, the 1.5 s before 12.06 and the last two sentences.

## A real score (needs the author's go)

**Nothing below has been generated.** Lyria 3.5 (Google, through the Gemini API) is a paid service; it runs only on
the author's explicit go, and this machine has no Gemini key yet. The package, ready to run:

- **What it buys**: a real chamber score in place of the synthesised bed: felt piano, low strings, a dark pad, one
  high glass-like tone; the same keys, motif, entries and stop-downs as above. The placements file stays; only the
  files change (and their `from` offsets, windowed with earshot `find`).
- **How**: one POST per cue to `v1beta/interactions` with `{"model": "lyria-3.5", "input": prompt}`; the MP3 comes
  base64 in the `model_output` step. Each take is measured for tuning (Lyria drifts 0 to +36 cents; retuned within
  5 cents), checked with earshot `describe` and `match` for drums, vocals and mood, windowed to its best 40-90 s, and
  placed by `audio/score/placements.json`. SynthID-watermarked; credited in `audio/CREDITS.md`.
- **Every prompt ends**: "Instrumental film-score cue for a restrained true-crime documentary, about N seconds, close
  and intimate, recorded dry with a small room. No drums, no percussion, no vocals, no choir, no risers. In tune at
  A = 440." (Lyria returns 60 to 90 s whatever is asked; the lengths are what the placements need.)

| Cue | Chapter | Needs | Prompt (before the shared ending) |
| --- | --- | --- | --- |
| L01 pulse | 01, 08 | 65 s | "A single soft low heartbeat-like pulse on C at 50 bpm, a felt-muted upright piano low C doubled by a quiet low string pizzicato, a dark sustained low C and G underneath, a sense of listening in a quiet room at night, no melody, C minor." |
| L02 tick | 02 | 75 s | "Sparse, delicate high muted piano notes at irregular gaps like a quiet clock in an empty room, over a faint low string drone on C, unsettled but calm, C minor." |
| L03 drone | 03 | 65 s | "A very low, still string and synth drone on C and G, an E-flat breathing in and out, dark air, barely moving, grave and restrained, C minor." |
| L04 rhythm | 04 | 65 s | "A faint, steady, low muted piano figure repeating gently at 66 bpm, low cellos holding C, A-flat, E-flat, B-flat, patient and searching, never a ticking countdown, C minor." |
| L05 high | 05 | 60 s | "One fragile, sustained high tone like a bowed glass or a very soft high violin harmonic on G, slowly breathing, over a faint low C, a small opening of light, C minor." |
| L06 cautious | 06 | 80 s | "A brighter but cautious felt piano motif in E-flat major, four notes rising and stepping back, sparse, with soft held strings, hopeful but uncertain." |
| L07 forward | 07 | 65 s | "Gently moving forward: a quiet eighth-note pulse on low piano and pizzicato under E-flat, B-flat, C minor, A-flat, the four-note motif above, grounded, warm, never heroic, 72 bpm." |
| L08 swell | 09 | 40 s | "A slow, restrained swell of strings and pad from A-flat major opening to E-flat major over twelve seconds, relief without triumph, then thinning to quiet." |
| L09 neutral | 10 | 75 s | "A neutral, sober documentary underscore: slow sustained chords C minor, A-flat, E-flat, B-flat on soft strings and pad, no melody, no drama." |
| L10 piano | 11-12 | 100 s | "A gentle, reflective solo felt piano in A-flat major and C minor, slow broken chords, the four-note motif C E-flat G F, tender and modest, ending on a single high C left to ring and decay naturally." |

**Cost** (about USD 0.08 a generation, sound.md 7):

| | Generations | USD |
| --- | --- | --- |
| Planned (L01-L10, one take each) | 10 | **0.80** |
| Retake allowance (a take with drums, voice, wrong mood, or out of tune beyond retuning) | up to 6 | 0.48 |
| **Ceiling** | 16 | **1.28** |

Also needed: a Gemini key on this machine (an environment secret for `generativelanguage.googleapis.com`), and about
30 minutes of checking and placing. Nothing is spent until the author says go.

---

# V2 score (22 December 2026)

The V2 script has its own score: `audio/tools/score_v2.py` writes two pieces as notes and plays them with fluidsynth on
MuseScore_General (recorded piano, cello, strings, harp; MIT, parts CC0 and public domain; Debian packages `fluidsynth`
and `musescore-general-soundfont`). Free, no drums, no synth pads. `audio/score/placements_v2.json` places them;
`audio/cues_v2.json` holds the rooms; there are no effects.

- **One** (C minor, 70.8 bpm, 91 bars, 0:00 to 5:09) plays straight through the whole story and lands on E-flat under
  "They found her alive". It never stops or fades to picture. In the four bars before the landing the pulse thins out.
- **Two** (A-flat major, 14 bars, 5:12 to the end) is the film's only change of music, at its one major turn. The last
  chord falls as the picture goes to black and rings out.
- **Under the six real voices** (23 December): three bars with a slow, low cello under the girl's mother; five bars with a
  falling bass, no eighths and no piano melody under the player and his mother; one bar under his last sentence.
- **No effect** from the mother's first sentence of the rescue to "They found her alive". The rooms are quiet airs only.
- Mix: `audio/tools/mix.py --edl design/edit/EDL_v2.json --cues audio/cues_v2.json --place
  audio/score/placements_v2.json --out out/audio/mix_v2.wav --m4a out/audio/mix_v2.m4a --stems`. After any change of
  timing run `audio/tools/score_v2.py` first (about 4 minutes), then the mix (about 3).
- Measured for the cut of 6:08.5: -14.2 LUFS, true peak -2.0 dB (wav) and -1.8 dB (AAC), loudness range 2.8; the voice at
  -16.4 LUFS (median); music and rooms 14.5 dB below the words (11.0 to 19.5), 8.1 dB below in long pauses. The real
  voices sit within 0.4 dB of the narrator around them. A speech recogniser checked 16 lines of the finished mix,
  among them all six real voices: two words were misheard, none was covered.

## Second version of the film (6:56.2, 23 December 2026)

- The first piece now has 100 bars and the second 17. `piano` begins with the title, 6.78 s before line 02.01, so the title stands on its first two bars; the music is up by 5 dB there because nobody speaks.
- The second piece begins under his mother's "It was the most amazing feeling" (08.03r) instead of line 08.04, and has a 17th bar, one bar of the accompaniment alone, under her voice.
- The mix measures -14.1 LUFS, true peak -1.8 dB; the music lies 16.7 dB under the voice.
