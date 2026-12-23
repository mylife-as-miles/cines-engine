# The edit tools

Run everything from the project folder (`claude-youtube/521-days-missing`) with the graphics Python, which has numpy and
OpenCV (`requirements/gfx.txt`;
call it `GFX` below, and set `GFX_PY` if `assemble.py` should use a different one from the one that runs it). Node and Playwright are preinstalled; the tools find Playwright through `npm root -g`.

| File | What it does |
| --- | --- |
| `assemble.py` | The edit: timing on the voice clock, shot renders, the join, the 720p review copy, contact sheets and checks. |
| `make_cut.py` | The design team's `design/shotplan.json` (plus `design/edit/overrides.json`) -> `design/edit/cut.json`. |
| `composite.py` | Corner-pin compositing of a canvas page, an image or a PDF page onto a screen or a sheet in a plate (used by `assemble.py`). |
| `type.html` | Story typography (supers, a large word, the day counter), ported from the last film's `gfx/type.html`. |
| `page_render.js` | Renders any canvas page (`type.html` or `gfx/<name>.html`) to an alpha layer (`.mov`, QuickTime RLE) or a still. |
| `parse_script.py` | (not part of the edit) the script parser. |
| `segments.py`, `smaller.py` | The finished film shot by shot, joined with the mix; a smaller copy. |
| `footage.py`, `photo_clips.py`, `house_photos.py` | Real news footage, the real photographs on our desk, pages on our screens. |
| `voice_cards.py` | The real people's words and the wave of their voice over the picture (`gfx/voice.html`). |
| `dolly.py`, `air.py`, `tone.py`, `title_valley.py` | Camera moves through stills, moving air, one light per shot, the title's picture. |
| `build/` | The order of work and the glue: see `../HOW_IT_WAS_MADE.md`. |

## Commands

```
$GFX tools/make_cut.py                                   # design/shotplan.json -> design/edit/cut.json, lists what is missing
$GFX tools/assemble.py time    [--cut design/edit/cut.json]
$GFX tools/assemble.py render  [--only id,id] [--force] [--jobs 1|2]
$GFX tools/assemble.py join    [--silent | --audio M]    # out/film/<name>.mp4, narration under it (48 kHz AAC)
$GFX tools/assemble.py review  [--silent | --audio M]    # out/film/<name>_720p.mp4
$GFX tools/assemble.py sheets                            # out/film/sheets_<name>/ (every2s_*.jpg, cuts_*.jpg, checks.json)
$GFX tools/assemble.py all                               # time, render, join, review, sheets
```

The proof: `$GFX tools/assemble.py all --cut design/edit/test_cut.json` (about 5 minutes on a quiet machine; the screen
composite is the slow shot, about 0.6 s a frame).

`--audio out/audio/<mix>.m4a` lays a finished mix under the picture in place of the bare narration (an AAC mix is
copied, not re-encoded, so its measured true peak holds). Make the mix on this cut's clock:
`audio/tools/mix.py --edl design/edit/EDL_<name>.json --m4a out/audio/<name>.m4a` (the mixer's default `--edl` is
`design/edit/EDL.json`, which this tool does not write). Without `--audio`, the narration lines are laid at their clock
times with nothing else: digital silence between lines and about -27 LUFS, a working lay to check timing, not a mix.

`render` uses one job by default (two at most) and gives x264 two threads: Blender renders share the machine. A shot is
rendered by a separate process (`assemble.py _shot <id>`), so a failure names its shot and leaves the others cached.

## The cut (`design/edit/cut.json`, or any file passed with `--cut`)

```
{"film": "521 Days Missing", "name": "cut",                 name: the outputs' names (EDL_<name>, <name>.mp4 ...)
 "voice": "audio/vo/scratch/v2/lines.json",                   the narration's lines file and takes (none: V1's)
 "timing": "audio/vo/timing_v2.json",                         optional: the clock's durations and pauses
 "slates": true,                                              optional: a rough cut (missing shots are id slates)
 "lines": {"from": "01.01", "to": "12.08"},                   or a list of line ids, in order
 "head": 0.6, "holds": {"03.02": 1.5}, "tail": 0.0,           silence before the first line / after a line / at the end
 "shots": [ {shot}, ... ]}
```

The voice clock comes from the cut's `voice` lines file (each line's `duration` and `pause_after`; a cut with no
`voice` uses V1's `audio/vo/scratch/lines.json`), or, when the cut names a `timing` file (entries `id`, `dur`,
`pause_after`), from that file's durations and pauses, the takes still coming from the voice file's folder (a duration
that differs from the lines file's is reported). A line starts where the one before it ended (speech, then pause, then
any hold). Re-voicing a line re-times the cut by itself. V2 is timed on `audio/vo/timing_v2.json` and its takes in
`audio/vo/scratch/v2/`.

A shot whose frame, pins or graphic does not exist renders as a plain dark ground; in a cut with `"slates": true` (a
rough cut) as a flat dark slate with the shot's id small in its top left corner, a work marker for the editor.

A shot:

