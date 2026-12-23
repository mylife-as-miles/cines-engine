#!/usr/bin/env python3
"""The edit of 521 Days Missing: timing on the voice clock, shot renders, the join, the review copy and the checks.

    <gfx python> tools/assemble.py time      the cut -> design/edit/EDL_<name>.json and .md (whole frames, every shot's source)
    <gfx python> tools/assemble.py render    every shot -> out/film/shots/<id>.mp4 (cached by a hash of its parameters)
    <gfx python> tools/assemble.py join      the shots -> out/film/<name>.mp4 (1920x1080, 24 fps, BT.709), the narration under it
    <gfx python> tools/assemble.py review    the shots -> out/film/<name>_720p.mp4 (the copy to watch), the narration under it
    <gfx python> tools/assemble.py sheets    contact sheets (a frame every 2 s; frame by frame around every cut) and the checks
    <gfx python> tools/assemble.py all       time, render, join, review, sheets
    options: --cut design/edit/test_cut.json (default design/edit/cut.json), --only id,id, --force, --jobs 1|2, --silent,
             --audio out/audio/<mix>.m4a (join/review: a finished mix in place of the bare narration)

A ported, smaller copy of the last film's tools/assemble.py (../prize-that-became-a-prison): the same anchor language
and the same cache, BT.709 and frame-exact rules, without that film's special cases. tools/README.md has the cut's fields.

The voice clock. The narration is the cut's "voice": a lines file, one entry per line (chapter, index or id, text, file,
duration, pause_after), the takes beside it (V2: "voice": "audio/vo/scratch/v2/lines.json"). With "timing" as well
(V2: "audio/vo/timing_v2.json", entries id, dur, pause_after) the clock takes that file's durations and pauses and the
takes still come from the voice file's folder; a duration that differs from the lines file's is reported. A cut that
names no voice is timed on V1's audio/vo/scratch/lines.json, as before. The cut names its lines ("lines": ["01.01", ...]
or {"from": "01.01", "to": "01.04"}); each line starts where the one before it ended: its speech, then its pause. "holds": {"01.03": 1.5} adds a silence of 1.5 s after
a line's pause (anchor "01.03h"); "head" is silence before the first line. A shot starts at an anchor:

    "03.02"          the start of line 03.02
    "03.02@0.45"     45 % of the way through its speech (negative: back into the pause before it)
    "03.02$"         the end of its speech;   any of them + or - seconds: "03.02$-0.2", "03.02+1.3"

A shot without "at" shares the time between its anchored neighbours (by its weight "w"); each shot ends where the next
starts; cut points are whole frames. The film ends at the last line's pause (or its hold), plus "tail" seconds.

Shot kinds (each renders at 1920x1080, 24 fps, every frame converted to BT.709 by a named matrix):
  plate   a Blender frame, out/stages/<stage>/color_<cam>.png, else frames/raw/<stage>/<cam>.png, else out/stages/<stage>/final_<cam>.png (or "file"); always the
          raw frame, graded here with scenes/shoot.py's GRADE and fresh grain on every frame. A slow move at constant
          speed: "move": {"push": 3, "drift": -2, "tilt": 1} in percent over the shot (push > 0 in, < 0 out; drift > 0
          right; tilt > 0 up); the framing zoom is raised just enough that no edge is ever pulled into frame.
          A real camera move instead: "move": {"cam": {"arc": 5, "dolly": 8, "hold": [0.4, 0.6]}} films the picture from
          moving places in its own set, with the set's own depth (tools/dolly.py, scenes/depth.py). While the depth file
          is missing, "push" (default 3) stands in.
          Light that changes in the shot: "play" (a list of pictures of the same frame with a time each, a numbered row of
          them, or one picture and the lamps that pulse in it: play_of below). Air that moves in it: "air" (falling snow,
          dust, petals: tools/air.py). "shake": {"px": 3, "hz": 5}, a camera that rides in a car.
  screen  a plate with a canvas page (or an image) laid on its screen through final_<cam>.corners.json, following the move.
  page    a plate with a page (a PDF page or an image) laid on its sheet, phrase marks under lines ("marks").
  photo   a still with a slow push and the archive's light grade.
  gfx     a canvas page (gfx/<name>.html, window.draw(mode, t)) for the shot's length, over the dark ground.
  ground  the text system's dark ground.
Any shot carries "layers": story type (page "type": tools/type.html) and graphics with alpha (page "<gfx name>"), each
with its own in and out time; a layer whose offset is under a frame starts at 0; a layer that starts or ends inside a
shot enters and leaves on its own motion (type) or a short alpha fade (graphics), so nothing pops.
A shot whose frame, pins or page does not exist yet renders as a plain dark ground with nothing on it (EDL "missing").
A gfx shot's "needs" ([[file, or another file], ...]) names plates its page draws (split_frame's panels): if any is
missing the shot is missing too. A rough cut ("slates": true in the cut) shows each missing shot as a flat dark slate
with its shot id small in the top left corner: a work marker for the editor, never in a finished cut (once every shot
exists there is nothing to mark).
Nothing here draws a label, a black frame, a fade to black or a dissolve: every join is a straight cut.
"""
import argparse
import concurrent.futures as cf
import hashlib
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
LINES = ROOT / "audio/vo/scratch/lines.json"            # V1's narration: the clock of a cut that names no "voice"
FILM_DIR = ROOT / "out/film"
SHOTS = FILM_DIR / "shots"
TONES = ROOT / "design/edit/tones.json"      # shot id -> its one light (tools/tone.py)
CUT = ROOT / "design/edit/cut.json"
DEFAULT_PY = "/tmp/claude-0/-home-user-cines-engine/73593c7c-6dfc-5879-82bf-97979958b8ab/scratchpad/gfxenv/bin/python"
PY = os.environ.get("GFX_PY") or (DEFAULT_PY if os.path.exists(DEFAULT_PY) else sys.executable)
W, H, FPS = 1920, 1080, 24
RENDER_VERSION = 2                       # bump to invalidate every cached shot
DRAFT = os.environ.get("DRAFT") == "1"   # a quick look: the 3D camera at two thirds of the size
TO_YUV = "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
TAGS = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
ENC = ["-c:v", "libx264", "-crf", "18" if DRAFT else "12", "-preset", "veryfast", "-aq-mode", "3", "-pix_fmt", "yuv420p", "-threads", "2", *TAGS]
TYPE_PAGE = "tools/type.html"
RENDERER = "tools/page_render.js"


def paths(cut):
    name = cut.get("name", "cut")
    return {"name": name, "edl": ROOT / f"design/edit/EDL_{name}.json", "md": ROOT / f"design/edit/EDL_{name}.md",
            "film": FILM_DIR / f"{name}.mp4", "review": FILM_DIR / f"{name}_720p.mp4", "vo": FILM_DIR / f"{name}_vo.wav",
            "sheets": FILM_DIR / f"sheets_{name}"}


def run(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], cwd=kw.pop("cwd", ROOT), capture_output=True, text=True, **kw)
    if r.returncode:
        raise RuntimeError(f"failed: {' '.join(map(str, cmd))}\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
    return r.stdout


def node_env():
    nr = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    return dict(os.environ, NODE_PATH=nr)


def probe_frames(path):
    out = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
               "stream=nb_read_packets", "-of", "csv=p=0", path])
    return int(out.strip().split(",")[0])


def tc(sec):
    ms = int(round(sec * 1000)); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{m:d}:{s:02d}.{ms // 10:02d}"


def rel(p):
    p = Path(p)
    return str(p.relative_to(ROOT)) if p.is_absolute() and ROOT in p.parents else str(p)


def image_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] == b"\x89PNG\r\n\x1a\n":
        return list(struct.unpack(">II", head[16:24]))
    import cv2
    im = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    return [im.shape[1], im.shape[0]]


# ------------------------------------------------------------------------------------------------ the voice clock

def voice_paths(cut=None):
    """The narration files a cut is timed on: (lines file, timing file or None). See the module's docstring."""
    cut = cut or {}
    lp = (ROOT / cut["voice"]).resolve() if cut.get("voice") else LINES
    tp = (ROOT / cut["timing"]).resolve() if cut.get("timing") else None
    for p in (lp, tp):
        if p is not None and not p.exists():
            raise SystemExit(f"no narration file {rel(p)}")
    return lp, tp


def _entries(path):
    d = json.load(open(path))
    return d.get("lines", d) if isinstance(d, dict) else d


def _line_id(x):
    return x.get("id") or f"{int(str(x['chapter'])[:2]):02d}.{int(x['index']):02d}"


