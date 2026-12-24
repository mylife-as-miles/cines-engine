# -- the pictures
def undo(im):
    """The light that finish() prints as this 8-bit picture: its grade, taken back."""
    y = im.astype(np.float32) / 255; l = (y @ np.array([.299, .587, .114], np.float32) + .0018) / 1.00361; r = y - (l[..., None] - .5) * np.array([.022, 0, -.026], np.float32)
    x = np.linspace(0, 1, 4096); r = np.interp(r, x + .22 * (x * x * (3 - 2 * x) - x), x).astype(np.float32) ** 2.2; T = r @ np.array([.2126, .7152, .0722], np.float32); b = 1 - .82 * T; return r * ((-b + np.sqrt(b * b + 4 * T / 9)) * 4.5 / np.maximum(T, 1e-5))[..., None]


def cut(r):
    """A room at half size without its people, and one mask for each of them. The rough outlines come from ROOMS, the edge is found in the picture."""
    A = cv2.resize(cv2.imread(str(STAGES / r["file"])), (960, 540), interpolation=cv2.INTER_AREA); M = np.full(A.shape[:2], cv2.GC_BGD, np.uint8); F = [cv2.fillPoly(np.zeros(A.shape[:2], np.uint8), [np.array(P, np.int32)], 1) for P in r["outline"]]; el = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1))
    for f in F: M[(cv2.dilate(f, el(9)) > 0) & (M != cv2.GC_FGD)] = cv2.GC_PR_BGD; M[(f > 0) & (M != cv2.GC_FGD)] = cv2.GC_PR_FGD; M[cv2.erode(f, el(7)) > 0] = cv2.GC_FGD
    cv2.setRNGSeed(7); cv2.grabCut(A, M, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK); m = ((M == 1) | (M == 3)).astype(np.uint8); n, L, st, _ = cv2.connectedComponentsWithStats(m); m = np.isin(L, [j for j in range(1, n) if st[j, 4] > 900]).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    d = np.stack([cv2.distanceTransform(1 - f, cv2.DIST_L2, 3) - .01 * f * k for k, f in enumerate(F)] + [np.full(A.shape[:2], 999., np.float32)] * (3 - len(F)), -1); own = d.argmin(-1); own[(F[1] > 0)] = 1 if len(F) > 1 else 0
    return np.concatenate([cv2.inpaint(A, cv2.dilate(m, np.ones((9, 9), np.uint8)), 9, cv2.INPAINT_TELEA)] + [(m * (own == k))[..., None] * np.uint8(255) for k in range(3)] + [cv2.dilate(m, np.ones((9, 9), np.uint8))[..., None] * np.uint8(255)], -1)


def houses(w=4096, h=448):
    """The lights of other houses at night, far out of focus: a band round the horizon."""
    rng = np.random.default_rng(12); a = np.zeros((h, w + 256, 3), np.float32); ppr = w / (2 * np.pi); C = [(.34, .08, 1.), (.02, .42, 1.), (.02, .85, .72), (.95, .05, .50), (1., .80, .42), (.10, .16, 1.)]
    for k in range(150):
        e = rng.gamma(1.6, .075) - .02; r = rng.uniform(.010, .026) * ppr; x = rng.uniform(0, w); y = (e + .12) * ppr; n = int(r + 3); X, Y = int(x), int(y)
        if Y - n < 1 or Y + n > h - 2: continue
        yy, xx = np.mgrid[-n:n + 1, -n:n + 1]; d = np.hypot(xx - (x - X), yy - (y - Y)); p = np.clip((r - d) / 1.6 + .5, 0, 1) * (.62 + .38 * (d / r) ** 4); c = np.array(C[int(rng.choice(6, p=[.27, .22, .17, .12, .10, .12]))]) * rng.uniform(.05, .34) * math.exp(-max(0, e - .08) * 3.); a[Y - n:Y + n + 1, X:X + 2 * n + 1] += p[..., None] * c
    a[:, :256] += a[:, w:]; return a[:, :w]


def thread(P, n):
    """The curve through the knots, evenly walked (position, arc length), and where each knot lies on it."""
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); u = np.linspace(0, 1, 40, endpoint=False)[None, :, None]; a, b, c, d = (Q[i:len(Q) - 3 + i, None] for i in range(4))
    o = np.vstack([(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)).reshape(-1, 3), P[-1:]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]); q = np.linspace(0, s[-1], n)
    return np.stack([np.interp(q, s, o[:, k]) for k in range(3)] + [q], -1), s[::40]


