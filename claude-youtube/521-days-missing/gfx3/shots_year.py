"""The year: 521 days as a road of glazed tiles over still water, seven to the row (Sunday to Saturday, real weekdays), one turn
of the helix to a year. Day 1 is 30 May 2025, day 521 is 1 November 2026. A day waits blank side up, lifts, turns over, rests.
04-01: brakes at August. 04-03: the rush to December. 04-04: round again to May, over last May. 08-05: the whole of it."""
import datetime as dt, math
import cv2
import moderngl
import numpy as np
import skia
from gl import Camera, HERE, SIGNAL, Track, cl, halton, io, mixf, out, ss
from terrain import face, tracked

N = 521; D0 = dt.date(2025, 5, 29); DATES = [D0 + dt.timedelta(k) for k in range(1, N + 1)]
assert DATES[-1] == dt.date(2026, 11, 1) and DATES[-1].weekday() == 6
WP, LP, TH = 1.10, 2.10, .26                                  # pitch across, pitch along, thickness
TURN = 365.25 / 7; R = TURN * LP / (2 * math.pi); RISE = 8.0; WATER = -3.2
Z = np.array([0., 0., 1.])
def day(y, m, d=1): return (dt.date(y, m, d) - D0).days
def rowof(k): return (k + 4) / 7                               # weeks since Sunday 25 May 2025
def unit(v): return v / np.linalg.norm(v)


def road(row, lat=0.0, h=0.0):
    """Centre line of the road at a week number: point, across (outward), along, up."""
    a = 2 * math.pi * row / TURN; q = 2 * math.pi / TURN; er = np.array([math.cos(a), math.sin(a), 0]); et = np.array([-math.sin(a), math.cos(a), 0])
    z = RISE * row / TURN + .75 * math.sin(3 * a + .6); dz = RISE / TURN + .75 * 3 * q * math.cos(3 * a + .6); b = math.radians(4 + 3 * math.sin(2 * a + 1.))
    T = unit(et * R * q + Z * dz); A = er * math.cos(b) + Z * math.sin(b); A = unit(A - T * (A @ T)); U = np.cross(A, T); C = er * R + Z * z
    return C + A * lat + U * h, A, T, U


class Path:
    """The same road, held at one row and opened: `turn(back)` is how far the way back swings (radians) at a distance behind that
    row, `level(back)` its height. m = 0 is the ring of the year, m = 1 the open road. Its length never changes."""
    RR = np.linspace(-1.5, 80, 1631)
    def __init__(s, row, turn, level):
        s.i = int(round(np.interp(row, s.RR, np.arange(len(s.RR))))); a = 2 * math.pi * s.RR / TURN; s.h0 = a + math.pi / 2; back = np.maximum((s.RR[s.i] - s.RR) * LP, -12.)
        s.h1 = s.h0[s.i] + turn(back); s.z0 = RISE * s.RR / TURN + .75 * np.sin(3 * a + .6); s.z1 = level(back); s.b0 = np.radians(4 + 3 * np.sin(2 * a + 1.)); s.p = np.array([math.cos(a[s.i]), math.sin(a[s.i])]) * R

    def frame(s, m, mz):
        h = s.h0 + (s.h1 - s.h0) * m; z = s.z0 + (s.z1 - s.z0) * mz; d = (s.RR[1] - s.RR[0]) * LP; b = s.b0 * (1 - m)
        xy = np.array([np.r_[0, np.cumsum((f[1:] + f[:-1]) / 2)] * d for f in (np.cos(h), np.sin(h))]).T; xy += s.p - xy[s.i]
        T = np.c_[np.cos(h), np.sin(h), np.gradient(z, d)]; T /= np.linalg.norm(T, axis=1)[:, None]; A = np.c_[np.sin(h) * np.cos(b), -np.cos(h) * np.cos(b), np.sin(b)]; A -= T * (A * T).sum(1)[:, None]; A /= np.linalg.norm(A, axis=1)[:, None]
        return np.c_[xy, z], A, T, np.cross(A, T), np.gradient(h, d)

    def at(s, F, rows):
        x = (np.atleast_1d(np.asarray(rows, float)) - s.RR[0]) / (s.RR[1] - s.RR[0]); i = np.clip(x.astype(int), 0, len(s.RR) - 2); u = x - i; return [f[i] * ((1 - u)[:, None] if f.ndim > 1 else 1 - u) + f[i + 1] * (u[:, None] if f.ndim > 1 else u) for f in F]


# ---- colour ---------------------------------------------------------------------------------------------------------------
def lin(c): c = np.asarray(c, float); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def hexl(s): return lin([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)])
M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])
def oklab(c): return M2 @ np.cbrt(M1 @ c)
def unlab(q): return np.maximum(np.linalg.inv(M1) @ (np.linalg.inv(M2) @ q) ** 3, 0)
def doy(d): return (d - dt.date(d.year, 1, 1)).days
GLAZE = [(0, "5FA0EC"), (18, "7DB8F2"), (34, "7C84DA"), (52, "8E7FC4"), (68, "7C8FC0"), (84, "4FA59A"), (100, "7CC46A"), (121, "58B948"), (145, "34A24A"), (160, "3FAF3C"), (178, "8CBF2C"), (196, "C9CC2C"),
         (212, "EAD435"), (232, "DEC862"), (250, "F2D524"), (276, "DCC21C"), (277, "A81C3C"), (290, "A81C3C"), (304, "7E2350"), (316, "6E3A44"), (328, "6B4A5C"), (336, "5C86CC"), (346, "6FB2F0"), (358, "93CCF6"), (365, "5FA0EC")]
def season(tab, d, mix=None):
    i = max(j for j in range(len(tab)) if tab[j][0] <= d); a, b = tab[i], tab[min(i + 1, len(tab) - 1)]; u = 0 if b[0] == a[0] else (d - a[0]) / (b[0] - a[0]); return a[1] + (np.asarray(b[1]) - a[1]) * u
GL_LAB = [(d, oklab(hexl(h))) for d, h in GLAZE]
# the light of each season: zenith, middle, horizon away from the sun, horizon under it, sun
SKY = [(0, [.02, .06, .28, .10, .25, .68, .34, .54, 1.02, 1.5, 1.05, .92, 3.5, 2.75, 2.1]), (45, [.05, .04, .24, .25, .20, .58, .56, .46, .88, 1.4, .85, .85, 3.4, 2.4, 1.9]),
       (105, [.07, .09, .38, .44, .30, .76, 1.0, .54, .84, 1.95, 1.0, .82, 4.0, 2.8, 1.9]), (148, [.04, .14, .44, .17, .42, .80, .52, .72, .92, 1.8, 1.25, .62, 4.2, 3.2, 1.9]),
       (180, [.05, .13, .42, .22, .38, .84, .62, .60, .95, 1.8, 1.1, .52, 4.3, 3.1, 1.8]), (225, [.07, .10, .38, .34, .32, .74, .80, .54, .74, 2.0, 1.08, .42, 4.4, 3.0, 1.6]),
       (258, [.08, .07, .33, .40, .24, .62, .82, .42, .58, 2.0, .98, .40, 4.4, 2.9, 1.5]), (290, [.07, .04, .25, .33, .14, .46, .66, .26, .46, 1.9, .72, .44, 4.2, 2.5, 1.4]),
       (320, [.05, .05, .23, .20, .17, .46, .44, .34, .62, 1.5, .85, .62, 3.6, 2.5, 1.7]), (342, [.02, .06, .28, .10, .25, .66, .34, .54, 1.02, 1.5, 1.1, .92, 3.7, 2.8, 2.05]), (365, [.02, .06, .28, .10, .25, .68, .34, .54, 1.02, 1.5, 1.05, .92, 3.5, 2.75, 2.1])]