def load_lines(cut=None):
    """Every narration line: text, speech, pause and its take. A take not named in the lines file is looked for beside
    it as <chapter>_<index>.wav (01.04 -> 01_04.wav)."""
    lp, tp = voice_paths(cut)
    out = {}
    for x in _entries(lp):
        lid = _line_id(x)
        take = lp.parent / (x.get("file") or f"{lid.replace('.', '_')}.wav")
        out[lid] = {"id": lid, "text": x["text"], "speech": float(x.get("duration", x.get("dur", 0.0))),
                    "pause": float(x.get("pause_after", 0.45)), "file": rel(take) if take.exists() else None}
    if tp is not None:                                    # the timing file sets the clock; the takes stay the lines file's
        for x in _entries(tp):
            lid = _line_id(x)
            sp, pa = float(x.get("dur", x.get("duration", 0.0))), float(x.get("pause_after", 0.45))
            if lid not in out:
                take = lp.parent / f"{lid.replace('.', '_')}.wav"
                out[lid] = {"id": lid, "text": x.get("text", ""), "file": rel(take) if take.exists() else None}
            elif abs(out[lid]["speech"] - sp) > 0.01 or abs(out[lid]["pause"] - pa) > 0.01:
                print(f"NOTE line {lid}: {rel(tp)} gives {sp:.3f} s + {pa:.2f} s, {rel(lp)} {out[lid]['speech']:.3f} s + "
                      f"{out[lid]['pause']:.2f} s (the timing file is used)", file=sys.stderr)
            out[lid].update(speech=sp, pause=pa)
    return out


def cut_line_ids(cut, lines):
    sel = cut["lines"]
    ids = sorted(lines)
    if isinstance(sel, dict):
        return [i for i in ids if sel["from"] <= i <= sel["to"]]
    return list(sel)


def build_clock(cut):
    """Every line and hold with its start, speech and end on the film's clock, in order."""
    lines = load_lines(cut)
    holds = cut.get("holds", {})
    t, segs = float(cut.get("head", 0.0)), {}
    for lid in cut_line_ids(cut, lines):
        if lid not in lines:
            raise SystemExit(f"line {lid} is not in {rel(voice_paths(cut)[0])}")
        L = dict(lines[lid]); L["start"] = t; L["end"] = t + L["speech"] + L["pause"]
        segs[lid] = L; t = L["end"]
        if lid in holds:
            segs[lid + "h"] = {"id": lid + "h", "start": t, "speech": 0.0, "end": t + float(holds[lid]), "hold": float(holds[lid])}
            t += float(holds[lid])
    return segs, t + float(cut.get("tail", 0.0))


ANCHOR = re.compile(r"(\d\d\.[A-Za-z0-9_]+?)(?:@(-?[0-9.]+)|(\$))?([+-][0-9.]+)?$")


def anchor_time(a, segs):
    m = ANCHOR.match(str(a))
    if not m or m.group(1) not in segs:
        raise ValueError(f"bad anchor {a!r}")
    s = segs[m.group(1)]
    span = s["speech"] or (s["end"] - s["start"])
    t = s["start"]
    if m.group(2):
        t += float(m.group(2)) * span
    elif m.group(3):
        t += span
    if m.group(4):
        t += float(m.group(4))
    return max(0.0, t)


# ------------------------------------------------------------------------------------------------ sources

def stand_in(p):
    """A cut made while the last pictures are still rendering (PREVIEWS=1 in the environment): for a missing
    out/stages/<stage>/color_<cam>[_graded].png the newest small colour preview of that camera (c<n>_<cam>.png), enlarged to
    the frame, in out/preview/standin/<stage>/ with the stage's depth files beside it. A finished picture always comes first."""
    import re
    if os.environ.get("PREVIEWS") != "1" or p.exists() or "/out/stages/" not in str(p) or not p.name.startswith("color_"):
        return p
    import cv2
    tail = "_graded.png" if p.name.endswith("_graded.png") else ".png"
    cam = p.name.removeprefix("color_").removesuffix(tail)
    for name in (cam, re.sub(r"_(night|dawn)(_car\d)?$", "", cam)):
        found = sorted(p.parent.glob(f"c[0-9]_{name}{tail}"), key=lambda q: q.stat().st_mtime)
        if found:
            break
    else:
        return p
    d = ROOT / "out/preview/standin" / p.parent.name
    d.mkdir(parents=True, exist_ok=True)
    q = d / p.name
    if not q.exists() or q.stat().st_mtime < found[-1].stat().st_mtime:
        cv2.imwrite(str(q), cv2.resize(cv2.imread(str(found[-1])), (W, H), interpolation=cv2.INTER_LANCZOS4))
    for f in p.parent.glob(f"{cam}.*"):
        if f.name.startswith((f"{cam}.depth.", f"{cam}.back")) and not (d / f.name).exists():
            (d / f.name).symlink_to(f)
    return q


def plate_image(s):
    """The raw frame of a plate shot: "file", out/stages/<stage>/color_<cam>.png (the full-colour render, 22 Dec 2026),
    frames/raw/<stage>/<cam>.png, or the older out/stages/<stage>/final_<cam>.png."""
    if s.get("file"):
        p = stand_in((ROOT / s["file"]).resolve())
        return p if p.exists() else None
    stage, cam = s["plate"].split("/")
    for p in (stand_in(ROOT / f"out/stages/{stage}/color_{cam}.png"), ROOT / f"frames/raw/{stage}/{cam}.png", ROOT / f"out/stages/{stage}/final_{cam}.png"):
        if p.exists():
            return p
    return None


def pins_file(s, img):
    if s.get("corners"):
        p = (ROOT / s["corners"]).resolve()
        return p if p.exists() else None
    stem = img.with_suffix("")
    for p in (Path(str(stem) + ".corners.json"), img.parent / f"final_{img.stem}.corners.json"):
        if p.exists():
            return p
    if "plate" in s:                       # a raw frame published apart from its final: the pins beside the final
        stage, cam = s["plate"].split("/")
        for name in ("color", "final"):
            p = ROOT / f"out/stages/{stage}/{name}_{cam}.corners.json"
            if p.exists():
                return p
    return None


def plan_move(move, n, size, c=(0.5, 0.5), zb=1.0):
    """A slow move at constant speed: the zoom in log space, the centre on a straight line, both ends clamped so the
    window never leaves the plate (the region the centre may take grows with the zoom, so the straight path between two
    allowed ends stays allowed). Returns zoom [z0, z1] and the centre's ends c0, c1 as plate fractions."""
    pw, ph = size
    base = max(W / pw, H / ph)
    push = float(move.get("push", 0.0)) / 100
    dx, dy = float(move.get("drift", 0.0)) / 100, -float(move.get("tilt", 0.0)) / 100
    fx = lambda z: W / (base * z * pw)                 # the window's width and height as plate fractions
    fy = lambda z: H / (base * z * ph)
    zmin = max(1.0, zb, fx(1.0) * (1 + abs(dx)) * 1.004, fy(1.0) * (1 + abs(dy)) * 1.004)
    z0, z1 = (zmin, zmin * (1 + push)) if push >= 0 else (zmin * (1 - push), zmin)
    tx, ty = dx * fx(z0), dy * fy(z0)
    def end0(cc, t, h0, h1):
        lo, hi = max(h0, h1 - t), min(1 - h0, 1 - h1 - t)
        return min(max(cc - t / 2, lo), hi) if lo <= hi else 0.5 - t / 2
    cx0 = end0(c[0], tx, fx(z0) / 2, fx(z1) / 2)
    cy0 = end0(c[1], ty, fy(z0) / 2, fy(z1) / 2)
    return {"zoom": [round(z0, 5), round(z1, 5)], "c0": [round(cx0, 5), round(cy0, 5)],
            "c1": [round(cx0 + tx, 5), round(cy0 + ty, 5)], "size": [pw, ph]}


def move_of(s):
    m = s.get("move", {"push": 3})
    return m if isinstance(m, dict) else {"push": 3}


def dark(reason):
    return {"kind": "ground", "seed": 1, "drift": [16, -6], "zoom": [1.0, 1.02], "missing": reason}


def depth_file(img):
    """The depth of a picture out/stages/<stage>/color_<cam>.png: <cam>.depth.json (scenes/depth.py) beside it
    (color_<cam>_blank.png, a screen set back to white for a texture, is the same place)."""
    p = ROOT / img
    d = p.parent / f"{p.stem.removeprefix('color_').removesuffix('_graded').removesuffix('_blank')}.depth.json"
    return d if d.exists() else None


def camera_table():
    """design/edit/moves.json: "stage/camera" -> the real camera move of every shot on that picture (tools/dolly.py), or
    "shot id" -> that shot's own move. The second renders behind near things (scenes/depth.py --moves) are made for the
    picture's move: a shot's own one may go the other way or less far, never further."""
    f = ROOT / "design/edit/moves.json"
    return json.loads(f.read_text()) if f.exists() else {}


def reveal_of(s, segs, start, warnings):
    """A second render of the same frame with something added (words built in the set, a lamp turned on), shown on the spoken
    word. "reveal": {"file", "at": anchor | "t0": s, "dur", "wipe": false for a plain change of light}; or "parts": a list of
    {"box": [x0, y0, x1, y1] of the frame, "at" | "t0", "dur", "tilt": how much lower its rows lie at the right border,
    "soft": width of its edge}, so one picture brings its words one by one.
    "instead": true drops the shot's flat type as soon as the picture exists."""
    r = s["reveal"]
    f = ROOT / r["file"]
    if not f.exists():
        f = stand_in(f.with_name(f.name.replace("_graded.png", ".png")))
    if not f.exists():
        warnings.append(f"{s['id']}: no word picture {r['file']} yet (the plain plate stands in)")
        return None
    raw = f.with_name(f.name.replace("_graded.png", ".png"))      # both pictures raw: the grade comes once, after the change
    f = raw if raw.exists() else f
    when = lambda p: anchor_time(p["at"], segs) - start if "at" in p else float(p.get("t0", 0.3))
    return {"image": rel(f), "parts": [{"box": p.get("box", [0, 0, 1, 1]), "t0": round(max(0.0, when(p)), 4), "wipe": p.get("wipe", r.get("wipe", True)),
                                        "dur": float(p.get("dur", r.get("dur", 0.7))), **{k: p[k] for k in ("tilt", "soft") if k in p}} for p in r.get("parts", [r])]}


