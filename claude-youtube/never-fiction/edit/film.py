#!/usr/bin/env python3
"""The film: every shot of the cut -> out/film/shots/, joined with straight cuts, the sound under it.

    <gfx python> edit/film.py [--from 0.01] [--to 0.07] [--size 1920x1080] [--silent] [--phone] [--as-planned] [--only 0.05b,0.06a]
                              [--again] [--out FILE] [--look sheet.png] [--final] [--without 0.06] [--lead-in 1.2] [--soft-end 1.3]

--from and --to take a row (0.07) or a shot (0.05b); without them it is the whole film. It cuts whatever is finished: cut.py says
which picture every shot has today, and out/film/missing.txt lists what only stands in. A shot is made again only if its picture,
its length, its move or its print has changed. --silent leaves the sound out, --phone adds the 720p copy for a telephone.
--final joins nothing as long as a shot has no final picture (edit/waiting.json names pictures that are being made again): it makes the
shots that are ready and says what it waits for. --without 0.06 leaves the narrator's line of that row out (a real voice that is there is heard).
--lead-in 1.2 begins so many seconds earlier, with the end of the shot before, if that one is final.
--soft-end 1.3 lets the sound go in the last seconds: for a part that is looked at alone, because in the film the music goes on there. --soft-start the same at the beginning. Neither ever lies on a word: if a line begins or ends inside it, it is made shorter and says so.
--spare lets the last shot run on to the end of its clip, without the words that begin there in the film: for a part that is shown alone.
--look sheet.png makes no film: it puts the first, middle and last frame of every shot into one picture, in seconds.

On the shared machine (it stops after GFX_BUDGET seconds and goes on in its next turn):
    HEAVY_PRIO=4 HEAVY_NAME=edit gfx/long.sh /root/venv-gfx/bin/python edit/film.py ...
"""
import argparse
import ast
import calendar
import hashlib
import json
import os
import subprocess
import sys
import time
import zlib

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import cv2  # noqa: E402
import numpy as np  # noqa: E402

import cut as C  # noqa: E402
import depth as D  # noqa: E402
import grain as G  # noqa: E402
import halo as H  # noqa: E402
import moves as M  # noqa: E402

FPS = C.FPS
P = C.P
OUT = P("out/film")
VERSION = 7                                                          # another number makes every shot again
START, BUDGET = time.time(), float(os.environ.get("GFX_BUDGET", 1e9))
THREADS = os.environ.get("OMP_NUM_THREADS", "2")
TO_YUV = "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
TAGS = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
STAGES = P("scenes/stages")
PHOTO_GRAIN = 8                                                      # for her photograph, if it comes without grain: it is never printed again
REAL_IN = ("0.03a", "1.01a", "3.20a", "4.17a", "4.22a")              # a real photograph lies in these pictures: no halo on them, nor on anything of the place "real" or "photo"
WORLD = dict(hospital_bay="screen", student_room="screen", lockers="screen", teaching_lab="screen", pavement="screen", shared_hall="screen", plain_room="screen", drive_night="screen",
             evidence_table="record", court="record", her_kitchen="home", suitcase_hall="home", romania_table="home", friend_room="home", photo="home")


def encoder(size):
    """Key frames only where a shot begins: between them fine grain settles and wakes with a jerk at each one. psy-rd's second number keeps the grain
    moving (three times as much of it as without), aq-mode 3 gives the dark parts their share."""
    full = size[1] >= 1080
    return ["-c:v", "libx264", "-preset", "medium" if full else "veryfast", "-crf", "16" if full else "17", "-aq-mode", "3", *(["-psy-rd", "1.0:0.3"] if full else []),
            "-pix_fmt", "yuv420p", "-g", "500", "-threads", THREADS, *TAGS]


