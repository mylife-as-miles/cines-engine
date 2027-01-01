"""The empty Crown Court in motion: a real camera move through the finished pictures of scenes/stages/court.py, and in every frame the haze in
which the winter sun is seen to fall from the windows, with slow dust in it. No noise: for each pixel the way from the eye to the wall is
walked, and at each step it is asked whether the sun gets there through one of the three windows.

    <gfx python> gfx/court.py final 4.05b [4.07a ...]        # out/clips/<id>.mp4, graded, as long as the cut says and one second more
    <gfx python> gfx/court.py still wide SECOND out.png [--size 960x540] [--plates PREFIX]

Needs, from the stage: out/stages/court/final_<cam>.png with its .depth.npz; final_<cam>_bare.png with its own depth where something stands
near; final_dock.dim.png. The move is the editor's rule (edit/moves.py), so these clips sit among the others as if they were one hand's.
"""
import ast
import json
import math
import os
import sys
from pathlib import Path
import cv2
import numpy as np
from numba import njit, prange
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(HERE / "table"), str(ROOT / "edit"), str(ROOT.parent / "521-days-missing" / "tools")]
import film as F  # noqa: E402

WHERE = ROOT / "out/stages/court"
# cam: how thick the haze is, how much dust is to be seen, and what the sun does (seconds: it goes behind a cloud from .. to; None: it stays)
SHOTS = {"4.05b": dict(cam="wide", haze=1.0, dust=260, cloud=None), "4.07a": dict(cam="door", haze=.8, dust=120, cloud=None), "4.08a": dict(cam="reports", haze=.7, dust=160, cloud=None),
         "4.08b": dict(cam="bench", haze=1.1, dust=420, cloud=None), "4.10a": dict(cam="dock", haze=.9, dust=160, cloud=(1.2, 3.6))}
GOLDLESS = np.array((1.0, .972, .915), np.float32)                          # the light in the haze: a pale winter sun, never gold


def stage():
    """SUN and where the windows are, read from the stage (which only Blender can import)."""
    env = {}
    for n in ast.parse((ROOT / "scenes/stages/court.py").read_text()).body:
        if isinstance(n, ast.Assign) and any(isinstance(q, ast.Name) and q.id in ("X0", "WIN_Y", "SUN", "WINDOWS") or isinstance(q, ast.Tuple) for q in n.targets): exec(compile(ast.Module([n], []), "court", "exec"), env)
    return env["WINDOWS"], np.array(env["SUN"], float), env["SUN_ANGLE"]


@njit(cache=True)
def through(x, y, z, sx, sy, sz, X, ys, r, sill, spring, spread):
    """How much of the sun gets to a place (0..1) through the three round-headed windows."""
    k = (x - X) / sx
    if k <= 0: return 0.0
    b, c, s, best = y - k * sy, z - k * sz, .03 + k * spread, 0.0
    for q in ys:
        d = r - abs(b - q) if c < spring else r - math.hypot(b - q, c - spring); d = min(d, c - sill); v = min(max(d / s * .5 + .5, 0.0), 1.0); best = max(best, v * v * (3 - 2 * v))
    return best


@njit(parallel=True, cache=True)
def shafts(depth, eye, right, up, fwd, kx, ky, sun, X, ys, r, sill, spring, spread, t, steps=44, far=17.0):
    """The lit haze between the eye and what each pixel shows."""
    h, w = depth.shape; o = np.zeros((h, w), np.float32); sx, sy, sz = sun
    for j in prange(h):
        for i in range(w):
            a, b = (i + .5 - w / 2) * kx, -(j + .5 - h / 2) * ky; d = (fwd[0] + a * right[0] + b * up[0], fwd[1] + a * right[1] + b * up[1], fwd[2] + a * right[2] + b * up[2]); L = min(depth[j, i], far) if depth[j, i] > 0 else far; ds = L / steps; e = ((i * 73 + j * 151) % 64) / 64.0; c = 0.0
            for n in range(steps):
                s = (n + e) * ds; x, y, z = eye[0] + d[0] * s, eye[1] + d[1] * s, eye[2] + d[2] * s; v = through(x, y, z, sx, sy, sz, X, ys, r, sill, spring, spread)
                if v > 0: c += v * (1 + .30 * math.sin(1.9 * x + 1.1 * y - .21 * t) * math.sin(1.3 * y - 1.7 * z + .17 * t + 1) + .18 * math.sin(4.3 * x - 3.1 * z + .34 * t) * math.sin(3.7 * y + 2.9 * z - .29 * t)) * ds
            o[j, i] = c * math.sqrt(1 + a * a + b * b)
    return o


