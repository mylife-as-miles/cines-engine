

# ------------------------------------------------------------------------------------------------------------------ 05-08
class Ring(Kit):
    """Ten pawns of coloured glass on a dark glass disc. Talk is light that jumps from head to head."""
    R = 2.6
    # going round from the far side: hers is 0 (far), the one with the dark back is 5 (near)
    COL = np.array([(.55, .30, .80), (.03, .70, 1.0), (1.0, .04, .40), (.98, .78, .07), (.05, .22, 1.0), (.03, .86, .36), (.42, .10, 1.0), (1.0, .10, .13), (.02, .82, .66), (.80, .88, 1.0)])

    def __init__(s, g, cold=0.):
        super().__init__(g, "lines_ring"); c = g.c; s.cold = cold; s.nt = g.tex(noise(), "f2", repeat=True)
        s.sky, s.bake, s.disc, s.pawn, s.arc = s.prog("SKY", z="1."), s.prog("BAKE"), s.prog("DISC"), s.prog("PAWNV", "PAWNF"), s.prog("ARCV", "ARCF"); s.blur, s.join = s.prog("BLUR"), s.prog("JOIN")
        s.V = {k: c.vertex_array(k, []) for k in (s.sky, s.bake, s.disc, s.arc, s.blur, s.join)}
        e = c.texture((2048, 1024), 4, dtype="f2"); e.repeat_x = True; fb = c.framebuffer([e]); fb.use(); s.nt.use(0); s.bake["noiseT"] = 0; s.put(s.bake, cold=cold); c.disable(moderngl.DEPTH_TEST | moderngl.BLEND); s.V[s.bake].render(moderngl.TRIANGLES, 3)
        e.build_mipmaps(); e.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); s.env = e
        q = np.array([[x, y, z] for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)], "f4"); I = np.array([0, 2, 3, 0, 3, 1, 4, 5, 7, 4, 7, 6, 0, 1, 5, 0, 5, 4, 2, 6, 7, 2, 7, 3, 0, 4, 6, 0, 6, 2, 1, 3, 7, 1, 7, 5], "u4")
        s.vp = c.vertex_array(s.pawn, [(c.buffer(q.tobytes()), "3f", "g")], c.buffer(I.tobytes())); T = lambda w, h: c.texture((w, h), 4, dtype="f2"); w, h = g.w, g.h
        D = c.depth_renderbuffer((w, h)); s.scT, s.arT = T(w, h), T(w, h); s.sc, s.ar = c.framebuffer([s.scT], D), c.framebuffer([s.arT], D); s.rfT, D2 = T(w // 2, h // 2), c.depth_renderbuffer((w // 2, h // 2)); s.rf = c.framebuffer([s.rfT], D2)
        s.a1T, s.a2T, s.sfT = T(w, h), T(w, h), T(w // 2, h // 2); s.a1, s.a2, s.sf = c.framebuffer([s.a1T]), c.framebuffer([s.a2T]), c.framebuffer([s.sfT])
        for t in (s.scT, s.arT, s.rfT, s.a1T, s.a2T, s.sfT): t.repeat_x = t.repeat_y = False
        a = np.arange(10) * 2 * np.pi / 10; s.base = np.stack([np.sin(a) * s.R, np.cos(a) * s.R, np.zeros(10)], -1)

    def seat(s, t):
        i = np.arange(10); p = s.base.copy(); p[:, 2] = .085 + .030 * np.sin(t * 1.9 + i * 2.1); return p

    def arcs(s, talk, t):
        """talk: (time, from, to, seconds in the air, lift). Returns uniform rows and the lights in the air now."""
        A, B, C, D = np.zeros((40, 4)), np.zeros((40, 4)), np.zeros((40, 4)), []; A[:, 3] = 99
        for k, (t0, i, j, f, up) in enumerate(talk[:40]):
            a, b = s.seat(t0)[i] + (0, 0, .99), s.seat(t0 + f)[j] + (0, 0, .99); c = SIGNAL if i == 0 else s.COL[i]; A[k], B[k], C[k] = (*a, t0), (*b, f), (*c, up); u = (t - t0) / f
            if 0 <= u <= 1.0: p = a + (b - a) * u; p[2] += 4 * u * (1 - u) * up; D.append((*p, *(np.asarray(c) * 1.0)))
        D = (D + [(0, 0, -50, 0, 0, 0)] * 6)[:6]; D = np.array(D); return A, B, C, D

    def frame(s, view, state, t, sub):
        """view(t) -> Camera, focus distance, aperture; state(t) -> dict(glow (10,), talk, turn (yaw), dark, power)."""
        g, c = s.g, s.c; asp = g.w / g.h; s.a1.use(); s.a1.clear(); s.a2.use(); s.a2.clear()
        for i in range(sub):
            tt = t + ((i + .5) / sub - .5) * .5 / FPS; jit = ((halton(i + 1, 2) - .5) * 2 / g.w, (halton(i + 1, 3) - .5) * 2 / g.h); cam, focus, apert = view(tt); st = state(tt)
            M = cam.mat(asp, jit).T.astype("f4").tobytes(); M0 = cam.mat(asp).T.astype("f4").tobytes(); P = s.seat(tt); A, B, C, D = s.arcs(st["talk"], tt); kind = st.get("kind", np.array([1, 0, 0, 0, 0, 2, 0, 0, 0, 0])); yaw = np.broadcast_to(st["turn"], 10); col = s.COL.copy()
            com = dict(eye=cam.eye, fwd=cam.f, rt=cam.r, upv=cam.u, lens=cam.lens, aspect=asp, time=tt, focus=focus, apert=apert, cold=s.cold, nf=(cam.near, cam.far), pA=np.c_[P, yaw], pC=np.c_[col * st.get("power", 1.), st["glow"]], pK=np.c_[kind, np.full(10, st.get("dark", 1.)), np.zeros((10, 2))], dP=np.c_[D[:, :3], np.zeros(6)], dC=D[:, 3:], aA=A, aB=B, aC=C)
            s.nt.use(0); s.env.use(1); s.rfT.use(2)
            for p in (s.sky, s.disc, s.pawn, s.arc):
                for n, k in (("noiseT", 0), ("envT", 1), ("refl", 2)):
                    if n in p: p[n] = k
                s.put(p, **com)
            for mir, fb, H in ((1, s.rf, g.h // 2), (0, s.sc, g.h)):
                fb.use(); fb.clear(0, 0, 0, 0, depth=1.); 
                for p in (s.sky, s.disc, s.pawn, s.arc):
                    s.put(p, mir=float(mir), Hpx=float(H), jit=(0, 0) if mir else jit)
                    if "cam" in p: p["cam"].write(M0 if mir else M)
                c.disable(moderngl.DEPTH_TEST | moderngl.BLEND | moderngl.CULL_FACE); s.V[s.sky].render(moderngl.TRIANGLES, 3)
                if not mir: s.V[s.disc].render(moderngl.TRIANGLES, 3)
                c.enable(moderngl.DEPTH_TEST | moderngl.CULL_FACE); c.cull_face = "back" if mir else "front"; s.vp.render(moderngl.TRIANGLES, instances=10); c.disable(moderngl.CULL_FACE)
                if not mir: s.ar.use(); s.arT  # the lights in the air go to their own picture, behind the same pawns
                if not mir: s.ar.color_mask = (True,) * 4; s.ar.clear(0, 0, 0, 0, depth=None) if False else s._wipe()
                c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE, moderngl.ZERO, moderngl.ONE; fb2 = fb if mir else s.ar; fb2.depth_mask = False; s.V[s.arc].render(moderngl.TRIANGLES, 44 * 6, instances=40); fb2.depth_mask = True; c.disable(moderngl.BLEND)
            c.disable(moderngl.DEPTH_TEST); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE; g.add["a"] = 5; g.add["k"] = 1 / sub
            s.a1.use(); s.scT.use(5); g.vq.render(moderngl.TRIANGLES, 3); s.a2.use(); s.arT.use(5); g.vq.render(moderngl.TRIANGLES, 3); c.disable(moderngl.BLEND)
        s.a1T.use(5); s.sf.use(); s.blur["src"] = 5; s.put(s.blur, px=(1 / g.w, 1 / g.h), maxr=30 * g.h / 1080); s.V[s.blur].render(moderngl.TRIANGLES, 3)
        g.acc.use(); s.sfT.use(6); s.a2T.use(7); s.join["src"], s.join["soft"], s.join["arcT"] = 5, 6, 7; s.V[s.join].render(moderngl.TRIANGLES, 3)
        return np.frombuffer(g.acc.read(components=4, dtype="f4"), np.float32).reshape(g.h, g.w, 4)[::-1, :, :3].copy()

    def _wipe(s):
        """Clear the colour of the arc picture and keep the depth it shares with the pawns."""
        if not hasattr(s, "wp"): s.wp = s.c.program(vertex_shader=QV % "0.", fragment_shader="#version 450\nin vec2 uv;out vec4 o;void main(){o=vec4(0.);}"); s.vw = s.c.vertex_array(s.wp, [])
        s.c.disable(moderngl.DEPTH_TEST); s.ar.depth_mask = False; s.vw.render(moderngl.TRIANGLES, 3); s.ar.depth_mask = True; s.c.enable(moderngl.DEPTH_TEST)


def ringed(g, dur):
    """playing .03  Among .57  Us .90 | game 2.18  crew 2.82  tries 3.10  figure out 3.72 (the shot ends on 'who's')."""
    R = Ring(g); hop = lambda *a: a
    talk = [hop(1.02, 1, 4, .30, .55), hop(1.30, 4, 8, .32, .7), hop(1.56, 8, 2, .32, .7), hop(1.80, 2, 6, .32, .75), hop(1.80, 9, 3, .34, .6), hop(2.00, 6, 9, .28, .5), hop(2.08, 3, 7, .30, .7), hop(2.24, 7, 1, .30, .7), hop(2.30, 9, 5, .30, .6), hop(2.42, 5, 2, .28, .55), hop(2.50, 1, 8, .28, .55), hop(2.58, 4, 7, .26, .5)]
    talk += [hop(2.80 + .012 * i, i, (i + 1) % 10, .24, .16) for i in range(10)] + [hop(2.84 + .015 * i, i, (i + 4) % 10, .34, .62) for i in range(1, 10)]
    lands = [(a + f, j, .9 if a < 2.7 else .55) for a, i, j, f, u in talk] + [(a, i, .5) for a, i, j, f, u in talk]
    at = Track((0, (.02, 2.60, .50)), (.55, (0, 2.55, .52)), (1.3, (0, 1.4, .42)), (2.2, (.1, .15, .20)), (3.1, (-.10, -1.55, .42)), (dur, (.05, -2.05, .60)))
    dist = Track((0, 1.05), (.55, 1.55), (1.3, 4.3), (2.2, 6.6), (3.1, 4.2), (dur, 2.55)); head = Track((0, 62.), (.55, 30.), (1.3, 12.), (2.2, -14.), (3.1, -22.), (dur, -14.)); pitch = Track((0, 6.), (.55, 9.), (1.3, 22.), (2.2, 31.), (3.1, 16.), (dur, 6.)); roll = Track((0, -9.), (.9, 2.), (2.2, -2.), (dur, 1.))
    foc = Track((0, (0, 2.6)), (.95, (0, 2.6)), (1.9, (0, .2)), (3.0, (0, -2.5)), (dur, (0, -2.6))); ap = Track((0, .020), (.9, .020), (2., .012), (3.1, .016), (dur, .022))
    def view(t):
        c = Camera(at(t), dist(t), head(t), pitch(t), 38, roll(t), near=.06, far=60.); return c, max(.3, float(np.dot(np.append(foc(t), .55) - c.eye, c.f))), ap(t)
    def state(t):
        gl = np.full(10, .16); 
        for a, j, k in lands:
            if t > a: gl[j] += k * math.exp(-(t - a) * 5.5) * ss(a, a + .04, t)
        gl[1:] = np.minimum(gl[1:], 1.5); calm = 1 - .45 * ss(3.1, 3.7, t); gl[1:] *= calm; on = ss(.50, .62, t) * (1 + 1.3 * math.exp(-max(0, t - .60) * 5)) * (.94 + .06 * math.sin(t * 7)); gl[0] = .03 + on
        yaw = np.zeros(10); u = io((t - 3.12) / .78, 2.6); yaw[5] = math.radians(-8 + 188 * u); return dict(glow=gl, talk=talk, turn=yaw, dark=1.)
    def shot(t, sub): return dict(hdr=R.frame(view, state, t, sub), finish=dict(glow=.11, exposure=1.15))
    return shot
