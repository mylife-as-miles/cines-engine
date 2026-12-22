"""The picture on the monitor in v2-06-01: the other app's sheet of glass from the end of v2-05-13, now seen straight on, with the
same empty bubbles in the same order. It is no shot of its own: the edit lays out/gfx3/v2-06-01_panel.mp4 on the screen in the other
family's dark room, where it is the light of the room. The air is that of shaders/lines_panes.glsl, the glass is in shaders/lines_monitor.glsl.

Voice times in v2-06-01: what she 3.34  told 3.50 | the other 4.0  player 4.24  there.        (5.58 s)
    python gfx3/render.py v2-06-01p --size 960x540 --sub 4 --out out/gfx3/v2-06-01_panel.mp4
"""
import math
import moderngl
import numpy as np
from gl import FPS, SIGNAL, halton, ss
from shots_lines import Kit, Panes, look, noise

TOLD, REPLY = 3.50, 4.26                                   # the two bubbles are in their place


def step(t, t1):
    """0 to 1, there for the first time at t1, a little too far, then at rest."""
    u = t - (t1 - .196); return 0. if u <= 0 else 1 - math.exp(-u * 8) * math.cos(u * 8)


class Front(Panes):
    YAW, DIST, FOV = math.radians(20), 8., 26.             # we look a little to the right in that world: teal on the left, violet on the right
    HALF, PITCH, LOW, R = (.98, .085, 1.42, .19), .43, -1.06, .165

    def __init__(s, g):
        super().__init__(g, g.tex(noise(), "f2", repeat=True, aniso=1.0)); a = s.YAW; s.D, s.X = np.array([math.sin(a), math.cos(a), 0.]), np.array([math.cos(a), -math.sin(a), 0.]); s.cam = look(-s.D * s.DIST, (0, 0, 0), s.FOV, near=.5, far=60.)
        A, M, B, O = s.AQUA, s.MINT, s.BLUE, SIGNAL
        # across, half width, colour, in its place at | from the oldest to the newest
        s.col = [(-.36, .45, A, None), (.42, .37, B, None), (.36, .47, O, None), (-.34, .49, M, None), (.42, .42, O, None), (-.42, .42, M, None), (.38, .47, O, TOLD), (-.36, .46, M, REPLY)]
        # soft lights far behind: across, how far, up, half width, half height, kind and seed (over 1 a round light, under 1 a plate of glass), hue, drift
        s.far = np.array([(-4.9, 9., .4, 2.0, 2.9, .30, .20, .10), (5.0, 10., .2, 2.2, 3.0, .62, .95, -.10), (-.2, 11., 2.0, 2.0, 1.5, .45, .55, .10),
                          (-4.6, 7., 1.3, 1.15, 1.15, 2.057, .10, .20), (-3.1, 8., -2.1, .95, .95, 2.20, .75, .16), (3.3, 7., 2.0, .95, .95, 2.343, .22, -.18), (4.9, 7., -1.2, 1.35, 1.35, 2.486, .95, -.20),
                          (-.7, 8., .9, 1.2, 1.2, 2.629, .30, .22), (2.7, 9., -2.7, .80, .80, 2.771, .60, .16)])
        s.far = s.far[np.argsort(-s.far[:, 1])]; s.nc = len(s.far)
        s.K = Kit(g, "lines_monitor"); s.slab, s.soft = s.K.prog("SLABV", "SLABF"), s.K.prog("SOFT"); s.V[s.soft] = g.c.vertex_array(s.soft, []); Q = np.array([[x, y, z] for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)], "f4"); I = np.array([0, 2, 3, 0, 3, 1, 4, 5, 7, 4, 7, 6, 0, 1, 5, 0, 5, 4, 2, 6, 7, 2, 7, 3, 0, 4, 6, 0, 6, 2, 1, 3, 7, 1, 7, 5], "u4")
        s.vs = g.c.vertex_array(s.slab, [(g.c.buffer(Q.tobytes()), "3f", "g")], g.c.buffer(I.tobytes()))
        T = lambda: g.c.texture((g.w // 2, g.h // 2), 4, dtype="f2"); s.hT = [T(), T()]; s.h = [g.c.framebuffer([q]) for q in s.hT]
        for q in s.hT: q.repeat_x = q.repeat_y = False

    def rows(s, t):
        """The column at t: (across, height, half width, scale, colour, light, flash). It is still gliding when the shot begins; each new bubble pushes the others up."""
        o = []
        for i, (u, hw, col, t1) in enumerate(s.col):
            lag = .010 * max(0, 5 - i); a, b = step(t - lag, TOLD), step(t - lag, REPLY); w = s.LOW + s.PITCH * (5 - i) + s.PITCH * (a + b) - .17 * math.exp(-(t + .02 * (5 - i)) / .34)
            if t1: q = step(t, t1); w = s.LOW - 1.25 * (1 - q) + (s.PITCH * step(t - .016, REPLY) if t1 == TOLD else 0.)
            if t1 and t < t1 - .2: continue
            k = 1 - ss(1.16, 1.38, w); hot, slow = col[0] > .9, .5 + .5 * math.sin(t * .9 + i * 2.4)
            if k < .15: continue
            lit = (2.2 + .25 * slow if hot else 1.45 + .25 * slow) if col[0] > .9 or col[1] > .9 else .55 + .45 * slow
            flash = 3.4 * math.exp(-abs(t - t1) * (4.5 if t > t1 else 14.)) if t1 else 0.         # it lights up the glass, not itself: the orange stays deep
            o.append((u, w, hw * k, k, col, lit * k + .14 * flash, flash))
        return o

    def moment(s, t, jit, i):
        g, c, cam = s.g, s.c, s.cam; asp = g.w / g.h; M = cam.mat(asp, jit).T.astype("f4").tobytes(); s.mv = dict(dE=(0, 0, 0), dW=(0, 0, 0), mom=float(i))
        s.nt.use(0); s._com(cam, t, dict(W=0., H=0., heat=0., head=-9., tail=0., rad=.01, power=1., hit=1e3, fb=s.DIST, ab=0.))
        for p in s.P_:
            s.put(p, mir=0., Hpx=float(g.h), jit=jit)
            if "cam" in p: p["cam"].write(M)
        s.put(s.bg, time=t * 7.); s.put(s.card, time=t * .06)
        f = s.far; P = s.X * (f[:, :1] + f[:, 7:] * (t - 2.8)) + s.D * f[:, 1:2] + np.array([0, 0, 1.]) * (f[:, 2:3] + .10 * np.sin(t * .6 + f[:, 5:6] * 40)); s.cb.write(np.c_[P, np.full(s.nc, -s.YAW), f[:, 3:7]].astype("f4").tobytes())
        s.b.use(); c.disable(moderngl.DEPTH_TEST | moderngl.BLEND | moderngl.CULL_FACE); s.V[s.bg].render(moderngl.TRIANGLES, 3)
        c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA, moderngl.ZERO, moderngl.ONE; s.V[s.card].render(moderngl.TRIANGLES, 6, instances=s.nc); c.disable(moderngl.BLEND)
        for k, (src, fb, d) in enumerate(((s.bT, s.h[0], (1 / g.w, 0.)), (s.hT[0], s.h[1], (0., 1 / g.h)), (s.hT[1], s.b, None))):     # out of focus, like a lens: wide and even
            fb.use(); src.use(3); p = s.soft if d else s.copy; p["src"] = 3
            if d: p["dirB"], p["sig"] = d, 24. * g.h / 540
            else: p["gainC"] = .74                         # the sheet is the light here, not the air behind it
            s.V[p].render(moderngl.TRIANGLES, 3)
        R = s.rows(t); q = [((*(s.X * u - s.D * (.27 + .05 * (n % 2)) + (0, 0, w)), -s.YAW), (hw, .11 * k, s.R * k, (s.R - .005) * k), (*col, lit)) for n, (u, w, hw, k, col, lit, fl) in enumerate(R)]
        # what shines on the sheet: the five brightest bubbles, and one light that wanders round its edge
        lamps = sorted(((np.array(C[:3]), (*E[:3], E[3] * .5 + b[6])) for (C, H, E), b in zip(q, R)), key=lambda b: -b[1][3])[:5]; a = .8 + .55 * t; lamps.append((s.X * 1.02 * math.cos(a) - s.D * .25 + np.array([0, 0, 1.5 * math.sin(a)]), (.10, .85, 1.0, 1.5)))
        bp, bl = np.zeros((6, 4)), np.zeros((6, 4)); bp[:len(lamps), :3] = [b[0] for b in lamps]; bl[:len(lamps)] = [b[1] for b in lamps]; s.put(s.slab, nB=len(lamps), bP=bp, bL=bl)
        s._pane((0., 0., 0., -s.YAW), s.HALF, (*s.TEALG, 1.25), 0.); s._copy()
        for b in q: s._pane(*b, 1., copy=False)

    def frame(s, t, sub):
        if min(abs(t - TOLD), abs(t - REPLY)) < .22 or t < .3: sub *= 4     # a bubble in flight needs finer steps
        g, c = s.g, s.c; g.acc.use(); g.acc.clear()
        for i in range(sub):
            s.moment(t + ((i + .5) / sub - .5) * .5 / FPS, ((halton(i + 1, 2) - .5) * 2 / g.w, (halton(i + 1, 3) - .5) * 2 / g.h), i)
            g.acc.use(); c.disable(moderngl.DEPTH_TEST | moderngl.CULL_FACE); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE; s.bT.use(0); g.add["a"] = 0; g.add["k"] = 1 / sub; g.vq.render(moderngl.TRIANGLES, 3); c.disable(moderngl.BLEND)
        return np.frombuffer(g.acc.read(components=4, dtype="f4"), np.float32).reshape(g.h, g.w, 4)[::-1, :, :3].copy()


def make(shot, g, dur):
    F = Front(g); return lambda t, sub: dict(hdr=F.frame(t, sub), finish=dict(glow=.11, exposure=1.35, vig=0., grain=.004))