class Court:
    def __init__(s, shot, size=(1920, 1080), plates="final_"):
        import depth as E
        import dolly as D
        import moves as V
        s.q = q = SHOTS[shot]; s.w, s.h = size; cam = q["cam"]; cut = json.loads((ROOT / "edit/cut.json").read_text())["shots"]; i = next(k for k, v in enumerate(cut) if v["id"] == shot); s.seconds = cut[i]["frames"] / 24
        read = lambda p: cv2.resize(cv2.imread(str(p))[..., ::-1], size, interpolation=cv2.INTER_AREA if size[0] < 1900 else cv2.INTER_LANCZOS4); f = WHERE / f"{plates}{cam}.png"; a = np.ascontiguousarray(read(f)); z, lens = E.load(["near", str(f.with_suffix("")) + ".depth.npz"], size); back = None; bare = WHERE / f"{plates}{cam}_bare.png"
        if bare.exists(): zb, _ = E.load(["near", str(bare.with_suffix("")) + ".depth.npz"], size); back = D.beyond(z, np.ascontiguousarray(read(bare)), zb)
        m = V.spec(cut, i); longer = (s.seconds + 1) / s.seconds; m = {k: (v * longer if k in ("zoom", "x", "y", "arc") else v) for k, v in m.items()}      # the second that is over goes on at the same speed
        if cam == "dock": m.update(zoom=1.5, arc=0.0)
        mv, zoom, kept = V.rig(m, z, lens, size, wires=0); mv.pop("wires", None); Rig = V.rigged(); s.a = Rig(a, z, lens, dict(mv, frame=(zoom - 1) * 100), back=back); s.dim = None; print(f"court {cam}: {m} -> {mv}, enlarged {zoom:.3f}, kept {kept}", flush=True)
        if q["cloud"]: s.dim = Rig(np.ascontiguousarray(read(WHERE / f"{plates}{cam}.dim.png")), z, lens, s.a.move, gl=s.a.c, first=s.a, back=None)
        g = np.sqrt(np.where(z > 0, 1 / np.maximum(z, .2), 0))[::2, ::2]; s.kz = 250 / g.max(); s.far = Rig(np.ascontiguousarray(np.repeat((g * s.kz + .5).astype(np.uint8)[..., None], 3, 2)), z, lens, s.a.move, gl=s.a.c, first=s.a)
        W, s.sun, ang = stage(); s.win = (W["x"] - .25, np.array(W["y"], float), W["wide"] / 2 - .04, W["sill"] + .03, W["sill"] + W["high"] - W["wide"] / 2, math.tan(math.radians(ang / 2 + .6))); s.M = np.array(json.loads(Path(str(f.with_suffix("")) + ".depth.json").read_text())["matrix_world"])
        r = np.random.default_rng(4); n = q["dust"]; s.motes = np.stack([r.uniform(-1, 1, n), r.uniform(-1, 1, n), r.uniform(.9, 7.5, n) ** 1.0], 1); s.mv = np.stack([r.uniform(-.018, .018, n), r.uniform(-.018, .018, n), r.uniform(-.020, .004, n)], 1); s.ph, s.sz = r.uniform(0, 6.28, n), r.uniform(.5, 1.0, n)

    def eye(s, u):
        """The camera of the frame in the room: its place and its three axes."""
        R, T, l = s.a.pose(u); flip = np.diag((1.0, -1.0, -1.0)); B = s.M[:3, :3] @ flip; return s.M[:3, 3] + B @ T, B @ R.T[:, 0], -(B @ R.T[:, 1]), B @ R.T[:, 2], s.a.f / 2 * l * s.a.zoom

    def frame(s, t, curve=None):
        n = round((s.seconds + 1) * 24); k = int(round(t * 24)); c = s.curve(n); u = float(c[min(k, n - 1)]); o = s.a.frame(u).astype(np.float32); light = 1.0
        if s.dim: light = 1 - F.ease(*s.q["cloud"], t); o = s.dim.frame(u).astype(np.float32) * (1 - light) + o * light
        o /= 255; w_ = s.far.frame(u)[..., 0].astype(np.float32) / s.kz; hw, hh = s.w // 3, s.h // 3; d = cv2.resize(np.where(w_ > .004, 1 / np.maximum(w_ * w_, 1e-4), 0), (hw, hh), interpolation=cv2.INTER_NEAREST).astype(np.float32)
        e, r, up, f, fl = s.eye(u); k_ = 1 / (fl / 3); h = shafts(d, e, r, up, f, k_, k_, tuple(s.sun), *s.win, t); h = cv2.resize(cv2.GaussianBlur(h, (0, 0), 1.1), (s.w, s.h), interpolation=cv2.INTER_CUBIC)
        h = s.q["haze"] * light * (1 - np.exp(-.115 * np.maximum(h, 0))) * .62; air = .020 * (1 - np.exp(-np.minimum(np.where(w_ > .004, 1 / np.maximum(w_ * w_, 1e-4), 18), 18) / 9)) * (.5 + .5 * light); o = o + (1 - o) * (h[..., None] * GOLDLESS + air[..., None] * np.array((.86, .94, 1.0), np.float32))
        import halo
        return halo.halo((np.clip(s.specks(o, t, e, r, up, f, fl, 1 / np.maximum(w_ * w_, 1e-4), light), 0, 1) * 255 + .5).astype(np.uint8))

    def curve(s, n):
        import moves as V
        if not hasattr(s, "_c"): s._c = V.curve(n, True, False)
        return s._c

    def specks(s, o, t, e, r, up, f, fl, z, light):
        """Dust: what of it floats in the sun lights up, and only that."""
        P = s.M[:3, 3] + (s.M[:3, :3] @ np.stack([s.motes[:, 0] * s.motes[:, 2] * s.w / s.a.f * 1.05, s.motes[:, 1] * s.motes[:, 2] * s.h / s.a.f * 1.05, -s.motes[:, 2]])).T + s.mv * t + .012 * np.stack([np.sin(.9 * t + s.ph), np.sin(.7 * t + 2 * s.ph), np.sin(.8 * t + 3 * s.ph)], 1); q = P - e; d = q @ f
        for k in np.nonzero(d > .5)[0]:
            x, y = q[k] @ r / d[k] * fl + s.w / 2, s.h / 2 - q[k] @ up / d[k] * fl
            if not (3 < x < s.w - 4 and 3 < y < s.h - 4) or z[int(y), int(x)] < d[k]: continue
            v = through(*P[k], *s.sun, *s.win) * light * (.45 + .55 * math.sin(1.3 * t + s.ph[k]) ** 2)
            if v < .02: continue
            g = s.w / 1920 * (.75 + 1.1 * s.sz[k] / d[k] ** .6); R = int(3 * g) + 1; i, j = int(x), int(y); yy, xx = np.mgrid[max(j - R, 0):min(j + R + 1, s.h), max(i - R, 0):min(i + R + 1, s.w)]; b = np.exp(-((xx + .5 - x) ** 2 + (yy + .5 - y) ** 2) / (2 * g * g)) * v * .34; o[yy[0, 0]:yy[-1, 0] + 1, xx[0, 0]:xx[0, -1] + 1] += (b[..., None] * GOLDLESS).astype(np.float32)
        return o


if __name__ == "__main__":
    from title import grade, printed
    a = sys.argv[1:]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d; size = tuple(int(q) for q in opt("--size", "1920x1080").split("x"))
    if a[0] == "still": printed(Court(next(k for k, v in SHOTS.items() if v["cam"] == a[1]), size, opt("--plates", "final_")).frame(float(a[2])), a[3])
    else:
        for k in a[1:]: C = Court(k); F.clip(lambda t, w, h, i: C.frame(t), C.seconds + 1.0, ROOT / f"out/clips/{k}.mp4", size, vf=grade(C.frame(C.seconds / 2)))
