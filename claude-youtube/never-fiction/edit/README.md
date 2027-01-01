# The edit

Everything that is finished, cut into the film at any moment. Run from the film's folder (`never-fiction/`), with the graphics Python (`/root/venv-gfx/bin/python`, here `GFXPY`).

| What you want | Run |
|---|---|
| Which picture, length and place every shot has today | `python3 edit/cut.py` |
| First, middle and last frame of some shots, in seconds | `GFXPY edit/film.py --from 0.01 --to 0.07 --size 480x270 --look sheet.png` |
| A part, silent, small | `GFXPY edit/film.py --from 0.01 --to 0.07 --size 960x540 --silent` |
| **The opening**, 0:00 to the end of the title, 1920x1080 and a phone copy | `edit/opening.sh` (on the shared machine `HEAVY=<the queue> edit/opening.sh`) |
| The opening with whatever is there today, stand-ins too, and its check: only to find faults early, never to send on | `edit/opening.sh now` |
| Chapter one as a piece of its own, 1.01a to 1.08b, when all its shots are final (`waiting.json` says which are not, and whose they are) | `edit/opening.sh chapter` |
| The title card on its own, with its music, a phone copy and a still | `edit/opening.sh title` |
| Any finished clip on its own, with one unbroken stretch of her tune and the room of its place, without narrator and effects (4.20a the candle, 3.08c the car window) | `edit/opening.sh single 4.20a` |
| How fast our pictures move, beside the last film | `GFXPY edit/speed.py --ours`, or `edit/speed.py FILM.mp4` |
| The film and a copy for a telephone | `GFXPY edit/film.py --phone` |
| Is a finished clip right? Length, format, brightness, borders, even grain, no pictures laid over each other (only every 4th one drawn, the rest mixed), and the whole sheet of the two real photographs inside the frame | `GFXPY edit/clip_check.py out/clips/1.02b.mp4 [more] [--sheet sheet.png]` |
| When does everything happen: cuts, first and last sound of each line, effects, music | `GFXPY edit/times.py --from 0.01 --to 0.07` |
| Is it right? | `GFXPY edit/check.py out/film/never_fiction.mp4` (the same `--from`, `--to`, `--as-planned` as film.py had) |

On the shared machine put the queue before it; it works in turns and keeps what is done:
`HEAVY_PRIO=4 HEAVY_NAME=edit gfx/long.sh GFXPY edit/film.py --phone`

## When something new arrives

Nothing has to be told: run `film.py` again. Only the shots whose picture, length, move or print changed are made again.

- **A picture**: `out/stages/<place>/final_<cam>_<state>.png`, with its `_graded` copy and its depth in one of the three forms of `depth.py`. **A finished clip**: `out/clips/<shot id>.mp4`; it is never moved, printed or grained again, and its last picture is held if it is too short.
- **Every tool that films writes to `<name>.part.mp4` and renames it at the very end** (`os.replace`), so that a stopped job leaves nothing that looks finished. A clip that cannot be read counts as missing, and one with fewer pictures than the cut needs is never final.
- **The narrator**: `out/vo/lines/<row, . as _>.wav` with `lines.json`. Record from `out/edit/script_now.json`, not from `script/script.json`: it holds the line that replaces a real recording which never came. A take whose words are no longer the script's is not used.
- **A real recording**: an entry in `edit/real.json`: `{"2.11": {"file": "out/archive/real/x.mp4", "from": 12.4, "to": 27.9, "words": [["Maria", 12.5], ...], "picture": false, "after": 0.45}}`. Seconds are those of the file; `"picture": false` uses only its sound; `"after"` is the pause behind it. Every later time moves with it.
- **The pauses give way to the music.** `keep.json` holds the times the music was written for: the title, the chapters, the end and every start of a piece. `cut.py` makes the pauses between lines a little longer or shorter (0.35 to 0.75 s) so that these stay; no line is hurried, the title and the chapter cards keep their length. What a stretch cannot carry waits for the next one, and the piece that moves is played again. New music for another cut: write `keep.json` again.
- **Six frames of room before the first word** (`BEFORE` in `cut.py`): telephones and websites swallow the first tenth of a second. The whole film moves with it; `keep.json` keeps the times without it.
- **A picture that comes before its words.** `"picture leads"` in `keep.json`: `{"0.02a": 16}` cuts to the owner's phone 16 frames before its row begins, in the narrator's pause, so that the message is there before it is read out. Only the cut moves. `"picture waits"` is the other way round: the kitchen (0.05b) comes 23 frames later, in the pause before "So what did he leave out?"; because 0.06a goes on from it, it starts 23 frames later in its clip, and `cut.py` works that out. A sound that belongs to the picture goes with it: `GFXPY audio/tools/parts.py --out out/score/stems_voice --only effects`.
- **After any change of time**: the music, effects and rooms are laid on the cut, so `GFXPY audio/tools/parts.py --out out/score/stems_voice` comes before `film.py` (the mixer takes the folder that fits the cut); the clips that follow the cut's lengths are made again by their own tools.

## What is where

