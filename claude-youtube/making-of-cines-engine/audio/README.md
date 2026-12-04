# Sound: How We Make Films with Claude

The soundtrack has four parts, mixed for YouTube:

- **The voice:** the narration, `out/vo/narration.wav` (Gemini TTS, voice Leda, 48 kHz mono). The first 12 s are the cold
  open, with no voice.
- **The music:** the series' five Lyria 3.5 takes (made for I Told One Person, reused: no new generation), all moved
  into E-flat major and laid out chapter by chapter so the bed changes at every chapter turn. Warmer and steadier under
  the "how" chapters, lighter under the D-Word chapters, thinner and cooler under the Blender documentary, brighter under
  the game trailer, quieter and simpler under "Where it falls short", and a closing take whose last chord lands on the
  end screen.
- **The effects:** the series library (`audio/sfx/`), named by the sequences on their words, at the series' levels.
- **The films' own sound:** the D-Word clips laid into the picture with `audio: true` play their own sound; the music
  stops under them. The Weight of Heaven's clips play picture only (its cut carries an uncleared song and string theme).

The video is the narration plus an 8 s end screen. Every sound is named on the narration's clock and placed from data,
never by hand: a re-voiced or re-timed chapter rebuilds the mix.

## Build

```
EP=/root/leonxlnx/earshot/.venv/bin/python
$EP tools/score_prep.py           # the takes in E-flat (rubberband), their downbeats and bar-line splices
                                  #   -> out/mix/takes/T*_eb.wav, audio/score/bars.json
node tools/cuesheet.js            # the sequences' named cues -> out/cuesheet.json
node tools/inserts.js             # the film clips in the picture -> out/inserts.json
uv run tools/build_mix.py         # -> out/mix/making_mix.wav, out/mix/stems/{voice,music,fx,clips}.flac, out/mix/report.json
uv run tools/check_mix.py         # loudness, the AAC encode, clicks at the joins, the clips -> out/mix/check.json
$EP tools/listen_mix.py           # earshot at the key moments -> out/mix/listen.json
```

- `build_mix.py` runs with `uv run` (numpy, scipy, soundfile) or with the earshot venv's python. It takes about
  2.5 minutes and under 4 GB of RAM for 18-21 minutes: every long buffer is float32 and worked in 20 s chunks, loudness
  comes from 10 ms K-weighted powers, the true-peak limiter works at 1 kHz. Options: `--no-fx` (no effects),
  `--sheet`, `--inserts`, `--name`.
- A cue name the sound map does not know prints as `MISSING` and goes into `report.json`.
- Do not run a mix, a render and an earshot batch at the same time (15 GB of RAM, 4 cores, no swap).
- Mux over the picture with `-c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart`.

## Files

| Path | What it is |
|---|---|
| `score_plan.json` | The five takes (prompts, what each came back as) and the five beds: take, key shift, clean sections, wrap window, level, distance under the voice, why. |
| `score/T1-T5.mp3`, `score/*.json`, `score/check.json` | The series' takes, their sidecars and the series' listening check. |
| `score/bars.json` | Each shifted take's downbeats and the bar-line splices its path uses (`tools/score_prep.py`). |
| `sound_map.json` | The music timeline by chapter (`beds.music.timeline`), every cue name's sound, level and class, the mix settings, and `made_sound` (below). |
| `sfx/*.flac`, `sfx/plan.json`, `sfx/check.json` | The series' effects library (source and licence of each in `plan.json`). |
| `*_series.*` | The series' last sound map, score plan and README (I Told One Person), kept for reference. |
| `CREDITS.md` | Every source and licence. |

## Music

**One key.** Lyria returned T1 in E-flat major / C minor, T2 in C major, T3 and T5 in G major, T4 in D major. As in the
series, every bed is moved into E-flat major: 0, +3, -4, +1, -4 semitones, rubberband at its quality setting (tempo kept),
each take's measured tuning removed (`tools/score_prep.py` -> `out/mix/takes/`).

**Paths, not loops.** Each take is played along a path of its clean stretches. The joins are bar-line splices found by
`score_prep.py` (beat-synchronous chroma, timbre and loudness over the 8 beats either side; `audio/score/bars.json`),
crossed in 140 ms that end 10 ms before the downbeat. T2's voice-like passages (26-42 s, 82-94 s) and T3's (32-42 s) are
never played. Lyria built these takes in repeating sections (T1 is A-B-C-B-C-D: its bars repeat every 16, 36.6 s), so
the wrap points are where the music is already the same (T1 0.99, T2 0.99 and 0.78, T4 0.98; T3's join over its voice-like
passage is the weakest, 0.61, a change of section). A bed that returns in a later chapter carries on from where it
stopped, so a take's material is heard through before any of it returns; within a chapter a passage returns after
21 s (organ, the shortest loop: it gets the least time), 27 s (cheeky), 37 s (sly) or 45 s (steady).

