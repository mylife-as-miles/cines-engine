"""romania_table_move: pictures of the home places made of planes, and the camera that travels through them.

A camera with `planes` is rendered once for each plane: what lies outside the window, the room, the chair, the table, what stands on it, what stands
nearest (romania_table_layers.render_planes). Every plane is complete, also where a nearer one stands before it, has its own soft edge from the
lens, its own depth and every lamp by itself, and is lit by everything in the room: only the camera does not see the others. Laid over each other
they are the picture; moved each by its own depth they are the room, seen from a camera that goes by. Nothing tears and nothing is invented.
Flames, steam and snow are drawn between the planes, where they stand.

    <gfx python> -I romania_table_move.py <x.planes.npz> <out.png|out.mp4|edges> [size=1920x1080] [state=night] [lamp=1.3 window=2,2,2.4 homes=1>0@2.0+0.15 ...]
         [push=0.06] [arc=3] [rise=0] [truck=0 lift=0 metres] [hold=0.5,0.5] [from=0 to=1] [seconds=4] [fps=24] [t=1] [u=0.5] [but=things,near] [depth=x.layers.npz]

push: how much larger the thing in focus is at the end (less than nothing: the camera backs out); arc: degrees round it (+: to the right);
pin=1: the push ends at the still instead of passing it in the middle (the way out begins nearer and no border is reached). A still is
the picture as it was rendered (the middle of the way), or the one at `u`. `but` leaves planes out (what stands behind them is really there).
`lamp=1>0.4` travels over the shot, `homes=1>0@2.0+0.15` 2 s after its start within 0.15 s, `phone=0>1@0.7+0.1>0@2.6+0.4` comes and goes. A shot
cut in two: [whole=9.6,2.875] this clip is the part of one way of 9.6 s that begins at 2.875 s.

What else may move: [sway=lace:0.022] a plane that hangs breathes, its foot by so many metres; [draws=candle_a:0.16@1.5+3] a flame draws itself up once; [burn=candle_her:0.05] a candle grows shorter by so
much over the shot and its light comes from lower down; [slide=sun] the light goes from <sun>_1 over <sun> to <sun>_3; [car=0.4 car_for=3 car_gain=1]
a light goes by outside (her_kitchen_sweep.py, from <x>.sweep.npz); [hum=0.02 swing=0.5] the lamp over the table is never quite even and never quite still; [creep=chair:shade:0.8:right]
one light grows over one plane from one side to the other during the shot, by so much.
"""
import json
import math
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import romania_table_alive as live  # noqa: E402
import romania_table_layers as lay  # noqa: E402

cv2 = live.cv2
HANGS = ("lamp", "lamp_2", "bounce")
STRIPS = 6                                                         # for light that creeps over a thing
K = 60.0                                                           # light is laid on the frame as the eye sees it (its logarithm): no rings round small lights


def curve(n, soft_start=True, soft_end=True, slow=0.5):
    """u for each of n frames, the film's own way to start and stop (edit/moves.py): already going when the shot begins, still going when it ends."""
    x = (np.arange(4 * n) + 0.5) / (4 * n)
    rise = lambda q: np.clip(q / 0.38, 0, 1) ** 2 * (3 - 2 * np.clip(q / 0.38, 0, 1))
    v = (rise(x) if soft_start else 1.0) * (rise(1 - x) if soft_end else 1.0) * np.ones_like(x)
    s = np.concatenate([[0], np.cumsum(slow + (1 - slow) * v)])
    return np.interp(np.linspace(0, 1, max(n, 2)), np.linspace(0, 1, len(s)), s / s[-1])[:n]


_KERNEL = None


def kernels():
    global _KERNEL
    if _KERNEL is None:
        import numba as nb

        @nb.njit(parallel=True, fastmath=True, cache=False)
        def coded(S, V, f, a, K):
            """(h, w, 4): the plane's light with its lamps as they burn now, coded, and its alpha."""
            h, w, _ = S.shape
            out = np.empty((h, w, 4), np.float32)
            for j in nb.prange(h):
                for i in range(w):
                    for c in range(3):
                        v = S[j, i, c]
                        for q in range(V.shape[0]):
                            v += V[q, j, i, c] * f[q, c]
                        out[j, i, c] = math.log1p(max(v, 0.0) * K)
                    out[j, i, 3] = a[j, i]
            return out

        @nb.njit(parallel=True, fastmath=True, cache=False)
        def over(out, q, K):
            h, w, _ = out.shape
            for j in nb.prange(h):
                for i in range(w):
                    a = min(max(q[j, i, 3], 0.0), 1.0)
                    for c in range(3):
                        out[j, i, c] = out[j, i, c] * (1 - a) + math.expm1(min(max(q[j, i, c], 0.0), 12.0)) / K
        _KERNEL = (coded, over)
    return _KERNEL