class Rooms(Kit):
    """Draws what Call says: one ray for each pixel through glass, rooms, prints and floor, then her line, then the lens."""
    N1, N2, NC = 260, 420, 22

    def __init__(s, g, dur):
        super().__init__(g, "lines_rooms"); c = g.c; s.C = Call(dur); s.lens = Kit(g, "lines_ring"); w, h = g.w, g.h
        s.scene, s.line, s.over, s.wipe, s.blur = s.prog("SCENE"), s.prog("LINEV", "LINEF"), s.prog("OVER"), s.prog("WIPE"), s.lens.prog("BLUR"); s.V = {k: c.vertex_array(k, []) for k in (s.scene, s.line, s.over, s.wipe, s.blur)}
        T = lambda w, h: c.texture((w, h), 4, dtype="f2"); D = c.depth_renderbuffer((w, h)); s.scT, s.lnT, s.a1T, s.a2T, s.sfT = T(w, h), T(w, h), T(w, h), T(w, h), T(w // 2, h // 2)
        for t in (s.scT, s.lnT, s.a1T, s.a2T, s.sfT): t.repeat_x = t.repeat_y = False
        s.sc, s.ln, s.a1, s.a2, s.sf = c.framebuffer([s.scT], D), c.framebuffer([s.lnT], D), c.framebuffer([s.a1T]), c.framebuffer([s.a2T]), c.framebuffer([s.sfT])
        s.nt = g.tex(noise(), "f2", repeat=True, aniso=1.0); f = houses(); s.ft = g.tex(np.concatenate([f, f[..., :1] * 0], -1).astype("f2"), "f2", aniso=1.0); s.ft.repeat_x = True
        P, K, M, A = [], [], [], []; W, H = 1920, 1080
        for r in ROOMS:
            f = STAGES / r["file"]; q = cached(f"room_{r['name'].replace(' ', '_')}_{hashlib.md5(f.read_bytes() + repr(r['outline']).encode()).hexdigest()[:10]}", lambda: cut(r)); im = cv2.imread(str(f)); im = im if im.shape[1] == W else cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC); up = lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)
            hole = up(cv2.GaussianBlur(q[..., 6], (0, 0), 1.2)).astype(np.float32)[..., None] / 255; pic = undo(im[..., ::-1]) * .93; bare = undo(up(q[..., :3])[..., ::-1]) * .93; P.append(pic); K.append(pic * (1 - hole) + bare * hole); M.append(np.stack([np.clip((up(cv2.GaussianBlur(q[..., 3 + k], (0, 0), .8)).astype(np.float32) / 255 - .5) * 2. + .5, 0, 1) for k in range(3)], -1))
            low = pic[H // 4:]; A += [low[:, W * k // 3:W * (k + 1) // 3].mean((0, 1)) for k in range(3)]
        def stack(L, dt, k):
            a = np.stack([np.concatenate([x, x[..., :1] * 0], -1) for x in L]); a = (a * 255 + .5).astype("u1") if dt == "f1" else a.astype("f2"); t = c.texture_array((W, H, 3), 4, a.tobytes(), dtype=dt); t.repeat_x = t.repeat_y = False; t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); return t
        s.pT, s.kT, s.mT = stack(P, "f2", 3), stack(K, "f2", 3), stack(M, "f1", 3); u = s.C.g[1]["u"]; ph = cv2.resize(P[1][:, int(u[0] * W):int(u[1] * W)], (672, 540), interpolation=cv2.INTER_AREA); s.ph = g.tex(np.concatenate([cv2.GaussianBlur(ph, (0, 0), 6.), ph[..., :1] * 0], -1).astype("f2"), "f2", aniso=1.0)     # a print is in soft focus: that somebody sits there in the window light is all it tells
        # what never changes in the shader
        p, C = s.scene, s.C; so = [q for r in ROOMS for q in r["solid"]]; fg = []; rg = []; k = 0
        for r in ROOMS:
            V = r["view"]; d = [(float((np.array([*q, 1.]) - V["c"]) @ V["M"][:, 2]), j) for j, q in enumerate(r["stand"])]; d.sort(reverse=True); rg.append((k, k + len(r["solid"]), len(fg), len(fg) + len(d))); k += len(r["solid"]); fg += d
        so += [((0, 0, 0), (0, 0, 0))] * (8 - len(so)); put = lambda n, a, t="f4": p[n].write(np.ascontiguousarray(a, dtype=t).tobytes()) if n in p else None
        put("so0", [q[0] for q in so]); put("so1", [q[1] for q in so]); put("rg", rg, "i4"); put("fg", fg); put("bx0", [r["box"][0] for r in ROOMS]); put("bx1", [r["box"][1] for r in ROOMS]); put("vC", [r["view"]["c"] for r in ROOMS]); put("vM", [r["view"]["M"].T for r in ROOMS]); put("vT", [(r["view"]["tx"], r["view"]["sy"] * 16 / 9, 0, 0) for r in ROOMS]); put("pnA", A)
        s.pS = np.array([(q["w"] / 2, q["w"] * 9 / 32, q["k"], q["r"]["D"]) for q in C.g]); s.tb = c.buffer(reserve=(s.N1 + s.N2) * 16); V = ROOMS[2]["view"]; q = (np.array([1.02, -.86, .69]) - V["c"]) @ V["M"]; s.tel = (.5 + .5 * q[0] / q[2] / V["tx"], .5 - .5 * q[1] / q[2] / V["tx"] * 16 / 9 + V["sy"] * 16 / 9)

    def _through(s, S, i, ax, last):
        """Where a line goes through sheet i: place on the glass, arc length."""
        c, X, N = ax; q = S[:, :3] - c; n = q @ N; k = np.nonzero((n[:-1] <= 0) != (n[1:] <= 0))[0]
        for j in (k[::-1] if last else k):
            u = n[j] / (n[j] - n[j + 1]); m = q[j] * (1 - u) + q[j + 1] * u; x = float(m @ X)
            if abs(x) < s.pS[i, 0] and abs(m[2]) < s.pS[i, 1]: return x, float(m[2]), float(S[j, 3] * (1 - u) + S[j + 1, 3] * u)
        return None

    def frame(s, t, sub):
        g, c, C = s.g, s.c, s.C; asp = g.w / g.h; h = .5 / FPS / sub; s.a1.use(); s.a1.clear(); s.a2.use(); s.a2.clear()
        for i in range(sub):
            tt = t + ((i + .5) / sub - .5) * .5 / FPS; jit = ((halton(i + 1, 2) - .5) * 2 / g.w, (halton(i + 1, 3) - .5) * 2 / g.h); cam, cm2 = C.view(tt), C.view(tt + h); B1, B2 = np.stack([cam.r, cam.u, cam.f]), np.stack([cm2.r, cm2.u, cm2.f]); W = B2.T @ B1; focus, apert = C.focus(tt, cam)
            ax, a2 = [C.axes(k, tt) for k in range(3)], [C.pane(k, tt + h) for k in range(3)]; seen = [float((cam.eye - a[0]) @ a[2] < -.03) for a in ax]
            com = dict(eye=cam.eye, fwd=cam.f, rt=cam.r, upv=cam.u, lens=cam.lens, aspect=asp, time=tt, focus=focus, apert=apert, Hpx=float(g.h), jit=jit, nf=(cam.near, cam.far), mom=float(i), dE=cm2.eye - cam.eye, dW=.5 * np.array([W[2, 1] - W[1, 2], W[0, 2] - W[2, 0], W[1, 0] - W[0, 1]]),
                       pnC=np.array([(*a[0], v) for a, v in zip(ax, seen)]), pnX=np.array([a[1] for a in ax]), pnN=np.array([a[2] for a in ax]), pnS=s.pS)
            S1, k1 = thread(C.line1(tt), s.N1); S2, k2 = thread(C.line2(tt), s.N2); L1, L2 = S1[-1, 3], S2[-1, 3]; h1, h2, tip1, tip2, surge = C.light(tt, L1, L2, k2); H = np.zeros((6, 4)); th = [s._through(S1, 1, ax[1], False), s._through(S1, 0, ax[0], True), s._through(S2, 0, ax[0], False), s._through(S2, 2, ax[2], True)]
            for q, j, hd in ((th[0], 2, h1), (th[1], 0, h1), (th[2], 1, h2), (th[3], 4, h2)):
                if q: H[j] = (q[0], q[1], ss(q[2] - .05, q[2] + .10, hd), 0)
            z = (S2[:, :3] - cam.eye) @ cam.f; j0 = int(np.nonzero(z < -.3)[0][-1]) + 1 if (z < -.3).any() else 0; q1 = S1[np.linspace(0, s.N1 - 1, s.NC).astype(int)]; q2 = S2[np.linspace(min(j0, s.N2 - 2), s.N2 - 1, s.NC).astype(int)]; tP = np.vstack([np.c_[q1[:, :3], np.clip((h1 - q1[:, 3]) / .2, 0, 1)], np.c_[q2[:, :3], np.clip((h2 - q2[:, 3]) / .2, 0, 1)]]); tP[s.NC - 1, 3] = 0
            Q, Q2 = [C.print_(k, tt) for k in range(3)], [C.print_(k, tt + h) for k in range(3)]; lit = C.lit(tt); sW = lit["wave"]; sW[2, :2] = s.tel
            s.put(s.scene, **com, pnD=np.array([(*(b[0] - a[0]), b[1] - C.pane(k, tt)[1]) for k, (a, b) in enumerate(zip(ax, a2))]), pnL=lit["tint"], pnW=sW, pnH=H, fl=C.flash(tt), TW=1920., asp=C.asp, tP=tP, qC=np.array([(*q[0], q[1]) for q in Q]), qX=np.array([(*q[2][:, 0], q[3]) for q in Q]), qU=np.array([(*q[2][:, 1], q[4]) for q in Q]),
                  qD=np.array([(*(b[0] - a[0]), float(a[5])) for a, b in zip(Q, Q2)]), qA=np.array([(*(b[2][:, 0] - a[2][:, 0]), a[6]) for a, b in zip(Q, Q2)]), qB=np.array([(*(b[2][:, 1] - a[2][:, 1]), a[7]) for a, b in zip(Q, Q2)]))
            for k, (n, x) in enumerate((("noiseT", s.nt), ("photoT", s.ph), ("farT", s.ft), ("picT", s.pT), ("cleanT", s.kT), ("maskT", s.mT))):
                if n in s.scene: x.use(k); s.scene[n] = k
            s.sc.use(); s.sc.clear(0, 0, 0, 0, depth=1.); c.disable(moderngl.BLEND | moderngl.CULL_FACE); c.enable(moderngl.DEPTH_TEST); s.V[s.scene].render(moderngl.TRIANGLES, 3)
            # her line, in a picture of its own: it keeps its depth order with everything above, and what is behind it goes dark, so the orange stays deep
            s.tb.write(np.vstack([S1, S2]).astype("f4").tobytes()); s.tb.bind_to_storage_buffer(5); s.put(s.line, **com); s.line["cam"].write(cam.mat(asp, jit).T.astype("f4").tobytes()); s.ln.use(); c.disable(moderngl.DEPTH_TEST); s.ln.depth_mask = False; s.V[s.wipe].render(moderngl.TRIANGLES, 3); c.enable(moderngl.DEPTH_TEST | moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE; c.blend_equation = moderngl.MAX
            for f, n, hd, tip, rn, sg in ((0, s.N1, h1, tip1, (th[0][2] if th[0] else k1[4], 1, th[1][2] if th[1] else k1[9], 0), (0, 0)), (s.N1, s.N2, h2, tip2, (th[2][2] if th[2] else k2[3], 0, th[3][2] if th[3] else 1e6, 2), surge)):
                if hd > 0: s.put(s.line, first=f, NP=n, head=hd, tail=-1., rad=C.RAD, power=C.power(tt), tipI=tip, inr=rn, surge=sg); s.V[s.line].render(moderngl.TRIANGLES, (n - 1) * 6)
            c.blend_equation = moderngl.FUNC_ADD; s.ln.depth_mask = True; c.disable(moderngl.DEPTH_TEST); g.add["a"] = 7; g.add["k"] = 1 / sub; s.a1.use(); s.scT.use(7); g.vq.render(moderngl.TRIANGLES, 3); s.a2.use(); s.lnT.use(7); g.vq.render(moderngl.TRIANGLES, 3); c.disable(moderngl.BLEND)
        s.a1T.use(5); s.sf.use(); s.blur["src"] = 5; s.put(s.blur, px=(1 / g.w, 1 / g.h), maxr=30 * g.h / 1080); s.V[s.blur].render(moderngl.TRIANGLES, 3); g.acc.use(); s.sfT.use(6); s.a2T.use(7); s.over["src"], s.over["soft"], s.over["lineT"] = 5, 6, 7; s.V[s.over].render(moderngl.TRIANGLES, 3)
        return np.frombuffer(g.acc.read(components=4, dtype="f4"), np.float32).reshape(g.h, g.w, 4)[::-1, :, :3].copy()


def ends(g, dur):
    """The mother .12  took .34  pictures .60  of the call 1.38  and 1.74  shared 2.28  them 2.56  with 2.86  investigators 3.06, then the pause: held."""
    R = Rooms(g, dur)
    def shot(t, sub): sub = moments(t, sub, (.04, 4), (.58, 8), (.80, 6), (.96, 5), (1.12, 6), (1.36, 5), (1.62, 6), (2.12, 4), (3.20, 8), (3.5, 6), (9, 4)); return dict(hdr=R.frame(t, sub), finish=dict(glow=.11, vig=.20 * ss(.0, .5, t), exposure=1. + .10 * R.C.flash(t)))
    return shot


def make(shot, g, dur):
    return {"v2-05-05": reach, "v2-05-08": ringed, "v2-05-13": crossing, "v2-07-02": backs, "v2-07-11": ends}[shot](g, dur)
