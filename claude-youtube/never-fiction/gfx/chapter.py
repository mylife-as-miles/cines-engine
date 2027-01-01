"""The chapters' names in the two rooms where a chapter begins, painted on the wall of the room itself: 2.00 "A Student" on the wall that the
television lights, 3.00 "The Same Night" in her kitchen under the lamp. (Chapter one has no name on the screen; "Twelve Pages" stands on the last
sheet, table/record.py.)

    <gfx python> gfx/chapter.py final 3.00a                         # out/clips/3.00a.mp4, as long as the cut says and one second more
    <gfx python> gfx/chapter.py still 3.00a SECOND out.png
    <gfx python> gfx/chapter.py layer 2.00a                         # out/gfx/layers/2.00a.mov: only the name, clear round it, to be laid over the room's own clip

2.00: the room's clip is the places' own and its camera stands still, so the name is a clear layer. It is black and lets a good quarter of the wall
through: whatever the television does to the wall it does to the name. It comes with the first change of the light and goes with the last.
3.00: the room keeps the light of every lamp apart. The name is taken out of each of these lights, as dark paint on a wall takes it: so it is as bright,
as blue or as gold as the wall is at that moment, what stands before the wall covers it, and the camera sees it from the side. Then the rooms' own
tools make the clip (scenes/stages/hospital_bay_relight.py, romania_table_move.py), so it joins its neighbours in the cut: the same programme on
the television, the same print, the same grain. Nothing of theirs is changed: a painted copy of their file goes to CACHE.
"""
import json
import math
import os
import subprocess
import sys
from pathlib import Path
import cv2
import numpy as np
import skia
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(HERE / "table"), str(ROOT / "edit"), str(ROOT / "scenes/stages")]
from prints import font  # noqa: E402

CACHE = Path("/tmp/claude-0/s/649034347245/scratchpad/gfx/chapter")
PAINT = np.array((.085, .080, .078), np.float32)                     # how much light the paint gives back, as a part of what the wall gives back
# at: where the name's foot begins (picture, 0..1); flat: a piece of bare wall there (x0, y0, x1, y1), from which the wall's plane is taken; cap: metres
NAMES = {"2.00a": dict(text="A Student", at=(.612, .176), flat=(.31, .06, .66, .28), cap=.137, lets=.30, comes=(.708, .85), goes=(5.125, .95)), "3.00a": dict(text="The Same Night", at=(.062, .592), flat=(.03, .30, .19, .50), cap=.136, lets=.45, comes=(.708, .85), goes=(5.125, .95))}