# ------------------------------------------------------------------------------------------------ the print
def print_of(place):
    """The film's print as the stage's own stills have it: its GRADE, the one of the module that its GRADE names, or shoot.py's."""
    def named(f, name="GRADE"):
        tree = ast.parse(open(f, encoding="utf8").read())
        alias = {a.asname or a.name: a.name for n in tree.body if isinstance(n, ast.Import) for a in n.names}
        for n in tree.body:
            if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == name:
                if isinstance(n.value, ast.Constant): return n.value.value
                if isinstance(n.value, ast.Attribute): return named(os.path.join(STAGES, alias[n.value.value.id] + ".py"), n.value.attr)
        return None
    f = os.path.join(STAGES, place + ".py")
    return (named(f) if os.path.exists(f) else None) or named(P("scenes/shoot.py"))


moving = G.moving


def drawn(s):
    """Lamps, windows and flames may spread (halo.py) in what we drew ourselves, never on a real photograph or real footage."""
    return s["picture"]["source"] in "bcd" and s["picture"]["source"] != "real" and not s["picture"].get("flat") and s["place"] not in ("photo", "real") and s["id"] not in REAL_IN


# ------------------------------------------------------------------------------------------------ pictures
def cloth(place, cam, size):
    """Where there is no picture yet: dark cloth with one soft light on it, in the colour of the world that the shot belongs to. Nothing is written on it."""
    w, h = size; k = h / 1080
    r = np.random.default_rng(zlib.crc32(f"{place}/{cam}".encode()))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    def soft(s, n): return cv2.resize(r.standard_normal((max(3, int(h / s) + 3), max(3, int(w / s) + 3))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * n
    warp, weft = 2 * np.pi / max(3.4 * k, 2.4), 2 * np.pi / max(4.1 * k, 2.6)
    a = 1 + .10 * np.sin(xx * warp + soft(40 * k, .9)) + .09 * np.sin(yy * weft + soft(30 * k, .9)) + soft(300 * k, .10) + soft(7 * k, .035)
    fold = np.sin((xx * np.cos(.5) + yy * np.sin(.5)) / (430 * k) + soft(500 * k, .8)) * .16
    cx, cy = r.uniform(.30, .70), r.uniform(.28, .55)
    d = ((xx / w - cx) / .46) ** 2 + ((yy / h - cy) / .52) ** 2
    light = .10 + 1.0 * np.exp(-d)
    rgb = np.array(dict(screen=(.145, .255, .275), record=(.235, .205, .160), home=(.330, .215, .110))[WORLD.get(place, "screen")], np.float32)
    return np.clip(((a + fold) * light)[..., None] * rgb * 255 + .5, 0, 255).astype(np.uint8)


def see(f, size):
    """A picture as RGB, not larger than it need be."""
    a = cv2.imread(P(f), cv2.IMREAD_COLOR)
    if a is None: raise SystemExit(f"cannot read {f}")
    a = a[..., ::-1]; w = int(size[0] * 1.16)
    return cv2.resize(a, (w, round(a.shape[0] * w / a.shape[1])), interpolation=cv2.INTER_AREA) if a.shape[1] > w * 1.05 else np.ascontiguousarray(a)


def sixteen_nine(a):
    """A picture of another shape is cut to 16:9 around its middle (never her photograph: that one comes in a frame of its own)."""
    h, w = a.shape[:2]
    if abs(w / h - 16 / 9) < .01: return a
    if w / h > 16 / 9: n = round(h * 16 / 9); return a[:, (w - n) // 2:(w - n) // 2 + n]
    n = round(w * 9 / 16); return a[(h - n) // 2:(h - n) // 2 + n]


# ------------------------------------------------------------------------------------------------ one shot
def recipe(s, spec, size, hold):
    """Everything that a shot is made of: if this is the same, the file that is there is right."""
    p = s["picture"]; files = [p.get("file"), p.get("printed"), p.get("clip")]
    if p.get("depth"): files += [p["depth"][1], *D.second(p["file"])]
    if s.get("captions"): files += ["edit/real.json", "gfx/voice_rows.json", "gfx/voice_words.json", "gfx/voice.html"]
    st = lambda f: [f, os.path.getsize(P(f)), int(os.path.getmtime(P(f)))] if f and os.path.exists(P(f)) else None
    grade = print_of(s["place"]) if p["source"] in "bcde" and p["source"] != "real" else ""
    if drawn(s): files.append("edit/halo.py")
    if name_of(s): files.append(name_of(s))
    return dict(v=VERSION, encoder=encoder(size), size=size, frames=s["frames"], picture={k: v for k, v in p.items() if k != "width"}, files=[x for x in map(st, files) if x], spec=spec, hold=hold, grade=grade, captions=s.get("captions"))


def breathe(a, how, n, seed):
    """Light that is never quite still, in a picture where nothing else lives: {"from": luma from which it is the lamp itself, "by": share that it gives up at most,
    "far": pixels at 1080p until its glow is down to a third, "seconds": [two lengths of breath]} -> frame i. It only ever goes down from the picture, so nothing burns out."""
    k = a.shape[0] / 1080; y = a.astype(np.float32); luma = y @ np.array([.2126, .7152, .0722], np.float32)
    lamp = cv2.morphologyEx((luma >= how["from"]).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); share = np.exp(-cv2.distanceTransform(1 - lamp, cv2.DIST_L2, 5) / (how["far"] * k))[..., None]
    p = np.random.default_rng(seed).uniform(0, 2 * np.pi, 2); t = np.arange(n) / FPS; g = .5 + .5 * (.72 * np.sin(2 * np.pi * t / how["seconds"][0] + p[0]) + .28 * np.sin(2 * np.pi * t / how["seconds"][1] + p[1]))
    lost = y * share * how["by"]
    return lambda i: np.clip(y - lost * g[i] + np.random.default_rng([seed, i]).random(luma.shape, np.float32)[..., None], 0, 255).astype(np.uint8)


def still(s, spec, size, hold):
    """The camera in front of a picture: a function that gives frame i (0..) of the shot, the print that goes over it, and a note."""
    p, n, (w, h), note = s["picture"], s["frames"], size, None
    seed = 1000 + zlib.crc32(s["id"].encode()) % 90000
    if p["source"] == "e": a, vf = cloth(s["place"], s["cam"], (int(w * 1.12), int(h * 1.12))), None
    elif p.get("flat"): a, vf, note = see(p["file"], size), "null", "its grain is in the picture already and stands still: it needs the picture before its print, or a clip"     # never grain twice
    elif s["place"] == "photo": a, vf = see(p["file"], size), G.grain(PHOTO_GRAIN, seed, G.level(see(p["file"], size)))
    else: a, vf = see(p["file"], size), None                         # the picture before its print: so the grain moves
    a, goes = sixteen_nine(a), any(spec[k] for k in ("zoom", "x", "y", "arc"))
    u = M.curve(spec["n"], spec["soft_start"], spec["soft_end"])[spec["at"]:spec["at"] + n]
    more = {k: v for k, v in hold.items() if k not in M.MINE}
    if p.get("depth") and goes and s["place"] != "photo":
        z, lens = D.load([p["depth"][0], P(p["depth"][1])], size)
        cam = M.Deep(a, spec, size, z, lens, hold.get("hold"), D.behind(P(p["file"]), a, z, size), **more)
        k, turn = cam.share
        if min(k, turn) < .99: note = f"{turn:.0%} of the turn and {k:.0%} of the rest of its move: more would show the picture's border"
    else: cam = M.Flat(a, spec, size, tuple(hold.get("hold", (.5, .5))), hold.get("frame", 0.0))
    lit = H.halo if drawn(s) else lambda x: x                         # after the camera, before the print and its grain
    first = lit(cam.frame(u[0]))
    if vf is None: vf = moving(print_of(s["place"]), seed, G.level(first))
    if hold.get("breathe") and not goes: live = breathe(cam.frame(u[0]), hold["breathe"], n, seed); return (lambda i: lit(live(i))), vf, note
    return (lambda i: lit(cam.frame(u[i])) if goes and i else first), vf, note       # a still is a still


def make(s, spec, size, f, hold):
    """One shot -> one file with exactly its frames. Returns what the lead should know about it, or nothing."""
    p, n, (w, h), note = s["picture"], s["frames"], size, None
    enc = [*encoder(size), "-video_track_timescale", "12288", "-an", "-movflags", "+faststart", f]
    words = captions(s)
    over = lambda vf: ["-vf", f"{vf},{TO_YUV}"] if not words else [x for q in words for x in ("-i", q)] + ["-filter_complex", layers(vf, len(words), size), "-map", "[v]"]
    if p["source"] == "a":
        late = p.get("from", 0); have = frames_in(P(p["file"])) - late
        if have < n: note = f"its clip has {have} pictures, the cut needs {n}: the last one is held for {(n - have) / FPS:.1f} s"
        cmd = ["-i", P(p["file"]), *over((f"trim=start_frame={late},setpts=PTS-STARTPTS," if late else "") + f"scale={w}:{h}:flags=lanczos,tpad=stop_mode=clone:stop_duration=30")]
    elif p["source"] == "real":                                       # real footage: as it is, whole, on a dark ground if it has another shape
        a = C.load(os.path.join(HERE, "real.json"))[p["row"]]
        cmd = ["-ss", f"{a['from'] + p['offset']:.4f}", "-i", P(p["clip"]), *over(f"fps={FPS}:round=near,scale={w}:{h}:force_original_aspect_ratio=decrease:flags=lanczos,pad={w}:{h}:-1:-1:0x0B0D0E,tpad=stop_mode=clone:stop_duration=30")]
    else:
        frame, vf, note = still(s, spec, size, hold)
        ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", *over(vf), *enc], stdin=subprocess.PIPE)
        for i in range(n): ff.stdin.write(frame(i).tobytes())
        ff.stdin.close()
        if ff.wait(): raise SystemExit(f"{s['id']}: ffmpeg failed")
        return note
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *cmd, "-frames:v", str(n), *enc], check=True)
    return note


def look(cut, take, size, out):
    """First, middle and last frame of each shot beside each other, without making the shot."""
    import check
    hold, rows = M.settings(), []
    for k in take:
        s = cut["shots"][k]; p, n = s["picture"], s["frames"]; row = []; at = (0, n // 2, n - 1)
        how = M.of(hold, s)
        if p["source"] in ("a", "real"):
            f, t0 = (P(p["file"]), p.get("from", 0) / FPS) if p["source"] == "a" else (P(p["clip"]), C.load(os.path.join(HERE, "real.json"))[p["row"]]["from"] + p["offset"])
            row = [check.grab(f, round(t0 * FPS) + i, size) for i in at]
        else:
            frame, vf, note = still(s, M.spec(cut["shots"], k), size, how)
            for i in at: row.append(np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}", "-i", "-", "-vf", vf + ",format=rgb24", "-f", "rawvideo", "-"], input=frame(i).tobytes(), capture_output=True, check=True).stdout, np.uint8).reshape(size[1], size[0], 3))
            if note: print(f"{s['id']}: {note}")
        rows.append(row)
    check.sheet(rows, out); print(out, [cut["shots"][k]["id"] for k in take])


def name_of(s):
    """A clear layer that the graphics lay ready for one shot, a chapter's name: out/gfx/layers/<shot>.mov, from the shot's first picture, 1:1.
    It is made for that shot's own clip and may move with its camera: over a stand-in it lies only if the camera stands still there."""
    f = f"out/gfx/layers/{s['id']}.mov"
    return f if os.path.exists(P(f)) and (s["picture"]["source"] == "a" or M.of(M.settings(), s).get("still")) else None


def captions(s):
    """What lies over the print: a chapter's name; the words and the wave of a real voice, as the graphics make them (gfx/voice_card.py), one clear layer for each row that is heard here."""
    name = [P(f) for f in [name_of(s)] if f]
    if not s.get("captions"): return name
    sys.path.insert(0, P("gfx"))
    import voice_card
    return name + [str(voice_card.layer(v["row"], v["at"], s["frames"], os.path.join(OUT, "words", f"{s['id']}_{v['row']}.mov"), shot=s["id"])) for v in s["voice"] if v["row"] in s["captions"]]


def layers(vf, n, size):
    """The picture with its print and grain first, the words over it."""
    g = f"[0:v]{vf},format=gbrp[p0];"
    for i in range(n): g += f"[{i + 1}:v]scale={size[0]}:{size[1]}:flags=area,format=gbrap[c{i}];[p{i}][c{i}]overlay=0:0:format=gbrp:eof_action=pass[p{i + 1}];"
    return g + f"[p{n}]{TO_YUV}[v]"


def waits(s):
    """Why a shot is not final yet, or nothing. edit/waiting.json: {shot: "YYYY-MM-DD HH:MM" (UTC)}: what is older than this is an old version;
    {shot: "clip"}: it is being filmed, a still will not do; {shot: "clip YYYY-MM-DD HH:MM"}: both.
    "for the rhythm only": {shot: a rejected clip}, used by `opening.sh now` and nothing else."""
    p, rule = s["picture"], C.load(os.path.join(HERE, "waiting.json"), {}).get(s["id"]) or ""
    if p["source"] == "real": return None
    if p["source"] not in "ab": return "no final picture yet" + (f" (now: {p['file']})" if p.get("file") else "")
    if rule.startswith("clip") and p["source"] != "a": return "it is being filmed: no clip yet"
    old = rule.removeprefix("clip").strip()
    if p["source"] == "a" and (n := C.clip_length(P(p["file"]))) < s["frames"] + p.get("from", 0): return f"{p['file']} cannot be read" if not n else f"{p['file']} has {n} pictures, the cut needs {s['frames'] + p.get('from', 0)}"
    if old and os.path.getmtime(P(p["file"])) < calendar.timegm(time.strptime(old, "%Y-%m-%d %H:%M")): return f"{p['file']} is the old version"
    if p["source"] == "b" and not p.get("depth") and s["place"] != "photo": return f"{p['file']} has no depth"


def spare(cut, k):
    """The cut with shot k running on to the end of its clip, for a piece that is shown on its own; how many frames that adds; the rows that would begin in them."""
    s = cut["shots"][k]; n = C.clip_length(P(s["picture"]["file"])) - s["picture"].get("from", 0) - s["frames"] if s["picture"]["source"] == "a" else 0
    if n <= 0: return cut, 0, []
    long = dict(s, frames=s["frames"] + n, end=s["end"] + n, seconds=round((s["frames"] + n) / FPS, 3), piece="_spare")
    return dict(cut, shots=cut["shots"][:k] + [long] + cut["shots"][k + 1:]), n, [r["id"] for r in cut["rows"] if s["end"] / FPS - .03 <= r["t"] < (s["end"] + n) / FPS]


def frames_in(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", f], capture_output=True, text=True, check=True)
    return int(r.stdout.strip().split(",")[0])


def shots_of(cut, a, b, only=None):
    """The shots from row or shot a to row or shot b, both included."""
    S = cut["shots"]; hit = lambda q, v: q["id"] == v or q["row"] == v
    i = next((k for k, q in enumerate(S) if hit(q, a)), None) if a else 0
    j = next((k for k in range(len(S) - 1, -1, -1) if hit(S[k], b)), None) if b else len(S) - 1
    if i is None or j is None: raise SystemExit(f"no row or shot {a if i is None else b} in this cut")
    return [k for k in range(i, j + 1) if not only or S[k]["id"] in only]


def segments(cut, take, size, again=False):
    """The shots that are wanted, each in its own file; what has not changed is kept."""
    d = os.path.join(OUT, "shots", f"{size[0]}x{size[1]}"); os.makedirs(d, exist_ok=True)
    book = os.path.join(d, "made.json"); made = C.load(book, {})
    hold, out, new = M.settings(), [], 0
    for k in take:
        s = cut["shots"][k]; spec = M.spec(cut["shots"], k); name = s["id"] + s.get("piece", ""); f = os.path.join(d, name + ".mp4")
        how = M.of(hold, s)
        key = hashlib.sha1(json.dumps(recipe(s, spec, size, how), sort_keys=True).encode()).hexdigest()[:16]
        out.append(f)
        if not again and made.get(name, [0])[0] == key and os.path.exists(f): continue
        if new and time.time() - START > BUDGET: print(f"gives the machine back after {time.time() - START:.0f} s, {len(out) - 1} of {len(take)} shots are there", flush=True); sys.exit(3)
        t = time.time(); note = make(s, spec, size, f + ".part.mp4", how); os.replace(f + ".part.mp4", f)
        made[name] = [key, note]; new += 1
        json.dump(made, open(book + ".tmp", "w"), indent=0, sort_keys=True); os.replace(book + ".tmp", book)
        print(f"{s['id']:7s} {s['frames']:4d} frames  {s['picture']['source']:4s} {s['place']}/{s['cam']}  {s['move'] or 'footage'}  {time.time() - t:.1f} s{'  ' + note if note else ''}", flush=True)
    names = [(cut["shots"][k]["id"], cut["shots"][k]["id"] + cut["shots"][k].get("piece", "")) for k in take]
    return out, [f"  {i:7s} {made[x][1]}" for i, x in names if made[x][1]]


# ------------------------------------------------------------------------------------------------ the film
def join(files, sound, f):
    """One after the other, straight cuts, nothing encoded again."""
    lst = f + ".list.txt"
    with open(lst, "w") as o: o.writelines(f"file '{x}'\n" for x in files)
    a = ["-i", sound, "-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-b:a", "256k", "-ar", "48000"] if sound else []      # as mix.py has measured it
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, *a, "-c:v", "copy", "-movflags", "+faststart", f + ".part.mp4"], check=True)
    os.replace(f + ".part.mp4", f); os.remove(lst)


def phone(f, out, kbits=1600):
    """A copy that plays on any telephone: 720p, AAC, two passes, a size one can send."""
    log = out + ".pass"
    base = ["ffmpeg", "-loglevel", "error", "-y", "-i", f, "-vf", "scale=1280:720:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-profile:v", "high", "-level", "4.0", "-preset", "medium", "-b:v", f"{kbits}k", "-maxrate", f"{kbits * 2}k", "-bufsize", f"{kbits * 4}k", "-threads", THREADS, *TAGS, "-passlogfile", log]
    subprocess.run([*base, "-pass", "1", "-an", "-f", "null", "-"], check=True)
    subprocess.run([*base, "-pass", "2", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out + ".part.mp4"], check=True)
    os.replace(out + ".part.mp4", out)
    for x in os.listdir(os.path.dirname(out)):
        if x.startswith(os.path.basename(log)): os.remove(os.path.join(os.path.dirname(out), x))


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--from", dest="a"); a.add_argument("--to", dest="b"); a.add_argument("--only"); a.add_argument("--size", default="1920x1080")
    for k in ("silent", "phone", "as-planned", "again", "final", "spare"): a.add_argument("--" + k, action="store_true")
    a.add_argument("--out"); a.add_argument("--look", metavar="PICTURE"); a.add_argument("--without", default=""); a.add_argument("--lead-in", type=float, default=0); a.add_argument("--soft-end", type=float, default=0); a.add_argument("--soft-start", type=float, default=0); a = a.parse_args()
    without = [x for x in a.without.split(",") if x]
    size = tuple(int(v) for v in a.size.split("x")); only = set(a.only.split(",")) if a.only else None
    subprocess.run([sys.executable, os.path.join(HERE, "cut.py")] + (["--as-planned"] if a.as_planned else []), check=True)
    cut = C.load(P("out/edit/cut_planned.json") if a.as_planned else os.path.join(HERE, "cut.json"))
    if os.path.basename(a.out or "").startswith("opening_now"):          # never sent on: there a rejected clip may hold the place of its shot, for the rhythm
        for s in cut["shots"]:
            f = C.load(os.path.join(HERE, "waiting.json"), {}).get("for the rhythm only", {}).get(s["id"])
            if f and s["picture"]["source"] != "a" and os.path.exists(P(f)): s["picture"] = dict(source="a", file=f, own=True); print(f"{s['id']}: {f}, for the rhythm only")
    take = shots_of(cut, a.a, a.b, only)
    if a.look: look(cut, take, size, a.look); return
    if a.final:
        wait = {cut["shots"][k]["id"]: w for k in take for w in [waits(cut["shots"][k])] if w}; ready = [k for k in take if cut["shots"][k]["id"] not in wait]
        if wait:
            if ready: segments(cut, ready, size, a.again)
            print(f"{len(ready)} of {len(take)} shots are final. Not joined; it waits for:\n" + "\n".join(f"  {i:7s} {w}" for i, w in wait.items())); sys.exit(4)
    film_cut, more, late = cut, 0, []
    if a.spare: cut, more, late = spare(cut, take[-1]); without += [i for i in late if i not in without]
    files, notes = segments(cut, take, size, a.again)
    def note(head, lines):
        if lines: open(os.path.join(OUT, f"missing{'_planned' if a.as_planned else ''}.txt"), "a", encoding="utf8").write(f"\n{head}\n" + "\n".join(lines) + "\n")
    note("SEEN WHILE MAKING THE SHOTS", notes)
    if only: print(f"{len(files)} shots in {os.path.dirname(files[0])}"); return
    part = bool(a.a or a.b)
    name = "never_fiction" + (f"_{a.a or 'start'}-{a.b or 'end'}" if part else "") + ("_planned" if a.as_planned else "") + ("" if size[1] == 1080 else f"_{size[1]}p") + ("_silent" if a.silent else "".join("_without_" + x for x in without))
    f = os.path.abspath(a.out) if a.out else os.path.join(OUT, name + ".mp4")
    t0, t1 = cut["shots"][take[0]]["start"] / FPS, cut["shots"][take[-1]]["end"] / FPS
    sound, extra = None, 0
    if a.lead_in and take[0] and not (a.final and waits(cut["shots"][take[0] - 1])):
        k = take[0] - 1; extra = min(round(a.lead_in * FPS), cut["shots"][k]["frames"]); g = segments(cut, [k], size)[0][0]; tail = g[:-4] + "_tail.mp4"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", g, "-vf", f"trim=start_frame={cut['shots'][k]['frames'] - extra},setpts=PTS-STARTPTS", *encoder(size), "-video_track_timescale", "12288", "-an", tail], check=True)
        files.insert(0, tail); t0 -= extra / FPS
    elif a.lead_in: print("no lead-in: the shot before is not final yet")
    if not a.silent:
        import mix
        sound, heard = mix.make(film_cut, t0, t1, os.path.join(OUT, "sound", name), without, late); note("SOUND", ["  " + x for x in heard])
        if a.soft_start or a.soft_end:
            a.soft_start, a.soft_end, told = mix.gentle(film_cut, t0, t1, a.soft_start, a.soft_end, without)
            for x in told: print(x)
        ways = [f"afade=t=in:d={a.soft_start}:curve=hsin"] * bool(a.soft_start) + [f"afade=t=out:st={t1 - t0 - a.soft_end:.4f}:d={a.soft_end}:curve=hsin"] * bool(a.soft_end)
        if ways: soft = os.path.join(OUT, "sound", name + "_soft.wav"); subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", sound, "-af", ",".join(ways), "-c:a", "pcm_s24le", soft], check=True); sound = soft
    join(files, sound, f)
    n, want = frames_in(f), sum(cut["shots"][k]["frames"] for k in take) + extra
    print(f"{f}: {n} frames, {n / FPS:.2f} s" + ("" if n == want else f"   WRONG: the cut has {want}"))
    if n != want: sys.exit(1)
    if a.phone: q = f[:-4] + "_phone.mp4"; phone(f, q); print(q, f"{os.path.getsize(q) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
