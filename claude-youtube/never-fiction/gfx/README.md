# The graphics of this film

Everything here stands in a place: a table under one lamp, a wall with window light on it, a street in the mist, an empty court. Words are ink on
paper, words on a phone, paint, or letters that the street lamp lights. No labels, no sources, no names of private people, nothing glossy.

`GFXPY=/root/venv-gfx/bin/python` `BPY=/root/venv-bpy/bin/python`; everything that takes more than a minute goes through the queue.

## Finished clips

    AGAIN=1 HEAVY_NAME=gfx bash gfx/finals.sh 0.02a 3.16a ...      # out/clips/<shot id>.mp4, through the queue, in turns of twenty minutes
    PIECES=58-100 HEAVY_NAME=gfx bash gfx/finals.sh 2.22a              # only these pictures anew: the pieces of a finished clip stay in out/gfx/parts/done_clips_<id> until it is approved, then delete them

1920x1080, 24 a second, no sound, as long as `edit/cut.json` says and one second more. They are graded and have their grain: **do not print them
again.** The grain is the film's (`edit/grain.py`, independent from frame to frame, strongest in the middle tones). The film's glow (`edit/halo.py`) is
on the title, the chapter names and the court only: on the table it lifts black print on white paper from 1 to 25 and more and the slips shine like
light boxes; her photograph and his never get a glow. Without `AGAIN=1` a clip that exists is left alone. A new one replaces the old one only when it is whole.

| Shots | Program | What it is |
|---|---|---|
| 0.02a 2.06a 2.12a 2.22a 3.08ba 3.16a 3.20a 3.22a 3.22b 4.00a 4.02a 4.03a 4.06a 4.14a 4.15a 4.16a 4.18a | `table/record.py` | the evidence table |
| 2.07a 3.05b 3.12a 3.17b 4.01a 4.07b 4.10b | `table/acts.py` | the same table, where a hand, a pin, a leaf or a folder does something |
| 0.03a 1.01a 4.17a 4.22a | `photo/photo.py` | her photograph |
| 0.07a | `title.py` | the title in the mist |
| 4.05b 4.07a 4.08a 4.08b 4.10a | `court.py` | the court, with the sun in its haze |
| real voices | `voice_card.py` | the words and the wave, a clear layer |

Each has `still`, `clip`, `final` and a docstring that says how. `record.py list` names every shot of the table.

## The table

Two threads hold the night. White pins and white cotton are what he did, gold pins and gold silk are the people who looked for her; both end
in 3.42am. A blank slip means: nobody has published this time. It stays blank. The gold is theirs and never on anything of his.

- `table/engine.py` draws it (OpenGL, off screen): what lies still is lit once per shot with real soft shadows, what moves is lit in every frame.
- `table/kit.py` makes paper, pins, thread, the calendar, turning leaves; `table/prints.py` the paper, the ink and the judge's pages;
  `table/hand.py` the hands.
- `table/times.json` says when something happens in each shot, in seconds from its first frame, taken from the recorded narration. Read a line
  again, and only this file changes.
- `Between` in `record.py` draws every second or fourth frame of a slow shot and makes the others from them. `quick(t)` says where it must not.
- Only pages 6 and 12 of the judge's remarks are ever sharp. They print private names and a street, so check those lines at 400 % after any
  change of light or camera. Leaves that turn carry `prints.soft`: the lines melted together before they get on the paper.
- The counts of 4.14 stand in `record.py` (`Slips`) and nowhere else. They come from `design/HEADLINES.md`.

Made once, in this order, if `out/gfx/tex` is empty: `table/prints.py`, `$BPY scenes/stages/evidence_export.py`, `table/kit.py`, then any shot.
The hands need the cast package in `/home/user/cast/`, which is never to be copied into this folder.

### The phones

Every screen is drawn by one page, `chat/chat.html` (our own design, no maker, no app), and laid on the glass of the same phone by `table/chat.py`:

| Mode of the page | Shot | What it shows |
|---|---|---|
| `keys` `days` | 0.02a 3.17b, 2.22a | the chat with his own words; no answer, because none is on record |
| `call_cool` `call_warm` | 3.08ba | a call that goes out and is answered: no number, no name, no clock |
| `lock_photos` | 3.12a | 02:20, "New message", "Photos"; none of the photographs, and not how many |
| `lock_her` `lock_her_empty` | 2.14b (her kitchen) | files for another lane: `chat/lock_files.js`, `chat/lock_round.py` -> `out/gfx/phone/`; no clock, because no time is on record |
| `film` | 4.15a 4.16a | what lies over a film that plays; the film is `out/clips/0.01a.mp4`, or a still of that place while the clip is missing |

The pictures of a mode are kept in `out/gfx/parts/chat/`. After a change to the page delete the folder of that mode there, or the old ones are used.
A lit phone has half the grain on its glass (`grain = .5` in the shot), and in 0.02a and 2.22a a little glow on the wood round it, never on its letters.

## Her photograph

`photo/surfaces.py` paints the wall, the cupboard top and the print; `photo/photo.py` lights and films them. The picture is the released file, whole
and in its own colours: `photo.py check first 9` measures the print against it (CIELAB). It and his are in `out/archive/photos/` and not in Git.

## The title and the court

Both take a finished picture with its depth and move a real camera through it (`../521-days-missing/tools/dolly.py`). The title needs
`out/stages/drive_night/final_title_mist.png`; its rows come out of the mist at `BEATS`, which are beats of the music's cue "maria".
The court needs its stage first:

    COURT_SPP=32 $BPY -I scenes/shoot.py -- court all out/stages/court/final.png --res 1920x1080 --spp 32 --nograde

which writes each camera's picture, its depth, and a second picture without the near things. The haze is `court.py`'s, not Blender's.

## Captions on real voices

`voice_card.layer(row, at, frames, out)`; the recordings come from `edit/real.json`, line breaks and sides from `voice_rows.json`.

## Chapter names

`chapter.py layer 2.00a` makes "A Student" as a clear layer, `out/gfx/layers/2.00a.mov`, for the edit to lay over the room's own clip (its camera must
stand still). Black, a good quarter of the wall comes through, so the television's light changes it too; needs `final_wall_tv_depth.png` and `.camera.json`.
`chapter.py final 3.00a` paints "The Same Night" on her kitchen's wall: it takes the name out of every kept light of `out/stages/her_kitchen/
final_wide.planes.npz`, and the room's own tool makes the clip. Chapter one has no name on the screen; "Twelve Pages" is 4.00a.

## Where three ideas come from

The yarn of three plies, the light that comes through a turning leaf and the letters pressed into the sheet (`table/engine.py`, `table/kit.py`) follow
the methods of three studies in github.com/gokayfem/glsl-studies (MIT). Written anew for this renderer; no code of theirs is in this folder.