def play_of(s, segs, start):
    """Pictures of one frame whose light differs, mixed over the shot. "play" is one of
      [{"file", "at": anchor | "t0": seconds}, ...]            each picture stands at its time, between two of them they mix
      {"files": "out/..._s%02d.png", "n": 14, "t0": 0, "t1": 2.2, "loop": 1.2}     a numbered row, evenly spaced; "loop": it runs again
      {"base": file, "pulse": [{"file", "every": 1.1, "first": 0.2, "up": .08, "len": .1, "down": .3}, ...]}    lamps that turn
    Returns (what is needed for drawing, the files that are missing)."""
    p = s["play"]
    when = lambda q: anchor_time(q["at"], segs) - start if "at" in q else float(q.get("t0", 0.0))
    if isinstance(p, dict) and "base" in p:
        out = {"base": p["base"], "pulse": [{**{k: float(q[k]) for k in ("every", "first", "up", "len", "down", "gain") if k in q}, "image": q["file"]} for q in p["pulse"]]}
        files = [p["base"], *[q["image"] for q in out["pulse"]]]
    else:
        if isinstance(p, dict):
            t0, t1, m = float(p.get("t0", 0.0)), float(p["t1"]), int(p["n"])
            keys = [[round(t0 + (t1 - t0) * i / max(1, m - 1), 4), p["files"] % i] for i in range(m)]
            out = {"keys": keys, **({"loop": float(p["loop"])} if p.get("loop") else {})}
        else:
            out = {"keys": sorted([round(when(q), 4), q["file"]] for q in p)}
        files = [f for _, f in out["keys"]]
    return out, [f for f in dict.fromkeys(files) if not (ROOT / f).exists()]


def resolve_source(s, n, warnings, segs=None, start=0.0):
    """What a shot shows, with its one light from design/edit/tones.json (tools/tone.py) where it has an entry."""
    src = source_of(s, n, warnings, segs, start)
    light = json.load(open(TONES)).get(s["id"]) if TONES.exists() else None
    if light and "missing" not in src and "slate" not in src:
        src["tone"] = light
    return src


def source_of(s, n, warnings, segs=None, start=0.0):
    kind = s.get("kind", "plate")
    if kind in ("plate", "screen", "page"):
        play = None
        if s.get("play") and kind == "plate":                 # the pictures stand in place of the plate; its name still finds the depth and the move
            play, gone = play_of(s, segs, start)
            if gone:
                warnings.append(f"{s['id']}: {len(gone)} light state(s) not there yet ({gone[0]}): the plain plate stands in")
                play = None
        img = ROOT / (play.get("base") or play["keys"][0][1]) if play else plate_image(s)
        if img is None:
            return dark(f"no frame for {s.get('plate') or s.get('file')}")
        mv = plan_move(move_of(s), n, image_size(img), s.get("c", [0.5, 0.5]), s.get("z", 1.0))
        src = {"kind": kind, "image": rel(img), "move": move_of(s), **mv}
        table = camera_table()
        cam = move_of(s).get("cam", table.get(s["id"], table.get(s.get("plate"))))      # "cam": false keeps a shot flat
        far = depth_file(img)
        if play and "/" in s.get("plate", ""):
            named = ROOT / f"out/stages/{s['plate']}.depth.json"
            far = named if named.exists() else far
        if play:
            src["play"] = play
        if s.get("shake"):
            src["shake"] = s["shake"]
        if s.get("air"):
            src["air"] = s["air"]
            if far:
                src["air_depth"] = rel(far)
        if cam:
            if far:
                src["cam"], src["depth"] = cam, rel(far)
            else:
                warnings.append(f"{s['id']}: no depth for {rel(img)} yet (a flat push stands in)")
        if kind == "plate":
            if s.get("flyer"):
                if all((ROOT / s["flyer"][k]).exists() for k in ("on", "off")):
                    src["flyer"] = s["flyer"]
                else:
                    warnings.append(f"{s['id']}: {s['flyer']['on']} is not there yet (the picture stands in without it)")
            rv = reveal_of(s, segs, start, warnings) if s.get("reveal") else None
            return {**src, "reveal": rv} if rv else src
        pf = pins_file(s, img)
        if pf is None:
            return dark(f"no corner pins beside {rel(img)}")
        src["pins"] = rel(pf)
        if s.get("which") is not None:
            src["which"] = s["which"]
        tex = dict(s.get("tex", {}))
        if "gfx" in tex:
            page = ROOT / f"gfx/{tex['gfx']}.html"
            if not page.exists():
                return dark(f"no graphic gfx/{tex['gfx']}.html")
            tex["page"] = rel(page)
        elif "image" in tex or "pdf" in tex:
            f = ROOT / (tex.get("image") or tex.get("pdf"))
            if not f.exists():
                return dark(f"no page {rel(f)}")
        else:
            return dark("a screen or page shot without a texture")
        src["tex"] = tex
        for k in ("marks", "soft", "tex_gain", "page_gain", "glow"):
            if k in s:
                src[k] = s[k]
        return src
    if kind == "photo":
        f = ROOT / s["photo"]
        if not f.exists():
            return dark(f"no photo {s['photo']}")
        mv = plan_move(move_of(s), n, image_size(f), s.get("c", [0.5, 0.5]), s.get("z", 1.0))
        return {"kind": "photo", "image": rel(f), "grade": s.get("grade", "archive"), "move": move_of(s), **mv}
    if kind == "gfx":
        page = ROOT / f"gfx/{s['gfx']}.html"
        if not page.exists():
            return dark(f"no graphic gfx/{s['gfx']}.html")
        for need in s.get("needs", []):                   # plates the page itself draws (split_frame's panels)
            alts = [need] if isinstance(need, str) else list(need)
            if not any((ROOT / f).exists() for f in alts):
                return dark(f"gfx/{s['gfx']}.html {s.get('mode', 'main')}: no frame {alts[-1]}")
        return {"kind": "gfx", "page": rel(page), "mode": s.get("mode", "main"), "in": s.get("in", 0.0),
                **({"plan": s["plan"]} if "plan" in s else {}), "seed": s.get("seed", 1), "drift": [16, -6], "zoom": [1.0, 1.02]}
    if kind == "clip":                                   # moving pictures made elsewhere: gfx3 renders, licensed film
        f = ROOT / s["clip"]
        if not f.exists():
            return dark(f"no clip {s['clip']}")
        return {"kind": "clip", "clip": rel(f), "in": float(s.get("in", 0.0)), "step": int(s.get("step", 1)),
                "look": s.get("look", "none")}
    if kind == "ground":
        return {"kind": "ground", "seed": s.get("seed", 1), "drift": s.get("drift", [24, -10]), "zoom": s.get("zoom", [1.0, 1.03])}
    raise SystemExit(f"{s['id']}: unknown kind {kind}")


def resolve_layers(s, segs, t0, dur, warnings):
    """Each layer's page, offset and length in the shot. Type layers get their exit time (`out`) in their parameters."""
    out = []
    fr = 1.0 / FPS
    for k, L in enumerate(s.get("layers", [])):
        a = anchor_time(L["at"], segs) - t0 if "at" in L else float(L.get("t0", 0.0))
        if a < fr:                                        # under a frame: from the head of the shot
            a = 0.0
        b = anchor_time(L["until"], segs) - t0 if "until" in L else (float(L["t1"]) if "t1" in L else dur)
        b = min(b, dur)
        if b - a < 0.4:
            warnings.append(f"{s['id']}: layer {k} lasts {b - a:.2f} s (dropped)")
            continue
        page = L.get("page", "type")
        d = {"page": TYPE_PAGE if page == "type" else f"gfx/{page}.html", "mode": L["mode"], "t0": round(a, 4),
             "secs": round(b - a, 4), "in": float(L.get("in", 0.0))}
        if not (ROOT / d["page"]).exists():
            warnings.append(f"{s['id']}: no page {d['page']} (layer dropped)")
            continue
        if page == "type":
            p = dict(L.get("params", {}))
            for k2, v in list(p.items()):                  # a parameter may be a time on the voice clock: {"at": anchor}
                if isinstance(v, dict) and "at" in v:
                    p[k2] = round(anchor_time(v["at"], segs) - t0 - a, 3)
            ends_inside = b < dur - fr
            # a type layer leaves on its own motion: inside the shot at its `until`, or (by default) finished 6 frames
            # before the cut, so the shot carries on clean; "hold": true keeps it to the cut
            if ends_inside or not L.get("hold"):
                # the exit takes 0.5 s (type.html): it must start no later than that before the layer ends, even when
                # the layer is short (a floor of 0.6 s used to leave a sub-1.1 s layer on screen at its end: a pop)
                p["out"] = round(max(0.05, (b - a) - (0.5 if ends_inside else 0.5 + 6 * fr)), 3)
            d["hash"] = "&".join(f"{k2}={str(v).replace('&', '%26').replace(' ', '%20')}" for k2, v in p.items())
        else:
            if "plan" in L:
                d["plan"] = L["plan"]
            leaves = b < dur - fr or not L.get("hold")      # like type: gone 6 frames before the cut unless it holds
            if b >= dur - fr and not L.get("hold"):
                d["secs"] = round(dur - 6 * fr - a, 4)
            d["fade"] = [0.25 if a > 0 else 0.0, 0.3 if leaves else 0.0]
        out.append(d)
    return out


