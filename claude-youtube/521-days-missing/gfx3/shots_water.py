"""v2-03-06, "he threw her phone into a river": the moment after, from inside the water. A plain phone sinks through the
last sun of the day, its light still on; it touches the stones and the light goes out. No hand, no throw, no person."""
import math
import moderngl
import numpy as np
from gl import FPS, HERE, QUAD, Camera, Track, cl, io, mixf, out, ss

SH = HERE / "shaders"


CASED = 1.0                                                                # her phone in its coral red case, as on the quilt and on the car seat (0: bare, with a grey rim)


def rotm(ax, ay, az):
    cx, sx, cy, sy, cz, sz = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay), math.cos(az), math.sin(az)
    return (np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]))


def make(shot, g, dur):
    c = g.c; com = (SH / "deep_common.glsl").read_text(); src = lambda n: com + (SH / n).read_text()
    # the bed, baked: near (fine) and far
    pb = g.prog(QUAD, src("deep_bed.glsl")); vb = g.quad(pb)
    def bake(n, span, mid):
        t, h = c.texture((n, n), 4, dtype="f2"), c.texture((n, n), 4, dtype="f4"); f = c.framebuffer([t, h]); f.use(); c.disable(moderngl.DEPTH_TEST | moderngl.BLEND)
        pb["span"], pb["mid"] = span, mid; vb.render(moderngl.TRIANGLES, 3); t.filter = moderngl.LINEAR, moderngl.LINEAR; t.repeat_x = t.repeat_y = False
        a = np.frombuffer(h.read(), np.float32).reshape(n, n, 4)[..., 0]; f.release(); h.release(); return t, a
    SN, MN, SF = 2.2, (.0, .35), 14.0
    near, hn = bake(2048, SN, MN); far, _ = bake(2048, SF, (0, 0))
    def bz(x, y): return float(hn[int(((y - MN[1]) / SN + .5) * 2048), int(((x - MN[0]) / SN + .5) * 2048)])

    pv = g.prog(QUAD, src("deep_view.glsl")); vv = g.quad(pv)
    ds = (SH / "deep_dots.glsl").read_text(); pd = g.prog(com + "#define VERT\n" + ds, com + ds)
    rs = np.random.RandomState(5); NB, NM = 150, 520; buf = c.buffer(reserve=(NB + NM) * 32)
    vd = c.vertex_array(pd, [(c.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], "f4").tobytes()), "2f", "g"), (buf, "4f 4f/i", "a", "b")])
    def put(p, k, v):
        if k in p: p[k] = v

    TL = 1.62                                                              # the moment it touches the stones
    land = np.array([.035, .0]); rest = rotm(math.radians(9), math.radians(-7), math.radians(-34))
    foot = [land + (rest @ np.array([x, y, 0]))[:2] for x in np.linspace(-.036, .036, 7) for y in np.linspace(-.074, .074, 13)]
    zl = max(bz(*q) for q in foot) + .006
    def phone(t):
        u = cl((t + .25) / (TL + .25)); fall = u * (1.12 - .12 * u); z = mixf(1.50, zl, fall); w = 1 - ss(TL - .35, TL + .10, t)
        x = land[0] + .10 * math.sin(3.6 * (t - TL)) * w; y = land[1] + .05 * math.sin(2.7 * (t - TL) + .0) * w
        b = max(0, t - TL); z += .010 * math.exp(-b * 9) * abs(math.sin(b * 17)) if b else 0
        a = rotm(math.radians(9 + w * (88 + 30 * math.sin(3.4 * (t - TL) + .6))), math.radians(-7 + w * 20 * math.sin(3.9 * (t - TL) + .5)), math.radians(-34 + w * (30 + 16 * math.sin(2.6 * (t - TL)))))
        return np.array([x, y, z]), a
    # bubbles leave the phone as it goes; the splash has left a crowd of them near the surface
    born = np.where(np.arange(NB) < 70, rs.uniform(-.25, -.02, NB), rs.uniform(-.05, TL * .95, NB)); bp = np.array([phone(b)[0] for b in born])
    spread = np.where(np.arange(NB)[:, None] < 70, rs.normal(0, .085, (NB, 3)), rs.normal(0, .016, (NB, 3))); br = np.exp(rs.normal(math.log(.0032), .55, NB)); br[70:] *= .75
    bph, sp = rs.uniform(0, 6.28, NB), .16 + 9 * br
    m0 = rs.uniform((-1.2, -.75, .06), (1.2, 2.2, 1.46), (NM, 3)); mr = np.exp(rs.normal(math.log(.0007), .4, NM)); mv = rs.normal(0, .016, (NM, 3)) + (.03, 0, -.004)
    at = Track((0, (.02, .0, 1.12)), (.75, (.02, .0, .74)), (TL, (.035, .0, .15)), (dur, (.035, .01, .085)))
    dist = Track((0, .86), (1.0, .80), (TL, .66), (dur, .56)); pitch = Track((0, -31.), (.75, -10.), (TL, 21.), (dur, 27.)); head = Track((0, -12.), (dur, 9.)); roll = Track((0, 5.), (1.2, -2.), (dur, 0.))
    k = [0]; view = lambda t: Camera(at(t), dist(t), head(t), pitch(t), 41, roll(t), near=.02, far=9.)
    def draw(fbo, t, j):
        cam = view(t); asp = g.w / g.h; M = cam.mat(asp, j); p, R = phone(t); k[0] += 1
        flick = 1 - .5 * ss(TL, TL + .03, t) + .35 * ss(TL + .08, TL + .11, t); lit = max(0., flick * (1 - ss(TL + .16, TL + .42, t)) - .25 * (abs(t - .9) < .03))
        put(pv, "cased", CASED); put(pv, "dead", ss(TL + .16, TL + .42, t)); put(pv, "thin", .94 * ss(TL + .16, TL + .60, t)); put(pv, "deep", ss(TL + .22, dur + .06, t))      # its light is out: black glass, the silt thins, the dark closes in
        for pr in (pv, pd):
            put(pr, "T", t); put(pr, "cam", tuple(M.T.astype("f4").flatten())); put(pr, "eye", tuple(cam.eye))
        put(pv, "inv", tuple(np.linalg.inv(M).T.astype("f4").flatten())); put(pv, "ph", tuple(p)); put(pv, "rot", tuple(R.T.astype("f4").flatten())); put(pv, "lit", (1, .3, .03, lit))
        put(pv, "spanN", SN); put(pv, "spanF", SF); put(pv, "midN", MN); put(pv, "seed", float(k[0] % 64)); put(pv, "tl", TL); put(pv, "land", tuple(land)); near.use(0); far.use(1); put(pv, "bedN", 0); put(pv, "bedF", 1)
        c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.BLEND); c.depth_func = "1"; vv.render(moderngl.TRIANGLES, 3); c.depth_func = "<="
        age = t - born; q = bp + spread; q[:, 2] += sp * np.maximum(age, 0) * (1 - .3 * np.exp(-np.maximum(age, 0) * 5)) ; q[:, 0] += .008 * np.sin(bph + age * 11); q[:, 1] += .008 * np.cos(bph + age * 9)
        on = (age > 0) & (q[:, 2] < 1.49); A = np.zeros((NB + NM, 8), "f4"); A[:NB, :3] = q; A[:NB, 3] = br * on; A[:NB, 4:] = np.stack([np.zeros(NB), on * 1.0, np.ones(NB), bph], 1)
        A[NB:, :3] = m0 + mv * t; A[NB:, 3] = mr; A[NB:, 4:] = np.stack([np.ones(NM), np.full(NM, .8), np.full(NM, 2.2), np.zeros(NM)], 1); buf.write(A.tobytes())
        put(pd, "right", tuple(cam.r)); put(pd, "up", tuple(cam.u)); put(pd, "px", 2 / (cam.lens * g.h)); put(pd, "foc", float(np.linalg.norm(p - cam.eye)))
        c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA; fbo.depth_mask = False; vd.render(moderngl.TRIANGLE_STRIP, 4, instances=NB + NM); fbo.depth_mask = True; c.disable(moderngl.BLEND)
    def f(t, sub):
        k[0] = round(t * FPS) * sub                                        # the noise's own count: the same in a part of the shot as in the whole of it
        return dict(hdr=g.frame(draw, t, sub, .4), finish=dict(exposure=1.12, glow=.13))
    f.phone, f.view = phone, view; return f