def spread_depth(z, near, far_px, scale):
    """1/depth of a plane made ready to travel: known everywhere, each thing a little larger than it is (its soft edge goes with it), and beside it
    on the far side a slope instead of a step. near(w): pixels by which the lens spreads a thing at 1/depth w; far_px: how far two things in this
    plane may shift against each other (pixels of this map)."""
    w = np.where((z > 0) & (z < 1e5), 1.0 / np.maximum(z, 1e-3), 0).astype(np.float32)
    gone = (w <= 0).astype(np.uint8)
    if gone.any() and not gone.all():
        _, lab = cv2.distanceTransformWithLabels(gone, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        v = np.zeros(lab.max() + 1, np.float32)
        ok = gone == 0
        v[lab[ok]] = w[ok]
        w = v[lab]
    el = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    w = cv2.morphologyEx(w, cv2.MORPH_CLOSE, el(max(1, int(round(2 * scale)))))       # pin holes: weave, needles
    r = int(np.clip(round(near(w) + 2 * scale), 1, 14))
    w1 = cv2.dilate(w, el(r))
    s = float(np.clip(far_px, 1.5 * scale, 18 * scale))
    k = int(math.ceil(2 * s))
    w2 = cv2.GaussianBlur(cv2.dilate(w1, el(k)), (0, 0), s)
    return np.maximum(w1, np.minimum(w2, cv2.dilate(w1, el(k))))


def fall_off(z, a, near, per_w, scale):
    """The other way to make a plane's depth ready (fine=1), for several things at different depths in one plane on a long way: the depth of each thing goes
    as far as its own soft edge, then falls no more steeply than the picture can follow. So a saucer that is hardly nearer than the cup behind it bends
    the cup by nothing, and the empty part beside a near thing does not slide over a farther one. per_w: pixels a thing at 1/depth w moves, over w."""
    w = np.where((z > 0) & (z < 1e5), 1.0 / np.maximum(z, 1e-3), 0).astype(np.float32)
    ok = w > 0
    floor = float(np.percentile(w[ok], 0.5))
    _, lab = cv2.distanceTransformWithLabels((~ok).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    v = np.zeros(lab.max() + 1, np.float32)
    v[lab[ok]] = w[ok]
    el = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    own = cv2.dilate(((a > 0.004) | ok).astype(np.uint8), el(max(1, int(round(1.5 * scale))))) > 0
    w = np.where(own, v[lab], floor).astype(np.float32)
    w = cv2.morphologyEx(w, cv2.MORPH_CLOSE, el(max(1, int(round(2 * scale)))))
    slope = 0.7 / max(per_w, 1e-3)
    K = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8), np.ones((3, 3), np.uint8)
    r = int(np.clip(round(0.5 * near(w) + 1.5 * scale), 1, 6))     # what is nearer keeps its soft edge where it stands before something
    w = cv2.dilate(w, el(r))
    for i in range(400):
        n = np.maximum(w, np.maximum(cv2.dilate(w, K[0]) - slope, cv2.dilate(w, K[1]) - 1.414 * slope))
        if float(np.abs(n - w).max()) < 1e-6:
            break
        w = n
    return cv2.GaussianBlur(w, (0, 0), 0.8)


def along(a, spread):
    """The edge of a plane made even along itself and left as sharp as it is across. The light is cleaned in the render, the edge is not: two dozen looks
    for each pixel, a little more here and a little less there, and enlarged that is a row of small steps."""
    g = cv2.GaussianBlur(a, (0, 0), 0.8)
    x, y = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    b = lambda q: cv2.GaussianBlur(q, (0, 0), 1.6)
    xx, yy, xy = b(x * x), b(y * y), b(x * y)
    th = 0.5 * np.arctan2(2 * xy, xx - yy) + np.pi / 2             # along the edge
    sure = np.sqrt((xx - yy) ** 2 + 4 * xy * xy) / (xx + yy + 1e-6)      # 1 on a clean edge, 0 in a corner or on a tip
    L = np.clip((sure - 0.55) / 0.35, 0, 1) * (2.2 + spread / 6)
    Y, X = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    c, s_ = (np.cos(th) * L).astype(np.float32), (np.sin(th) * L).astype(np.float32)
    out, n = np.zeros_like(a), 0.0
    for k in np.linspace(-2, 2, 9):
        w = math.exp(-k * k / 2)
        out += w * cv2.remap(a, X + np.float32(k) * c, Y + np.float32(k) * s_, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        n += w
    return np.clip(out / n, 0, 1)


def run_out(box, a, S, V, W, z, size, spread):
    """A blurred thing that the edge of its plane cuts off goes on for as far as the lens spreads it, and fades."""
    n = int(math.ceil(0.5 * spread)) + 6
    cut = lambda v: bool(((v > 0.01) & (v < 0.6)).any())
    x0, y0, x1, y1 = box
    L, R, T, B = (n if inner and cut(v) else 0 for v, inner in ((a[:, 0], x0 > 0), (a[:, -1], x1 < size[0]), (a[0], y0 > 0), (a[-1], y1 < size[1])))
    if not (L or R or T or B):
        return box, a, S, V, W, z
    pad = ((T, B), (L, R))
    a_, S, W, z = np.pad(a, pad, "edge"), np.pad(S, pad + ((0, 0),), "edge"), np.pad(W, pad, "edge"), np.pad(z, pad)
    V = np.pad(V, ((0, 0),) + pad + ((0, 0),), "edge") if len(V) else V
    h, w = a_.shape
    past = np.hypot(np.maximum(np.maximum(L - np.arange(w), np.arange(w) - (w - 1 - R)), 0)[None], np.maximum(np.maximum(T - np.arange(h), np.arange(h) - (h - 1 - B)), 0)[:, None])
    end = np.exp(-past / max(1.0, spread / 7)) * np.clip((n - past) / 4, 0, 1)
    end = np.where(a_ < 0.6, end, 1.0).astype(np.float32)
    return (x0 - L, y0 - T, x1 + R, y1 + B), a_ * end, S * end[..., None], V * end[..., None] if len(V) else V, W, z


class Planes:
    """The file: one dict for each plane (name, box, alpha, depth, light), from far to near."""

    def __init__(s, path):
        with np.load(path) as z:
            s.meta = json.loads(str(z["meta"]))
            s.planes = []
            for j, p in enumerate(s.meta["planes"]):
                q = dict(p, light={n: z[f"p{j}_{n}"] for n in p["groups"]}, depth=z[f"p{j}_m_depth"].astype(np.float32), alpha=z[f"p{j}_m_alpha"].astype(np.float32) if f"p{j}_m_alpha" in z.files else None)
                s.planes.append(q)


class Way:
    def __init__(s, P, size, move=None, gains=None, vary=(), but=(), sway=None, burn=None, slide=(), passing=None, hum=0.0, swing=0.0, creep=None, fine=False):
        """move: push, arc, rise, truck, lift, hold; vary: groups whose gain changes in the shot; but: planes left out; sway {plane: metres};
        burn {candle: metres}; slide: lamps that wander from <n>_1 to <n>_3; passing(seconds since the start): more light, seen from the picture's own
        place (h, w, 3) or None, with passing.depth."""
        s.meta, s.size, s.move = P.meta, tuple(size), dict(move or {})
        s.sway, s.burn, s.slide, s.passing = dict(sway or {}), dict(burn or {}), tuple(slide), passing
        c = s.meta["cam"]
        s.gains = {**s.meta.get("gains", {}), **(gains or {})}
        for n in s.slide:                                          # all its places are kept as bright as the lamp itself
            s.gains.update({n + q: s.gains.get(n, 1.0) for q in ("_1", "_3")})
            vary = (*vary, n, n + "_1", n + "_3")
        for n in s.burn:
            s.gains[n + "_3"] = s.gains.get(n, 1.0)
            vary = (*vary, n + "_3")
        s.hum, s.swing = hum, swing
        s.creep = dict(creep or {})                                # {plane: (group, how much more of it at the end, the side it comes from)}
        if hum or swing:
            vary = (*vary, *HANGS)
        vary = (*vary, *(n + "_2" for n in vary))
        flick = set(live.breath(s.meta, 0.0))
        g = lambda n: np.broadcast_to(np.asarray(live.gain_of(s.gains, n), np.float32), (3,))
        s.over = float(s.meta.get("over", 1.0))
        s.fs, (s.ws, s.hs) = c["f"], c["res"]                      # the lens in pixels of the render
        s.fo = s.fs * s.over * s.size[0] / s.ws                    # and of the frame: the picture as it was planned, its margin kept for the way
        s.zp = float(s.move.get("depth", c["focus"]))
        s.names = []
        s.P = []
        r = 1 + s.move.get("push", 0.0)
        s.pin = float(s.move.get("pin", 0.5))                      # where on the way the push stands at the still
        s.dolly = (r - 1) / (s.pin + r * (1 - s.pin))
        h = s.move.get("hold", (0.5, 0.5))
        s.pivot = np.array([(h[0] - 0.5) * s.size[0] / s.fo, (h[1] - 0.5) * s.size[1] / s.fo, 1.0]) * s.zp
        far = max(np.linalg.norm(s.pose(u)[1]) for u in (0.0, 1.0)) * s.fs * 2      # pixels of the render that a thing at 1 m goes by, at most
        co = lambda w: float(live.coc(c, 1.0 / max(float(np.percentile(w, 90)), 1e-3))) / 2
        for p in P.planes:
            if p["name"] in but:
                continue
            x0, y0, x1, y1 = p["box"]
            G = {n: np.maximum(np.nan_to_num(a.astype(np.float32)), 0) * g(n) for n, a in p["light"].items()}
            vary_ = [n for n in G if (n in flick or n in vary) and G[n].max() > 1e-5]
            S = sum((a for n, a in G.items() if n not in vary_), np.zeros((y1 - y0, x1 - x0, 3), np.float32))
            V = np.stack([G[n] for n in vary_]) if vary_ else np.zeros((0, 1, 1, 3), np.float32)
            if p["name"] in s.creep and s.creep[p["name"]][0] in G:    # light that comes over a thing from one side: its group cut into soft strips that grow one after the other
                n, _, side = s.creep[p["name"]]
                if n in vary_:
                    V, vary_ = np.delete(V, vary_.index(n), 0), [q for q in vary_ if q != n]
                else:
                    S = S - G[n]
                hi, wi = S.shape[:2]
                q = np.linspace(0, STRIPS - 1, wi, dtype=np.float32)[None, :] if side in ("left", "right") else np.linspace(0, STRIPS - 1, hi, dtype=np.float32)[:, None]
                q = STRIPS - 1 - q if side in ("right", "bottom") else q
                band = [np.broadcast_to(0.5 - 0.5 * np.cos(np.pi * np.clip(1 - np.abs(q - i), 0, 1)), (hi, wi))[..., None] * G[n] for i in range(STRIPS)]
                V = np.stack([*(V if len(V) else []), *band]).astype(np.float32)
                vary_ = [*vary_, *(f"{n}~{i}" for i in range(STRIPS))]
            d = p["depth"]
            k = d.shape[1] / (x1 - x0)                             # the depth may be finer than the light
            if k > 1:
                d = cv2.resize(d, (x1 - x0, y1 - y0), interpolation=cv2.INTER_NEAREST)
            a = p["alpha"]
            w = 1.0 / np.maximum(d[(d > 0) & (d < 1e5)], 1e-3) if ((d > 0) & (d < 1e5)).any() else np.array([0.1])
            apart = far * float(np.percentile(w, 98) - np.percentile(w, 2)) / 2
            W = fall_off(d, np.clip(a, 0, 1), co, 0.5 * far, s.ws / 1920) if fine and a is not None and (d > 0).any() and apart > 1 else spread_depth(d, co, 0.8 * apart, s.ws / 1920)
            box, al = (x0, y0, x1, y1), np.ones(S.shape[:2], np.float32) if a is None else np.clip(a, 0, 1)
            if a is not None:
                spread = float(live.coc(c, 1.0 / max(float(np.median(w)), 1e-3)))
                al = along(al.astype(np.float32), spread)
                box, al, S, V, W, d = run_out(box, al, S, V, W, d, (s.ws, s.hs), spread)
            s.P.append(dict(name=p["name"], box=box, S=S, V=V, vary=vary_, a=al, W=W, z=d, whole=a is None,
                            items=[it for it in s.meta.get("alive", []) if it.get("plane") == p["name"]], code=None))
        if s.passing is not None:
            d = s.passing.depth
            W = spread_depth(d, co, 2.0, s.ws / 1920)
            s.cross = dict(name="passing", box=(0, 0, d.shape[1], d.shape[0]), W=W, whole=True)
        s.ones = np.ones((s.size[1], s.size[0]), np.float32)
        s.ones3 = np.repeat(s.ones[..., None], 3, 2)

    # ------------------------------------------------------------ the camera
    def pose(s, u):
        """R (first camera to second) and where the second stands, in the first one's own axes: right, down, forward."""
        m, k = s.move, u - 0.5
        a, b = math.radians(m.get("arc", 0.0) * k), math.radians(m.get("rise", 0.0) * k)
        ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
        R = np.array([[1, 0, 0], [0, cb, sb], [0, -sb, cb]]) @ np.array([[ca, 0, -sa], [0, 1, 0], [sa, 0, ca]])
        d = 1 - s.dolly * (u - s.pin)
        T = s.pivot - R.T @ (s.pivot * d)
        return R, T + np.array([m.get("truck", 0.0) * k, -m.get("lift", 0.0) * k, 0.0])

    def cam(s, u):
        """The same in the words of romania_table_alive."""
        c = s.meta["cam"]
        R, T = s.pose(u)
        ax = np.stack([np.array(c["right"], float), -np.array(c["up"], float), np.array(c["fwd"], float)])
        n = R @ ax
        return dict(c, loc=(np.array(c["loc"], float) + T @ ax).tolist(), right=n[0].tolist(), up=(-n[1]).tolist(), fwd=n[2].tolist(), f=s.fo, res=list(s.size), focus=c["focus"] - s.dolly * (u - s.pin) * s.zp)

    def reach(s, p, R, T, more=6):
        """The part of the frame in which this plane may be seen from the moved camera: its four borders at its nearest and its farthest, turned and
        shifted as the camera is. (Once only the shift was counted and not the turn: a towel far behind lost its end in a straight line.)"""
        w, h = s.size
        x0, y0, x1, y1 = p["box"]
        xs, ys = np.meshgrid((np.linspace(x0, x1, 9) - s.ws / 2) / s.fs, (np.linspace(y0, y1, 9) - s.hs / 2) / s.fs)
        d = np.stack([xs.ravel(), ys.ravel(), np.ones(xs.size)], 1)
        X, Y = [], []
        for W in np.percentile(p["W"], (0, 1, 50, 99, 100)):
            q = (d - np.asarray(T)[None] * float(W)) @ R.T             # (ray / W - T) seen by the second camera, times W
            ok = q[:, 2] > 1e-3
            X.append(q[ok, 0] / q[ok, 2] * s.fo + w / 2)
            Y.append(q[ok, 1] / q[ok, 2] * s.fo + h / 2)
        X, Y = np.concatenate(X), np.concatenate(Y)
        return max(0, int(X.min()) - more), max(0, int(Y.min()) - more), min(w, int(math.ceil(X.max())) + more), min(h, int(math.ceil(Y.max())) + more)

    def maps(s, p, R, T, still):
        """Which place of the plane each pixel of the frame shows: two maps, and the part of the frame they are for."""
        w, h = s.size
        x0, y0, x1, y1 = p["box"]
        W = p["W"]
        X0, Y0, X1, Y1 = s.reach(p, R, T)
        if p["whole"]:
            X0, Y0, X1, Y1 = 0, 0, w, h
        if X1 - X0 < 2 or Y1 - Y0 < 2:
            return None
        n = 2                                                      # the way things shift is smooth: worked out for every second pixel
        gx = np.arange(X0, X1 + n, n, dtype=np.float32) + n / 2
        gy = np.arange(Y0, Y1 + n, n, dtype=np.float32) + n / 2
        rx, ry = np.meshgrid((gx - w / 2) / s.fo, (gy - h / 2) / s.fo)
        M = R.T.astype(np.float32)
        dx, dy, dz = (M[i, 0] * rx + M[i, 1] * ry + M[i, 2] for i in range(3))
        sx, sy = dx / dz, dy / dz
        if not still:
            for _ in range(6):
                W_ = cv2.remap(W, (sx * s.fs + s.ws / 2 - x0 - 0.5).astype(np.float32), (sy * s.fs + s.hs / 2 - y0 - 0.5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
                q = (1 - T[2] * W_) / dz                           # everything over the depth: z'/z = (1 - Tz/z)/dz
                sx, sy = dx * q + T[0] * W_, dy * q + T[1] * W_
        sx, sy = sx * s.fs + s.ws / 2 - x0 - 0.5, sy * s.fs + s.hs / 2 - y0 - 0.5
        fx = (np.arange(X0, X1, dtype=np.float32) + 0.5 - (X0 + n / 2)) / n
        fy = (np.arange(Y0, Y1, dtype=np.float32) + 0.5 - (Y0 + n / 2)) / n
        mx, my = np.meshgrid(fx, fy)
        up = lambda a: cv2.remap(a.astype(np.float32), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if still:
            return up(sx), up(sy), (X0, Y0, X1, Y1)
        return up(sx), up(sy), (X0, Y0, X1, Y1)

    # ------------------------------------------------------------ what moves by itself
    def breathe(s, p, mx, my, t):
        """Cloth that hangs from a rail in the draught of an old window: still at the top, its foot goes out and comes back, and a slow fold runs down it."""
        r = np.nonzero((p["a"] > 0.4).any(1))[0]
        top, foot = float(r[0]), float(r[-1]) + 1
        if p["box"][1] <= 0:                                       # its rail is above the picture
            top = foot - max(foot - top, 2.0 * s.fs / float(np.median(p["z"][p["z"] > 0])))
        v = np.clip((my - top) / (foot - top), 0, 1.1)
        x = mx / max(1, p["a"].shape[1])
        px = s.sway[p["name"]] * s.fs / float(np.median(p["z"][p["z"] > 0]))
        g = v ** 1.5 * px
        a = 0.62 * np.sin(2 * math.pi * t / 4.4 - 1.5 * v + 1.4 * x) + 0.30 * np.sin(2 * math.pi * t / 2.3 - 3.6 * v + 5.0 * x) + 0.12 * np.sin(2 * math.pi * t / 1.3 - 6.0 * v + 11.0 * x)
        return mx - (g * a).astype(np.float32), my + (0.22 * g * np.abs(a)).astype(np.float32)

    def shorter(s, p, mx, my, down):
        """The candle of this plane, `down` {name: metres} shorter: its top comes down along the rest of it."""
        for it in p["items"]:
            d = down.get(it["name"])
            if not d:
                continue
            c = s.meta["cam"]
            _, y0, z = (float(q[0]) for q in live.project(c, it["at"]))
            cut, px = y0 - p["box"][1] + 0.016 * s.fs / z, d * s.fs / z
            k = np.clip((cut + px - my) / 1.5 + 0.5, 0, 1)         # above this line the picture is the top of the candle, lowered
            my = np.where(k > 0.5, my - np.float32(px), my).astype(np.float32)
        return mx, my

    # ------------------------------------------------------------ a frame
    def frame(s, u=0.5, t=1.0, gains=None, x=0.0, since=None):
        """Scene light (h, w, 3) at u along the way and t seconds; x: the share of the shot that is over; since: seconds since its start."""
        coded, over = kernels()
        now = {**s.gains, **(gains or {})}
        flick = live.breath(s.meta, t)
        if s.hum or s.swing:                                       # a lamp on its flex: its light is never quite even, and it has not quite stopped swinging (from one of its two places to the other)
            a, b = 1 + s.hum * live.wander(t, 0.55, 17), s.swing * math.sin(2 * math.pi * t / 2.05 + 0.4) * (0.8 + 0.2 * live.wander(t, 0.2, 5))
            for n in HANGS:
                flick[n] = a * (1 + (b if n == "lamp" else -b if n == "lamp_2" else 0.0))
        was_ = lambda n: np.broadcast_to(np.asarray(live.gain_of(s.gains, n), np.float32), (3,))
        for n in s.slide:
            for q, at in (("_1", 0.0), ("", 0.5), ("_3", 1.0)):
                now[n + q] = was_(n) * max(0.0, 1 - abs(x - at) / 0.5)
        down = {}
        for n, d in s.burn.items():
            down[n] = d * x
            flick[n + "_3"] = 0.5 * (flick.get(n, 1.0) + flick.get(n + "_2", 1.0)) * x
            flick[n], flick[n + "_2"] = flick.get(n, 1.0) * (1 - x), flick.get(n + "_2", 1.0) * (1 - x)
        R, T = s.pose(u)
        still = (abs(u - 0.5) < 1e-9 and s.pin == 0.5) or not any(s.move.get(q) for q in ("push", "arc", "rise", "truck", "lift"))
        out = np.zeros((s.size[1], s.size[0], 3), np.float32)
        cam = s.cam(0.5 if still else u)
        g = dict(now)
        for it in s.meta.get("alive", []):                         # a flame is as bright as the light it gives
            if it["name"] not in g and it.get("light") in g:
                g[it["name"]] = float(np.mean(g[it["light"]]))
        L = {}
        for it in s.meta.get("alive", []):
            L["m_" + it["name"]], L["s_" + it["name"]] = s.ones3, s.ones
        for p in s.P:
            m = s.maps(p, R, T, still)
            if m is not None:
                f = np.ones((len(p["vary"]), 3), np.float32)
                for i, n in enumerate(p["vary"]):
                    n, _, strip = n.partition("~")
                    was = was_(n)
                    f[i] = np.broadcast_to(np.asarray(live.gain_of(now, n), np.float32), (3,)) / np.maximum(was, 1e-9) * np.float32(flick.get(n, 1.0))
                    if strip:
                        f[i] *= 1 + s.creep[p["name"]][1] * float(live.smooth(1.5 * x - 0.5 * int(strip) / (STRIPS - 1) * 1.6 + 0.1))
                if p["code"] is None or not np.array_equal(p["code"][0], f):
                    p["code"] = (f, coded(p["S"], p["V"], f, p["a"], np.float32(K)))
                mx, my, (X0, Y0, X1, Y1) = m
                if p["name"] in s.sway:
                    mx, my = s.breathe(p, mx, my, t)
                if down:
                    mx, my = s.shorter(p, mx, my, down)
                q = cv2.remap(p["code"][1], mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
                over(out[Y0:Y1, X0:X1], q, np.float32(K))
            for it in p["items"]:
                b = g.get(it["name"], 1.0)
                if b and it["kind"] == "screen":                   # card=0>1@0.9+0.3: when the card comes
                    it = dict(it, card=float(np.mean(now.get("card", 1.0))))
                if b:
                    if down.get(it["name"]):
                        lower = lambda q: [q[0], q[1], q[2] - down[it["name"]]]
                        it = dict(it, at=lower(it["at"]), pane=[lower(q) for q in it["pane"]])
                    live.DRAW[it["kind"]](cam, it, L, t, out, float(b))
        if s.passing is not None and since is not None:
            a = s.passing(since)
            if a is not None:
                mx, my, _ = s.maps(s.cross, R, T, still)
                out += np.maximum(cv2.remap(a, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), 0)
        return out

    def past(s, us, t=1.0, least=0.02, slack=1.0):
        """Does a plane come to its own border inside the picture? For each plane and side how many pixels of the frame are drawn out of its last row, how
        large that part of the frame is, and how much wider the render must be (`over`) for it not to happen: [(u, plane, side, pixels, share, over)].
        Only what is seen counts: where the plane is there (alpha over `least`) and nothing nearer covers it."""
        out = []
        w, h = s.size
        for u in us:
            R, T = s.pose(u)
            still = (abs(u - 0.5) < 1e-9 and s.pin == 0.5) or not any(s.move.get(q) for q in ("push", "arc", "rise", "truck", "lift"))
            seen = np.ones((h, w), np.float32)
            for p in reversed(s.P):
                m = s.maps(p, R, T, still)
                if m is None:
                    continue
                mx, my, (X0, Y0, X1, Y1) = m
                a = cv2.remap(p["a"], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
                there = a * seen[Y0:Y1, X0:X1] > least
                ph, pw = p["a"].shape
                for side, d, half in (("left", -0.5 - mx, s.ws), ("right", mx - pw + 0.5, s.ws), ("top", -0.5 - my, s.hs), ("bottom", my - ph + 0.5, s.hs)):
                    bad = there & (d > slack)
                    if int(bad.sum()) > 30:
                        g = float(d[bad].max())
                        out.append((round(float(u), 3), p["name"], side, round(g * s.fo / s.fs, 1), round(float(bad.mean()) * (X1 - X0) * (Y1 - Y0) / (w * h), 5), round(s.over * (1 + 2 * g / half), 3)))
                for side, v, cut in (("left", there[:, 0], X0 > 0), ("right", there[:, -1], X1 < w), ("top", there[0], Y0 > 0), ("bottom", there[-1], Y1 < h)):
                    inside = (mx > 0) & (mx < pw - 1) & (my > 0) & (my < ph - 1)
                    at = {"left": inside[:, 0], "right": inside[:, -1], "top": inside[0], "bottom": inside[-1]}[side]
                    if cut and int((v & at).sum()) > 3:                # the part of the frame it is drawn in was taken too small
                        out.append((round(float(u), 3), p["name"], side + "*", 0.0, round(float((v & at).sum()) / (w * h), 5), round(s.over, 3)))
                seen[Y0:Y1, X0:X1] *= 1 - a
        return out

    def depth(s):
        """Metres along the camera's axis for the still, as it is framed: what stands foremost at each pixel; 0 where there is nothing."""
        w, h = s.size
        out = np.zeros((h, w), np.float32)
        I = np.eye(3)
        for p in s.P:
            m = s.maps(p, I, np.zeros(3), True)
            if m is None:
                continue
            mx, my, (X0, Y0, X1, Y1) = m
            z = cv2.remap(p["z"], mx, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
            a = cv2.remap(p["a"], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            ok = (z > 0) & (z < 1e5) & (a > 0.5)
            out[Y0:Y1, X0:X1][ok] = z[ok]
        return out


# ---------------------------------------------------------------- a shot
ENCODE = ["-c:v", "libx264", "-preset", "medium", "-crf", "16", "-aq-mode", "3", "-psy-rd", "1.0:0.3", "-pix_fmt", "yuv420p", "-g", "500",
          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart"]      # as edit/film.py has it


def film(W, path, seconds, fps=24, t0=1.0, first=0.0, last=1.0, gains=None, exposure=0.0, grade=None, ends=(True, True), whole=None):
    """gains(seconds since the start, share of the shot) -> {group: gain}."""
    n = int(round(seconds * fps))
    if whole:                                                      # this clip is a part of one longer way: (its seconds, where in it this clip begins)
        long, at = int(round(whole[0] * fps)), int(round(whole[1] * fps))
        u = first + (last - first) * curve(max(long, at + n), *ends)[at:at + n]
    else:
        u = first + (last - first) * curve(n, *ends)
    w, h = W.size
    bad = W.past(u[np.unique(np.linspace(0, n - 1, 5).astype(int))])      # never unseen: a plane drawn out of its last row of pixels
    for b in bad:
        print("EDGE u=%.3f: %s ends inside the picture on the %s, %.1f px are made up (%.4f of the frame); the render must be %.3f times as wide as the picture" % b, flush=True)
    if bad and os.environ.get("EDGE") != "ok":
        raise SystemExit(f"EDGE {path}: not filmed; render that plane wider (`over` of the camera), travel less, or look at it and say EDGE=ok")
    p = end = None
    for i in range(n):
        lin = W.frame(float(u[i]), t0 + i / fps, gains(i / fps, i / max(1, n - 1)) if gains else None, i / max(1, n - 1), i / fps)
        px = lay.sharp(lay.picture(lin, exposure, seed=i))
        if p is None:
            end = lay.Finish(path, px, grade)
            p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-vf", end.vf + ",scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                                  "-threads", os.environ.get("OMP_NUM_THREADS", "2"), *ENCODE, path], stdin=subprocess.PIPE)
        p.stdin.write(end.glow(px).tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError("ffmpeg failed")
    print(f"FILM {path} {n} frames {w}x{h}", flush=True)


def travels(v):
    """"0>1@0.7+0.1>0@2.6+0.4" -> (what it is at (seconds, share of the shot), its greatest value)."""
    num = lambda q: np.asarray([float(w) for w in q.split(",")] if "," in q else float(q), float)
    first, *legs = v.split(">")
    at, top = num(first), num(first)
    steps = []
    for leg in legs:
        q, _, when = leg.partition("@")
        s0, _, d = when.partition("+")
        steps.append((at, num(q), float(s0) if when else None, float(d or 0.1)))
        at = num(q)
        top = np.maximum(top, at)                                  # the picture is kept at its brightest, the shot takes away

    def f(s, x):
        y = steps[0][0]
        for a, b, s0, d in steps:
            k = x if s0 is None else live.smooth((s - s0) / max(1e-3, d))
            y = y + (b - a) * k
        return y
    return f, top.tolist()


def main(argv):
    src, dst = argv[:2]
    P = Planes(src)
    arg = dict(a.split("=", 1) for a in argv[2:] if "=" in a)
    take = lambda n, d: type(d)(arg.pop(n, d))
    size = tuple(int(q) for q in arg.pop("size", "1920x1080").split("x"))
    num = lambda q: [float(v) for v in q.split(",")] if "," in q else float(q)
    state = arg.pop("state", "")
    gains = {**P.meta.get("gains", {}), **P.meta.get("states", {}).get(state, {})}
    move = {n: float(arg.pop(n)) for n in ("push", "arc", "rise", "truck", "lift", "depth_of", "pin") if n in arg}
    if "depth_of" in move:
        move["depth"] = move.pop("depth_of")
    if "hold" in arg:
        move["hold"] = num(arg.pop("hold"))
    secs, fps, t, u, a0, a1, ex = take("seconds", 4.0), take("fps", 24), take("t", 1.0), take("u", 0.5), take("from", 0.0), take("to", 1.0), take("exposure", float(P.meta.get("exposure", 0.0)))
    but, deep = tuple(q for q in arg.pop("but", "").split(",") if q), arg.pop("depth", None)
    ends = tuple(q == "soft" for q in arg.pop("ends", "soft,soft").split(","))
    whole = num(arg.pop("whole")) if "whole" in arg else None
    pairs = lambda n: {a: float(b) for a, b in (q.split(":") for q in arg.pop(n, "").split(",") if q)}
    sway, burn, slide = pairs("sway"), pairs("burn"), tuple(q for q in arg.pop("slide", "").split(",") if q)
    for q in [q for q in arg.pop("draws", "").split(",") if q]:    # draws=candle_a:0.16@1.5+3.0: this flame draws itself up by so much, from so many seconds on, for so long
        n, _, v = q.partition(":")
        much, _, when = v.partition("@")
        s0, _, d = when.partition("+")
        for it in P.meta["alive"]:
            if it["name"] == n:
                it.setdefault("lift", []).append((float(much), float(s0) + (t if dst.endswith(".mp4") else float(os.environ.get("T0", "1"))), float(d)))
    passing = None
    if "car" in arg:
        import her_kitchen_sweep as sweep
        passing = sweep.passing(src.replace(".planes.npz", ".sweep.npz"), float(arg.pop("car")), take("car_for", 3.4), take("car_gain", 0.5), arg.pop("car_way", ""))
    for q in [q for q in arg.pop("fall", "").split(",") if q]:     # fall=snow:0.7:0.3:1.15: how fast, how slanted and how large these flakes are
        n, v, lean, size_ = (q.split(":") + ["0.16", "1"])[:4]
        for it in P.meta["alive"]:
            if it["name"] == n:
                it.update(speed=float(v), lean=float(lean), size=it.get("size", 1.0) * float(size_))
    hum, swing, fine = float(arg.pop("hum", 0.0)), float(arg.pop("swing", 0.0)), bool(float(arg.pop("fine", 0)))
    creep = {a: (b, float(c), d) for a, b, c, d in (q.split(":") for q in arg.pop("creep", "").split(",") if q)}
    if swing and not any("lamp_2" in p["groups"] for p in P.meta["planes"]):      # a picture from before the lamp was a pair
        swing = 0.0
    timed, base = {}, {}
    for n, v in arg.items():
        if ">" in v:
            timed[n], base[n] = travels(v)
        else:
            base[n] = num(v)
    W = Way(P, size, move, {**gains, **base}, tuple(timed), but, sway, burn, slide, passing, hum, swing, creep, fine)
    if dst == "edges":                                             # only asks: does any plane end inside the picture on this way?
        n = int(round(secs * fps))
        us = a0 + (a1 - a0) * (curve(int(round(whole[0] * fps)), *ends)[int(round(whole[1] * fps)):][:n] if whole else curve(n, *ends))
        bad = W.past(us[np.unique(np.linspace(0, len(us) - 1, 3).astype(int))])
        print("EDGES", os.path.basename(src), "over %.3f" % W.over, "u %.3f to %.3f" % (us[0], us[-1]), "clean" if not bad else "", flush=True)
        for b in bad:
            print("   u=%.3f %-8s %-6s %6.1f px %.4f of the frame, over %.3f" % b, flush=True)
        return
    at = (lambda s, x: {n: f(s, x) for n, f in timed.items()}) if timed else None
    if dst.endswith(".mp4"):
        film(W, dst, secs, fps, t, a0, a1, at, ex, ends=ends, whole=whole)
        return
    since = t - float(os.environ.get("T0", "1"))                   # a single picture out of a shot that begins at 1 s
    x = float(np.clip(since / secs, 0, 1))
    px = lay.sharp(lay.picture(W.frame(u, t, at(since, x) if at else None, x, since), ex))
    lay.write(px, dst)
    lay.luma(lay.graded(dst))
    if deep:                                                       # for the editor: how far everything in this still is, and the lens as planned
        c = dict(P.meta["cam"])
        c.update(mm=c["mm"] * W.over, fstop=(c["fstop"] or 0) * W.over, f=W.fo, res=list(size))
        np.savez_compressed(deep, m_depth=W.depth()[..., None].astype(np.float16), meta=np.array(json.dumps(dict(cam=c, gains={}, alive=[], of=os.path.basename(src)))))


if __name__ == "__main__":
    main(sys.argv[1:])