def time_cmd(cut, P):
    segs, end = build_clock(cut)
    shots, warnings = cut["shots"], []
    starts = [anchor_time(s["at"], segs) if "at" in s else None for s in shots]
    if starts[0] is None or starts[0] > 0:
        starts[0] = 0.0
    bounds = starts + [end]
    i = 0
    while i < len(shots):                                 # share the time between anchored neighbours, by weight
        if bounds[i] is None:
            j = i
            while bounds[j] is None:
                j += 1
            a, b = bounds[i - 1], bounds[j]
            ws = [shots[k].get("w", 1.0) for k in range(i - 1, j)]
            acc = a
            for k in range(i, j):
                acc += (b - a) * ws[k - i] / sum(ws)
                bounds[k] = acc
            i = j
        i += 1
    f = [int(round(b * FPS)) for b in bounds]
    total = f[-1]
    edl_shots = []
    for k, s in enumerate(shots):
        n = f[k + 1] - f[k]
        if n <= 0:
            raise SystemExit(f"shot {s['id']} has no frames: check its anchor {s.get('at')}")
        if n < 12:
            warnings.append(f"{s['id']}: only {n} frames")
        t0, dur = f[k] / FPS, n / FPS
        src = resolve_source(s, n, warnings, segs, t0)
        if "missing" in src:
            if cut.get("slates"):                          # a rough cut: the slate carries the shot id (a work marker)
                src["slate"] = s["id"]
            warnings.append(f"{s['id']}: MISSING {src['missing']} ({'a dark slate with its id' if cut.get('slates') else 'a plain dark ground'})")
            layers = []
        else:
            built = "reveal" in src and s["reveal"].get("instead")      # the words stand in the set: no flat type over them
            layers = [] if built else resolve_layers(s, segs, t0, dur, warnings)
            if src["kind"] == "gfx":                       # the page itself is the shot's first layer, full length
                layers.insert(0, {"page": src["page"], "mode": src["mode"], "t0": 0.0, "secs": round(dur, 4), "in": src["in"],
                                  **({"plan": src["plan"]} if "plan" in src else {}), "fade": [0.0, 0.0]})
        cov = [v["id"] for v in segs.values() if "text" in v and min(v["start"] + v["speech"], t0 + dur) - max(v["start"], t0) > 0.12]
        e = {"id": s["id"], "start": round(t0, 4), "start_tc": tc(t0), "start_frame": f[k], "frames": n, "duration": round(dur, 4),
             "source": src, "layers": layers, "voice": cov}
        for key in ("note", "see", "line"):
            if key in s:
                e[key] = s[key]
        edl_shots.append(e)
    voice = [{"id": v["id"], "start": round(v["start"], 3), "speech": round(v["speech"], 3), "end": round(v["end"], 3),
              **({"text": v["text"], "file": v["file"]} if "text" in v else {"hold": v["hold"]})} for v in segs.values()]
    lp, tp = voice_paths(cut)
    edl = {"film": cut.get("film", "521 Days Missing"), "name": P["name"], "cut": rel(CUT), "fps": FPS, "size": [W, H],
           "total_frames": total, "duration": round(total / FPS, 3), "duration_tc": tc(total / FPS),
           "timing": f"measured narration, {rel(tp) + ' (the takes: ' + rel(lp) + ')' if tp else rel(lp)}",
           "shots": edl_shots, "voice": voice, "warnings": warnings}
    P["edl"].parent.mkdir(parents=True, exist_ok=True)
    P["edl"].write_text(json.dumps(edl, indent=1, ensure_ascii=False) + "\n")
    write_md(edl, P)
    print(f"EDL {rel(P['edl'])}: {len(edl_shots)} shots, {edl['duration_tc']} ({total} frames)")
    for e in edl_shots:
        print(f"  {e['id']:<10} {e['start_tc']:>8}  frame {e['start_frame']:>5}  {e['frames']:>4} f  {e['source']['kind']:<7}"
              f" {len(e['layers'])} layers  {', '.join(e['voice'])}")
    for w in warnings:
        print("  WARNING", w)
    return edl


def describe(src):
    k = src["kind"]
    if "missing" in src:
        return f"MISSING ({src['missing']}): {'dark slate with its id' if src.get('slate') else 'dark ground'}"
    if k in ("plate", "screen", "page", "photo"):
        mv = ", ".join(f"{a} {b:+g} %" for a, b in src["move"].items() if not isinstance(b, (dict, bool)))
        extra = f", {src['tex'].get('gfx') or src['tex'].get('image') or src['tex'].get('pdf')} on its pins" if k in ("screen", "page") else ""
        return f"{k} `{src['image']}`, {mv}, framed {src['zoom'][0]:.3f}-{src['zoom'][1]:.3f}x{extra}"
    if k == "clip":
        return f"clip `{src['clip']}` from {src['in']:.2f} s"
    if k == "gfx":
        return f"gfx `{src['page']}` mode {src['mode']}"
    return "the dark ground"


