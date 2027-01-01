"""The chapters' names in the two rooms where a chapter begins, painted on the wall of the room itself: 2.00 "A Student" on the wall that the
television lights, 3.00 "The Same Night" in her kitchen under the lamp. (Chapter one has no name on the screen; "Twelve Pages" stands on the last
sheet, table/record.py.)

    <gfx python> gfx/chapter.py layer 2.00a 3.00a                   # out/gfx/layers/<shot>.mov: only the name, clear round it; the cut lays it over the room's own clip

The layer is black and lets a part of the wall through: whatever the light does to the wall it does to the name.
2.00: the camera stands still. The name comes with the first change of the television's light and goes with the last.
3.00: the camera moves. The name stands in metres on the plaster between the lamp and the table and is seen anew for every picture by the same camera as
the room's clip (scenes/stages/romania_table_move.py), so it lies still on the wall. It is laid bare letter by letter from the left, and goes the same way.
If the room's move is changed, "move" in NAMES must be changed with it and the layer made again.
"""
import json
import math
import os
import resource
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

# at: where the name's foot begins (picture, 0..1); flat: a piece of bare wall there (x0, y0, x1, y1), from which the wall's plane is taken; cap: metres
NAMES = {"2.00a": dict(text="A Student", at=(.612, .176), flat=(.31, .06, .66, .28), cap=.137, lets=.30, comes=(.708, .85), goes=(5.125, .95)), "3.00a": dict(text="The Same Night", at=(.062, .592), flat=(.03, .30, .19, .50), cap=.136, lets=(.45, .38), comes=(.708, .80), goes=(5.25, .80), move=dict(push=.08, arc=3))}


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
    return dict(a=a, px=px, run=(px * .3, X), corners=np.array([at(i, j) for i, j in ((0, 0), (W, 0), (W, H), (0, H))]), ends=np.array([at(px * .3, px * .9), at(X, px * .9)]), caps=np.array([at(i, j) for i in (px * .3, X) for j in (px * .4, px * 1.4)]), on=cv2.GaussianBlur(on.astype(np.float32), (0, 0), .7), far=c[2])


def seen(g, f, size, R=np.eye(3), T=np.zeros(3), say=False, ink=None):
    """The name as a camera sees it that stands at T and is turned by R (the first camera's axes: right, down, ahead): how much of each pixel is paint.
    ink: how strong it is from its first letter (0) to its last (1)."""
    w, h = size; d = np.array([1.0, -1.0, 1.0]); to = lambda p: (lambda q: np.stack([q[:, 0] / q[:, 2] * f + w / 2, q[:, 1] / q[:, 2] * f + h / 2], 1))((p * d - T) @ np.asarray(R).T); dst = to(g["corners"]); H, W = g["a"].shape; S = 4
    if say: c, e = to(g["caps"]), to(g["ends"]); print(f"name: wall {g['far']:.2f} m off, capitals {np.linalg.norm(c[1] - c[0]) * 1080 / h:.0f} px of 1080 at its beginning and {np.linalg.norm(c[3] - c[2]) * 1080 / h:.0f} at its end, from ({e[0][0] / w:.3f} {e[0][1] / h:.3f}) to ({e[1][0] / w:.3f} {e[1][1] / h:.3f})", flush=True)
    a = g["a"] if ink is None else g["a"] * ink((np.arange(W, dtype=np.float32) + .5 - g["run"][0]) / (g["run"][1] - g["run"][0]))[None, :]; big = cv2.GaussianBlur(a.astype(np.float32), (0, 0), max(.3, .32 * W / np.linalg.norm(dst[1] - dst[0]))); M = cv2.getPerspectiveTransform(np.array([(0, 0), (W, 0), (W, H), (0, H)], np.float32) - .5, (dst * S - .5).astype(np.float32))
    return cv2.resize(cv2.warpPerspective(big, M, (w * S, h * S), flags=cv2.INTER_LINEAR), (w, h), interpolation=cv2.INTER_AREA)


def painted(name, z, f, up, over=1.0):
    """How much of each sample of this picture is paint (0..1); what stands before the wall covers it."""
    g = stand(name, z, f, up, over); return seen(g, f * 1.0, z.shape[::-1], say=True) * g["on"]


