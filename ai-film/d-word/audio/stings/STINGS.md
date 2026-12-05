# THE D-WORD: scene-ending stings

Free, local work only (fluidsynth + FluidR3_GM, and cuts from the theme already paid for). No new generation.

## The theme they belong to
`audio/theme/D-WORD_theme_lyria_take1.mp3` (the Lyria big-band swing song used in the intro, cut per `take1_edit.json`).
- Tempo: 120 BPM (a bar = 1.997 s, from the intro edit; librosa's beat tracker reads 117.5).
- Key: **Eb major** (the verse sits on its relative, C minor; the ending/button 46-56 s is clearly Eb major, chroma Eb > G > Bb).
- The button: hits at 49.76 s, then the build, the final big hit at 52.48 s, ringing out to about 55.7 s.

## The stings (48 kHz stereo, 24-bit; each normalised to about -16 LUFS, sample peak no higher than -3 dBFS)
| File | Length | What it is | How made |
| --- | --- | --- | --- |
| `sting_theme_final_hit_ring.wav` | 3.75 s | the theme's own final hit with its natural ring (pickup at 52.18, hit 52.48) | cut from the theme 52.10-55.85 s at zero crossings, 0.8 s fade on the dying ring |
| `sting_theme_brass_stab_short.wav` | 1.62 s | one theme brass stab (49.76 s) and a beat of its sustain | cut 49.62-51.25 s, 0.5 s fade |
| `sting_button_brass_hits_Eb.wav` | 3.80 s | the classic band button: ba-da (Ab6), ba (Bb7), BAAH held Eb6/9 with crash and timpani, trumpets fall off at the end | MIDI: trumpets, trombones, brass section, tenor sax, upright bass, piano stab, timpani, kit |
| `sting_wahwah_trombone_deflate.wav` | 2.96 s | sad trombone Bb-A-Ab-G, each note a "wah" swell, the last one wobbling (vibrato by pitch bend) | MIDI: trombone with expression swells, soft bass C |
| `sting_dun_dun_DUN_dark_reveal_Cm.wav` | 3.22 s | "dun dun DUNNN" in C minor: two low brass + timpani + piano hits, then a held C minor with a flat-5 and b9 top, timpani roll, crash | MIDI: trombones, tuba, brass section, horns, trumpets, timpani, low piano |
| `sting_muted_trumpet_cheeky_tag_Eb.wav` | 2.81 s | cheeky Harmon-mute trumpet tag over pizz bass, ride and rim, ending on Eb with a shake and a piano/splash button | MIDI |
| `sting_swing_transition_Eb_to_Ab.wav` | 3.35 s | short swing walk (Bb-B-C bass, rising trumpet/sax riff) landing on an open Ab6 (the IV): leads on, does not close | MIDI |
| `sting_snare_roll_brass_hit_Eb.wav` | 3.50 s | snare roll crescendo straight into one big Eb6 brass + piano stab with crash ("ba-dum... BAH") | MIDI |

Swing is written as triplet eighths (the off-beat at 2/3 of the beat). MIDI and the two scripts are in `src/`
(`make_stings_midi.py OUTDIR` writes and renders the MIDI; `finish_stings.py RAWDIR THEME.mp3 DSTDIR` trims, fades,
normalises and cuts the theme hits).

## Spotting, takes 1-8 (provisional)
Read from `out/takes/K0N_cel.mp4` (the files `K04_cel_v3`/`K06_cel_v2` were being written by other jobs; check the
times again if those replace `K04_cel`/`K06_cel`). **The Whisper word-timing pass did not finish** (the model
was killed / would not load in time on the shared machine), so the start times are set from 0.2 s level profiles of
each take's last 8 s and the next take's first 3 s, and from the take plan. Each start must be checked against the
last word before the mix: move a sting later, never earlier, if it lands on a word.

| Take | Sting | Starts at (s in take) | Gain | Plays | Fade-out | Runs into next take | Why |
| --- | --- | --- | --- | --- | --- | --- | --- |
| K01 | none | | | | | | the scene runs straight into take 2's arrival exchange; no button |
| K02 | `sting_button_brass_hits_Eb.wav` | 28.40 | -6 dB | 3.2 s | 0.8 s | 1.6 s (K03 opens quiet for 2 s) | the finger, the laugh, the trophy into the drawer |
| K03 | `sting_theme_brass_stab_short.wav` | 29.40 | -8 dB | 1.62 s | 0.5 s | 1.0 s (K04's first line starts at about 1.0 s) | the shutdown and the apology |
| K04 | none | | | | | | the silence and the clock's five seconds are the joke |
| K05 | `sting_muted_trumpet_cheeky_tag_Eb.wav` | 28.20 | -9 dB | 2.81 s | 0.6 s | 1.0 s | after "Fuck you both.", over the second laugh as Stan walks off |
| K06 | `sting_swing_transition_Eb_to_Ab.wav` | 28.60 | -10 dB | 3.0 s | 0.8 s | 1.6 s (K07 opens quiet) | Stan walks off pretending to look for something; carries into Gary's table |
| K07 | `sting_wahwah_trombone_deflate.wav` | 28.90 | -10 dB | 2.3 s | 0.6 s | 1.2 s (cut before Karen speaks) | "Don't." and Gary happily back at work: Stan deflated |
| K08 | none | | | | | | "That's depressing." lands better dry: Act IV turns sad here |

Unplaced, kept for later: `sting_theme_final_hit_ring.wav` (the biggest button: for the end of takes 13-14 or an
act end), `sting_dun_dun_DUN_dark_reveal_Cm.wav` (a dark reveal, e.g. SOUL INTAKE 000 in take 3, or later),
`sting_snare_roll_brass_hit_Eb.wav` (a spare button).

`placements.json` holds the same table: `at` is seconds from the take's start, `gain_db` applies to the normalised
file, `play_s` is how much of the file to play, `fade_out` ends at `at + play_s`. The music rules still hold when the
stings go into the mix: no sting over a word, dialogue stays clear; a sting that overlaps the next take's first line
is ducked about 25 dB with a slow (>1 s) move or cut shorter.
