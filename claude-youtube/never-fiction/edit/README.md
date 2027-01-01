# The edit

Everything that is finished, cut into the film at any moment. Run from the film's folder (`never-fiction/`), with the graphics Python (`/root/venv-gfx/bin/python`, here `GFXPY`).

| What you want | Run |
|---|---|
| Which picture, length and place every shot has today | `python3 edit/cut.py` |
| First, middle and last frame of some shots, in seconds | `GFXPY edit/film.py --from 0.01 --to 0.07 --size 480x270 --look sheet.png` |
| A part, silent, small | `GFXPY edit/film.py --from 0.01 --to 0.07 --size 960x540 --silent` |
| The film and a copy for a telephone | `GFXPY edit/film.py --phone` |
| Is it right? | `GFXPY edit/check.py out/film/never_fiction.mp4` (the same `--from`, `--to`, `--as-planned` as film.py had) |

On the shared machine put the queue before it; it works in turns and keeps what is done:
`HEAVY_PRIO=4 HEAVY_NAME=edit gfx/long.sh GFXPY edit/film.py --phone`

## When something new arrives

Nothing has to be told: run `film.py` again. Only the shots whose picture, length, move or print changed are made again.

- **A picture**: `out/stages/<place>/final_<cam>_<state>.png`, with its `_graded` copy and its depth in one of the three forms of `depth.py`. **A finished clip**: `out/clips/<shot id>.mp4`; it is never moved, printed or grained again, and its last picture is held if it is too short.
- **The narrator**: `out/vo/lines/<row, . as _>.wav` with `lines.json`. Record from `out/edit/script_now.json`, not from `script/script.json`: it holds the line that replaces a real recording which never came. A take whose words are no longer the script's is not used.
- **A real recording**: an entry in `edit/real.json`: `{"2.11": {"file": "out/archive/real/x.mp4", "from": 12.4, "to": 27.9, "words": [["Maria", 12.5], ...], "picture": false, "after": 0.45}}`. Seconds are those of the file; `"picture": false` uses only its sound; `"after"` is the pause behind it. Every later time moves with it.
- **After any change of time**: the music, effects and rooms are laid on the cut, so `GFXPY audio/tools/parts.py` comes before `film.py`; the clips that follow the cut's lengths are made again by their own tools.

## What is where

| File | Does |
|---|---|
| `cut.py` | plan + script + takes → `cut.json` (frames, pictures, moves, voices, captions, silences), `out/film/missing.txt`, `out/film/captions.srt`. Same inputs, same cut. `--as-planned` takes the planned lengths and every real voice as if it were there |
| `moves.py` | the words of the plan ("push 3%", "track left 6%") as numbers; the camera that travels through a picture with depth, and the plain one. `moves.json` (if there is one) holds what a camera needs beyond that, e.g. `{"hospital_bay/him": {"hold": [0.62, 0.5]}}` |
| `depth.py` | how far everything in a picture is away |
| `film.py` | makes the shots (`out/film/shots/`), joins them with straight cuts, lays the sound under them |
| `mix.py` | narrator, real voices and the four parts of `audio/tools/parts.py` → -14 LUFS, true peak at most -1.5 dBTP. It dips nothing: the dips are in the parts |
| `check.py` | length, black, frozen, cuts, brightness, borders, voices, loudness; contact sheets |

`out/film/missing.txt` is the list of everything that stands in, is too short or was made for an older cut. Nothing of that is ever written on a picture.