| Field | Meaning |
| --- | --- |
| `id` | Unique; the cached file is `out/film/shots/<id>.mp4`. |
| `at` | Where it starts: `"03.02"` (the line's start), `"03.02@0.45"` (45 % through its speech; negative goes back into the pause before it), `"03.02$"` (the end of its speech), `"03.02h"` (a hold), any of them `+1.2` or `-0.3` seconds. The first shot starts at 0. A shot without `at` shares the time between its neighbours by its weight `w`. A shot ends where the next starts; cuts land on whole frames. |
| `kind` | `plate` (default), `screen`, `page`, `photo`, `gfx`, `ground`, `clip`. |
| `clip` | a moving picture from a file, frame for frame (`gfx3/render.py` writes them to `out/gfx3/`). `in` seconds to start at, `step` source frames per film frame (averaged), `look`: `none` (default) or `film` (a light grade, vignette and grain, for footage made elsewhere). |
| `plate` | `"<stage>/<cam>"`: `frames/raw/<stage>/<cam>.png`, else `out/stages/<stage>/final_<cam>.png` (always the raw frame; the grade is applied here). `file` names any image instead (the proof's stand-ins). |
| `reveal` | plate: `{"file": path, "t0": 0.3, "dur": 0.7}`, a second frame of the same camera with one thing added (a word built in the set); a soft edge of light brings it in from the left. |
| `move` | `{"push": 3, "drift": -2, "tilt": 1}`, percent over the shot: push > 0 in, < 0 out (log space, constant speed); drift > 0 right; tilt > 0 up. Default `{"push": 3}`. The framing zoom is raised just enough that no edge is pulled into frame (both ends of the path clamped; the path between them stays inside). `c` [x, y] moves the framing's centre (plate fractions), `z` a tighter base framing. No depth warp, no parallax. |
| `tex` | screen / page: `{"gfx": "<name>", "mode": "screen", "in": 0, "plan": {...}}` (a canvas page rendered for the shot), `{"image": path}` or `{"pdf": path, "n": 1, "dpi": 300}`. |
| `corners` | Optional pins file; by default `<frame>.corners.json` or `final_<cam>.corners.json` beside the frame (written by `scenes/shoot.py`). `which` picks a page or screen when the file holds several. |
| `marks` | page with a PDF: `[{"phrase": "...", "t": 1.2, "dur": 0.5}]`, a marker under each line of the phrase, ending at t + dur x lines. `soft`: phrases blurred unreadable. Emails and phone numbers are always erased. |
| `tex_gain`, `page_gain`, `glow` | A screen's backlight (linear gain on its face), a page's exposure (default 1.6), `{"sigma_px", "gain"}` spill past the face. |
| `photo`, `grade` | photo: the image path; `grade` archive (default) or none. |
| `gfx`, `mode`, `in`, `plan` | gfx: `gfx/<gfx>.html` drawn full frame over the dark ground from `in` seconds of its own clock. |
| `needs` | gfx: the plates a page draws by itself (split_frame), each a path or a list of alternatives; the shot is missing until one of each exists. `make_cut.py` fills it from `gfx/data/split_frame.json`. |
| `layers` | Story type and graphics over the shot (below). |
| `note`, `see`, `line`, `hero`, `to` | Carried into the edit list for reading. |

A layer:

```
{"page": "type", "mode": "super", "params": {"a": "MAY 29, 2025", "b": "UTAH", "pos": "tl"},
 "at": "02.01@0.1" | "t0": 0.3,  "until": "02.01$" | "t1": 4.0,  "hold": false}
{"page": "<gfx name>", "mode": "link", "plan": {...}, "in": 0.0, "at": ..., "until": ...}
```

A layer whose offset is under one frame starts at 0. A type layer enters on its own motion (words rise out of a mask)
and leaves on it (they sink back) at `until`, or, by default, finishes leaving 6 frames before the cut so the shot
carries on clean; `"hold": true` keeps it to the cut. A graphics layer fades its alpha in (0.25 s) when it starts inside
the shot and out (0.3 s) the same way. A parameter may be a time on the voice clock: `"land": {"at": "01.01@0.95"}`
becomes seconds from the layer's start.

Type modes (`tools/type.html`, parameters in `params`; every mode takes `look`: `sys`, the Archivo system the last film
shipped, or `B`, its cinema serif):

- `super`: `a` (the main line; a date sets its year heavy and the rest light; a place is light tracked capitals), `b` (a
  line under it), `pre` (a line over it), `pos` tl / tr / bl / br / tc / bc / c, `x`, `y` (fractions or px: the block's
  left and top), `size`, `fit` (largest width as a fraction of the frame), `shade` 1 (a soft dark ellipse under it).
- `word`: `w`, `size` (150), `wt` (weight, 200), `track` (0.12 em), `pos` c / cl / cr / tc / bc, `x`, `y`, `ink`, `shade`.
- `counter`: `to` (521), `from` (0), `unit` (DAYS), `land` (seconds when the count lands), `run` (how long it counts),
  `size` (200), `pos`. Lining tabular figures, right-aligned in the widest number's box, so the count never shifts.

Type is ink only. This film's amber belongs to the signal graphics.

## Adding a graphic page

Write `gfx/<name>.html` with a `<canvas id="c" width="1920" height="1080">`, `window.draw(mode, t)` that draws the
frame for `mode` at `t` seconds from `t` alone, and `window.READY = true` once fonts and images are loaded. A plan
passed as `plan` in the cut arrives as `window.PLAN` before the first frame. Draw on a transparent canvas for a layer
over a plate; fill it for a full-frame or screen page. Look at stills first:
`node tools/page_render.js gfx/<name>.html still <mode> <t> out/x.png [--bg plate.png] [--plan p.json]`.
`gfx/test_signal.html` is the proof's test page (an amber link, a screen glow), not a design.

## make_cut

`$GFX tools/make_cut.py [--plan design/shotplan.json] [--overrides design/edit/overrides.json] [--out design/edit/cut.json] [--slates]`.
V2: `$GFX tools/make_cut.py --plan design/shotplan_v2.json --overrides design/edit/overrides_v2.json --out design/edit/cut_v2.json --slates`
(the V2 overrides give the calendar shots the PLAN its gfx spec names: the full surface and the months each flip turns through). The plan's `plates`
map (`{"v2-03-02": "lake_town/final_porch_night"}`) names each shot's render, and its `voice` (and `timing`, or by
default `audio/vo/timing_<name>.json` when that exists) is copied into the cut, so the cut is timed on its own narration.
The plan's shape and how each field maps are in its docstring. The cut's narration runs whole chapters, from the first
shot's chapter to the last shot's (or the plan's own `"lines"`), so a chapter's last line is never dropped. Hand changes go in `design/edit/overrides.json`, by
shot id, applied last (a value replaces a field, `null` removes it, `"drop": true` removes the shot, `"add_layers"`
appends layers), so a new plan does not lose them. The output is the same for the same inputs. Shots whose frame, pins
or graphic do not exist yet are listed and kept: `assemble.py` renders each as a plain dark ground with nothing on it
(with `--slates`, a dark slate carrying the shot id).

## What is cached where

| Path | What |
| --- | --- |
| `design/edit/EDL_<name>.json`, `.md` | The edit list (`time`): every shot's frames, source, framing, layers and the voice it covers. |
| `out/film/shots/<id>.mp4` + `<id>.json` | Each shot, 1920x1080, 24 fps, H.264 CRF 17, BT.709 tagged. The `.json` holds the hash of its parameters, its frame count and the files it was made from (size and time of the plate, pins, pages, `type.html`, `page_render.js`, `composite.py`, `scenes/shoot.py`, and the grade's text). A shot re-renders only when that hash changes. Cuts share this folder: give each cut's shots their own ids. |
| `out/film/<name>.mp4` | The joined master: the shots re-encoded once (CRF 18), no re-timing, frame count checked against the edit list, the narration laid under it (`<name>_vo.wav`, the lines at their clock times, 48 kHz). |
| `out/film/<name>_720p.mp4` | The review copy. |
| `out/film/sheets_<name>/` | `every2s_*.jpg`, `cuts_*.jpg` (frames -2, -1, the cut, +1 around every cut; labels on the sheets only), `checks.json` (frame count, black frames, one-frame spikes, and each shot's first and last frame against black and a flash). |
| `out/film/tmp/` | Each render's scratch (layers, textures), deleted when the shot is done. |
| `/tmp/page_*.png` | A PDF page rasterised once (by its size and time). |

Colour: every frame is drawn in RGB and reaches YUV through one named BT.709 conversion
(`scale=out_color_matrix=bt709:out_range=tv`), after the grade and the layers; the layers are RGB with alpha, so no
BT.601 step sneaks in. Plates, screens and pages take `scenes/shoot.py`'s GRADE with its grain made fresh on every
frame; photos take the archive's light grade; the ground and full-frame graphics take only a fine grain.

Nothing in these tools draws a label, a black frame, a fade to black or a dissolve.

## Added for the V2 cut (December 2026)

| Tool | What it does |
| --- | --- |
| `segments.py` | Encodes every filmed shot once with the finishing curve and joins the film from those pieces, so one changed shot does not mean encoding all of them again. |
| `smaller.py` | The finished film again with fewer bits, for the app's upload limit of 400 MiB. |
| `finish_lut.py` | The finishing curve of the whole film (`design/edit/finish.cube`). |
| `tone.py` | One light for a finished picture (`design/edit/tones.json`). |
| `touch.py` | Small touch-ups on a finished room picture (`design/edit/touch.json`). |
| `footage.py` | Real news footage, cut, cropped and graded (`design/edit/footage.json`). The clips themselves stay outside the project. |
| `voice_line.py` | The thin line that moves with a voice on the laptop in the call room. |
| `drive.py` | The night road runs under the car (v2-07-07). |
| `retouch/` | Five one-time retouches, each on a copy of a finished picture: `morning.py` (02-07), `paint.py dust` (02-08), `paint.py vigil` then `vig2.py` (04-05), `care.py` (08-06), `van.py` (08-08). They read from and write to `out/retouch/`. |