def stand(name, z, f, up, over=1.0):
    """Where the name stands on its wall, in metres and in the camera's own axes (right, up, ahead), and its letters as a flat print: for a picture with
    this depth (metres along the axis), lens (pixels) and the world's up as the camera has it. over: how much wider this picture is than the frame it
    was planned for."""
    h, w = z.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); ray = np.dstack([(xx + .5 - w / 2) / f, -(yy + .5 - h / 2) / f, np.ones_like(z)]); into = lambda x, y: ((x - .5) / over + .5, (y - .5) / over + .5)
    a, b = into(*name["flat"][:2]), into(*name["flat"][2:]); q = np.s_[round(a[1] * h):round(b[1] * h):3, round(a[0] * w):round(b[0] * w):3]; P = (ray * z[..., None])[q].reshape(-1, 3); P = P[z[q].ravel() > 0]; ok = np.ones(len(P), bool)
    for _ in range(6): c = P[ok].mean(0); n = np.linalg.svd(P[ok] - c, full_matrices=False)[2][2]; d = np.abs((P - c) @ n); ok = d < max(.012, 1.5 * np.median(d))
    n = n * -np.sign(n[2]); up = np.array(up, float); v = up - n * (up @ n); v /= np.linalg.norm(v); u = np.cross(v, n); u *= np.sign(u[0]); x, y = into(*name["at"]); r = np.array([(x - .5) * w / f, -(y - .5) * h / f, 1.0]); O = r * (c @ n) / (r @ n)
    px = 240; t = font("serif", 100, 500); cap = -t.getBounds([t.unicharToGlyph(ord("H"))])[0].top(); t = font("serif", 100 * px / cap, 500); W, H = math.ceil(t.measureText(name["text"]) + .04 * px * len(name["text"])) + px, 2 * px; s = skia.Surface.MakeRasterN32Premul(W, H); k = s.getCanvas(); k.clear(0); X = px * .3
    for i, ch in enumerate(name["text"]): k.drawString(ch, X, px * 1.4, t, skia.Paint(AntiAlias=True, Color=0xFFFFFFFF)); X += t.measureText(name["text"][:i + 1]) - t.measureText(name["text"][:i]) + .04 * px
    a = s.toarray()[..., 3].astype(np.float32) / 255; wear = cv2.GaussianBlur(np.random.default_rng(5).standard_normal((H, W)).astype(np.float32), (0, 0), 5); a *= np.clip(.95 + .9 * wear / wear.std() * .06, 0, 1)
    m = name["cap"] / px; at = lambda i, j: O + u * (i - px * .3) * m + v * (px * 1.4 - j) * m; on = np.abs((ray * z[..., None] - c) @ n) < .05
    return dict(a=a, px=px, corners=np.array([at(i, j) for i, j in ((0, 0), (W, 0), (W, H), (0, H))]), ends=np.array([at(px * .3, px * .9), at(X, px * .9)]), caps=np.array([at(i, j) for i in (px * .3, X) for j in (px * .4, px * 1.4)]), on=cv2.GaussianBlur(on.astype(np.float32), (0, 0), .7), far=c[2])


def seen(g, f, size, R=np.eye(3), T=np.zeros(3), say=False):
    """The name as a camera sees it that stands at T and is turned by R (the first camera's axes: right, down, ahead): how much of each pixel is paint."""
    w, h = size; d = np.array([1.0, -1.0, 1.0]); to = lambda p: (lambda q: np.stack([q[:, 0] / q[:, 2] * f + w / 2, q[:, 1] / q[:, 2] * f + h / 2], 1))((p * d - T) @ np.asarray(R).T); dst = to(g["corners"]); H, W = g["a"].shape; S = 4
    if say: c, e = to(g["caps"]), to(g["ends"]); print(f"name: wall {g['far']:.2f} m off, capitals {np.linalg.norm(c[1] - c[0]) * 1080 / h:.0f} px of 1080 at its beginning and {np.linalg.norm(c[3] - c[2]) * 1080 / h:.0f} at its end, from ({e[0][0] / w:.3f} {e[0][1] / h:.3f}) to ({e[1][0] / w:.3f} {e[1][1] / h:.3f})", flush=True)
    big = cv2.GaussianBlur(g["a"], (0, 0), max(.3, .32 * W / np.linalg.norm(dst[1] - dst[0]))); M = cv2.getPerspectiveTransform(np.array([(0, 0), (W, 0), (W, H), (0, H)], np.float32) - .5, (dst * S - .5).astype(np.float32))
    return cv2.resize(cv2.warpPerspective(big, M, (w * S, h * S), flags=cv2.INTER_LINEAR), (w, h), interpolation=cv2.INTER_AREA)


def painted(name, z, f, up, over=1.0):
    """How much of each sample of this picture is paint (0..1); what stands before the wall covers it."""
    g = stand(name, z, f, up, over); return seen(g, f * 1.0, z.shape[::-1], say=True) * g["on"]


def paint(a, m): return (a.astype(np.float32) * (1 - m[..., None] * (1 - PAINT))).astype(a.dtype)