**By chapter** (`audio/sound_map.json`, beds.music.timeline; times from the no-effects mix on the 23-chapter narration):

| Chapter | Bed (take) | Plays | From the take | Music re voice (dB, 3 s windows) |
|---|---|---|---|---|
| C00 cold open | none: the films' own sound | 0:00-0:10.4 | | |
| C01 hook, C02 overview | sly (T1) | 0:10.4-1:14.0 | its start: a music-box intro led in under the title card, growing under the hook | -15.7, -15.1 |
| C03 what cines-engine is | organ (T3) | 1:14.0-2:09.6 | 3.9 s | -15.0 |
| C04 build your own | steady (T4) | 2:14.7-3:30.4 | its soft start | -14.9 |
| C05 The Weight of Heaven | sly | 3:36.4-4:16.3 | carried on (65.5 s) | -15.0 |
| C06 look and camera | steady | 4:22.9-5:29.1 | carried on | -14.8 |
| C07 references | organ | 5:36.5-6:31.6 | carried on | -15.0 |
| C08 the auteur prompt | sly | 6:39.1-7:32.4 | carried on | -15.0 |
| C09 generating the takes | steady | 7:37.4-8:31.2 | carried on | -14.8 |
| C10 edit, grade, sound | organ | 8:37.0-9:19.2, out under the sequence's silence | carried on | -15.1 |
| C11 the D-Word | cheeky (T2) | 9:23.0-10:05.6 | its start | -16.1 |
| C12 2D look | sly | 10:12.0-11:10.7 | carried on | -16.0 |
| C13 takes in CapCut | cheeky | 11:15.2-11:52.5 | carried on | -16.0 |
| C14 the free clean-up | sly | 11:58.7-12:59.1 | carried on | -16.0 |
| C15 sound for the D-Word | cheeky | 13:04.4-14:03.4, out under "The D-Word!" | carried on | -16.0 |
| C16 the voice experiment | organ | 14:08.6-14:48.2, out under both voices | carried on | -16.0 |
| C22 the Blender documentary | steady, thinned (high-pass 200 Hz, loudness kept) | 14:55.6-16:25.3 | carried on | -15.3 |
| C23 the game trailer | cheeky from its fullest section, +2 dB above 5 kHz | 16:31.9-17:58.3 | 58.1 s | -14.5 |
| C17 how Claude listens | sly | 18:05.4-19:18.6, crossfades into C18 | carried on | -15.0 |
| C18 skills, agents, reviews | organ | 19:18.6-20:00.2 | carried on | -15.0 |
| C19 where it falls short | steady from its sparse start, low-passed at 3.2 kHz | 20:07.2-20:44.1 | its start | -19.0 |
| C20 cost, C21 end card, end screen | close (T5) | 20:44.1-21:30.0 | aligned: its final chord (53.1 s in the take) lands 3.2 s into the end screen and rings out | -15.0 |

**Turns and stop-downs.** The bed changes at every chapter turn. Where a chapter ends on "Copy this", the music fades out
in 0.5 s by those words and the takeaway is spoken in the clear; the next chapter's bed enters with its first word, on a
downbeat (a 0.15 s fade). Chapters without one crossfade (1 s, centred on the turn, the new bed's downbeat on the first
word): C02-C03, C17-C18, C19-C20. The music also stops for every film clip with its own sound (fading out by its first
frame, back on a downbeat at its last; clips less than 4 s apart are one stop-down) and for the sequences' silences
(C10 "so you won't hear them here"; C16 "Nobody had listened" to "Osita did"). No music under the cold open: the sly
bed's music-box intro is led in very low under the title card that ends it.

**Levels.** Each bed is levelled to the narration (level_db, heard where nobody speaks) and ducked under it: speech
regions from the narration's envelope (pauses under 1.2 s merged, so the bed never pumps between sentences), 0.35 s
attack, 0.9 s release, a 3 dB presence dip at 2.5 kHz under the voice, the side raised up to 3 dB where the bed is well
correlated. Each segment's under_db is calibrated from a measured mix: about 15 dB under the voice (3 s windows) under
the how chapters, 16 under the D-Word chapters, 15.5 under the documentary, 14.5 under the game trailer, 19 under "Where
it falls short". An air floor (-62 LUFS) keeps nothing digitally dead.

## Effects

The sequences name their effects with `S.cue` on words (`out/cuesheet.json`, from `node tools/cuesheet.js`). The sound
map gives each name its file and level: the series' names and levels, plus every file in `audio/sfx/` under its own name
(pops, card lands and steps 21 dB under; others as story effects 14 dB under). `check` (C08) is the three rising plucks of
`grow`, 21 dB under. C04's twelve recipe-step ticks (`silent_click`) are the small synth click there, 25 dB under (a
`keep_every: 2` in the map would thin them to six); elsewhere `silent_click` is a rocker switch 14 dB under.