def write_md(edl, P):
    L = [f"# {edl['film']}: edit decision list `{edl['name']}`", "",
         f"Generated by `tools/assemble.py time --cut {edl['cut']}`; do not edit by hand. Machine-readable: `{rel(P['edl'])}`.", "",
         f"**Length {edl['duration_tc']}** ({edl['total_frames']} frames at {FPS} fps, {len(edl['shots'])} shots). Timing: "
         f"{edl['timing']}. Every join is a straight cut.", "",
         "| Shot | Starts | Frame | Frames | Picture | Layers | Voice |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for e in edl["shots"]:
        lay = "; ".join(f"`{Path(x['page']).stem}:{x['mode']}` {x['t0']:.2f}+{x['secs']:.2f} s" for x in e["layers"])
        L.append(f"| {e['id']} | {e['start_tc']} | {e['start_frame']} | {e['frames']} | {describe(e['source'])} | {lay} | {', '.join(e['voice'])} |")
    L += ["", "## Narration on the clock", "", "| Line | Starts | Speech | Ends |", "| --- | --- | --- | --- |"]
    L += [f"| {v['id']} | {tc(v['start'])} | {v['speech']:.2f} s | {tc(v['end'])} |" for v in edl["voice"]]
    if edl["warnings"]:
        L += ["", "## Warnings", ""] + [f"- {w}" for w in edl["warnings"]]
    P["md"].write_text("\n".join(L) + "\n")


# ------------------------------------------------------------------------------------------------ rendering

def grade_filter():
    src = (ROOT / "scenes/shoot.py").read_text()
    m = re.search(r'^GRADE = \((.*?)\)\s*(?:#.*)?$', src, re.S | re.M)
    return "".join(re.findall(r'"([^"]*)"', m.group(1))).replace("allf=u", "allf=t+u")   # grain fresh on every frame


def stamp(p):
    p = ROOT / p
    if not p.exists():
        return None
    st = p.stat()
    return [st.st_size, int(st.st_mtime)]


def shot_deps(e):
    src, deps = e["source"], set()
    for k in ("image", "pins", "clip", "depth"):
        if k in src:
            deps.add(src[k])
    if "cam" in src:
        deps.add("tools/dolly.py")
        for d in {src["depth"], *([rel(depth_file(ROOT / src["reveal"]["image"]))] if "reveal" in src and depth_file(ROOT / src["reveal"]["image"]) else [])}:
            back = d.removesuffix(".depth.json") + ".back.json"
            deps.update({d} | ({back} if (ROOT / back).exists() else set()))
    if "reveal" in src:
        deps.add(src["reveal"]["image"])
    if "flyer" in src:
        deps.update(src["flyer"][k] for k in ("on", "off"))
    if "play" in src:
        deps.update([src["play"]["base"], *[q["image"] for q in src["play"]["pulse"]]] if "base" in src["play"] else [f for _, f in src["play"]["keys"]])
    if "air" in src:
        deps.update({"tools/air.py"} | ({src["air_depth"]} if "air_depth" in src else set()))
    if "tex" in src:
        for k in ("page", "image", "pdf"):
            if k in src["tex"]:
                deps.add(src["tex"][k])
        deps.add("tools/composite.py")
    for L in e["layers"]:
        deps.add(L["page"])
    if e["layers"] or "tex" in src:
        deps.add(RENDERER)
    if src["kind"] in ("plate", "screen", "page"):
        deps.add("scenes/shoot.py")
    return sorted(deps)


def shot_hash(e):
    keep = {"source": e["source"], "layers": e["layers"], "frames": e["frames"], "v": RENDER_VERSION,
            "deps": {d: stamp(d) for d in shot_deps(e)}}
    if DRAFT:
        keep["draft"] = 1
    if e["source"]["kind"] in ("plate", "screen", "page"):
        keep["grade"] = grade_filter()
    return hashlib.sha1(json.dumps(keep, sort_keys=True).encode()).hexdigest()[:16]


def is_current(e):
    out, side = SHOTS / f"{e['id']}.mp4", SHOTS / f"{e['id']}.json"
    try:
        return out.exists() and json.load(open(side))["hash"] == shot_hash(e)
    except Exception:
        return False


def move_affine(src, i, n):
    """The plate-to-output affine of frame i (2x3): zoom in log space, the centre on its straight line."""
    import numpy as np
    pw, ph = src["size"]
    u = i / max(1, n - 1)
    z0, z1 = src["zoom"]
    z = z0 * (z1 / z0) ** u
    s = max(W / pw, H / ph) * z
    cx = src["c0"][0] + (src["c1"][0] - src["c0"][0]) * u
    cy = src["c0"][1] + (src["c1"][1] - src["c0"][1]) * u
    if "shake" in src:                                    # the camera rides in a car: small, uneven, never the same twice
        k, t = src["shake"], i / FPS
        a = lambda f, p: math.sin(6.2832 * f * t + p)
        cx += k.get("px", 3) / W * (0.5 * a(k.get("hz", 5) * 0.37, 1.0) + 0.3 * a(k.get("hz", 5) * 0.83, 2.1) + 0.2 * a(k.get("hz", 5) * 1.71, 0.4))
        cy += k.get("px", 3) / W * 1.5 * (0.45 * a(k.get("hz", 5) * 0.53, 0.2) + 0.35 * a(k.get("hz", 5) * 1.0, 1.3) + 0.2 * a(k.get("hz", 5) * 1.93, 3.0))
    hx, hy = W / (2 * s), H / (2 * s)                     # a safety net only: plan_move keeps the path inside
    x = min(max(cx * pw, hx), pw - hx); y = min(max(cy * ph, hy), ph - hy)
    return np.float64([[s, 0, W / 2 - s * x], [0, s, H / 2 - s * y]])


def read_rgb(path):
    import cv2
    return cv2.cvtColor(cv2.imread(str(ROOT / path), cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)


def reveal_masks(rv, h, w):
    """For each part: where it belongs (soft box) and how far along its own width every column lies."""
    import numpy as np
    ss = lambda a: (lambda k: k * k * (3 - 2 * k))(np.clip(a, 0, 1))
    xx, yy = np.linspace(0, 1, w, dtype=np.float32)[None, :, None], np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    out, rest = [], np.ones((h, w, 1), np.float32)
    for p in rv["parts"]:
        x0, y0, x1, y1 = p["box"]
        side = lambda d, open_: np.float32(1) if open_ else ss(d / p.get("soft", 0.02) + 0.5)
        row = yy - p.get("tilt", 0) * xx                  # a line of letters on a wall that runs away from the camera
        m = side(xx - x0, x0 <= 0) * side(x1 - xx, x1 >= 1) * side(row - y0, y0 <= 0) * side(y1 - row, y1 >= 1) * np.ones((h, w, 1), np.float32)
        m = np.minimum(m, rest)
        rest = rest - m
        out.append([m, np.clip((xx - x0) / max(1e-6, x1 - x0), 0, 1), p])
    out[0][0] = out[0][0] + rest                          # what no box claims comes with the first part
    return out


def reveal_k(rv, parts, t):
    """How far the second picture is in at time t, for every place of the frame (over 1 where the edge of light passes)."""
    import numpy as np
    k = 0.0
    for m, x, p in parts:
        u = np.clip((t - p["t0"]) / p["dur"], 0, 1)
        if p["wipe"]:
            u = u * (2 - u) if u < 1 else 1.0             # quick in, soft landing
            q = np.clip((u * 1.36 - x) / 0.36, 0, 1)
            k = k + m * q * q * (3 - 2 * q) * (1 + 0.8 * np.exp(-(((u * 1.36 - x) - 0.30) / 0.12) ** 2) * (1 - u))
        else:
            k = k + m * (u * u * (3 - 2 * u))
    return k


def cam_frames(src, n):
    """A real camera through the finished picture (tools/dolly.py); a reveal's second picture is filmed by the same camera."""
    import cv2
    import numpy as np
    sys.path.insert(0, str(TOOLS))
    import dolly
    from match_back import match                              # what the move uncovers has the light of the picture it is seen in
    d = Path(ROOT / src["depth"])
    cam = d.name.removesuffix(".depth.json")
    bare, rv, two = read_rgb(src["image"]), src.get("reveal"), None
    z, meta = dolly.load(d.parent, cam)
    small = (lambda a: a[np.ix_(*[(np.arange(k * 2 // 3) * 1.5 + 0.75).astype(int) for k in a.shape[:2]])]) if DRAFT else (lambda a: a)
    less = (lambda a: cv2.resize(a, (W * 2 // 3, H * 2 // 3), interpolation=cv2.INTER_AREA)) if DRAFT else (lambda a: a)
    shown = (lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC)) if DRAFT else (lambda a: a)
    behind = dolly.back(d.parent, cam, z, src["cam"])
    behind = behind and (less(behind[0]), small(behind[1]), small(behind[2]))
    bare, z = less(bare), small(z)
    one = dolly.Dolly(bare, z, meta, src["cam"], back=match(bare, z, behind))
    if rv:
        d2, img = depth_file(ROOT / rv["image"]), less(read_rgb(rv["image"]))
        if d2:                                                # what is added stands in the set: it has a depth of its own, and hides the plain picture
            z2, meta2 = dolly.load(d2.parent, d2.name.removesuffix(".depth.json"))
            own = dolly.back(d2.parent, d2.name.removesuffix(".depth.json"), z2, src["cam"])            # second renders in the light of the second picture
            z2 = small(z2)
            lent = dolly.beyond(z2, bare, z, behind) if not own else None
            two = dolly.Dolly(img, z2, meta2, src["cam"], gl=one.c, first=one, back=match(img, z2, (less(own[0]), small(own[1]), small(own[2]))) if own
                              else match(img, z2, lent) if (lent[2] > 0).any() else match(img, z, behind))   # nothing stands in front of the plain picture: nothing to lend
        else:
            two = dolly.Dolly(img, z, meta, src["cam"], gl=one.c, first=one, back=match(img, z, behind))
        parts = reveal_masks(rv, 270, 480)
        ends = [(p["t0"], p["t0"] + p["dur"]) for _, _, p in parts]
    for i in range(n):
        t, u = i / FPS, i / max(1, n - 1)
        if not rv or t <= min(a for a, _ in ends):
            yield shown(one.frame(u)).tobytes()
        elif t >= max(b for _, b in ends):
            yield shown(two.frame(u)).tobytes()
        else:
            k = np.broadcast_to(np.asarray(reveal_k(rv, parts, t), np.float32), (270, 480, 1))
            a, b = one.frame(u).astype(np.float32), two.frame(u).astype(np.float32)
            yield shown((a + (b - a) * two.map(u, k) + 0.5).clip(0, 255).astype(np.uint8)).tobytes()


def flyer_frames(src, n, frames):
    """Something that flies through the picture (a drone): its own render on nothing (straight alpha, not graded), laid over
    every frame on a path of its own. "on"/"off": with and without its light; "blink": seconds {every, first, len, fade};
    "path": [[u, dx, dy, size, roll], ...] from where it was rendered (pixels of the finished frame, degrees)."""
    import cv2
    import numpy as np
    from scipy.interpolate import PchipInterpolator
    f, b = src["flyer"], src["flyer"]["blink"]
    def load(name):
        a = cv2.imread(str(ROOT / f[name]), cv2.IMREAD_UNCHANGED).astype(np.float32)[..., [2, 1, 0, 3]] / 255
        a[..., :3] *= a[..., 3:]
        return a if a.shape[1] == W else cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)
    on, off = load("on"), load("off")
    ys, xs = np.where(np.maximum(on[..., 3], off[..., 3]) > 0.002)
    x0, y0, x1, y1 = max(0, xs.min() - 3), max(0, ys.min() - 3), min(W, xs.max() + 4), min(H, ys.max() + 4)
    on, off, c = on[y0:y1, x0:x1], off[y0:y1, x0:x1], ((x0 + x1) / 2, (y0 + y1) / 2)
    path = np.float64(f["path"])
    at = PchipInterpolator(path[:, 0], path[:, 1:]) if len(path) > 1 else lambda u: path[0, 1:]
    for i, raw in enumerate(frames):
        t = i / FPS
        dx, dy, size, roll = at(i / max(1, n - 1))
        dx += 1.6 * math.sin(2 * math.pi * 0.31 * t + 1.0)       # it hangs in the air, not on a rail
        dy += 2.4 * math.sin(2 * math.pi * 0.47 * t) + 0.9 * math.sin(2 * math.pi * 1.13 * t + 0.6)
        roll += 0.5 * math.sin(2 * math.pi * 0.31 * t + 2.2)
        s = (t - b["first"]) % b["every"] if t >= b["first"] else 1e9
        k = 1.0 if s < b["len"] else math.exp(-(s - b["len"]) / b["fade"])
        img = off + (on - off) * k if k > 0.004 else off
        M = cv2.getRotationMatrix2D((c[0] - x0, c[1] - y0), -roll, size) + np.float64([[0, 0, x0 + dx], [0, 0, y0 + dy]])
        small = size < 0.98                                       # drawn smaller: averaged first, so the thin arms do not flicker
        lay = cv2.warpAffine(cv2.GaussianBlur(img, (0, 0), 0.42 * math.sqrt(1 / size ** 2 - 1)) if small else img, M, (W, H), flags=cv2.INTER_LINEAR)
        under = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)
        yield (under * (1 - lay[..., 3:]) + lay[..., :3] * 255 + 0.5).clip(0, 255).astype(np.uint8).tobytes()


def play_shares(p, t):
    """The light at time t: {picture: share}; the shares add up to 1."""
    ss = lambda x: (lambda k: k * k * (3 - 2 * k))(min(1.0, max(0.0, x)))
    if "base" in p:
        out = {}
        for q in p["pulse"]:
            s = (t - q.get("first", 0.0)) % q["every"] if t >= q.get("first", 0.0) else 1e9
            up, hold, down = q.get("up", 0.08), q.get("len", 0.1), q.get("down", 0.3)
            k = q.get("gain", 1.0) * (ss(s / up) if s < up else 1.0 if s < up + hold else 1 - ss((s - up - hold) / down))
            if k > 0.004:
                out[q["image"]] = out.get(q["image"], 0.0) + k
        rest = 1 - sum(out.values())
        return {p["base"]: rest, **out} if abs(rest) > 0.004 else out
    keys = p["keys"]
    if p.get("loop"):
        t = t % p["loop"]
    if t <= keys[0][0]:
        return {keys[0][1]: 1.0}
    for (a, f), (b, g) in zip(keys, keys[1:]):
        if t < b:
            k = (t - a) / max(1e-6, b - a)
            return {f: 1.0} if f == g or k < 0.004 else {f: 1 - k, g: k} if k < 0.996 else {g: 1.0}
    return {keys[-1][1]: 1.0}


def lit_frames(src, n):
    """A place whose light changes while it is filmed (an evening that goes by, a lamp switched off, a beacon): pictures of the same
    frame, each filmed by the shot's own camera, mixed as light adds up (linear, not as the picture's numbers)."""
    import cv2
    import numpy as np
    shares = [play_shares(src["play"], i / FPS) for i in range(n)]
    last = {}
    for i, w in enumerate(shares):
        last.update({f: i for f in w})
    lin = np.float32([(x / 255) ** 2.2 for x in range(256)])
    back = (np.linspace(0, 1, 4097) ** (1 / 2.2) * 255 + 0.5).astype(np.uint8)
    have, one, shown = {}, None, (lambda a: a)
    if "cam" in src:
        sys.path.insert(0, str(TOOLS))
        import dolly
        from match_back import match
        d = Path(ROOT / src["depth"])
        cam = d.name.removesuffix(".depth.json")
        z, meta = dolly.load(d.parent, cam)
        small = (lambda a: a[np.ix_(*[(np.arange(k * 2 // 3) * 1.5 + 0.75).astype(int) for k in a.shape[:2]])]) if DRAFT else (lambda a: a)
        less = (lambda a: cv2.resize(a, (W * 2 // 3, H * 2 // 3), interpolation=cv2.INTER_AREA)) if DRAFT else (lambda a: a)
        shown = (lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC)) if DRAFT else shown
        behind = dolly.back(d.parent, cam, z, src["cam"])
        behind = behind and (less(behind[0]), small(behind[1]), small(behind[2]))
        whole, z = z, small(z)

        def seen(f):                                          # a light state with second renders of its own shows them in its own light
            q = depth_file(ROOT / f)
            c = q and q.name.removesuffix(".depth.json")
            b = dolly.back(q.parent, c, whole, src["cam"]) if q and c != cam and (q.parent / f"{c}.back.json").exists() else None
            return (less(b[0]), small(b[1]), small(b[2])) if b else behind
    for i, w in enumerate(shares):
        for f in w:
            if f in have:
                continue
            if "cam" in src:
                pic = less(read_rgb(f))
                have[f] = dolly.Dolly(pic, z, meta, src["cam"], gl=one and one.c, first=one, back=match(pic, z, seen(f)))
                if one is None:
                    one = have[f]
                    one.c.gc_mode = "auto"                # a state that is over gives its memory back
            else:
                have[f] = read_rgb(f)
        u = i / max(1, n - 1)
        take = (lambda f: shown(have[f].frame(u))) if "cam" in src else \
            (lambda f: cv2.warpAffine(have[f], move_affine(src, i, n), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE))
        if len(w) == 1:
            yield take(next(iter(w))).tobytes()
        else:
            acc = sum(k * lin[take(f)] for f, k in w.items())
            yield back[(np.clip(acc, 0, 1) * 4096 + 0.5).astype(np.int32)].tobytes()
        for f in [f for f in have if last[f] <= i]:
            del have[f]


def plate_frames(src, n):
    frames = lit_frames(src, n) if "play" in src else cam_frames(src, n) if "cam" in src else flat_frames(src, n)
    if "flyer" in src:
        frames = flyer_frames(src, n, frames)
    if "air" in src:
        sys.path.insert(0, str(TOOLS))
        import air
        frames = air.frames({**src, "depth": src.get("air_depth")}, n, frames, W, H, ROOT)
    yield from frames


def flat_frames(src, n):
    import cv2
    import numpy as np
    img, rv = read_rgb(src["image"]), src.get("reveal")
    if rv:
        one, two = img, read_rgb(rv["image"])
        if one.shape != two.shape:
            two = cv2.resize(two, one.shape[1::-1], interpolation=cv2.INTER_AREA)
        add, parts = two.astype(np.float32) - one, reveal_masks(rv, *one.shape[:2])
        ends = [(p["t0"], p["t0"] + p["dur"]) for _, _, p in parts]
    for i in range(n):
        t = i / FPS
        if rv and t <= min(a for a, _ in ends):
            img = one
        elif rv and t >= max(b for _, b in ends):
            img = two
        elif rv:                                          # a soft edge of light goes across, left to right, brightest where it passes
            img = (one + add * reveal_k(rv, parts, t) + 0.5).clip(0, 255).astype(np.uint8)
        yield cv2.warpAffine(img, move_affine(src, i, n), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).tobytes()


_VIG = {}


def media_grade(img, grade):
    """The archive's light grade (real photographs): saturation 0.78, the shadows a little cooler, a soft vignette."""
    import numpy as np
    if grade == "none":
        return img
    x = img.astype(np.float32) / 255.0
    lum = x @ np.float32([0.2126, 0.7152, 0.0722])
    x = lum[..., None] + (x - lum[..., None]) * 0.78
    x = (x - 0.5) * 1.04 + 0.5
    x += np.clip(1.0 - lum / 0.5, 0, 1)[..., None] * np.float32([-0.012, 0.0, 0.022])
    if "v" not in _VIG:
        yy, xx = np.ogrid[:H, :W]
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / np.sqrt(2)
        _VIG["v"] = (1.0 - 0.28 * np.clip((r - 0.35) / 0.65, 0, 1) ** 1.6)[..., None].astype(np.float32)
    return (np.clip(x * _VIG["v"], 0, 1) * 255 + 0.5).astype(np.uint8)


def photo_frames(src, n):
    import numpy as np
    for fr in plate_frames(src, n):
        yield media_grade(np.frombuffer(fr, np.uint8).reshape(H, W, 3), src["grade"]).tobytes()


def ground_frames(src, n):
    """The text system's dark ground: near black, slow mottling under a lamp, fibre, drifting."""
    import cv2
    import numpy as np
    rs = np.random.RandomState(src["seed"])
    GW, GH = 2300, 1400
    g = np.full((GH, GW, 3), (7, 8, 10), np.float32)
    yy, xx = np.mgrid[0:GH, 0:GW].astype(np.float32)
    for _ in range(40):
        x, y, rad, a = rs.rand() * GW, rs.rand() * GH, 140 + rs.rand() * 560, 0.012 + rs.rand() * 0.03
        g += np.exp(-(((xx - x) ** 2 + (yy - y) ** 2) / (2 * (rad / 2) ** 2)))[..., None] * np.float32([150, 170, 190]) * a
    g += (rs.rand(GH, GW, 1).astype(np.float32) - 0.5) * 6
    g = np.clip(g, 0, 255).astype(np.uint8)
    (dx, dy), (z0, z1) = src["drift"], src["zoom"]
    for i in range(n):
        u = i / max(1, n - 1)
        s = z0 * (z1 / z0) ** u * max(W / (GW - 2 * abs(dx) - 40), H / (GH - 2 * abs(dy) - 40))
        cx, cy = GW / 2 + dx * (u - 0.5), GH / 2 + dy * (u - 0.5)
        yield cv2.warpAffine(g, np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]]), (W, H),
                             flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).tobytes()


def clip_frames(src, n):
    """A moving picture from a file, frame for frame. `step` source frames make one film frame (a 60 fps film at step 2
    plays even and a little slowed, with the two source moments averaged into one natural shutter)."""
    import numpy as np
    k = src["step"]
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{src['in']:.4f}", "-i", str(ROOT / src["clip"]), "-frames:v", str(n * k), "-vf",
                          f"scale={W}:{H}:flags=lanczos:in_color_matrix=bt709,format=rgb24", "-fps_mode", "passthrough", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    size, last = W * H * 3, None
    for _ in range(n):
        got = [b for b in (p.stdout.read(size) for _ in range(k)) if len(b) == size]
        if got:
            last = got[0] if len(got) == 1 else (np.mean([np.frombuffer(b, np.uint8) for b in got], 0) + .5).astype(np.uint8).tobytes()
        if last is None:
            raise RuntimeError(f"no picture in {src['clip']}")
        yield last
    p.stdout.close(); p.wait()


def slate_frames(src, n):
    """A rough cut's stand-in for a missing shot: a flat dark slate, the shot id small in the top left corner (a work
    marker for the editor; the assembler's only text, and only in a cut that asks for slates)."""
    import cv2
    import numpy as np
    img = np.full((H, W, 3), (12, 13, 16), np.uint8)
    cv2.putText(img, str(src["slate"]), (44, 62), cv2.FONT_HERSHEY_SIMPLEX, 0.82, (118, 124, 132), 1, cv2.LINE_AA)
    fr = img.tobytes()
    for _ in range(n):
        yield fr


def render_page(page, mode, t0, secs, out, hash_=None, plan=None, work=None):
    c = ["node", RENDERER, page, "seq", mode, f"{t0:.4f}", f"{t0 + secs:.4f}", out, "--fps", str(FPS)]
    if hash_:
        c += ["--hash", hash_]
    if plan is not None:
        pj = Path(work) / (Path(out).stem + ".plan.json")
        pj.write_text(json.dumps(plan))
        c += ["--plan", pj]
    run(c, env=node_env())


def composite_frames(src, n, work):
    sys.path.insert(0, str(TOOLS))
    import composite as C
    import numpy as np
    plate = read_rgb(src["image"])
    ph, pw = plate.shape[:2]
    pins = C.load_pins(ROOT / src["pins"], pw, ph, src.get("which"))
    tex = page = None
    T = src["tex"]
    if "page" in T:                                       # a canvas page, rendered for the shot's length
        mov = Path(work) / "tex.mov"
        render_page(T["page"], T.get("mode", "screen"), float(T.get("in", 0.0)), n / FPS + 0.1, mov, plan=T.get("plan"), work=work)
        tex = C.Texture(str(mov))
    elif "pdf" in T:
        page = C.PdfPage(str(ROOT / T["pdf"]), T.get("n", 1), T.get("dpi", 300))
    elif src["kind"] == "screen":
        tex = C.Texture(str(ROOT / T["image"]))
    else:
        page = C.ImagePage(str(ROOT / T["image"]))
    comp = C.Composite(plate, pins, src["kind"], tex=tex, page=page, marks=src.get("marks", []), soft=src.get("soft", []),
                       fps=FPS, tex_gain=src.get("tex_gain", 1.0), page_gain=src.get("page_gain", 1.6), glow=src.get("glow"))
    if "cam" in src:                                      # the real camera: the plate through tools/dolly.py, the texture on the same corners
        import cv2
        import dolly
        d = ROOT / src["depth"]
        cam = d.name.removesuffix(".depth.json")
        z, meta = dolly.load(d.parent, cam)
        film = dolly.Dolly(plate, z, meta, src["cam"], back=dolly.back(d.parent, cam, z, src["cam"]))
        far = dolly.flat(z, pins)
        for i in range(n):
            u = i / max(1, n - 1)
            comp.plate_lin = C.srgb_to_lin(film.frame(u).astype(np.float32) / 255.0)
            comp.H_pp = cv2.getPerspectiveTransform(comp.src_q, np.float32(film.points(u, pins, far))).astype(np.float64)
            yield comp.frame(i, np.eye(2, 3)).tobytes()
        return
    for i in range(n):
        yield comp.frame(i, move_affine(src, i, n)).tobytes()


def overlay_chain(layers, fc, last, ins, work):
    for i, L in enumerate(layers):
        mov = Path(work) / f"layer{i}.mov"
        render_page(L["page"], L["mode"], L["in"], L["secs"], mov, hash_=L.get("hash"), plan=L.get("plan"), work=work)
        ins = ins + ["-i", str(mov)]
        fi, fo = L.get("fade", [0, 0])
        fd = (f"fade=t=in:st=0:d={fi:.3f}:alpha=1," if fi else "") + \
             (f"fade=t=out:st={max(0.0, L['secs'] - fo):.3f}:d={fo:.3f}:alpha=1," if fo else "")
        fc += (f"[{i + 1}:v]format=rgba,setpts=PTS-STARTPTS,{fd}tpad=start_duration={L['t0']:.4f}:color=0x00000000[t{i}];"
               f"{last}[t{i}]overlay=eof_action=pass:format=auto[o{i}];")
        last = f"[o{i}]"
    return fc, last, ins


def render_shot(e):
    import cv2
    cv2.setNumThreads(2)
    SHOTS.mkdir(parents=True, exist_ok=True)
    (FILM_DIR / "tmp").mkdir(parents=True, exist_ok=True)
    out, side = SHOTS / f"{e['id']}.mp4", SHOTS / f"{e['id']}.json"
    h = shot_hash(e)
    work = Path(tempfile.mkdtemp(prefix=f"shot-{e['id']}-", dir=FILM_DIR / "tmp"))
    tmp = work / "shot.mp4"
    src, n = e["source"], e["frames"]
    try:
        ins = ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
        if src.get("slate"):
            first = "[0:v]format=rgb24[g];"                 # a rough cut's slate: flat, no grain
        elif src["kind"] in ("plate", "screen", "page"):
            first = f"[0:v]{grade_filter()}[g];"            # scenes/shoot.py GRADE, its grain fresh every frame, in RGB
        elif src["kind"] == "clip":
            first = {"none": "[0:v]format=rgb24[g];", "film": "[0:v]eq=saturation=0.94:gamma=0.97,format=rgb24,vignette=angle=PI/6.5,noise=alls=4:allf=t+u[g];"}[src["look"]]
        else:
            first = "[0:v]format=rgb24,noise=alls=5:allf=t+u[g];"
        fc, last, ins = overlay_chain(e["layers"], first, "[g]", ins, work)
        fc += f"{last}{TO_YUV}[v]"                          # the one named BT.709 conversion, after the layers
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[v]", "-frames:v", str(n),
                               "-r", str(FPS), *ENC, str(tmp)], stdin=subprocess.PIPE, cwd=ROOT)
        gen = slate_frames if src.get("slate") else \
            {"plate": plate_frames, "photo": photo_frames, "ground": ground_frames, "gfx": ground_frames, "clip": clip_frames}.get(src["kind"])
        frames = gen(src, n) if gen else composite_frames(src, n, work)
        if "tone" in src:                                 # one light for the whole picture, before the film grade
            sys.path.insert(0, str(TOOLS))
            import tone
            frames = tone.frames(src["tone"], n, frames, W, H, FPS, ROOT / src["clip"] if "clip" in src else None, src.get("in", 0.0))
        for fr in frames:
            ff.stdin.write(fr)
        ff.stdin.close()
        if ff.wait():
            raise RuntimeError(f"{e['id']}: ffmpeg failed")
        got = probe_frames(tmp)
        if got != n:
            raise RuntimeError(f"{e['id']}: rendered {got} frames, the edit list has {n}")
        tmp.rename(out)
        side.write_text(json.dumps({"hash": h, "frames": n, "source": src, "layers": e["layers"]}, indent=1, ensure_ascii=False))
    finally:
        shutil.rmtree(work, ignore_errors=True)


def render_cmd(cut, P, a):
    edl = json.load(open(P["edl"]))
    only = set(a.only.split(",")) if a.only else None
    todo = [e for e in edl["shots"] if (only is None or e["id"] in only) and (a.force or not is_current(e))]
    jobs = max(1, min(3, a.jobs))
    print(f"render: {len(todo)} of {len(edl['shots'])} shots ({jobs} at a time)", flush=True)
    t0, failed = time.time(), []
    with cf.ThreadPoolExecutor(jobs) as ex:
        futs = {ex.submit(subprocess.run, [PY, __file__, "_shot", e["id"], "--cut", rel(CUT)], capture_output=True, text=True): e for e in todo}
        for k, fu in enumerate(cf.as_completed(futs), 1):
            e, r = futs[fu], fu.result()
            if r.returncode:
                failed.append(e["id"]); print(f"  FAILED {e['id']}: {r.stderr[-1500:]}", flush=True)
            else:
                print(f"  {k}/{len(todo)} {e['id']} ({e['frames']} f) {time.time() - t0:.0f} s", flush=True)
    if failed:
        raise SystemExit(f"render failed: {failed}")


# ------------------------------------------------------------------------------------------------ narration, join

def narration(edl, P):
    """The narration's lines at their times on the clock, 48 kHz mono, as long as the picture (a plain lay, no mix)."""
    import numpy as np
    sr, total = 48000, edl["total_frames"] / FPS
    buf = np.zeros(int(round(total * sr)), np.float32)
    for v in edl["voice"]:
        if not v.get("file"):
            continue
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ROOT / v["file"]), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32)
        k = int(round(v["start"] * sr))
        m = min(len(x), len(buf) - k)
        if m > 0:
            buf[k:k + m] += x[:m]
    pk = float(np.abs(buf).max()) if len(buf) else 0
    if pk > 0.98:
        buf *= 0.98 / pk
    pcm = (np.clip(buf, -1, 1) * 32767).astype("<i2").tobytes()
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "-", str(P["vo"])], input=pcm)
    if p.returncode:
        raise RuntimeError("could not write the narration")
    return P["vo"]


def join_cmd(cut, P, a, review=False):
    edl = json.load(open(P["edl"]))
    stale = [e["id"] for e in edl["shots"] if not is_current(e)]
    if stale:
        raise SystemExit(f"shots not rendered or out of date: {stale}")
    lst = FILM_DIR / f"concat_{P['name']}.txt"
    lst.write_text("".join(f"file '{SHOTS / (e['id'] + '.mp4')}'\n" for e in edl["shots"]))
    out = P["review"] if review else P["film"]
    tmp = out.with_suffix(".tmp.mp4")
    aud, acodec = [], ["-c:a", "aac", "-b:a", "192k" if review else "256k", "-ar", "48000"]
    if getattr(a, "audio", None):                         # a finished mix (audio/tools/mix.py, made on this cut's EDL)
        mix = (ROOT / a.audio).resolve()
        if not mix.exists():
            raise SystemExit(f"no mix {a.audio}")
        aud = ["-i", mix]
        if mix.suffix.lower() in (".m4a", ".aac", ".mp4"):  # already AAC with its true peak measured: copied, not re-encoded
            acodec = ["-c:a", "copy"]
    elif not a.silent:
        vo = narration(edl, P)
        aud = ["-i", vo]
    import finish_lut                                      # the finishing curve (design/edit/finish.cube): lifts only what is already bright
    vf = finish_lut.FILTER_REVIEW if review else finish_lut.FILTER
    q = ["-crf", "21", "-maxrate", "5M", "-preset", "veryfast"] if review else ["-crf", "16", "-maxrate", "24M", "-preset", "medium"]
    amap = ["-map", "0:v", "-map", "1:a", *acodec] if aud else ["-an"]
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, *aud, "-vf", vf, *amap, "-fps_mode", "passthrough",
         "-frames:v", str(edl["total_frames"]), "-c:v", "libx264", "-profile:v", "high", *q, "-aq-mode", "3", "-bufsize", "40M", "-pix_fmt", "yuv420p",
         "-threads", "2", *TAGS, "-t", f"{edl['total_frames'] / FPS:.6f}", "-movflags", "+faststart", tmp])
    got = probe_frames(tmp)
    lst.unlink(missing_ok=True)
    if got != edl["total_frames"]:
        raise SystemExit(f"joined {got} frames, the edit list has {edl['total_frames']}")
    tmp.rename(out)
    print(f"wrote {rel(out)}: {got} frames ({edl['total_frames']} in the edit list), {tc(got / FPS)}"
          + (f", the mix {a.audio}" if getattr(a, "audio", None) else "" if a.silent else ", narration 48 kHz AAC"))


# ------------------------------------------------------------------------------------------------ sheets and checks

def sheets_cmd(cut, P, a):
    import cv2
    import numpy as np
    edl = json.load(open(P["edl"]))
    film = P["film"] if P["film"].exists() else P["review"]
    SH = P["sheets"]
    SH.mkdir(parents=True, exist_ok=True)
    for f in SH.glob("*.jpg"):
        f.unlink()
    cuts = [s["start_frame"] for s in edl["shots"][1:]]
    idx = {}
    for s in edl["shots"]:
        for k in range(s["start_frame"], s["start_frame"] + s["frames"]):
            idx[k] = s["id"]
    every = set(range(0, edl["total_frames"], 2 * FPS))
    around = {c + d for c in cuts for d in (-2, -1, 0, 1)}
    cap = cv2.VideoCapture(str(film))
    grabs, lum, i = {}, [], 0
    while True:
        ok, im = cap.read()
        if not ok:
            break
        small = cv2.resize(im, (480, 270), interpolation=cv2.INTER_AREA)
        lum.append(float(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).mean()))
        if i in every or i in around:
            grabs[i] = small
        i += 1
    n = i

    def label(img, text):                                  # the sheet's own labels: never in the film
        img = img.copy(); cv2.rectangle(img, (0, 0), (480, 18), (0, 0, 0), -1)
        cv2.putText(img, text, (4, 13), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1)
        return img

    def grid(tiles, cols, path):
        rows = [tiles[k:k + cols] + [np.zeros_like(tiles[0])] * (cols - len(tiles[k:k + cols])) for k in range(0, len(tiles), cols)]
        cv2.imwrite(str(path), np.vstack([np.hstack(r) for r in rows]), [cv2.IMWRITE_JPEG_QUALITY, 82])
    ev = [label(grabs[k], f"{tc(k / FPS)} f{k} {idx.get(k, '')}") for k in sorted(every) if k in grabs]
    for p in range(0, len(ev), 36):
        grid(ev[p:p + 36], 4, SH / f"every2s_{p // 36 + 1:02d}.jpg")
    tiles = [label(grabs[c + d], f"f{c + d} {idx.get(c + d, '')} {'CUT' if d == 0 else d}") for c in cuts for d in (-2, -1, 0, 1) if c + d in grabs]
    for p in range(0, len(tiles), 32):
        grid(tiles[p:p + 32], 4, SH / f"cuts_{p // 32 + 1:02d}.jpg")
    # the luma check: each shot's first and last frame against black and against a flash (a step from its neighbour)
    shots = []
    for s in edl["shots"]:
        f0, f1 = s["start_frame"], s["start_frame"] + s["frames"] - 1
        r = {"id": s["id"], "first": round(lum[f0], 1) if f0 < n else None, "last": round(lum[f1], 1) if f1 < n else None}
        flags = []
        for k, nm in ((f0, "first"), (f1, "last")):
            if k < n and lum[k] < 4.0:
                flags.append(f"{nm} frame black ({lum[k]:.1f})")
            inner = k + 1 if nm == "first" else k - 1
            if k < n and 0 <= inner < n and lum[k] - lum[inner] > 12:
                flags.append(f"{nm} frame flashes ({lum[k]:.1f} against {lum[inner]:.1f} beside it)")
        r["flags"] = flags
        shots.append(r)
    black = [k for k, v in enumerate(lum) if v < 4.0]
    spikes = [k for k in range(1, n - 1) if lum[k] - max(lum[k - 1], lum[k + 1]) > 12]
    rep = {"film": rel(film), "frames": n, "expected": edl["total_frames"], "black_frames": black[:50],
           "one_frame_spikes": spikes[:50], "mean_luma_min": round(min(lum), 1), "mean_luma_median": round(sorted(lum)[n // 2], 1),
           "shots": shots}
    (SH / "checks.json").write_text(json.dumps(rep, indent=1))
    print(f"sheets -> {rel(SH)}: {n} frames read ({edl['total_frames']} in the edit list); black {len(black)}, "
          f"one-frame spikes {len(spikes)}, luma {rep['mean_luma_min']}..median {rep['mean_luma_median']}")
    for r in shots:
        print(f"  {r['id']:<10} first {r['first']:>5}  last {r['last']:>5}  {'; '.join(r['flags']) or 'ok'}")


def main():
    global CUT
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["time", "render", "join", "review", "sheets", "all", "_shot"])
    ap.add_argument("id", nargs="?")
    ap.add_argument("--cut", default="design/edit/cut.json")
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--only")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--silent", action="store_true", help="no narration under the picture")
    ap.add_argument("--audio", help="join/review: lay this finished mix under the picture instead of the bare narration "
                    "(AAC is copied as it is; mix it with audio/tools/mix.py --edl design/edit/EDL_<name>.json)")
    a = ap.parse_args()
    CUT = (ROOT / a.cut).resolve()
    cut = json.load(open(CUT))
    P = paths(cut)
    if a.cmd == "_shot":
        edl = json.load(open(P["edl"]))
        return render_shot(next(x for x in edl["shots"] if x["id"] == a.id))
    if a.cmd in ("time", "all"):
        time_cmd(cut, P)
    if a.cmd in ("render", "all"):
        render_cmd(cut, P, a)
    if a.cmd in ("join", "all"):
        join_cmd(cut, P, a)
    if a.cmd in ("review", "all"):
        join_cmd(cut, P, a, review=True)
    if a.cmd in ("sheets", "all"):
        sheets_cmd(cut, P, a)


if __name__ == "__main__":
    main()
