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

MUSIC_SECTION

EFFECTS_SECTION

CLIPS_SECTION

MEASURED_SECTION

LISTEN_SECTION