**Not yet in the mix:** out/SEQ_READY had not appeared when this was written, so the cue sheet in `out/` is from an older
narration (1097 s) and the mixer ignores it. The full mix is `node tools/cuesheet.js && node tools/inserts.js && uv run
tools/build_mix.py && uv run tools/check_mix.py`; `report.json` then gives every effect as heard by class.

## The films' own sound

- **D-Word clips with `audio: true`** (`out/inserts.json`): cut from their source at srcIn for t1 - t0, with 25 ms fades, on
  the clips stem. Each clip's own gated loudness (its line) is brought to the narration's loudness as it plays in the mix,
  plus the insert's gain (the teams set -1 to -4 dB); a clip with no line is not pushed up more than 6 dB over the source
  film's own level. Stan's finger (no line) sits at -10 dB re the voice; the lines at -1 to -4.
- **The cold open's Weight of Heaven cuts** play picture only by rule (cut v32 carries an uncleared song and string
  theme), so each carries the film's own made sound instead (`made_sound` in the sound map): the cathedral opens the
  video on the film's opening stroke of the bell with its cathedral air (`out/edits/stems_v9/bell.wav` from 0.35 s and
  `air_above.wav`: the bell made in code for movement I), 6 dB under the voice; the fleet carries the scene's made sound at
  the same moment (`out/edits/Q14_effects.wav`: the wind on the plain, the armies' gear, the fleet's timber), 9 dB under.
  No choir, no line, no song or strings, never v32's own mix. The five cuts: bell -6, finger -10, fleet -9, "Jesus
  Christ. That's depressing." -2, "I don't know." -2 dB re the voice.
- **Never played:** any clip from `claude-game/` (Crownfall's music: rights unconfirmed) or `claude-blender/` (its clips
  are silent). A clip from there marked audio true is played picture only and listed in report.json.
- **Clearing the voice** (`check.json`, the narration's 10 ms frames over -40 dBFS): C15 "The D-Word!" is clear; C11's
  chatter overlaps only the soft tail of "chatter." (-39 to -44 dBFS). Three start on the narration's last syllable, as
  the inserts stood: C13 "Fuck you both." (712.52; the voice runs to 712.69), C16 new voice (875.965; to 876.08), C16
  old voice (888.215; to 888.33, and its end runs 0.05 s into "Copy"). Their t0 (and srcIn) need moving in the sequences;
  the mix cannot move them without breaking lip sync.

## Measured (the no-effects mix, `out/mix/making_mix_nofx.wav`, 1290.02 s)

| Measure | Value |
|---|---|
| Integrated loudness | **-14.0 LUFS** (ffmpeg ebur128) |
| True peak | **-2.2 dBTP** (sample peak -2.2 dBFS); after an AAC 256 kbps encode **-1.89 dBTP** (4x oversampled, at 1011.35 s), -14.0 LUFS. The limiter sits at -2.2 dBTP, 0.2 dB under the brief's -2.0: an encode of a -2.0 master measured exactly -1.50 |
| Loudness range | 3.7 LU |
| Voice | high-pass 70 Hz, 2:1 compressor (at most 3.3 dB); -13.9 LUFS in the mix |
| Master | +3.1 dB of gain; the true-peak limiter does at most 3.5 dB, on the loudest syllables; the stems take the same gain curve |
| Music under the voice | median **15.3 dB under** (p95 12.9); by chapter in the table above |
| End screen | -18.0 LUFS: the closing chord rings out to the last frame |
| Joins | 117 turns, fades, stop-downs and splices checked on the music stem and the mix: no step over 2.2 dB, no click (step and top-end burst together); no isolated sample jump anywhere on the music stem |
| Clips | music out under every one (the air floor only, -47 to -59 LUFS); see above for the voice |

## For a human ear

1. **The cold open** (0-12 s): does the bell's opening stroke on the cathedral, the fleet's wind and timber and the three
   D-Word moments read as one cold open? Is the bell too loud or too soft at -6 dB?
2. **The "Copy this" stop-downs** (the takeaway in the clear, 15 times): a signature, or too often?
3. **The splices**, especially the organ's join over its voice-like passage (the weakest, a change of section), and the
   organ's short loop (21 s) in C03, C07, C10, C16 and C18.
4. **The key moves**: T3 and T5 down 4 semitones, T2 up 3 (listen for rubberband's softening on the organ and guitar).
5. **C22 and C23**: is the thinned steady bed cool enough for the documentary, the cheeky bed bright enough for the trailer?
6. **C19**: quiet and simple enough, or gone?
7. **The effects** once they are in: whether 230-odd cues read as few and quiet.

earshot (`tools/listen_mix.py` -> `out/mix/listen.json`) has not been run on a final mix yet; it cannot judge taste.