SKY = [(d, np.array(v)) for d, v in SKY]
def yearday(k): return doy(D0 + dt.timedelta(int(k))) + (k - int(k))
MOTIF = [(0, 4), (60, 3), (88, 5), (125, 0), (190, 1), (262, 2), (308, 3), (335, 4), (365, 4)]                        # which drawing is under the glaze


# ---- drawings -------------------------------------------------------------------------------------------------------------
def motifs(n=1024):
    """Six patterns, drawn as pale lines and shapes, tiling: grass, wheat, leaves, twigs, frost, blossom."""
    out_ = []
    def leaf(c, x, y, s, a, p, vein):
        q = skia.Path(); q.moveTo(0, 0); q.cubicTo(s * .42, -s * .25, s * .34, -s * .8, 0, -s); q.cubicTo(-s * .34, -s * .8, -s * .42, -s * .25, 0, 0)
        c.save(); c.translate(x, y); c.rotate(a); c.drawPath(q, p)
        for i in range(1, 6): z = -s * i / 6.5; c.drawLine(0, z + s * .1, s * .2 * math.sin(i / 6 * 3), z - s * .05, vein); c.drawLine(0, z + s * .1, -s * .2 * math.sin(i / 6 * 3), z - s * .05, vein)
        c.drawLine(0, s * .22, 0, -s * .92, vein); c.restore()
    for kind in range(6):
        rng = np.random.default_rng(50 + kind); srf = skia.Surface(n, n)
        with srf as c0:
            c0.clear(skia.ColorBLACK)
            items = [(rng.random() * n, rng.random() * n, rng.random(), rng.random(), rng.random()) for _ in range({0: 190, 1: 60, 2: 46, 3: 26, 4: 30, 5: 44}[kind])]
            for x, y, a, b, e in items:
                for ox in (-n, 0, n):
                    for oy in (-n, 0, n):
                        if not (-320 < x + ox < n + 320 and -420 < y + oy < n + 420): continue
                        c = c0; c.save(); c.translate(x + ox, y + oy); g = int(90 + 150 * e); P = skia.Paint(AntiAlias=True, Color=skia.Color(g, g, g)); S = skia.Paint(AntiAlias=True, Color=skia.Color(g, g, g), Style=skia.Paint.kStroke_Style, StrokeWidth=5, StrokeCap=skia.Paint.kRound_Cap)
                        V = skia.Paint(AntiAlias=True, Color=skia.Color(25, 25, 25), Style=skia.Paint.kStroke_Style, StrokeWidth=3.4)
                        if kind == 0:
                            c.rotate((a - .5) * 50); h = 150 + 170 * b; q = skia.Path(); q.moveTo(-8, 0); q.quadTo(-6 + 30 * (a - .5), -h * .6, 60 * (a - .5), -h); q.quadTo(12 + 30 * (a - .5), -h * .5, 8, 0); c.drawPath(q, P)
                        elif kind == 1:
                            c.rotate((a - .5) * 34); h = 330; S.setStrokeWidth(6); c.drawLine(0, 0, 0, -h * .62, S)
                            for i in range(9):
                                for sg in (-1, 1): c.save(); c.translate(sg * 11, -h * .60 - i * 17); c.rotate(sg * 24); c.drawOval(skia.Rect(-8, -20, 8, 12), P); S.setStrokeWidth(2); c.drawLine(0, -18, sg * 7, -76, S); c.restore()
                        elif kind == 2: leaf(c, 0, 0, 150 + 110 * b, a * 360, P, V)
                        elif kind == 3:
                            def twig(c, l, w, d):
                                S.setStrokeWidth(w); c.drawLine(0, 0, 0, -l, S)
                                if d > 0:
                                    for z, an in ((.45, 34), (.7, -30), (1., 14)): c.save(); c.translate(0, -l * z); c.rotate(an + 14 * (b - .5)); twig(c, l * .58, w * .62, d - 1); c.restore()
                            c.rotate((a - .5) * 90); twig(c, 180, 11, 3)
                        elif kind == 4:
                            for i in range(6):
                                c.save(); c.rotate(i * 60 + a * 60); r = 70 + 100 * b; S.setStrokeWidth(5); c.drawLine(0, 0, 0, -r, S)
                                for z in (.35, .55, .75): S.setStrokeWidth(3.6); c.drawLine(0, -r * z, r * .26 * (1.2 - z), -r * (z + .2), S); c.drawLine(0, -r * z, -r * .26 * (1.2 - z), -r * (z + .2), S)
                                c.restore()
                        else:
                            r = 34 + 34 * b
                            for i in range(5): c.save(); c.rotate(i * 72 + a * 72); c.drawOval(skia.Rect(-r * .52, -r * 1.5, r * .52, -r * .2), P); c.restore()
                            c.drawCircle(0, 0, r * .24, skia.Paint(AntiAlias=True, Color=skia.Color(20, 20, 20)))
                        c.restore()
        a = srf.toarray()[..., 0]; out_.append(cv2.GaussianBlur(a, (0, 0), 1.6))
    return np.stack(out_)


def numerals(cw=256, ch=256):
    s = skia.Surface(cw * 8, ch * 4)
    with s as c:
        c.clear(skia.ColorBLACK); f = face(ch * .98, 560, 100); p = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)
        for d in range(1, 32):
            t = str(d); i, j = (d - 1) % 8, (d - 1) // 8; tr = -ch * .02; w = sum(f.getWidths(f.textToGlyphs(t))) + tr * (len(t) - 1); tracked(c, t, i * cw + (cw - w) / 2, j * ch + ch * .5 + ch * .98 * .35, f, p, tr)
    return s.toarray()[..., 0].copy()


def noise(n=1024):
    rng = np.random.default_rng(5); f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.rfftfreq(n)[None] ** 2; amp = np.where(f > 0, 1 / np.maximum(f, 1e-9) ** .60, 0) * np.exp(-f * 50) * (f > (2.2 / n) ** 2)
    a = np.fft.irfft2(amp * np.exp(2j * np.pi * rng.random(amp.shape)), s=(n, n)); return (np.argsort(np.argsort(a.ravel())).reshape(n, n) / n ** 2 * 255).astype(np.uint8)