def cloak(shot, out=None, over=None):
    """The name as a clear layer. over: {second: picture} -> what it looks like there."""
    q = NAMES[shot]; base = ROOT / "out/stages/student_room/final_wall_tv"; cam = json.loads(Path(f"{base}.camera.json").read_text()); w, h = 1920, 1080; z = cv2.resize(cv2.imread(f"{base}_depth.png", cv2.IMREAD_UNCHANGED).astype(np.float32) / 1000, (w, h), interpolation=cv2.INTER_NEAREST)
    f = np.array(cam["looks"], float) if "looks" in cam else np.array((0, 1.0, 0)); r = np.cross(f, (0, 0, 1.0)); r /= np.linalg.norm(r); m = painted(q, z, float(cam.get("lens", 35)) / 36 * w, (0.0, float(np.cross(r, f)[2]), float(f[2]))) * (1 - q["lets"])
    soft = lambda x: (lambda k: k * k * (3 - 2 * k))(min(max(x, 0), 1)); how = lambda t: soft((t - q["comes"][0]) / q["comes"][1]) * (1 - soft((t - q["goes"][0]) / q["goes"][1]))
    if over is not None: return {t: np.clip(p * (1 - m[..., None] * how(t)) + .5, 0, 255).astype(np.uint8) for t, p in over.items()}
    n = next(v["frames"] for v in json.loads((ROOT / "edit/cut.json").read_text())["shots"] if v["id"] == shot) + 24; out = Path(out); out.parent.mkdir(parents=True, exist_ok=True); tmp = out.with_suffix(".part.mov")
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", "24", "-i", "-", "-c:v", "qtrle", "-pix_fmt", "argb", str(tmp)], stdin=subprocess.PIPE); a = np.zeros((h, w, 4), np.uint8); d = np.random.default_rng(3)
    for i in range(n): a[..., 3] = np.floor(m * how(i / 24) * 255 + d.random((h, w), np.float32) * (m > 0)).astype(np.uint8); p.stdin.write(a.tobytes())      # the edges are spread over the 8 bits by chance, so the slow coming has no steps
    p.stdin.close(); assert p.wait() == 0; os.replace(tmp, out); print("wrote", out, n, "pictures")


def kitchen(shot, still=None, out=None):
    import moves as V
    import romania_table_layers as lay
    import romania_table_move as R
    cut = json.loads((ROOT / "edit/cut.json").read_text())["shots"]; i = next(k for k, v in enumerate(cut) if v["id"] == shot); sec = cut[i]["frames"] / 24; go = V.spec(cut, i); longer = (sec + 1) / sec; src = ROOT / "out/stages/her_kitchen/final_wide.planes.npz"
    P = R.Planes(str(src)); q = next(p for p in P.planes if p["name"] == "room"); c = P.meta["cam"]; x0, y0, x1, y1 = q["box"]; w, h = c["res"]; z = np.zeros((h, w), np.float32); z[y0:y1, x0:x1] = cv2.resize(q["depth"], (x1 - x0, y1 - y0), interpolation=cv2.INTER_NEAREST)
    m = painted(NAMES[shot], z, c["f"], (c["right"][2], c["up"][2], c["fwd"][2]), float(P.meta.get("over", 1.0)))[y0:y1, x0:x1]; q["light"] = {k: paint(v, m) for k, v in q["light"].items()}
    W = R.Way(P, (1920, 1080), dict(push=go["zoom"] / 100 * longer, arc=go["arc"] * longer * 4 / 3), {**P.meta.get("gains", {}), **P.meta.get("states", {}).get("night", {})}); ev = float(P.meta.get("exposure", 0.0))
    if still is None: tmp = CACHE / f"{shot}.mp4"; CACHE.mkdir(parents=True, exist_ok=True); R.film(W, str(tmp), sec + 1, exposure=ev, ends=(True, False)); os.replace(tmp, out); return
    u = float(R.curve(round((sec + 1) * 24), True, False)[round(still * 24)]); lay.write(lay.sharp(lay.picture(W.frame(u, 1 + still, None, still / (sec + 1), still), ev)), str(out)); lay.graded(str(out))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "still": kitchen(a[1], float(a[2]), a[3])
    elif a[0] == "layer": [cloak(i, ROOT / f"out/gfx/layers/{i}.mov") for i in a[1:]]
    else: [kitchen(i, None, str(ROOT / f"out/clips/{i}.mp4")) for i in a[1:]]
