p="gfx3/shots_lines.py"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
r("            for mir, fb, H in ((1, s.rf, g.h // 2), (0, s.sc, g.h)):\n","""            hook = st.get("hook")
            if hook and hook.begin(cam, tt, jit, sub, s.sc):        # the camera is on the other side: nothing of the ring is left to draw
                s.ar.use(); s.ar.clear(0, 0, 0, 0, depth=1.); s._add(1 / sub); continue
            for mir, fb, H in ((1, s.rf, g.h // 2), (0, s.sc, g.h)):
""")
r("c.disable(moderngl.CULL_FACE)\n                if not mir: s.ar.use(); s._wipe()","c.disable(moderngl.CULL_FACE)\n                if hook: hook.seam(mir, H)\n                if not mir: s.ar.use(); s._wipe()")
r("                if not mir: s.V[s.star].render(moderngl.TRIANGLES, 3)\n","                if not mir: s.V[s.star].render(moderngl.TRIANGLES, 3)\n                if hook: hook.line(mir, H, near=True)\n")
i=s.index("            c.disable(moderngl.DEPTH_TEST); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE; g.add[\"a\"] = 5; g.add[\"k\"] = 1 / sub\n"); j=s.index("        s.a1T.use(5); s.sf.use(); s.blur")
s=s[:i]+"            s._add(1 / sub)\n"+s[j:]
r("    def _wipe(s):\n","""    def _add(s, k):
        g, c = s.g, s.c; c.disable(moderngl.DEPTH_TEST | moderngl.CULL_FACE); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE; g.add["a"] = 5; g.add["k"] = k
        s.a1.use(); s.scT.use(5); g.vq.render(moderngl.TRIANGLES, 3); s.a2.use(); s.arT.use(5); g.vq.render(moderngl.TRIANGLES, 3); c.disable(moderngl.BLEND)

    def _wipe(s):
""")
r('def make(shot, g, dur):\n    return {"v2-05-05": reach, "v2-05-08": ringed}[shot](g, dur)','''# ------------------------------------------------------------------------------------------------------------------ 05-13
def spline(P, n):
    """A smooth curve through points, evenly walked: n x 3."""
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        u = np.linspace(0, 1, 60, endpoint=False)[:, None]; a, b, c, d = Q[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3))
    o = np.vstack(o + [P[-1:]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]); q = np.linspace(0, s[-1], n); return np.stack([np.interp(q, s, o[:, k]) for k in range(3)], -1)


class Panes(Kit):
    """The other app: a tear in the ring's night, her line going through it, a canyon of glass panes with empty bubbles behind."""
    SY = 4.9
    AQUA, MINT, BLUE, TEALG = (.02, .50, 1.0), (.02, .92, .55), (.10, .20, 1.0), (.06, .80, .86)

    def __init__(s, g, nt):
        super().__init__(g, "lines_panes"); c = g.c; s.nt = nt; w, h = g.w, g.h; rng = np.random.default_rng(21)
        s.bg, s.card, s.slab, s.thr, s.tear, s.copy = s.prog("BG"), s.prog("CARDV", "CARDF"), s.prog("SLABV", "SLABF"), s.prog("THRV", "THRF"), s.prog("SEAM"), s.prog("COPY"); s.V = {k: c.vertex_array(k, []) for k in (s.bg, s.card, s.thr, s.tear, s.copy)}
        T = lambda: c.texture((w, h), 4, dtype="f2"); s.bT, s.kT = T(), T(); s.b, s.k = c.framebuffer([s.bT]), c.framebuffer([s.kT])
        for t in (s.bT, s.kT): t.repeat_x = t.repeat_y = False
        q = np.array([[x, y, z] for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)], "f4"); I = np.array([0, 2, 3, 0, 3, 1, 4, 5, 7, 4, 7, 6, 0, 1, 5, 0, 5, 4, 2, 6, 7, 2, 7, 3, 0, 4, 6, 0, 6, 2, 1, 3, 7, 1, 7, 5], "u4"); s.vs = c.vertex_array(s.slab, [(c.buffer(q.tobytes()), "3f", "g")], c.buffer(I.tobytes()))
        # the far canyon, back to front
        n = 120; y = np.sort(rng.uniform(15.5, 74, n))[::-1]; side = np.where(np.arange(n) % 2 == 0, -1., 1.); x = side * (3.0 + rng.gamma(2.0, 1.7, n) + .05 * (y - 15)); z = rng.uniform(-4.2, 7.0, n); hh = rng.uniform(.8, 1.7, n); ww = hh * rng.uniform(.50, .78, n)
        s.nc = n; s.cb = s.buf(np.stack([np.stack([x, y, z, -side * rng.uniform(.25, .85, n)], -1), np.stack([ww, hh, rng.random(n), rng.random(n)], -1)], 1).astype("f4"), 4)
        # the line: between the two heads, then away from hers, through the tear, in and out of the panes, into one bubble
        a = spline([(0, -2.6, 1.10), (.16, -1.3, 1.78), (.12, .5, 1.98), (.02, 1.9, 1.55), (0, 2.6, 1.10)], 110); b = spline([(0, 2.6, 1.10), (.14, 3.5, 1.62), (.30, 4.9, 1.74), (.12, 6.4, 1.28), (-.62, 8.0, 1.10), (-.52, 9.2, 1.72), (.18, 10.2, 2.12), (.86, 11.3, 2.02), (.80, 12.28, 1.83)], 260)
        P = np.vstack([a, b[1:]]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); s.P, s.L = P, L; s.np = len(P); s.tb = s.buf(np.c_[P, L].astype("f4"), 5); s.s1 = L[len(a) - 1]; s.sY = float(np.interp(s.SY, P[len(a):, 1], L[len(a):])); s.s2 = L[-1]; s.iY = int(np.searchsorted(L, s.sY))
        k = np.linspace(s.sY - .8, L[-1], 26); s.kP = np.stack([np.interp(k, L, P[:, j]) for j in range(3)], -1); s.kL = k
        # panes: centre, yaw, half width, half thickness, half height, corner | bubbles: across, up, half width, colour, appears at
        A, M, B = s.AQUA, s.MINT, s.BLUE; S_ = SIGNAL
        s.panes = [((-3.3, 15.0, 2.5, .38), (.85, .05, 1.45, .17), [(-.30, .95, .36, A, 0), (.28, .50, .40, M, 0), (-.22, .02, .46, A, 0), (.34, -.46, .32, B, 0), (-.34, -.92, .34, A, 0)]),
                   ((4.0, 15.4, .9, -.42), (.85, .05, 1.40, .17), [(-.30, .90, .36, B, 0), (.24, .44, .44, M, 0), (.36, -.04, .32, M, 0), (-.26, -.50, .42, A, 0)]),
                   ((.42, 12.75, 1.55, -.06), (.98, .055, 1.42, .19), [(-.36, 1.04, .44, A, 0), (.42, .66, .36, B, 0), (.36, .24, .46, S_, 2.36), (-.34, -.20, .48, M, 2.92), (.44, -.64, .38, S_, 3.40), (-.44, -1.06, .36, M, 3.86)]),
                   ((2.45, 11.7, 1.95, -.60), (.60, .045, 1.08, .15), [(-.18, .62, .30, A, 0), (.16, .22, .32, M, 0), (-.20, -.20, .28, B, 0), (.20, -.62, .26, M, 0)]),
                   ((-1.75, 11.2, 1.20, .55), (.62, .045, 1.12, .15), [(-.20, .68, .30, M, 0), (.18, .26, .34, A, 0), (-.16, -.18, .36, A, 0), (.24, -.62, .26, B, 0)]),
                   ((1.22, 8.5, 2.05, -.85), (.52, .042, .85, .14), [(-.12, .40, .28, M, 0), (.14, .0, .28, A, 0), (-.14, -.40, .26, B, 0)]),
                   ((-1.18, 7.2, .95, .80), (.52, .042, .90, .14), [(.10, .42, .28, A, 0), (-.12, .02, .30, M, 0), (.14, -.38, .26, A, 0)])]

    def begin(s, cam, t, jit, sub, dst):
        """The far world for this moment; True when the camera has gone through and it is all there is."""
        g, c = s.g, s.c; v = s.st(t); s.v = v; asp = g.w / g.h; s.M, s.M0 = cam.mat(asp, jit).T.astype("f4").tobytes(), cam.mat(asp).T.astype("f4").tobytes(); s.jit = jit; past = cam.eye[1] > s.SY - .03
        if v["W"] <= 0: s.nt.use(0); s._com(cam, t, v); return False
        on = np.clip((v["head"] - s.kL) / .25, 0, 1) * (1 + .5 * np.sin(s.kL * 3.7 - t * 19)); s.kon = np.c_[s.kP, on]
        s.nt.use(0); s._com(cam, t, v); Q = lambda p, f: s.put(p, mir=0., Hpx=float(g.h), jit=f)
        for p in s.P_: Q(p, jit); (p["cam"].write(s.M) if "cam" in p else None)
        s.b.use(); c.disable(moderngl.DEPTH_TEST | moderngl.BLEND | moderngl.CULL_FACE); s.V[s.bg].render(moderngl.TRIANGLES, 3)
        c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA; s.V[s.card].render(moderngl.TRIANGLES, 6, instances=s.nc); c.disable(moderngl.BLEND); last = s.np - 1
        for (x, y, z, a), hs, bubs in s.panes:
            if y < cam.eye[1] + .1: continue
            z = z + .035 * math.sin(t * .8 + x * 3); n = np.array([math.sin(a), -math.cos(a), 0.]); ax = np.array([math.cos(a), math.sin(a), 0.])
            i = max(s.iY, int(np.searchsorted(s.P[s.iY:, 1], y)) + s.iY); last = s._run(i, last, s.b); s._pane((x, y, z, a), hs, (*s.TEALG, 1.0), 0.)
            q = []
            for u, w, hw, col, t0 in bubs:
                k = 1. if not t0 else (0. if t < t0 else 1 + .9 * math.exp(-(t - t0) * 9) * math.sin((t - t0) * 21 - 1.35) if t < t0 + 1.2 else 1.)
                if k < .05: continue
                h1 = abs(math.sin(u * 91.7 + w * 37.1 + x * 11.3)); lit = (.16 + .55 * max(0., math.sin(t * 1.3 + h1 * 40)) ** 6) if not t0 else .80 + 1.6 * math.exp(-(t - t0) * 5) + .10 * math.sin((t - t0) * 6)
                p = np.array([x, y, z]) + ax * u * (hs[0] / .98 if hs[0] > .9 else 1.) + n * (.15 + .03 * h1) + (0, 0, w); q.append(((*p, a), (hw * k, .062 * k, .150 * k, .148 * k), (*col, lit), 1.))
            yb = y - .16; i = max(s.iY, int(np.searchsorted(s.P[s.iY:, 1], yb)) + s.iY) if yb > s.SY else s.iY; last = s._run(i, last, s.b)
            if q:
                s._copy()
                for b in q: s._pane(*b, copy=False)
        s._run(s.iY, last, s.b)
        if past: dst.use(); c.disable(moderngl.BLEND | moderngl.DEPTH_TEST); s.bT.use(3); s.copy["src"] = 3; s.copy["gainC"] = 1.; s.V[s.copy].render(moderngl.TRIANGLES, 3); return True
        return False

    @property
    def P_(s): return (s.bg, s.card, s.slab, s.thr, s.tear)

    def _com(s, cam, t, v):
        asp = s.g.w / s.g.h
        for p in s.P_:
            for n, k in (("noiseT", 0), ("backT", 3)):
                if n in p: p[n] = k
            s.put(p, eye=cam.eye, fwd=cam.f, rt=cam.r, upv=cam.u, lens=cam.lens, aspect=asp, time=t, focus=v["fb"], apert=v["ab"], nf=(cam.near, cam.far), sY=s.SY, sW=max(v["W"], 1e-4), sH1=max(v["H"], 1e-3), sX=.27, sZ=1.55, heat=v["heat"], NP=s.np, head=v["head"], tail=v["tail"], rad=v["rad"], power=v["power"])
        if v["W"] > 0 and hasattr(s, "kon"): s.put(s.slab, tP=s.kon)

    def _copy(s):
        c = s.c; s.k.use(); c.disable(moderngl.BLEND | moderngl.DEPTH_TEST | moderngl.CULL_FACE); s.bT.use(3); s.copy["src"] = 3; s.copy["gainC"] = 1.; s.V[s.copy].render(moderngl.TRIANGLES, 3); s.b.use(); s.kT.use(3)

    def _pane(s, C, H, E, kind, copy=True):
        if copy: s._copy()
        c = s.c; s.put(s.slab, sC=C, sH=H, sE=E, kindB=kind); c.disable(moderngl.BLEND | moderngl.DEPTH_TEST); c.enable(moderngl.CULL_FACE); c.cull_face = "front"; s.vs.render(moderngl.TRIANGLES); c.disable(moderngl.CULL_FACE)

    def _run(s, i, j, fb):
        """Her line from point i to point j."""
        if j > i:
            c = s.c; fb.use(); c.disable(moderngl.DEPTH_TEST); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE; s.V[s.thr].render(moderngl.TRIANGLES, (j - i) * 6, first=i * 6); c.disable(moderngl.BLEND)
        return min(i, j)

    def seam(s, mir, H):
        if s.v["heat"] <= 0: return
        c = s.c; s.put(s.tear, mir=float(mir), Hpx=float(H), jit=(0, 0) if mir else s.jit); s.bT.use(3); s.nt.use(0); c.enable(moderngl.DEPTH_TEST | moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA, moderngl.ZERO, moderngl.ONE_MINUS_SRC_ALPHA; s.V[s.tear].render(moderngl.TRIANGLES, 3); c.disable(moderngl.BLEND)

    def line(s, mir, H, near):
        c = s.c; s.put(s.thr, mir=float(mir), Hpx=float(H), focus=s.v["fa"], apert=s.v["aa"], jit=(0, 0) if mir else s.jit); s.thr["cam"].write(s.M0 if mir else s.M); c.enable(moderngl.DEPTH_TEST | moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE, moderngl.ZERO, moderngl.ONE; s.V[s.thr].render(moderngl.TRIANGLES, s.iY * 6); c.disable(moderngl.BLEND)


def crossing(g, dur):
    """Their 0  conversation .18  continued .78  on 1.54  a different 2.02  app 2.40, then the pause holds the new place."""
    R = Ring(g); B = Panes(g, R.nt)
    ey = Track((0, (-.92, -3.95, 1.22)), (.78, (-.80, -2.55, 1.40)), (1.25, (-.62, .10, 1.56)), (1.62, (-.40, 2.85, 1.68)), (1.88, (-.12, 4.95, 1.66)), (2.12, (-.02, 6.75, 1.62)), (2.5, (.02, 8.45, 1.56)), (3.2, (.12, 8.98, 1.56)), (dur, (.20, 9.22, 1.58)))
    at = Track((0, (.30, 1.6, .98)), (.78, (.14, 3.6, 1.24)), (1.25, (.16, 5.6, 1.46)), (1.62, (.16, 7.8, 1.55)), (1.88, (.12, 9.6, 1.52)), (2.12, (.16, 11.2, 1.52)), (2.5, (.34, 12.6, 1.55)), (dur, (.42, 12.7, 1.52)))
    roll = Track((0, 3.), (.78, -1.), (1.6, -7.), (2.1, 5.), (2.6, 0.), (dur, -.6)); fov = Track((0, 38.), (.78, 42.), (1.75, 54.), (2.5, 43.), (dur, 40.))
    head = Track((0, B.s1 + .01), (.72, B.s1 + .01), (1.12, B.sY), (1.6, B.sY + 3.0), (2.36, B.s2), (dur, B.s2 + .5)); W = Track((.80, .0), (.98, .035), (1.2, .16), (1.5, .62), (1.80, 1.75), (2.0, 2.2)); Hh = Track((.74, .05), (.92, 1.5), (1.2, 2.6), (1.8, 3.4))
    foc = Track((0, (0, .2)), (.7, (0, 2.6)), (1.2, (0, 4.9)), (3, (0, 4.9)))
    def st(t):
        f = lambda y: max(.3, float((y - ey(t)[1]) * 1.)); fb = max(.8, mixf(9., 12.6, ss(1.9, 2.4, t)) - float(ey(t)[1]))
        return dict(W=float(W(t)) if t > .80 else 0., H=float(Hh(t)), heat=0. if t < .74 else ss(.74, .84, t) * (1 + 1.3 * math.exp(-(t - .84) * 6)), head=float(head(t)), tail=mixf(-1., B.s1 - .2, ss(1.0, 1.5, t)), rad=.0125, power=1. + .5 * math.exp(-abs(t - .80) * 9), fb=fb, ab=mixf(.006, .013, ss(2.1, 2.7, t)), fa=max(.4, float(np.dot((*foc(t), .9) - ey(t), (0, 1, 0)))), aa=.012)
    B.st = st
    def view(t): c = look(ey(t), at(t), float(fov(t)), float(roll(t)), near=.05, far=120.); return c, max(.3, float(np.dot(np.append(foc(t), .8) - c.eye, c.f))), .013
    col = R.COL.copy(); yaw = np.zeros(10); yaw[5] = math.radians(-176)
    def state(t):
        gl = np.full(10, .20) + .10 * np.sin(t * 2 + np.arange(10) * 1.9); back = .5 + .5 * math.sin(t * 9); gl[0] = 1.05 + .35 * back; gl[5] = .75 + .4 * (1 - back); h = B.v if hasattr(B, "v") else None
        return dict(glow=gl, talk=[(9, 0, 5, .3, .5)], turn=yaw, dark=1., hits=[(.74, 0, .9, SIGNAL), (.30, 5, .5, R.COL[5]), (.50, 0, .5, SIGNAL)], hook=B, sea=ss(.76, 1.3, t))
    def shot(t, sub): sub = moments(t, sub, (.7, 5), (2.45, 8), (9, 4)); return dict(hdr=R.frame(view, state, t, sub), finish=dict(glow=.11, exposure=1.15))
    return shot


def make(shot, g, dur):
    return {"v2-05-05": reach, "v2-05-08": ringed, "v2-05-13": crossing}[shot](g, dur)''')
open(p,"w").write(s)
