# TWELVE score bank: where every sound comes from

Built by `tools/score_bank.py`, played by `tools/score_render.py`. Every file here is 48 kHz FLAC, levelled to
-20 dBFS RMS over its steady part. `bank.json` maps each instrument to its files, with each sample's root note,
measured tuning, loop region and release point, and the source file name and SHA-256 prefix of the source recording.

## Recorded instruments

| Instrument | What it is | Source | Licence |
| --- | --- | --- | --- |
| `cello` | Cello section, sustained with vibrato, two bow weights (soft `p` = v1, full `f` = v3), every third C2 to D5, stereo | VSCO-2-CE (Versilian Studios Chamber Orchestra 2, Community Edition), `Strings/Cello Section/susvib`. Recorded by Sam Gossner and Simon Dalzell; sample cutting by Elan Hickler (Soundemote). Taken from the npm packages `@minicut/music-samples-1` and `-2` 1.0.0, which carry the VSCO-2-CE files unchanged: two were checked byte for byte against `raw.githubusercontent.com/sgossner/VSCO-2-CE/master` (SHA-256 `abdcea43…` for `susvib_C1_v1_1.wav`, `324c53ab…` for `Player_dyn2_rr1_010.wav`) | CC0 1.0 |
| `contrabass` | Double bass, arco sustain, F#1 to G#3, mono | tonejs-instruments by Nicholaus P. Brosowsky (npm `tonejs-instrument-contrabass-wav` 1.1.0). The project's `sample-source-info.txt` names VSO2 (Versilian Studios) as the recording | samples CC-BY 3.0 (code MIT) |
| `organ` | Pipe organ, one registration, every minor third C1 to C5, mono; the renderer makes it the far end of a church (low-passed at 3 kHz, mostly reverb, the same note an octave lower at -10 dB as a 16-foot stop) | tonejs-instruments (npm `tonejs-instrument-organ-wav` 1.1.0); source VSO2 | CC-BY 3.0 |
| `piano` | Grand piano (Yamaha C5), velocity layers 4, 8 and 12 of 16 as `p`, `mf`, `f`, every minor third C2 to C7, stereo; its stretch tuning kept as a smooth curve | Salamander Grand Piano V3 by Alexander Holm (npm `@audio-samples/piano-velocity4`, `-8`, `-12` 1.0.5, Ogg Vorbis 48 kHz; original at archive.org/details/SalamanderGrandPianoV3) | CC-BY 3.0 |
| `piano_upright` | Upright piano, one dynamic, every major third A1 to A6, stereo (a second piano voice; not in the brief's list) | VSCO-2-CE `Keys/Upright Piano` (same packages as the cello) | CC0 1.0 |
| inside `radio_band` | Trumpet (tonejs-instruments, VSO2, CC-BY 3.0); F horn, tenor trombone, tuba sustains (VSCO-2-CE `Brass/*/sus`, CC0) | as above | as above |

## Generated here with Stable Audio 3.0 Small (on this machine, free)

Model: Stable Audio 3.0 Small SFX, `stable-audio-3-small-sfx-q8_0.gguf`, audio.cpp on CPU, 8 steps, guidance 1.0.
Licence: Stability AI Community License (free below USD 1M annual revenue; https://stability.ai/license).
Prompts and seeds: `audio/gen/score/sa_plan_1.json` and `sa_plan_2.json`, and in `bank.json` under each instrument.
The raw takes stay in `audio/gen/score/` (not committed).

| Instrument | Takes used | How it was checked |
| --- | --- | --- |
| `bowed_metal` | three pitched samples: a bowed steel sheet, seed 31 (strongest partial 447.5 Hz, rooted A4 +29 c), a bowed steel sheet, seed 32 (666 Hz, E5 +18 c), a bowed brass crotale, seed 81 (944 Hz, A#5 +22 c); and as the unpitched bed a bowed crash cymbal, seed 12 | earshot match "a metal instrument bowed with a bow, an eerie sustained metallic singing tone": strong for all four (z +3.7 to +4.7, 90 to 100 % in forced choice against a synth pad, a singing bowl, a kettle, a violin, a struck gong). Two bowed tam-tam takes (seeds 71, 72) were dropped: earshot heard them as a gong struck with a mallet (94 %, 54 %) |
| `winter_wind` | three takes of "cold winter wind blowing softly outside a building at night...", seeds 51, 52, 53; their fade-ins and slow swells evened out, chained into a 45 s seamless loop, the right side half a loop behind the left | earshot match: strong (z +4.0, 98 %); it beat earshot's own catalogue winds (z +2.8, +2.0) |
| `fluorescent_hum` | two takes of "the steady electrical hum and faint buzz of old fluorescent tube lights...", seeds 41, 42; a 34.8 s seamless loop. Its hum sits on 100 Hz and its overtones, as on 50 Hz mains | earshot match: strong (z +5.2, >99 % against a fridge, an engine, a synth drone, a shaver) |

Not used: a "distant church organ drone" from the music model (seed 61); it came back as a fixed A-E flat-D cluster
that would fight the score's key. The organ samples played through the renderer's far church do that job instead.

## Synthesised here (no third-party material)

| Instrument | How |
| --- | --- |
| `music_box` | `score_dsp.music_box_note`: a steel tine's four bending modes (1, 6.27, 17.55, 34.4 x f0), each a slowly beating pair; a 2 ms pluck; the pin's faint click and its short drag off the tine; a small wooden case; every tine a fixed few cents out of tune (an old comb). Rings 1 to 2.5 s by register. |
| `sub` | `score_dsp.sub_drone`: two sines a fifth of a hertz apart (a slow beat about 8 dB deep), a trace of the octave at -26 dB, a slow drift in level, low-passed at 140 Hz. 99.8 % of its energy is below 60 Hz at MIDI 26. |
| the room | `score_dsp.church_ir`: a dark stone church built from octave bands of decaying noise (lows ring about 5 s, highs die early), early reflections, low-passed at 3.8 kHz ("church"); a 6 s darker one ("church_far"); a 0.8 s room ("room"). |

## The child's voice (the production's own)

All 13 `child_*` textures are made from this film's own takes of the Girl's voice, both generated for this
production with Higgsfield MAGI-2 (see `prompts/tests/T01_girl-sings.md` and `prompts/child/CHILD_parts.md`):
`out/takes/T01_girl_voice.mp3` ("and a partridge in a pear tree", 4.3 s) and the sound of
`out/takes/CHILD_C5_t1.mp4` ("Five... gold... rings!", 4 s). Treatments (all in `score_bank.py`): phase-vocoder
stretch (pitch kept), tape-style slowing (pitch lowered), reversal, a grain cloud, a whisper made from her
formants laid on breath, a frozen vowel, then a gentle compressor so no word leaps out, a low-pass between 2.2
and 3.8 kHz, and a long dark reverb.

## Music

- "Silent Night" (Stille Nacht), Franz Xaver Gruber, 1818: public domain. The four-part brass harmony in
  `radio_band` was written here.
- "The Twelve Days of Christmas": traditional; the tune as sung today is Frederic Austin's 1909 setting (Austin
  died in 1952; public domain in the UK since 2023 and in the US as a pre-1929 publication). Only the opening
  phrase is used, in `demo.wav`.

## What the licences ask

- CC0 (VSCO-2-CE): nothing. Credited anyway.
- CC-BY 3.0 (Salamander Grand Piano, tonejs-instruments): attribution where the film is published. The author
  keeps credits off the picture, so these go in the film's description:
  "Piano: Salamander Grand Piano V3 by Alexander Holm (CC BY 3.0). Double bass, organ and trumpet samples:
  tonejs-instruments by Nicholaus P. Brosowsky (CC BY 3.0), recorded by Versilian Studios."
- Stability AI Community License: free below USD 1M annual revenue.
