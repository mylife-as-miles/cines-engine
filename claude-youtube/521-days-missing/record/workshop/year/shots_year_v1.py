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
        s.p = dict(tile=P("tile", "TILEV", "TILEF"), rail=P("tile", "RAILV", "TILEF"), tshad=P("tile", "TILEV", "DEPTHF"), rshad=P("tile", "RAILV", "DEPTHF"), word=P("word", "WORDV", "WORDF"), water=P("air", "WATERV", "WATERF"), flake=P("air", "FLAKEV", "FLAKEF"),
                   sky=c.program(vertex_shader=full, fragment_shader=f"#version 450\n#define SKY\n{com}\n{src['air']}"))
        rng = np.random.default_rng(521); I = []
        for i, d in enumerate(DATES):
            k = i + 1; row, col = (k + 4) // 7, (k + 4) % 7; C, A, T, U = road(row + .5); C = C + A * (col - 3) * WP; y = doy(d); lab = season(GL_LAB, y).copy(); h = rng.random(4)
            if d.month in (3, 4, 5):                               # blossom among the new green
                if h[0] < .74 * ss(80, 96, y) * (1 - ss(118, 136, y)): lab = oklab(hexl(["F59AC0", "F7B6D2", "EE7FB0", "FBD3E0"][int(h[1] * 4)]))
            if d.month in (9, 10): lab = oklab(hexl("DEC41E" if h[0] > ss(258, 288, y) else "B3203A" if h[1] > .35 else "8E1840")) if 258 < y < 288 else lab      # gold and red side by side, never the orange between
            lab[0] += (h[2] - .5) * .07; ch = 1 + (h[3] - .5) * .22; a = (h[1] - .5) * .24; lab[1:] = ch * np.array([lab[1] * math.cos(a) - lab[2] * math.sin(a), lab[1] * math.sin(a) + lab[2] * math.cos(a)]); rgb = unlab(lab)
            j = max(q for q in range(len(MOTIF)) if MOTIF[q][0] <= y); m0, m1 = MOTIF[max(0, j - 1)][1], MOTIF[j][1]; cold = max(ss(318, 344, y), 1 - ss(30, 74, y)) if (y > 200 or y < 90) else 0
            I.append(np.r_[C, A, T, U, rgb, k, h[1], d.day, col, m0, m1, 1. if h[0] < cl((y - MOTIF[j][0]) / 14 + .15) else 0., cold])
        s.inst = np.array(I, "f4"); ib = s.ib = c.buffer(s.inst.tobytes(), dynamic=True); fmt = "3f 3f 3f 3f 3f 4f 4f/i", "iC", "iA", "iT", "iU", "iCol", "iD", "iM"
        tv, ti = indexed(tile_mesh()); tb, tx, bb = c.buffer(tv.tobytes()), c.buffer(ti.tobytes()), c.buffer((box_mesh(WP, LP, .10) - np.array([0, 0, .235, 0, 0, 0], "f4")).tobytes())
        def rail():
            V = []; rows = np.arange(1, 75.001, .1)
            for sd in (-1, 1):
                pr = [(-.06, .06), (.06, .06), (.06, -.30), (-.06, -.30)]; nn = [(0, 1), (1, 0), (0, -1), (-1, 0)]; Q = []
                for r in rows: C, A, T, U = road(r, sd * (3 * WP + .55 + .075)); Q.append(([C + A * a + U * b for a, b in pr], [A * a + U * b for a, b in nn], r * 7 - 4))
                for (p0, n0, k0), (p1, n1, k1) in zip(Q[:-1], Q[1:]):
                    for e in range(4):
                        a, b = p0[e], p0[(e + 1) % 4]; c_, d = p1[e], p1[(e + 1) % 4]
                        for p, n, k in ((a, n0, k0), (b, n0, k0), (d, n1, k1), (a, n0, k0), (d, n1, k1), (c_, n1, k1)): V.append(np.r_[p, n[e], k])
            return np.array(V, "f4")
        rb = c.buffer(rail().tobytes()); A = lambda pr, *b, ix=None: c.vertex_array(pr, [x for x in b], ix, skip_errors=True); s.p = s.p; q = s.p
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

    def cull(s, M, wave, lead, reach):
        """Put the days that this view can see first in the instance buffer; returns how many."""
        P = s.inst[:, :3]; q = np.c_[P, np.ones(N)] @ M.T; k = np.hypot(np.hypot(*M[0, :3][:2]), M[0, 2]); kx, ky = np.linalg.norm(M[0, :3]), np.linalg.norm(M[1, :3]); w = np.maximum(q[:, 3], 0) if abs(M[3, 3] - 1) > 1e-6 or np.any(M[3, :3]) else np.ones(N)
        ok = (np.abs(q[:, 0]) < w + kx * reach) & (np.abs(q[:, 1]) < w + ky * reach) & (q[:, 3] > -reach) & (s.inst[:, 15] < wave + lead); v = s.inst[ok]; s.ib.write(v.tobytes()) if len(v) else None; return len(v)

    def draw(s, fbo, cam, t, jit, i, wave, look, sun, signs=(), lead=56., span=26., aspan=30., rise=1.5, click=1.0, run=(0, 0, 0), foc=None, ext=15.0, haze=.006, mist=.05, exposure=.62, ice=0.0, snow=0.0, fill=1.0, soft=.9, ridge=1.0, stars=0.0,
             flakes=None, body=(.030, .040, .16), gloss=.10, deep=(.030, .022, .105), light=1.0):
        """look: 15 numbers (zenith, middle, horizon, horizon under the sun, sun). sun: heading (degrees from +x, ccw), height."""
        g, c, asp = s.g, s.g.c, s.g.w / s.g.h; a, e = math.radians(sun[0] + (halton(i + 1, 5) - .5) * soft), math.radians(sun[1] + (halton(i + 1, 7) - .5) * soft); sv = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)])
        foc = cam.at if foc is None else foc; r = unit(np.cross(-sv, Z)); u = np.cross(r, -sv); L = np.eye(4); L[0, :3], L[1, :3], L[2, :3] = r / ext, u / ext, -sv / (ext * 2.6); L[:3, 3] = -L[:3, :3] @ foc
        b4 = lambda m: np.asarray(m).T.astype("f4").tobytes(); M = cam.mat(asp, jit); mir = np.eye(4); mir[2, 2] = -1; mir[2, 3] = 2 * WATER; meye = cam.eye * (1, 1, -1) + (0, 0, 2 * WATER)
        for n, (k, tx) in enumerate(s.T.items()): tx.use(n)
        un = dict(sun=sv, skyZ=look[0:3], skyM=look[3:6], skyH=look[6:9], skyS=look[9:12], sunC=look[12:15] * light, deep=deep, haze=haze, time=t, exposure=exposure, waterZ=WATER, ice=ice, snow=snow, fill=fill, mist=mist, ridge=ridge, shj=(halton(i + 1, 2) - .5, halton(i + 1, 3) - .5),
                  noiseT=0, numT=1, motT=2, shadT=5, wave=wave, lead=lead, span=span, aspan=aspan, rise=rise, clickK=click, runAt=run[0], runK=run[1], lastK=run[2], Rad=R, half_=(.5, 1.01))
        for p in s.p.values(): s.put(p, **un)
        def word(d, m, depth):
            p = s.p["word"]; q = s.words[d["w"]]; q["sd"].use(6); p["cam"].write(m); s.put(p, wO=d["o"], wX=d["x"], wU=d["u"], wN=d["n"], wS=d["s"], wP=d["p"], wCount=float(q["n"]), faceC=d.get("face", (.93, .89, .82)), sideC=d.get("side", (.40, .10, .14)), cold=d.get("cold", 0.), emis=d.get("emis", 0.), sdfT=6, depthOnly=int(depth)); q["v"].render(moderngl.TRIANGLES)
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
        def flying(MB, eye, full):
            if not flakes: return
            p = s.p["flake"]; p["cam"].write(MB); F = {**dict(kinds=(0, 0, 0, 0), box=(26., 26., 13.), ctr=cam.eye + cam.f * 9, wind=(1.2, .5, -.5), size=.15, amount=.0, softC=(1., 1., 1.), leafA=(.46, .008, .055), leafB=(.80, .56, .02), petA=(.95, .38, .55), petB=(.98, .70, .80), chaffC=(.85, .60, .18), n=5000), **flakes}
            nn = F.pop("n"); s.put(p, camR=cam.r, camU=cam.u, **F); fl = 1.0
            if max(F["kinds"]) > 0: p["soft"] = 0; s.v["leaf"].render(moderngl.TRIANGLES, instances=nn if full else nn // 2)
            if F["amount"] > 0: p["soft"] = 1; p["size"] = flakes.get("ssize", .07); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA; c.disable(moderngl.CULL_FACE); fbo.depth_mask = False; s.refl.depth_mask = False; s.v["soft"].render(moderngl.TRIANGLES, instances=nn); fbo.depth_mask = True; s.refl.depth_mask = True; c.disable(moderngl.BLEND)
        F = np.array([1, 1, -1.]); c.enable_direct(0x3000); s.refl.use(); s.refl.clear(0, 0, 0, 1, depth=1.0); MB = scene(M @ mir, meye, False); back(cam.f * F, cam.r * F, cam.u * F); flying(MB, meye, False); c.disable_direct(0x3000)
        fbo.use(); fbo.clear(0, 0, 0, 1, depth=1.0); MB = scene(M, cam.eye, True); s.refl.color_attachments[0].use(7); p = s.p["water"]; p["cam"].write(MB); s.put(p, reflT=7, res=(g.w, g.h), body=body, gloss=gloss, far_=6000.); s.v["water"].render(moderngl.TRIANGLES)
        back(cam.f, cam.r, cam.u); flying(MB, cam.eye, True)


def sky_at(k): return season(SKY, yearday(k))


def make(shot, g, dur):
    if shot == "v2-04-03":
        Y = Year(g, ["SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER 2025"]); S = [("SEPTEMBER", 16.0, .50), ("OCTOBER", 20.0, 1.0), ("NOVEMBER", 24.6, 1.5), ("DECEMBER 2025", 29.0, 2.2)]
        row = Track((-.1, 11.0), (.0, 12.0), (.50, 16.2), (1.0, 20.3), (1.52, 24.4), (2.1, 25.5), (dur, 25.95)); hgt = Track((0, 1.55), (.50, 1.72), (1.5, 1.75), (2.2, 1.45), (dur, 1.60)); lat = Track((0, .9), (.5, -.5), (1.1, .5), (2.2, .30), (dur, -.20))
        ahead = Track((0, 4.4), (1.4, 4.2), (2.2, 3.5), (dur, 3.1)); roll = Track((0, -8.), (.5, 6.), (1.1, -6.), (2.2, 2.), (dur, 2.)); wave = Track((-.1, 136.), (0, 142.), (.50, 172.), (1.0, 203.), (1.5, 224.), (2.1, 235.), (dur, 247.)); SPAN = 22.
        clock = Track((-.1, 100.), (0, 104.), (.50, 126.), (1.0, 154.), (1.5, 178.), (2.1, 194.), (dur, 206.))
        def rush(t, sub):
            i = [0]
            def draw(fbo, t, j):
                r = row(t); k = clock(t); look = sky_at(k); eye, A, T, U = road(r, lat(t), hgt(t)); at = road(r + ahead(t), lat(t) * .3 - .15, .50 + .12 * ss(1.6, 2.3, t))[0]; cam = Eye(eye, at, mixf(60, 41, ss(1.35, 2.3, t)), roll(t))
                signs = []; w = wave(t)
                for name, rw, _ in S:
                    last = name[0] == "D"; d = Y.sign(name, rw, 3.4, 7.7, rlat=.1); d["p"] = cl((w - SPAN - (rw * 7 - 4) - 1) / 12) if not last else cl((t - 1.62) / .55); d["cold"] = ss(2.2, 4.8, t) if last else .3 * (name[0] == "N"); d["emis"] = mixf(1.7, .50, ss(172, 192, k)); d["face"] = (1.0, .93, .80)
                    d["side"] = {"S": (.34, .04, .13), "O": (.32, .02, .10), "N": (.16, .06, .14), "D": (.03, .10, .42)}[name[0]]; signs.append(d)
                y = yearday(k); lf = ss(255, 280, y) * (1 - ss(318, 334, y)) if y > 200 else 0; sn = ss(312, 340, y) if y > 200 else 1.; ch = 1 - ss(262, 285, y) if y > 200 else 0
                Y.draw(fbo, cam, t, j, i[0], w, look, (162. + 11. * ss(2.4, dur, t), 17. - 2.5 * ss(2.4, dur, t)), signs, light=1 + .75 * ss(2.5, 4.4, t), span=SPAN, rise=mixf(3.1, 1.3, ss(1.4, 2.2, t)), foc=road(r + 3.6)[0], ext=13., ice=ss(325, 345, y) if y > 200 else 1., haze=.0035, mist=.035, snow=ss(1.0, 5.2, t) * .62,
                       flakes=dict(kinds=(.42 * lf, .42 * lf, .42 * lf + .35 * ch, 0), amount=.12 + .8 * sn, ssize=.055, softC=(1., 1., 1.) if sn > .3 else (1.5, 1.1, .6))); i[0] += 1
            return dict(hdr=g.frame(draw, t, sub * 2 if t < 1.75 else sub), finish=dict(glow=.08))
        return rush
    if shot == "v2-08-05":
        Y = Year(g, ["521"]); END = 2.95; AZ = 203.; az = Track((-.1, 138.), (0, 140.), (.9, 160.), (1.9, 190.), (END, AZ), (dur, AZ)); rad = Track((-.1, 21.6), (0, 22.0), (.9, 27.), (1.9, 36.), (END, 39.8), (dur, 39.8))
        zz = Track((-.1, 16.6), (0, 16.9), (.9, 20.5), (1.8, 23.5), (END, 18.6), (dur, 18.6)); near = road(74.4, -1.0, .3)[0]; far = np.array([0., 0., 6.3]); wave = Track((-.1, 508.), (0, 512.), (1.25, 541.), (dur, 700.)); SPAN = 18.
        gold = np.array([.03, .07, .36, .14, .20, .70, .72, .36, .66, 2.2, 1.0, .36, 4.8, 3.2, 1.7]); dusk = np.array([.010, .030, .22, .05, .09, .44, .42, .15, .46, 1.4, .45, .26, 2.3, 1.35, .85])
        def whole(t, sub):
            i = [0]
            def draw(fbo, t, j):
                a, r = math.radians(az(t)), rad(t); eye = np.array([r * math.cos(a), r * math.sin(a), zz(t)]); u = io((t - .15) / (END - .25), 1.6); at = near + (far - near) * u; cam = Eye(eye, at, mixf(56, 49, ss(.2, END, t)), mixf(-8, 0, ss(0, 2.4, t)), near=.3); d = ss(1.3, 2.7, t)
                n = np.array([math.cos(math.radians(AZ)), math.sin(math.radians(AZ)), 0]); x = np.cross(Z, n); signs = [dict(w="521", o=np.array([0, 0, WATER + .1]) - n * 5.6 - x * .5, x=x, u=Z, n=n, s=8.9, p=cl((t - 2.3) / .8), face=(1., .92, .72), side=(.10, .05, .30), emis=.80)]
                last = ss(1.40, 1.95, t); run = (mixf(524., -14., io((t - 1.75) / 1.45, 1.5)), ss(1.7, 1.9, t), last)
                Y.draw(fbo, cam, t, j, i[0], wave(t), mixf(gold, dusk, d), (AZ + 40., 26.), signs, span=SPAN, rise=1.8, run=run, foc=np.array([0, 0, 3.]) if t > .9 else road(73.5)[0], ext=mixf(12., 27., ss(.6, .9, t)), haze=.0016, mist=.018, snow=.42, fill=mixf(1.1, 1.5, d), soft=2.4, gloss=.06, body=(.012, .040, .15), light=1.25, exposure=.78,
                       flakes=dict(amount=.25, ssize=.05, n=3000, softC=(1.4, 1.1, .8))); i[0] += 1
            return dict(hdr=g.frame(draw, t, sub * 2 if t < 1.0 else sub), finish=dict(glow=.11))
        return whole