# ---- solids ---------------------------------------------------------------------------------------------------------------
def tile_mesh(w=1.0, l=2.02, th=TH, rc=.075, bv=.05, seg=4):
    """A rounded, bevelled slab: positions and normals as triangles, top face at +th/2."""
    ol = []
    for cx, cy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(seg + 1): a = math.radians(a0 + 90 * i / seg); ol.append((cx * (w / 2 - rc), cy * (l / 2 - rc), math.cos(a), math.sin(a)))
    ol = np.array(ol); prof = []
    for i in range(4): a = math.pi / 2 * (1 - i / 3); prof.append((bv * (1 - math.cos(a)), th / 2 - bv * (1 - math.sin(a)), math.cos(a), math.sin(a)))
    prof += [(d, -z, c, -s) for d, z, c, s in prof[::-1]]; rings = []
    for d, z, c, s in prof: q = np.c_[ol[:, :2] + ol[:, 2:] * (rc - d), np.full(len(ol), z)]; rings.append((q, np.c_[ol[:, 2:] * c, np.full(len(ol), s)]))
    P, M, n = [], [], len(ol)
    for (a, na), (b, nb) in zip(rings[:-1], rings[1:]):
        for i in range(n): j = (i + 1) % n; P += [a[i], b[i], b[j], a[i], b[j], a[j]]; M += [na[i], nb[i], nb[j], na[i], nb[j], na[j]]
    for (r, nn), s in ((rings[0], 1), (rings[-1], -1)):
        for i in range(n): P += [(0, 0, r[0, 2]), r[i], r[(i + 1) % n]]; M += [(0, 0, s)] * 3
    return np.c_[np.array(P), np.array(M)].astype("f4")


def indexed(m):
    v, i = np.unique(m, axis=0, return_inverse=True); return v.astype("f4"), i.reshape(-1).astype("u4")


def box_mesh(w, l, h):
    P = []
    for ax in range(3):
        for s in (-1, 1):
            n = np.zeros(3); n[ax] = s; u = np.zeros(3); u[(ax + 1) % 3] = 1; v = np.zeros(3); v[(ax + 2) % 3] = 1
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, -1), (1, 1), (-1, 1)): P.append(np.r_[(n + u * a + v * b) * (w / 2, l / 2, h / 2), n])
    return np.array(P, "f4")


def word_mesh(text, wght=640, wdth=104, track=.05, depth=.20, px=256):
    """Cut letters, cap height 1, foot on z = 0, centred on x: vertices (pos, normal, st, letter), the outline as a signed distance."""
    f = face(px / .686, wght, wdth); k = 1 / px; gl = f.textToGlyphs(text); w = f.getWidths(gl); pad = int(px * .12); W = int(sum(w) + track * px * (len(text) - 1)) + 2 * pad; H = px + 2 * pad
    srf = skia.Surface(W, H); V = []; x = float(pad); segs = []
    with srf as c:
        c.clear(skia.ColorBLACK); p = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)
        for i, g in enumerate(gl):
            path = f.getPath(g)
            if path is not None and text[i] != " ":
                c.save(); c.translate(x, px + pad); c.drawPath(path, p); c.restore(); cur = st = None
                for verb, pts in path:
                    q = [np.array([a.x(), a.y()]) for a in pts]
                    if verb == skia.Path.kMove_Verb: cur = st = q[0]; continue
                    if verb == skia.Path.kClose_Verb: new = [st]
                    elif verb == skia.Path.kLine_Verb: new = [q[-1]]
                    elif verb in (skia.Path.kQuad_Verb, skia.Path.kConic_Verb): a, b, e = (q if len(q) == 3 else [cur, *q]); new = [(1 - u) ** 2 * a + 2 * u * (1 - u) * b + u * u * e for u in np.linspace(0, 1, 8)[1:]]
                    elif verb == skia.Path.kCubic_Verb: a, b, d, e = (q if len(q) == 4 else [cur, *q]); new = [(1 - u) ** 3 * a + 3 * u * (1 - u) ** 2 * b + 3 * u * u * (1 - u) * d + u ** 3 * e for u in np.linspace(0, 1, 10)[1:]]
                    else: continue
                    for e in new:
                        if np.hypot(*(e - cur)) > .2: segs.append((cur + (x, 0), e + (x, 0), i))
                        cur = e
                b = path.getBounds(); x0, x1, z0, z1 = x + b.left() - 3, x + b.right() + 3, -b.bottom() - 3, -b.top() + 3
                for s in (-1, 1):
                    for a, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z0), (x1, z1), (x0, z1)): V.append(((a - W / 2) * k, s * depth / 2, z * k, 0, s, 0, a / W, (px + pad - z) / H, i))
            x += w[i] + track * px
    cov = srf.toarray()[..., 0]; ins = (cov > 127).astype(np.uint8); sd = (cv2.distanceTransform(ins, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - ins, cv2.DIST_L2, 5)); sd = np.clip(sd, -20, 40) + (cov / 255. - ins) * .0
    for a, b, i in segs:
        d = b - a; n = np.array([d[1], -d[0]]) / np.hypot(*d); m = (a + b) / 2 + n * 2.5; mx, my = int(np.clip(m[0], 0, W - 1)), int(np.clip(m[1] + px + pad, 0, H - 1))
        if ins[my, mx]: n = -n
        A = [((a[0] - W / 2) * k, y, -a[1] * k, n[0], 0, -n[1], 0, 0, i) for y in (-depth / 2, depth / 2)]; B = [((b[0] - W / 2) * k, y, -b[1] * k, n[0], 0, -n[1], 0, 0, i) for y in (-depth / 2, depth / 2)]
        V += [A[0], B[0], B[1], A[0], B[1], A[1]]
    # snow that can lie on every upward edge: a rounded cap over each run, given as the bare edge and the height it may reach
    runs, last = [], None; rng = np.random.default_rng(len(text))
    for a, b, i in segs:
        d = b - a; n = np.array([d[1], -d[0]]) / np.hypot(*d); m = (a + b) / 2 + n * 2.5; mx, my = int(np.clip(m[0], 0, W - 1)), int(np.clip(m[1] + px + pad, 0, H - 1)); n = -n if ins[my, mx] else n
        if -n[1] < .42: last = None; continue
        if last is not None and np.hypot(*(last - a)) < .5: runs[-1][0].append(b)
        else: runs.append(([a, b], i))
        last = b
    for q, i in runs:
        q = np.array(q); ds = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; L = ds[-1]
        if L < .06 * px: continue
        u = np.linspace(0, L, max(5, int(L / (.03 * px)))); x_, z_ = np.interp(u, ds, q[:, 0]), np.interp(u, ds, q[:, 1]); e = np.minimum(u, L - u) / px; wob = np.interp(u, np.linspace(0, L, 6), rng.uniform(.72, 1.12, 6)); hh = np.sqrt(np.clip(e / .085, 0, 1)) * wob; J = np.linspace(0, math.pi, 8); G = []
        for a, z, h in zip(x_, z_, hh): G.append([((a - W / 2) * k, -math.cos(j) * (depth / 2 + .010), -z * k - .004, 0, -math.cos(j), math.sin(j) + .15, h * math.sin(j) ** .62, -2., i) for j in J])
        for A, B in zip(G[:-1], G[1:]):
            for j in range(7): V += [A[j], B[j], B[j + 1], A[j], B[j + 1], A[j + 1]]
    return np.array(V, "f4"), (sd * k).astype(np.float16), (W - 2 * pad) * k, len(text)