def soft(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def cloak(shot, out=None, over=None):
    """The name as a clear layer. over: {second: picture} -> what it looks like there."""
    q = NAMES[shot]; w, h = 1920, 1080; n = next(v["frames"] for v in json.loads((ROOT / "edit/cut.json").read_text())["shots"] if v["id"] == shot) + 24; where = {"2.00a": lit_wall, "3.00a": her_wall}[shot](q, (w, h), n)
    if over is not None: return {t: np.clip(p * (1 - where(round(t * 24))[..., None]) + .5, 0, 255).astype(np.uint8) for t, p in over.items()}
    out = Path(out); out.parent.mkdir(parents=True, exist_ok=True); tmp = out.with_suffix(".part.mov"); there = lambda t: q["comes"][0] < t < sum(q["goes"])
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", "24", "-i", "-", "-c:v", "qtrle", "-pix_fmt", "argb", str(tmp)], stdin=subprocess.PIPE); a = np.zeros((h, w, 4), np.uint8); d = np.random.default_rng(3)
    for i in range(n): m = where(i) if there(i / 24) else np.zeros((h, w), np.float32); a[..., 3] = np.floor(m * 255 + d.random((h, w), np.float32) * (m > 0)).astype(np.uint8); p.stdin.write(a.tobytes())      # the edges are spread over the 8 bits by chance, so the slow coming has no steps
    p.stdin.close(); assert p.wait() == 0; os.replace(tmp, out); print("wrote", out, n, "pictures, at most", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024, "MB")


def lit_wall(q, size, n):
    """2.00: the wall behind his television. The camera stands still."""
    base = ROOT / "out/stages/student_room/final_wall_tv"; cam = json.loads(Path(f"{base}.camera.json").read_text()); z = cv2.resize(cv2.imread(f"{base}_depth.png", cv2.IMREAD_UNCHANGED).astype(np.float32) / 1000, size, interpolation=cv2.INTER_NEAREST)
    f = np.array(cam["looks"], float) if "looks" in cam else np.array((0, 1.0, 0)); r = np.cross(f, (0, 0, 1.0)); r /= np.linalg.norm(r); m = painted(q, z, float(cam.get("lens", 35)) / 36 * size[0], (0.0, float(np.cross(r, f)[2]), float(f[2]))); return lambda i: m * (1 - q["lets"]) * soft((i / 24 - q["comes"][0]) / q["comes"][1]) * (1 - soft((i / 24 - q["goes"][0]) / q["goes"][1]))


def her_wall(q, size, n):
    """3.00: the plaster between the lamp and the table in her kitchen. The camera moves: the name is seen anew for each picture, by the same camera as
    the room's clip (q["move"]: the words given to romania_table_move.py for it)."""
    import romania_table_move as R
    with np.load(ROOT / "out/stages/her_kitchen/final_wide.planes.npz") as P: meta = json.loads(str(P["meta"])); k = next(k for k, p in enumerate(meta["planes"]) if p["name"] == "room"); d = P[f"p{k}_m_depth"].astype(np.float32)      # only this: all its lights take a gigabyte
    c = meta["cam"]; x0, y0, x1, y1 = meta["planes"][k]["box"]; w, h = c["res"]; z = np.zeros((h, w), np.float32); z[y0:y1, x0:x1] = cv2.resize(d, (x1 - x0, y1 - y0), interpolation=cv2.INTER_NEAREST)
    over = float(meta.get("over", 1.0)); g = stand(q, z, c["f"], (c["right"][2], c["up"][2], c["fwd"][2]), over); W = R.Way.__new__(R.Way); W.move = dict(q["move"]); W.fo = c["f"] * over * size[0] / w; W.zp = float(W.move.get("depth", c["focus"])); r = 1 + W.move.get("push", 0.0); W.dolly = 2 * (r - 1) / (r + 1)
    o = W.move.get("hold", (.5, .5)); W.pivot = np.array([(o[0] - .5) * size[0] / W.fo, (o[1] - .5) * size[1] / W.fo, 1.0]) * W.zp; u = R.curve(n)
    # one letter after the other, as if the lamp's glow came along the wall: each needs three tenths of a second; the far word, in the softer edge of the light, is a little stronger
    run = lambda x, t, at: soft((t - at[0] - np.clip(x, 0, 1) * (at[1] - .3)) / .3); ink = lambda t: lambda x: (1 - np.interp(x, (0, 1), q["lets"])) * run(x, t, q["comes"]) * (1 - run(x, t, q["goes"])); return lambda i: seen(g, W.fo, size, *W.pose(float(u[min(i, n - 1)])), say=i in (40, 78, 140), ink=ink(i / 24))


if __name__ == "__main__":
    if sys.argv[1] != "layer": sys.exit(__doc__)
    for i in sys.argv[2:]: cloak(i, ROOT / f"out/gfx/layers/{i}.mov")