| File | Does |
|---|---|
| `cut.py` | plan + script + takes → `cut.json` (frames, pictures, moves, voices, captions, silences), `out/film/missing.txt`, `out/film/captions.srt`. Same inputs, same cut. `--as-planned` takes the planned lengths and every real voice as if it were there |
| `moves.py` | the words of the plan ("push 3%", "track left 6%") as numbers; the camera that travels through a picture with depth, and the plain one. `moves.json`: to which side each shot circles, which ones stand still, and what a single camera needs beyond that |
| `halo.py`, `grain.py` | how light spreads, and the grain that follows the brightness |
| `speed.py` | how many pixels a second the picture moves |
| `opening.sh`, `waiting.json` | the opening in one command; the pictures of it that are being made again (anything older than the time there is refused), and rejected clips that may hold a place in `opening.sh now` only |
| `depth.py` | how far everything in a picture is away |
| `film.py` | makes the shots (`out/film/shots/`), joins them with straight cuts, lays the sound under them |
| `mix.py` | narrator, real voices and the four parts of `audio/tools/parts.py` → -14 LUFS, true peak at most -1.5 dBTP. It dips nothing: the dips are in the parts |
| `check.py`, `clip_check.py` | length, black, frozen, cuts, brightness, borders, steady grain, voices, loudness; contact sheets. The second one for a single clip |

## What was decided, and why

- **The sound has one mixer, `edit/mix.py`.** The sound lane delivers four parts at their last levels, with the dips and silences in them; the mixer adds them and the voices, one gain and the limiter. **No car door in 1.08b**: the headlights go out half a second before the cut, which leaves no time for one, and the silence after the engine says it.
- **The voice at 0.06 belongs to the detective.** Until the recording is here the narrator says what the officer said, and `opening.sh` also makes a copy that is silent there (`film.py --without 0.06`). No real voice is ever read in the speaker's own "I".
- **Grain once, and it moves.** A finished clip gets none here. A still is filmed from the picture *before* its print, and the print with its grain goes on frame by frame. A picture that only exists printed keeps the grain it has, standing still, and `missing.txt` names it.
- **The order of the print: camera move, halo, print, grain.** `halo.py` lets lamps, lit windows and flames spread a little in everything we drew. Never on real footage or a real photograph: `REAL_IN` in `film.py` names the shots in which one lies. `grain.py` makes the grain strongest in the middle tones and weak in deep black and near white, on average as strong as the stage's GRADE says. A tool that films its own clip uses both in the same order: `rgb = halo.halo(rgb)`, then `vf = grain.moving(GRADE, seed, grain.level(rgb))`.
- **For the next film too: fine grain freezes, or beats, in the encoder.** x264 lets it settle between two key frames and wakes it with a jerk at each one. So: key frames only where a shot begins (`-g 500`), `-aq-mode 3` for the dark parts, `-psy-rd 1.0:0.3`, `-crf 16`, and **no cap** (`-maxrate`, `-bufsize`) at 1920x1080: with 24 Mbit/s our grain came in fours, four frames at full strength, eight at half of it, twice a second. That was my own rule until 1 January, 08:30, and several clips had to be encoded again from their pictures. Nobody sees it in a still: `clip_check.py` measures it (0.85 or more is steady).
- **Name the colour conversion.** ffmpeg turns RGB into video by the old BT.601 rule unless told otherwise, even if the file is labelled BT.709. Every tool needs `scale=out_color_matrix=bt709:out_range=tv,format=yuv420p` and the four tags.
- **A chapter's name lies over its shot.** The graphics put a clear layer at `out/gfx/layers/<shot>.mov`, from the shot's first picture, 1:1; the film lays it over print and grain by itself. It may move with the camera of that shot's own clip (3.00a); over a stand-in it is laid only where the camera stands still.
- **A lamp in a still can breathe.** `"breathe"` for a shot in `moves.json`: the lamp and its glow give up a few percent and take them back over some seconds (2.14a, the line of light under the door), so that a picture in which nothing lives doesn't look frozen.
- **A piece that is shown on its own ends softly.** In the film the music flows on behind the title and the next sentence begins. `film.py --spare` lets the last shot run on to the end of its clip, without the words that begin there, and `--soft-end 0.8` lets the music ring out. A soft start or end never lies on a word: where a line begins or ends inside it, `film.py` makes it shorter and says so. In those last frames the music and the rooms also keep their own level: in the film they make way for the next sentence, in the piece none comes (`mix.py`, `late`). `--lead-in 1` puts the last second of the shot before in front, and `--soft-start 0.5` lets the sound come in softly: for a piece that begins in the middle of the film. `opening.sh` makes the author's opening that way; the film never does.
- **How strong the moves are.** Twice the plan's percent and a turn round the subject, because the plan's own numbers read as a photograph. Measured on our pictures with 521's settings (6 % closer, 3 degrees, 3.25 s), our moves run at 92 % of that speed. That is the title picture alone; `speed.py --ours` measures the others as their depth arrives. The 521 film itself was not measured.
- **Thin twigs before mist tear** when the camera turns. In the stills of the street everything from 11 m on is therefore one plane (`"wall": 11` in `moves.json`): tree, roofs and mist travel together, the car and the wall still slide before them. The distance then moves about half as fast, which is the price. Anything else with bars or twigs wants a second picture without them (`<name>.back0.png`, `.back0_depth.png`) or a filmed shot.

`out/film/missing.txt` is the list of everything that stands in, is too short or was made for an older cut. Nothing of that is ever written on a picture.