class Eye(Camera):
    """A camera placed at a point, looking at a point."""
    def __init__(s, eye, at, fov, roll=0.0, near=.12, far=8000.):
        s.eye, s.at = np.asarray(eye, float), np.asarray(at, float); s.f = unit(s.at - s.eye); rt = unit(np.cross(s.f, Z)); up = np.cross(rt, s.f); r = math.radians(roll)
        s.r, s.u = rt * math.cos(r) + up * math.sin(r), up * math.cos(r) - rt * math.sin(r); s.lens = 1 / math.tan(math.radians(fov) / 2); s.near, s.far = near, far; s.dist = np.linalg.norm(s.at - s.eye)


class Year:
    def __init__(s, g, words, shadow=2048):
        s.g = g; c = g.c; com = (HERE / "shaders/year_common.glsl").read_text(); src = {k: (HERE / f"shaders/year_{k}.glsl").read_text() for k in ("tile", "word", "air")}
        P = lambda f, v, fr: c.program(vertex_shader=f"#version 450\n#define {v}\n{com}\n{src[f]}", fragment_shader=f"#version 450\n#define {fr}\n{com}\n{src[f]}")
        full = "#version 450\nout vec2 uv;void main(){uv=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));gl_Position=vec4(uv*2.-1.,1.,1.);}"
        s.p = dict(tile=P("tile", "TILEV", "TILEF"), rail=P("tile", "RAILV", "TILEF\n#define RAILP"), tshad=P("tile", "TILEV", "DEPTHF"), rshad=P("tile", "RAILV", "DEPTHF"), word=P("word", "WORDV", "WORDF"), water=P("air", "WATERV", "WATERF"), flake=P("air", "FLAKEV", "FLAKEF"),
                   sky=c.program(vertex_shader=full, fragment_shader=f"#version 450\n#define SKY\n{com}\n{src['air']}"))
        rng = np.random.default_rng(521); I = []
        for i, d in enumerate(DATES):
            k = i + 1; row, col = (k + 4) // 7, (k + 4) % 7; C, A, T, U = road(row + .5); C = C + A * (col - 3) * WP; y = doy(d); lab = season(GL_LAB, y).copy(); h = rng.random(4)
            if d.month in (3, 4, 5):                               # blossom among the new green
                if h[0] < .74 * ss(80, 96, y) * (1 - ss(118, 136, y)): lab = oklab(hexl(["F59AC0", "F7B6D2", "EE7FB0", "FBD3E0"][int(h[1] * 4)]))
            if d.month in (9, 10): lab = oklab(hexl("DEC41E" if h[0] > ss(258, 288, y) else "B3203A" if h[1] > .35 else "8E1840")) if 258 < y < 288 else lab      # gold and red side by side, never the orange between
            lab[0] += (h[2] - .5) * .07; ch = 1 + (h[3] - .5) * .22; a = (h[1] - .5) * .24; lab[1:] = ch * np.array([lab[1] * math.cos(a) - lab[2] * math.sin(a), lab[1] * math.sin(a) + lab[2] * math.cos(a)]); rgb = unlab(lab)
            j = max(q for q in range(len(MOTIF)) if MOTIF[q][0] <= y); m0, m1 = MOTIF[max(0, j - 1)][1], MOTIF[j][1]; cold = max(ss(318, 344, y), 1 - ss(30, 74, y)) if (y > 200 or y < 90) else 0
            I.append(np.r_[C, A, T, U, rgb, k, h[1], d.day, col, m0, m1, 1. if h[0] < cl((y - MOTIF[j][0]) / 14 + .15) else 0., cold, 1 / R])
        s.inst = np.array(I, "f4"); ib = s.ib = c.buffer(s.inst.tobytes(), dynamic=True); fmt = "3f 3f 3f 3f 3f 4f 4f 1f/i", "iC", "iA", "iT", "iU", "iCol", "iD", "iM", "iK"
        tv, ti = indexed(tile_mesh()); tb, tx, bb = c.buffer(tv.tobytes()), c.buffer(ti.tobytes()), c.buffer((box_mesh(WP, LP, .10) - np.array([0, 0, .235, 0, 0, 0], "f4")).tobytes())
        K = []; rows = np.arange(1, 75.001, .1); pr = [(-.06, .06), (.06, .06), (.06, -.30), (-.06, -.30)]; nn = [(0, 1), (1, 0), (0, -1), (-1, 0)]      # the rails: row, side, corner, normal
        for sd in (-1, 1):
            for r0, r1 in zip(rows[:-1], rows[1:]):
                for e in range(4):
                    for rr, q_ in ((r0, e), (r0, e + 1), (r1, e + 1), (r0, e), (r1, e + 1), (r1, e)): K.append((rr, sd * (3 * WP + .625), *pr[q_ % 4], *nn[e]))
        s.rk = np.array(K, float); fr = {v: road(v) for v in rows}; V = np.array([np.r_[fr[q_[0]][0] + fr[q_[0]][1] * (q_[1] + q_[2]) + fr[q_[0]][3] * q_[3], fr[q_[0]][1] * q_[4] + fr[q_[0]][3] * q_[5], q_[0] * 7 - 4] for q_ in K], "f4")
        rb = s.rb = c.buffer(V.tobytes(), dynamic=True); A = lambda pr, *b, ix=None: c.vertex_array(pr, [x for x in b], ix, skip_errors=True); s.p = s.p; q = s.p
        s.v = dict(tile=A(q["tile"], (tb, "3f 3f", "g", "gn"), (ib, *fmt), ix=tx), bed=A(q["tile"], (bb, "3f 3f", "g", "gn"), (ib, *fmt)), rail=A(q["rail"], (rb, "3f 3f 1f", "rp", "rn", "rk")),
                   tshad=A(q["tshad"], (tb, "3f 3f", "g", "gn"), (ib, *fmt), ix=tx), bshad=A(q["tshad"], (bb, "3f 3f", "g", "gn"), (ib, *fmt)), rshad=A(q["rshad"], (rb, "3f 3f 1f", "rp", "rn", "rk")),
                   sky=c.vertex_array(q["sky"], []), water=A(q["water"], (c.buffer(np.array([-1, -1, 1, -1, 1, 1, -1, -1, 1, 1, -1, 1], "f4").tobytes()), "2f", "g")))
        st = np.array([(x, y + e) for y in np.linspace(-1, 1, 6)[:-1] for x, e in ((-1, 0), (0, 0), (0, .4), (-1, 0), (0, .4), (-1, .4), (0, 0), (1, 0), (1, .4), (0, 0), (1, .4), (0, .4))], "f4")
        s.v["leaf"] = A(q["flake"], (c.buffer(st.tobytes()), "2f", "g")); s.v["soft"] = A(q["flake"], (c.buffer(np.array([-1, -1, 1, -1, 1, 1, -1, -1, 1, 1, -1, 1], "f4").tobytes()), "2f", "g"))
        s.words = {}
        for w in words:
            m, sd, wd, n = word_mesh(w, **({"depth": .16, "track": .02, "wght": 600} if w == "521" else {})); s.words[w] = dict(v=A(q["word"], (c.buffer(m.tobytes()), "3f 3f 2f 1f", "g", "gn", "gt", "gi")), sd=g.tex(sd, "f2", aniso=8.), w=wd, n=n)
        s.T = dict(noiseT=g.tex(noise(), repeat=True, aniso=4.), numT=g.tex(numerals(), aniso=16.)); mo = motifs(); s.T["motT"] = t = c.texture_array((mo.shape[2], mo.shape[1], len(mo)), 1, mo.tobytes(), alignment=1); t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.anisotropy = 8.
        s.sd = c.depth_texture((shadow, shadow)); s.sd.compare_func = "<="; s.sd.filter = (moderngl.LINEAR, moderngl.LINEAR); s.sd.repeat_x = s.sd.repeat_y = False; s.sf = c.framebuffer(depth_attachment=s.sd)
        s.refl = g.target(g.w // 2, g.h // 2, depth=True); s.refl.color_attachments[0].filter = (moderngl.LINEAR, moderngl.LINEAR)

    def put(s, p, **kw):
        for k, v in kw.items():
            if k in p: p[k] = tuple(np.asarray(v, float).tolist()) if np.ndim(v) == 1 else v

    def sign(s, text, row, read, width, lat=0.0, h=0.0, rlat=0.0, turn=0.0, lean=0.0):
        """Where a name stands: across the road at `row`, turned to face the road `read` weeks before it."""
        C, A, T, U = road(row, lat, TH / 2 + h); e = road(row - read, rlat)[0]; n = e - C; n[2] = 0; n = unit(n); a = math.radians(turn); n = np.array([n[0] * math.cos(a) - n[1] * math.sin(a), n[0] * math.sin(a) + n[1] * math.cos(a), 0])
        u = unit(U - n * (U @ n)); x = np.cross(u, n); return dict(w=text, o=C, x=x, u=u, n=n, s=width / s.words[text]["w"])

    def lay(s, path, m, mz):
        """Move every tile and both rails to where this road lies now."""
        F = path.frame(m, mz); C, A, T, U, k = path.at(F, (s.inst[:, 15] + 4) // 7 + .5); s.inst[:, :12] = np.c_[C + A * ((s.inst[:, 18] - 3) * WP)[:, None], A, T, U]; s.inst[:, 23] = k
        q = s.rk; C, A, T, U, _ = path.at(F, q[:, 0]); s.rb.write(np.c_[C + A * (q[:, 1] + q[:, 2])[:, None] + U * q[:, 3:4], A * q[:, 4:5] + U * q[:, 5:6], q[:, 0] * 7 - 4].astype("f4").tobytes()); return F

    def cull(s, M, wave, lead, reach):
        """Put the days that this view can see first in the instance buffer; returns how many."""
        P = s.inst[:, :3]; q = np.c_[P, np.ones(N)] @ M.T; k = np.hypot(np.hypot(*M[0, :3][:2]), M[0, 2]); kx, ky = np.linalg.norm(M[0, :3]), np.linalg.norm(M[1, :3]); w = np.maximum(q[:, 3], 0) if abs(M[3, 3] - 1) > 1e-6 or np.any(M[3, :3]) else np.ones(N)
        ok = (np.abs(q[:, 0]) < w + kx * reach) & (np.abs(q[:, 1]) < w + ky * reach) & (q[:, 3] > -reach) & (s.inst[:, 15] < wave + lead); v = s.inst[ok]; v = v[np.argsort(q[ok, 3])]; s.ib.write(v.tobytes()) if len(v) else None; return len(v)

    def draw(s, fbo, cam, t, jit, i, wave, look, sun, signs=(), lead=56., span=26., aspan=30., rise=1.5, click=1.0, run=(0, 0, 0), foc=None, ext=15.0, haze=.006, mist=.05, exposure=.62, ice=0.0, snow=0.0, fill=1.0, soft=.9, ridge=1.0, stars=0.0,
             flakes=None, mirror=1, glow=None, glowC=None, band=.20, turn=1., stop=1e6, lastW=-1e4, flip=0, lamp=None, cloud=.62, calm=1.0, wsh=1.0, body=(.030, .040, .16), gloss=.10, deep=(.030, .022, .105), light=1.0, quiet=0.0, still=()):
        """look: 15 numbers (zenith, middle, horizon, horizon under the sun, sun). sun: heading (degrees from +x, ccw), height."""
        g, c, asp = s.g, s.g.c, s.g.w / s.g.h; a, e = math.radians(sun[0] + (halton(i + 1, 5) - .5) * soft), math.radians(sun[1] + (halton(i + 1, 7) - .5) * soft); sv = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)])
        foc = cam.at if foc is None else foc; r = unit(np.cross(-sv, Z)); u = np.cross(r, -sv); L = np.eye(4); L[0, :3], L[1, :3], L[2, :3] = r / ext, u / ext, -sv / (ext * 2.6); L[:3, 3] = -L[:3, :3] @ foc
        b4 = lambda m: np.asarray(m).T.astype("f4").tobytes(); M = cam.mat(asp, jit); mir = np.eye(4); mir[2, 2] = -1; mir[2, 3] = 2 * WATER; meye = cam.eye * (1, 1, -1) + (0, 0, 2 * WATER)
        for n, (k, tx) in enumerate(s.T.items()): tx.use(n)
        s.seen = [(d["w"], [(q[:2] / q[3]) for a in (-.5, .5) for z in (0, 1) for q in [cam.mat(asp) @ np.r_[d["o"] + d["x"] * a * d["s"] * s.words[d["w"]]["w"] + d["u"] * z * d["s"], 1]]]) for d in signs if d["p"] > 0]
        un = dict(sun=sv, skyZ=look[0:3], skyM=look[3:6], skyH=look[6:9], skyS=look[9:12], sunC=look[12:15] * light, deep=deep, haze=haze, time=t, exposure=exposure, waterZ=WATER, ice=ice, snow=snow, fill=fill, mist=mist, ridge=ridge, shj=(halton(i + 1, 2) - .5, halton(i + 1, 3) - .5),
                  noiseT=0, numT=1, motT=2, shadT=5, wave=wave, lead=lead, span=span, aspan=aspan, rise=rise, clickK=click, runAt=run[0], runK=run[1], lastK=run[2], turnD=turn, stopK=stop, glow=sv if glow is None else unit(np.array([math.cos(math.radians(glow[0])) * math.cos(math.radians(glow[1])), math.sin(math.radians(glow[0])) * math.cos(math.radians(glow[1])), math.sin(math.radians(glow[1]))])),
                  glowC=look[12:15] * light if glowC is None else glowC, band=band, cloud=cloud, calm=calm, wsh=wsh, lastW=wave if lastW < -999 else lastW, flip=flip, lampP=(0, 0, 0) if lamp is None else lamp, half_=(.5, 1.01))
        for p in s.p.values(): s.put(p, **un)
        def word(d, m, depth):
            p = s.p["word"]; q = s.words[d["w"]]; q["sd"].use(6); p["cam"].write(m); s.put(p, wO=d["o"], wX=d["x"], wU=d["u"], wN=d["n"], wS=d["s"], wP=d["p"], wCount=float(q["n"]), faceC=d.get("face", (.93, .89, .82)), sideC=d.get("side", (.40, .10, .14)), cold=d.get("cold", 0.), emis=d.get("emis", 0.), wSplit=float(d.get("split", q["n"])), wP2=d.get("p2", 0.), pile=d.get("pile", 0.), shOn=d.get("shade", 1.), sdfT=6, depthOnly=int(depth)); q["v"].render(moderngl.TRIANGLES)
        # the light's view
        c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.BLEND); s.sf.use(); s.sf.clear(depth=1.0); LB = b4(L)
        for n in ("tshad", "rshad"): s.p[n]["cam"].write(LB)
        m = s.cull(L, wave, lead, 5.)
        if m: s.p["tshad"]["part"] = 0; s.v["tshad"].render(moderngl.TRIANGLES, instances=m); s.p["tshad"]["part"] = 1; s.v["bshad"].render(moderngl.TRIANGLES, instances=m)
        s.v["rshad"].render(moderngl.TRIANGLES)
        for d in signs:
            if d["p"] > 0: word(d, LB, True)
        for p in s.p.values():
            if "lightM" in p: p["lightM"].write(LB)
        s.sd.use(5)
        def scene(M, eye, full):
            MB = b4(M)
            for p in s.p.values(): s.put(p, eye=eye)
            for n in ("tile", "rail"): s.p[n]["cam"].write(MB)
            p = s.p["tile"]; m = s.cull(M, wave, lead, 5.)
            if m: p["part"] = 0; s.v["tile"].render(moderngl.TRIANGLES, instances=m); p["part"] = 1; s.v["bed"].render(moderngl.TRIANGLES, instances=m)
            s.p["rail"]["part"] = 2; s.v["rail"].render(moderngl.TRIANGLES)
            for d in signs:
                if d["p"] > 0: word(d, MB, False)
            return MB
        def back(f, rt, up): q = s.p["sky"]; s.put(q, fwd=f, rt=rt, upv=up, lens=cam.lens, aspect=asp, stars=stars); c.depth_func = "<="; s.v["sky"].render(moderngl.TRIANGLES, 3); c.depth_func = "<"
        def zone(P): q = np.c_[P, np.ones(len(P))] @ cam.mat(asp).T; n = q[:, :2] / np.maximum(q[:, 3:], .05); return [*(n.min(0) - .012), *(n.max(0) + .012)], q[:, 3].max()
        zs = [zone(np.array([d["o"] + d["x"] * x * d["s"] * s.words[d["w"]]["w"] + d["u"] * z * d["s"] for x in (-.5, .5) for z in (0, 1)])) for d in signs if d["p"] > 0] + [zone(np.asarray(q)) for q in still]
        zs = (zs + [([9., 9., -9., -9.], 0.)] * 3)[:3]
        def flying(MB, eye, full):
            if not flakes: return
            s.p["flake"]["quiet"] = float(quiet); s.p["flake"]["qz"].write(np.array([z[0] for z in zs], "f4").tobytes()); s.p["flake"]["qw"].write(np.array([z[1] for z in zs], "f4").tobytes())
            p = s.p["flake"]; p["cam"].write(MB); F = {**dict(kinds=(0, 0, 0, 0), box=(26., 26., 13.), ctr=cam.eye + cam.f * 9, wind=(1.2, .5, -.5), size=.15, amount=.0, softC=(1., 1., 1.), leafA=(.42, .006, .050), leafB=(.74, .66, .035), leafC=(.150, .050, .022), petA=(.95, .38, .55), petB=(.98, .70, .80), chaffC=(.85, .60, .18), n=5000), **flakes}
            nn = F.pop("n"); s.put(p, camR=cam.r, camU=cam.u, **F); fl = 1.0
            if max(F["kinds"]) > 0: p["soft"] = 0; s.v["leaf"].render(moderngl.TRIANGLES, instances=nn if full else nn // 2)
            if F["amount"] > 0: p["soft"] = 1; p["size"] = flakes.get("ssize", .07); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA; c.disable(moderngl.CULL_FACE); fbo.depth_mask = False; s.refl.depth_mask = False; s.v["soft"].render(moderngl.TRIANGLES, instances=nn); fbo.depth_mask = True; s.refl.depth_mask = True; c.disable(moderngl.BLEND)
        F = np.array([1, 1, -1.]); c.enable_direct(0x3000); 
        if i % mirror == 0: s.refl.use(); s.refl.clear(0, 0, 0, 1, depth=1.0); MB = scene(M @ mir, meye, False); back(cam.f * F, cam.r * F, cam.u * F); flying(MB, meye, False)      # slow frames: the mirror picture serves two moments
        c.disable_direct(0x3000)
        fbo.use(); fbo.clear(0, 0, 0, 1, depth=1.0); MB = scene(M, cam.eye, True); s.refl.color_attachments[0].use(7); p = s.p["water"]; p["cam"].write(MB); s.put(p, reflT=7, res=(g.w, g.h), body=body, gloss=gloss, far_=6000.); s.v["water"].render(moderngl.TRIANGLES)
        back(cam.f, cam.r, cam.u); flying(MB, cam.eye, True)


def sky_at(k): return season(SKY, yearday(k))
def moments(sub, n): return n if sub >= 4 else sub             # --sub 4 or more: the shot's own count for each frame; less: a quick proof


def make(shot, g, dur):
    if shot == "v2-04-03":
        Y = Year(g, ["SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER 2025"]); S = [("SEPTEMBER", 16.0), ("OCTOBER", 20.0), ("NOVEMBER", 24.4), ("DECEMBER 2025", 29.5)]
        row = Track((-.1, 10.8), (.0, 12.0), (.32, 16.1), (.64, 20.2), (.95, 24.3), (1.30, 26.0), (1.9, 26.20), (dur, 26.38)); hgt = Track((0, 1.60), (.32, 1.80), (.95, 1.84), (1.4, 1.42), (dur, 1.62)); lat = Track((0, .9), (.32, -.5), (.70, .5), (1.4, .34), (dur, -.16))
        ahead = Track((0, 4.4), (.95, 4.2), (1.4, 3.5), (dur, 3.2)); roll = Track((0, -8.), (.32, 6.), (.70, -6.), (1.35, 2.), (dur, 2.)); wave = Track((-.1, 135.), (0, 142.), (.32, 174.), (.64, 207.), (.86, 231.), (1.3, 242.), (dur, 254.)); SPAN = 22.
        clock = Track((-.1, 97.), (0, 104.), (.32, 126.), (.64, 154.), (.95, 178.), (1.35, 194.), (dur, 206.))
        def rush(t, sub):
            i = [0]; t0 = t
            def draw(fbo, t, j):
                r = row(t); k = clock(t); look = sky_at(k); eye, A, T, U = road(r, lat(t), hgt(t)); at = road(r + ahead(t), lat(t) * .3 - .10, .50 + .16 * ss(1.0, 1.4, t))[0]; cam = Eye(eye, at, mixf(60, 41, ss(.90, 1.42, t)), roll(t))
                signs = []; w = wave(t)
                for name, rw in S:
                    last = name[0] == "D"; d = Y.sign(name, rw, 3.4, 7.0 if last else 7.7, lat=-.12 if last else 0., rlat=.1); d["emis"] = mixf(1.7, .50, ss(172, 192, k)); d["face"] = (1.0, .93, .80); d["side"] = {"S": (.34, .04, .13), "O": (.32, .02, .10), "N": (.16, .06, .14), "D": (.03, .10, .42)}[name[0]]
                    if last: d.update(p=cl((t - .70) / .46), split=9., p2=cl((t - 1.56) / .42), cold=ss(2.0, 4.4, t), pile=ss(2.1, 5.0, t))
                    else: d.update(p=cl((w - SPAN - (rw * 7 - 4) - 1) / 12), cold=.3 * (name[0] == "N"))
                    signs.append(d)
                y = yearday(k); lf = ss(255, 280, y) * (1 - ss(318, 334, y)) if y > 200 else 0; sn = ss(312, 340, y) if y > 200 else 1.; ch = 1 - ss(262, 285, y) if y > 200 else 0
                Y.draw(fbo, cam, t, j, i[0], w, look, mirror=1 if t0 < 1.4 else 2, sun=(162. + 11. * ss(1.9, dur, t), 17. - 2.5 * ss(1.9, dur, t)), signs=signs, light=1 + .75 * ss(2.2, 4.4, t), span=SPAN, rise=mixf(3.1, 1.3, ss(.95, 1.6, t)), foc=road(r + 3.6)[0], ext=13., ice=ss(325, 345, y) if y > 200 else 1., haze=.0035, mist=.035, snow=ss(.9, 5.2, t) * .62,
                       flakes=dict(kinds=(.42 * lf, .42 * lf, .42 * lf + .35 * ch, 0), amount=.12 + .8 * sn, ssize=.055, softC=(1., 1., 1.) if sn > .3 else (1.5, 1.1, .6))); i[0] += 1
            near = min([(rw - row(t)) * LP if rw - row(t) > -.4 else 99. for _, rw in S[:3]]); n = 20 if near < 5. and t < 1.1 else 12 if t < 1.05 else 8 if t < 1.45 else 5 if t < 2.1 else 4
            return dict(hdr=g.frame(draw, t, moments(sub, n)), finish=dict(glow=.08))
        rush.Y = Y; return rush
    if shot == "v2-04-01":
        # the curtain: the eye is down on the road; the last days of July stand up before the lens, dates towards us, fall away flat, and August is there
        Y = Year(g, ["AUGUST 2025"]); ROW = 14.05; SPAN = 17.; look = np.array([.022, .105, .44, .12, .33, .84, .92, .64, .44, 2.3, 1.42, .60, 4.6, 3.4, 1.8]);      # hot August: blue overhead, gold at the edge
        wave = Track((-.1, 67.), (0, 69.), (.12, 71.6), (.24, 82.), (.36, 99.), (.50, 112.), (.8, 120.), (dur, 124.))      # the wave stops at 31 August: the days after it still lie face down
       
        row = Track((-.1, 8.30), (0, 8.36), (.22, 8.58), (.55, 9.78), (1.0, 10.18), (dur, 10.72)); lat = Track((-.1, 1.0), (0, .95), (.5, .75), (1.0, .2), (dur, -1.0)); hgt = Track((0, .50), (.35, .80), (.8, 1.30), (dur, 1.72)); fov = Track((0, 60.), (.5, 46.), (dur, 42.))
        def curtain(t, sub):
            i = [0]; t0 = t
            def draw(fbo, t, j):
                r = row(t); eye = road(r, lat(t), hgt(t))[0]; tg = road(ROW, mixf(.3, -.10, ss(0, .9, t)), mixf(1.5, .92, ss(.05, .7, t)))[0]; cam = Eye(eye, tg, fov(t), mixf(4., -1., ss(0, 1.4, t)), near=.06)
                d = Y.sign("AUGUST 2025", ROW, 3.9, 6.9, rlat=-.3); d.update(p=cl((t - .16) / .36), split=7., p2=cl((t - .36) / .32), emis=.75, face=(1., .93, .80), side=(.46, .04, .14))
                Y.draw(fbo, cam, t, j, i[0], wave(t), look, (mixf(44., 68., cl(t / dur)), 24.), [d], glow=(100., 9.), span=SPAN, turn=-1., stop=94.5, aspan=34., lead=230., rise=.62, light=1.15, body=(.010, .075, .19), cloud=.50, foc=road(r + 3.2)[0], ext=11., soft=1.1, haze=.0032, mist=.035, mirror=1 if t0 < .8 else 2, quiet=ss(dur - 1.15, dur - .65, t),
                       flakes=dict(kinds=(0, 0, .30, 0), amount=.42, ssize=.045, softC=(1.7, 1.15, .5), wind=(.5, .3, .10))); i[0] += 1
            return dict(hdr=g.frame(draw, t, moments(sub, 14 if t < .12 else 18 if t < .48 else 8 if t < .75 else 4)), finish=dict(glow=.10))
        curtain.Y = Y; return curtain
    if shot == "v2-04-04":
        # the orbit: round the outside of the ring through ice, blossom and green, to where this May stands straight above the last one
        Y = Year(g, ["MAY 2026", "MAY 2025"]); STOP = .60; ang = Track((-.1, 39.6), (0, 41.4), (.25, 46.6), (.46, 50.7), (STOP, 51.75), (.95, 52.0), (dur, 52.25)); out_ = Track((0, 10.2), (.35, 11.0), (STOP, 14.0), (dur, 14.6)); zz = Track((0, 9.6), (.4, 11.8), (.8, 13.2), (dur, 12.4))
        wave = Track((-.1, 296.), (0, 308.), (.42, 394.), (.62, 412.), (dur, 430.)); SPAN = 20.; clock = Track((-.1, 262.), (0, 270.), (.5, 340.), (dur, 352.)); lead_ = Track((0, 3.4), (.3, 2.4), (STOP, .2), (dur, 0.))
        spring = np.array([.010, .110, .46, .050, .300, .78, .52, .74, .84, 1.9, 1.45, .85, 4.4, 3.6, 2.4])      # a clean May morning: blue overhead, pale warm edge
        nf = road(52.1)[0]; nf = unit(nf * (1, 1, 0)); nx = np.cross(Z, nf); nx = unit(nx + Z * 1.75 * RISE / (2 * math.pi * (R + 3.)))      # the road climbs: the name climbs with it
        def stand(w, row, width, h): return dict(w=w, o=road(row, 3.0, TH / 2 + .10)[0], x=nx, u=Z, n=nf, s=width / Y.words[w]["w"])
        def orbit(t, sub):
            i = [0]; t0 = t
            def draw(fbo, t, j):
                q = road(ang(t))[0] * (1, 1, 0); e = unit(q); eye = e * (R + out_(t)) + Z * zz(t); c = road(ang(t) + lead_(t))[0]; tg = unit(c * (1, 1, 0)) * (R + 1.) + Z * mixf(c[2] + .6, 6.3, ss(.40, .95, t)); cam = Eye(eye, tg, mixf(54, 46, ss(.2, .8, t)), mixf(-9, 0, ss(.1, .75, t)), near=.3)
                pk = .50 * ss(-.05, .20, t) * (1 - .84 * ss(.34, .70, t)); fresh = ss(.05, .60, t)
                a = stand("MAY 2026", 52.1, 10.2, 0); a.update(p=cl((t - .26) / .32), split=4., p2=cl((t - .38) / .26), emis=.62, face=(1., .95, .84), side=(.62, .10, .28)); b = stand("MAY 2025", 1.9, 7.4, 0); b.update(p=cl((t - .72) / .28), split=4., p2=cl((t - .80) / .25), emis=.10, face=(.62, .66, .80), side=(.10, .12, .34))
                Y.draw(fbo, cam, t, j, i[0], wave(t), mixf(sky_at(clock(t)), spring, fresh), (mixf(-62., -20., fresh), 36.), [a, b], span=SPAN, fill=mixf(1.1, 1.45, fresh), light=1.12, cloud=.40, calm=.8, wsh=.45, body=mixf(np.array([.030, .040, .16]), np.array([.006, .085, .19]), fresh), rise=mixf(3.0, 1.4, ss(.3, .7, t)), foc=np.append((e * R)[:2], 5.), ext=mixf(16., 13., ss(.3, .7, t)), haze=.0022, mist=.02, ice=0., mirror=1 if t0 < .8 else 2, soft=1.0, quiet=ss(dur - 1.15, dur - .65, t),
                       flakes=dict(kinds=(0, pk, pk, 0), size=.17, amount=.10, ssize=.05, box=(30., 30., 15.), wind=(1.6, .7, -.35), ctr=eye + cam.f * 11)); i[0] += 1
            return dict(hdr=g.frame(draw, t, moments(sub, 48 if t < .33 else 18 if t < .57 else 10 if t < .8 else 4)), finish=dict(glow=.08))
        orbit.Y = Y; return orbit
    if shot == "v2-08-05":
        # the coil opens: the ring of the year is seen whole for a moment, then runs out into one road, back to day one, as we come down to the last day
        Y = Year(g, ["521"]); PIV = 75.5; path = Path(PIV, lambda b: -.98 * np.sin(2 * np.pi * np.maximum(b, 0) / 90.) * np.clip(b / 16., 0, 1), lambda b: WATER + 1.2 + 3.0 * (1 - np.clip(b / 34., 0, 1) ** 2 * (3 - 2 * np.clip(b / 34., 0, 1))) + .25 * np.sin(np.maximum(b, 0) * .13))
        h = path.h1[path.i]; back = -np.array([math.cos(h), math.sin(h), 0]); right = np.array([back[1], -back[0], 0]); P0 = np.array([*path.p, WATER])
        def L(f, r_, u): return P0 + back * f + right * r_ + Z * u                       # back along the road, to the right, above the water
        eye = Track((-.1, L(-7.4, -4.2, 19.6)), (0, L(-7.8, -4.4, 19.8)), (.45, L(-15., -4.5, 24.)), (.95, L(-33., 3., 30.5)), (1.35, L(-21., 3.8, 19.5)), (1.72, L(-10.4, 2.4, 10.4)), (2.45, L(-4.35, 2.2, 6.5)), (dur, L(-4.2, 1.35, 6.4)))
        aim = Track((-.1, L(7., 3.4, 14.4)), (0, L(7., 3.4, 14.4)), (.45, L(5., 6., 12.)), (.95, L(4., 13., 6.)), (1.35, L(9., 9., 4.)), (1.72, L(16., 5.2, 2.2)), (2.45, L(18., 3.2, 1.5)), (dur, L(18., 2.9, 1.42)))
        open_ = lambda t: (io((t - .92) / 1.30, 2.0), ss(1.20, 2.40, t)); wave = Track((-.1, 507.), (0, 511.), (1.05, 541.), (dur, 700.)); SPAN = 18.
        gold = np.array([.03, .09, .38, .12, .24, .72, .66, .40, .66, 2.2, 1.05, .34, 4.8, 3.2, 1.7]); dusk = np.array([.004, .017, .105, .010, .060, .270, .055, .140, .360, 2.5, 1.36, .36, 1.70, 1.45, 1.20])
        def hang(t): return path.at(path.frame(*open_(t)), [PIV])[0][0][2] - path.at(path.frame(1., 1.), [PIV])[0][0][2]      # how far the last day still has to come down
        def whole(t, sub):
            i = [0]; t0 = t
            def draw(fbo, t, j):
                m, mz = open_(t); F = Y.lay(path, m, mz); hg = hang(t) * ss(.95, 1.72, t); cam = Eye(eye(t) + Z * hg, aim(t) + Z * hg, mixf(56, 54, ss(.3, 2.3, t)), mixf(-7, 0, ss(0, 1.9, t)), near=.12); d = ss(.9, 2.2, t); hd = math.degrees(math.atan2(back[1], back[0]))
                sg = dict(w="521", o=L(68., -16.5, .05), x=right, u=Z, n=-back, s=18.6, p=cl((t - 2.35) / .75), face=(1., .90, .73), side=(.05, .09, .26), emis=1.0, shade=0.)
                last = ss(1.98, 2.30, t); run = (524. - 538. * (math.exp(3.6 * cl((t - 2.26) / 1.02)) - 1) / (math.exp(3.6) - 1), ss(2.20, 2.30, t), last)      # an even pace for the eye: slow over the near tiles, faster and faster towards the horizon
                C, A, T, U, _ = path.at(F, [PIV]); lamp = C[0] - A[0] * 3 * WP + U[0] * .5
                r = Y.inst[np.argmin(np.abs(Y.inst[:, 15] - 521))]; one = [r[:3] + r[3:6] * x + r[6:9] * y + U[0] * TH / 2 for x in (-.5, .5) for y in (-1, 1)]      # the last day itself, its 1 must stay clear too
                Y.draw(fbo, cam, t, j, i[0], wave(t), mixf(gold, dusk, d), (mixf(hd - 38., hd + 148., ss(1.0, 1.9, t)) if False else hd + 128., mixf(30., 38., d)), [sg], span=SPAN, rise=1.7, run=run, lastW=521. + 21. * cl((t - 1.45) / .62), flip=1, lamp=lamp, glow=(hd - 7., mixf(9., -2.5, d)), glowC=mixf(np.array([4.6, 2.9, 1.4]), np.array([.50, .31, .17]), d), band=mixf(.20, .115, d), cloud=mixf(.62, .020, d), wsh=mixf(1., .22, d), calm=mixf(1., .30, d),
                       foc=L(mixf(0., 9., ss(1.6, 2.3, t)), mixf(15., 5., ss(1.6, 2.3, t)), 6.), ext=mixf(26., 16., ss(1.7, 2.4, t)), haze=.0014, mist=.012, snow=.42, fill=mixf(1.1, 1.7, d), soft=2.0, gloss=.06, body=(.010, .045, .13), exposure=.78, mirror=1 if t0 < 3.1 else 2, quiet=ss(dur - 1.15, dur - .65, t), still=[one],
                       flakes=dict(amount=.12, ssize=.04, n=3000, softC=(1.4, 1.1, .8))); i[0] += 1
            return dict(hdr=g.frame(draw, t, moments(sub, 8 if t < .5 else 16 if t < .8 else 12 if t < 1.0 else 20 if t < 1.48 else 12 if t < 1.56 else 20 if t < 1.96 else 12 if t < 2.95 else 6 if t < 3.2 else 4)), finish=dict(glow=.10))
        whole.Y = Y; return whole
