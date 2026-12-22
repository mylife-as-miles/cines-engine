"""The lines between people. 05-05: a phone held in the air by its lines, cut bundle by bundle until it hangs from one.

Voice times inside each shot (word onsets measured in audio/vo/scratch/v2, moved to the shot's own clock):
  05-05  that .92  one 1.40  ways 1.84  controlled 2.36  who 2.84  she 3.18  reach 3.52            (4.50 s)
"""
import math
import numpy as np
import moderngl
from gl import Camera, FPS, HERE, SIGNAL, Track, cl, halton, io, mixf, out, ss
from terrain import cached

QV = "#version 450\nout vec2 uv;void main(){uv=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));gl_Position=vec4(uv*2.-1.,%s,1.);}"


def noise(n=1024, seed=11):
    rng = np.random.default_rng(seed); f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.rfftfreq(n)[None] ** 2
    amp = np.where(f > 0, 1 / np.maximum(f, 1e-9) ** .62, 0) * np.exp(-f * 60) * (f > (2.2 / n) ** 2)
    a = np.fft.irfft2(amp * np.exp(2j * np.pi * rng.random(amp.shape)), s=(n, n)); a = np.argsort(np.argsort(a.ravel())).reshape(n, n) / n ** 2
    return a.astype(np.float16)


def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


class Kit:
    """Small helpers shared by the shots here: programs cut out of one file by #define, uniforms, storage buffers."""
    def __init__(s, g, name):
        s.g, s.c = g, g.c; s.src = (HERE / f"shaders/{name}.glsl").read_text(); s.P = {}

    def prog(s, v, f=None, z="0."):
        d = lambda n: s.src.replace("#version 450", f"#version 450\n#define {n}", 1)
        k = v + str(f); s.P[k] = s.c.program(vertex_shader=d(v) if f else QV % z, fragment_shader=d(f or v)); return s.P[k]

    @staticmethod
    def put(p, **kw):
        for k, v in kw.items():
            if k not in p: continue
            if isinstance(v, np.ndarray) and v.ndim == 2: p[k].write(v.astype("f4").tobytes())
            else: p[k] = tuple(np.asarray(v, float).tolist()) if np.ndim(v) == 1 else v

    def buf(s, a, i): b = s.c.buffer(np.ascontiguousarray(a).tobytes()); b.bind_to_storage_buffer(i); return b


# ------------------------------------------------------------------------------------------------------------------ 05-05
CYAN, AZURE, TEAL, GREEN, LIME = (.03, .72, 1.0), (.05, .26, 1.0), (.02, .85, .62), (.05, .90, .22), (.55, .92, .06)
VIOLET, PURPLE, MAGENTA, ROSE, LEMON = (.30, .10, 1.0), (.58, .06, .95), (1.0, .05, .62), (1.0, .08, .26), (1.0, .78, .10)
PH = np.array([.37, .77, .042])                                                         # half sizes of the phone
CUTS = [(.92, 2), (1.40, 2), (1.84, 3), (2.36, 7), (2.84, 4), (3.18, 3), (3.52, 3)]      # word onset, bundles that go
NN = 60


def rot(yaw, lean, roll):
    """Phone axes in the world: x across the glass, y up it, z out of it; at rest the glass faces the camera (-y)."""
    a, b, c = map(math.radians, (yaw, lean, roll)); B = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
    Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
    Ro = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]); return Rz @ Rx @ B @ Ro


def rim(s):
    """A point on the phone's outline and its outward direction, s in 0-1 clockwise from the top centre."""
    w, h, r = PH[0], PH[1], .115; L = np.array([w - r, r * np.pi / 2, 2 * (h - r), r * np.pi / 2, 2 * (w - r), r * np.pi / 2, 2 * (h - r), r * np.pi / 2, w - r]); c = np.concatenate([[0], np.cumsum(L)])
    x = (s % 1) * c[-1]; i = min(int(np.searchsorted(c, x, "right")) - 1, 8); u = x - c[i]; a = u / r
    C = {1: (w - r, h - r, math.pi / 2), 3: (w - r, -h + r, 0), 5: (-w + r, -h + r, -math.pi / 2), 7: (-w + r, h - r, math.pi)}
    if i in C: cx, cy, a0 = C[i]; n = np.array([math.cos(a0 - a), math.sin(a0 - a)]); return np.array([cx, cy]) + n * r, n
    return {0: (np.array([u, h]), np.array([0, 1.])), 2: (np.array([w, h - r - u]), np.array([1., 0])), 4: (np.array([w - r - u, -h]), np.array([0, -1.])),
            6: (np.array([-w, -h + r + u]), np.array([-1., 0])), 8: (np.array([-w + r + u, h]), np.array([0, 1.]))}[i]


class Hung:
    """Everything that is computed once: the lines at rest, when each is cut, how the phone moves, how the cut lines fall."""
    PER = 13

    def __init__(s, dur):
        s.dur = dur; rng = np.random.default_rng(5); NBn = 24; per = s.PER
        cols = [CYAN, VIOLET, MAGENTA, AZURE, TEAL, CYAN, LEMON, AZURE, ROSE, PURPLE, CYAN, GREEN, VIOLET, AZURE, MAGENTA, TEAL, LIME, VIOLET, CYAN, MAGENTA, AZURE, LEMON, PURPLE, TEAL]
        # where each bundle runs: image-plane angle follows its place on the rim, depth alternates; a few come past the lens
        s.bs = (np.arange(NBn) + .5) / NBn; A = []; s.n2 = []; s.rp = []
        for i, q in enumerate(s.bs):
            p, n = rim(q); s.rp.append(p); s.n2.append(n); th = math.atan2(p[1] * .82, p[0] * 1.25) + rng.normal(0, .06); fwdb = i % 5 == 2
            y = -rng.uniform(5.5, 8) if fwdb else (9., 19., 13., 25., 16.)[i % 5] + rng.uniform(-1.5, 1.5); R = rng.uniform(3.4, 4.6) if fwdb else (4.7 + y) * rng.uniform(.38, .66)
            A.append((R * math.cos(th) * 1.25, y, max(.25 + rng.uniform(0, .5), 1.9 + R * math.sin(th) * .82)))
        s.anchor = np.array(A); s.rp, s.n2 = np.array(s.rp), np.array(s.n2)
        order = [5, 17, 9, 20, 2, 14, 12, 0, 7, 22, 10, 18, 4, 15, 11, 23, 6, 19, 8, 1, 13, 3, 16, 21]
        s.td = np.zeros(NBn); k = 0
        for t, n in CUTS:
            for j in range(n): s.td[order[k]] = t - .03 + (.30 * j / max(1, n - 1) if n > 4 else .07 * j); k += 1
        # the lines
        nb = np.repeat(np.arange(NBn), per); m = len(nb); s.n = m + 1; s.b = np.append(nb, NBn); s.per = per
        a = np.concatenate([np.arange(per) for _ in range(NBn)]) * 2.39996; rr = np.sqrt((np.tile(np.arange(per), NBn) + .5) / per)
        s.fan = rng.normal(0, 1, (m, 3)) * np.array([1.0, 1.6, .75]) * (.35 + .055 * np.abs(s.anchor[nb, 1]))[:, None]
        s.end = s.anchor[nb] + s.fan; s.end[:, 2] = np.maximum(s.end[:, 2], .12 + .3 * rng.random(m))
        s.jr = np.stack([np.cos(a) * rr, np.sin(a) * rr], -1); s.ph = a
        s.root = np.zeros((m, 3)); s.nrm = np.zeros((m, 3))
        for i in range(m):
            p, n = rim(s.bs[nb[i]] + s.jr[i, 0] * .0165); s.root[i] = (*(p - n * .035), s.jr[i, 1] * .019); s.nrm[i] = (*n, -.15)
        # her line: from the top right corner to a light far up on the right
        p, n = rim(.075); s.root = np.vstack([s.root, (*(p - n * .035), 0)]); s.nrm = np.vstack([s.nrm, (*n, 0)]); s.end = np.vstack([s.end, (8.6, 17., 7.4)])
        s.jr = np.vstack([s.jr, (0, 0)]); s.ph = np.append(s.ph, 0); s.tds = np.append(s.td[nb] + rng.uniform(0, .07, m), 99.)
        s.rad = np.append(rng.choice([.0062, .0078, .0098], m, p=[.35, .4, .25]) * 1.5, .0125); c = np.array(cols)[nb] * rng.uniform(.72, 1.2, (m, 1)); c = c * (1 + rng.normal(0, .10, (m, 3)))
        s.col = np.vstack([np.maximum(c, .01), SIGNAL]); s.bcol = np.vstack([np.array(cols), SIGNAL])
        s.seed = rng.random(s.n); s.way = np.where(rng.random(s.n) < .5, -1., 1.); s.way[-1] = 1; s.shade = np.append(1 - .55 * (1 - rr) * rng.uniform(.6, 1, m), 1.)
        s.loose = np.append((s.n2[nb, 1] > .3) | (rng.random(m) < np.where(nb % 3 == 1, .35, .88)) | np.isin(nb, (7, 9, 10)), False)              # these come away from the phone and are gone, the rest stay on it
        s._pose(); s._fall()

    def _pose(s):
        """The phone is a weight on springs: every cut is a jolt away from the lines that went, and it sinks as it is let go."""
        h = 1 / 384; T = np.arange(0, s.dur + .2, h); rng = np.random.default_rng(3)
        tgt = Track((0, (0, 0, 2.02, 25, 5, 1.5)), (.9, (0, 0, 2.02, 25, 5, 1.5)), (1.5, (.02, 0, 1.99, 23, 5, 3.)), (2.3, (.04, 0, 1.94, 22, 4, -1.)), (2.7, (.05, .02, 1.80, 18, 7, -7)), (3.3, (.08, .04, 1.74, 21, 5, -10)), (3.75, (.12, .06, 1.62, 27, 3, -17)), (s.dur + .3, (.12, .06, 1.60, 24, 3, -15)))
        x = tgt(0).copy(); v = np.zeros(6); X = []; ev = []
        for i in range(24):
            d = unit(s.anchor[i] - (0, 0, 2.)); big = 1.0 if s.td[i] < 2.2 else .55; r = np.append(s.rp[i], 0)
            ev.append((s.td[i], np.concatenate([-d * np.array([.42, .25, .42]) * big, [d[0] * 34 * big * (1 if r[1] > 0 else -1) * .5, d[1] * 9 * big, (r[0] * d[2] - r[1] * d[0]) * -110 * big]])))
        w = np.array([7.5, 7.5, 7.5, 6.5, 7., 6.2]); z = np.array([.26, .3, .26, .22, .22, .17])
        for t in T:
            for te, dv in ev:
                if te <= t < te + h: v = v + dv
            v = v + (w * w * (tgt(t) - x) - 2 * z * w * v) * h; x = x + v * h; X.append(x.copy())
        s.pT, s.pX = T, np.array(X)

    def pose(s, t):
        x = np.array([np.interp(t, s.pT, s.pX[:, i]) for i in range(6)]); return x[:3], rot(*x[3:])

    U = (np.linspace(0, 1, NN) ** 1.55)[None, :, None]

    def rest(s, t, idx=slice(None)):
        """The lines while they hold: nearly straight, a little sag, a tremor when something near them is cut."""
        c, R = s.pose(t); p0 = c + s.root[idx] @ R.T; n = s.nrm[idx] @ R.T; e = s.end[idx].copy(); d = np.linalg.norm(e - p0, axis=1)[:, None, None]; u = s.U
        one = idx == slice(None) or s.b[idx].max() == 24; x = u * d
        ax = p0[:, None] + (e - p0)[:, None] * u + n[:, None] * .17 * (1 - np.exp(-x / .16)) * np.exp(-x / 1.3)
        q = np.clip(u * d / 1.1, 0, 1); q = q * q * (3 - 2 * q); T = unit(e - p0); S = unit(np.cross(T, (0, 0, 1.))); W = np.cross(S, T); a = s.ph[idx][:, None, None] + u * d * .55
        r = .050 * q * (1 - np.clip(u * 1.2, 0, 1)) * np.sqrt((s.jr[idx] ** 2).sum(1))[:, None, None]; p = ax + (np.cos(a) * S[:, None] + np.sin(a) * W[:, None]) * r
        b = np.minimum(s.b[idx], 23); near = np.zeros(len(b)); f = np.zeros(len(b))
        for te, k in CUTS:
            if t > te: f = f + np.exp(-(t - te) * 4.5) * (1.0 if k < 6 else 1.6)
        amp = f[:, None, None] * .020 * np.sin(math.pi * np.clip(u * 1.0, 0, 1)) * (.5 + s.seed[idx][:, None, None])
        p[..., 2:3] += -.011 * d * 4 * u * (1 - u) + amp * np.sin(t * 55 + s.seed[idx][:, None, None] * 20 - u * 9); p[..., 0:1] += amp * .5 * np.sin(t * 47 + s.seed[idx][:, None, None] * 9 - u * 8)
        if one:                                                                                # her line bears the weight: straight, with a slow hum in it
            k = -1; hum = .012 + .05 * math.exp(-max(0, t - 3.55) * 2.2) * (t > 3.5); p[k] = p0[k] + (e[k] - p0[k]) * u[0]; p[k, :, 2] += -.010 * d[k, 0, 0] * 4 * u[0, :, 0] * (1 - u[0, :, 0]) * (1 - .7 * ss(3.4, 3.9, t)) + hum * np.sin(math.pi * u[0, :, 0] * 3) * math.sin(t * 38)
        return p

    HZ = 60

    def _fall(s):
        """Verlet ropes. A line falls from the moment it is cut: some let go of the phone, the rest let go of the far light."""
        def run():
            m = s.n - 1; sub = 4; dt = 1 / (s.HZ * sub); g = np.array([0, 0, -7.4]); idx = np.arange(m); rng = np.random.default_rng(8); F = int((s.dur + .1) * s.HZ) + 2
            X = s.rest(0)[:m].copy(); V = np.zeros_like(X); live = np.zeros(m, bool); O = np.zeros((F, m, NN, 3), np.float32); L = np.linalg.norm(np.diff(X, axis=1), axis=2, keepdims=True); hits = []; wet = np.zeros((m, NN), bool)
            inv = np.ones((m, NN, 1)); col = s.loose[:m]; cur = rng.normal(0, 1, (m, 3)); U = s.U
            for f in range(F):
                O[f] = np.where(live[:, None, None], X, s.rest(f / s.HZ)[:m]) if not live.all() else X
                for k in range(sub):
                    t = f / s.HZ + (k + 1) * dt; new = ~live & (s.tds[:m] <= t)
                    if new.any():
                        a, b = s.rest(t - dt)[:m], s.rest(t)[:m]; X[new] = b[new]; V[new] = ((b - a) / dt)[new] * .6; live |= new; L[new] = np.linalg.norm(np.diff(b[new], axis=1), axis=2, keepdims=True); far = np.cumsum(L[new], 1); L[new] *= 1 + np.where(col[new][:, None, None], .02, (.55 + .5 * s.seed[:m][new][:, None, None]) * np.exp(-(far / 2.6) ** 2))
                        T = unit(s.end[:m] - b[:, 0]); w = np.where(col[:, None, None], 1 - U, U); kick = np.where(col[:, None, None], 1., -1.) * T[:, None] * w ** 1.5 * 1.1 + cur[:, None] * np.sin(U * 5 + s.seed[:m, None, None] * 9) * np.array([.7, .7, .5]); V[new] += kick[new]
                        inv[new, 0] = np.where(col[new], 1., 0.)[:, None]; inv[new, -1] = np.where(col[new], 0., 1.)[:, None]
                    if not live.any(): continue
                    drop = col & live & (s.tds[:m] + .30 + .25 * s.seed[:m] < t); inv[drop, -1] = 1.; held = col & ~drop
                    P0 = X.copy(); V = V * (1 - .55 * dt) + g * dt; X = X + V * dt; c, R = s.pose(t); pr = c + s.root[:m] @ R.T; pin = ~col; X[pin, 0] = pr[pin]; X[pin, 1] = pr[pin] + (s.nrm[:m] @ R.T)[pin] * L[pin, 0]; X[held, -1] = s.end[:m][held]
                    for it in range(9):
                        for o in (0, 1):
                            A, B = X[:, o:-1:2], X[:, o + 1::2]; q = A.shape[1]; B = B[:, :q]; D = B - A; l = np.linalg.norm(D, axis=2, keepdims=True); wa, wb = inv[:, o:-1:2], inv[:, o + 1::2][:, :q]; e = D * ((l - L[:, o::2][:, :q]) / np.maximum(l, 1e-6)) / np.maximum(wa + wb, 1e-6); e = np.where(l > L[:, o::2][:, :q], e, e * .04)
                            X[:, o:-1:2] += e * wa; X[:, o + 1::2][:, :q] -= e * wb
                        X[pin, 0] = pr[pin]
                    D = X[:, 2:] - X[:, :-2]; l = np.linalg.norm(D, axis=2, keepdims=True); lo2 = .90 * (L[:, 1:] + L[:, :-1]); e = D / np.maximum(l, 1e-5) * np.maximum(0, lo2 - l) * .16 * live[:, None, None]; X[:, 2:] += e * inv[:, 2:]; X[:, :-2] -= e * inv[:, :-2]   # a cable will not fold sharply
                    # the phone is solid: a line that would pass through it goes round the back
                    n = 16; Q = (X[:, :n] - c) @ R; ins = (np.abs(Q[..., 0]) < PH[0] + .004) & (np.abs(Q[..., 1]) < PH[1] + .004) & (np.abs(Q[..., 2]) < PH[2] + .012); ins[:, :1] = False; over = (np.abs(Q[..., 0]) < PH[0] + .03) & (np.abs(Q[..., 1]) < PH[1] + .03) & (Q[..., 2] > 0) & (Q[..., 2] < .6); X[:, :n] += over[..., None] * (np.sign(Q[..., :1]) * R[:, 0] * .010 - R[:, 2] * .004)
                    if ins.any(): Q[ins, 2] = -(PH[2] + .013); Y = c + Q @ R.T; X[:, :n] = np.where(ins[..., None], Y, X[:, :n])
                    lo = X[..., 2] < .006 + .010 * s.seed[:m, None]; V = (X - P0) / dt; V[:, 1:-1] += .30 * (.5 * (V[:, 2:] + V[:, :-2]) - V[:, 1:-1]); first = lo & ~wet & live[:, None]
                    if first.any() and len(hits) < 4000:
                        i, j = np.nonzero(first); w = np.minimum(4, np.abs(V[i, j, 2])); hits += [(X[a, b, 0], X[a, b, 1], t, z) for a, b, z in zip(i, j, w)]
                    wet |= lo; X[..., 2] = np.where(lo, .006 + .010 * s.seed[:m, None], X[..., 2]); V[lo] *= np.array([.965, .965, 0.])
                    V = np.clip(V, -16, 16)
            H = np.array(hits) if hits else np.zeros((1, 4)); H = H[(np.abs(H[:, 1]) < 8)]
            # one ring for each patch of water in each tenth of a second
            key = np.floor(np.c_[H[:, 0] / 1.1, H[:, 1] / 1.1, H[:, 2] / .10]).astype(int); _, k = np.unique(key, axis=0, return_index=True); H = H[k]; out_ = np.zeros((F + 1, m, NN, 3), np.float16); out_[:F] = O; out_[F, 0, 0, 0] = len(H); flat = out_[F].reshape(-1); flat[1:1 + min(H.size, flat.size - 1)] = H.reshape(-1)[:flat.size - 1]
            return out_
        a = cached("lines_fall7", run); s.X = a[:-1]; fl = a[-1].astype(np.float32).reshape(-1); k = int(a[-1, 0, 0, 0]); s.H = fl[1:1 + k * 4].reshape(-1, 4)

    def at(s, t):
        """All lines at time t, and how fast each point moves."""
        r = s.rest(t); f = min(t * s.HZ, len(s.X) - 2.001); i = int(f); u = f - i; m = s.n - 1; x = s.X[i].astype(np.float32) * (1 - u) + s.X[i + 1].astype(np.float32) * u; w = np.linalg.norm(s.X[i + 1].astype(np.float32) - s.X[i].astype(np.float32), axis=2) * s.HZ
        dead = s.tds[:m] <= t; p = r.astype(np.float32)
        for _ in range(10): x[:, 1:-1] = .25 * x[:, :-2] + .5 * x[:, 1:-1] + .25 * x[:, 2:]
        p[:m][dead] = x[dead]; sp = np.zeros(p.shape[:2], np.float32); sp[:m][dead] = w[dead]; return np.concatenate([p, sp[..., None]], -1)


class Reach(Kit):
    def __init__(s, g, dur):
        super().__init__(g, "lines"); c = g.c; s.H = Hung(dur); h = s.H; s.dur = dur
        s.nt = g.tex(noise(), "f2", repeat=True, aniso=1.0); s.sky, s.bake, s.water = s.prog("SKY", z="1."), s.prog("BAKE"), s.prog("WATER", z="0.")
        s.str, s.haze, s.lamp, s.phone = s.prog("STRANDV", "STRANDF"), s.prog("HAZEV", "HAZEF"), s.prog("LAMPV", "LAMPF"), s.prog("PHONEV", "PHONEF")
        s.V = {k: c.vertex_array(k, []) for k in (s.sky, s.bake, s.water, s.str, s.haze)}
        e = c.texture((2048, 1024), 4, dtype="f2"); e.repeat_x = True; fb = c.framebuffer([e]); fb.use(); s.nt.use(0); s.bake["noiseT"] = 0; c.disable(moderngl.DEPTH_TEST | moderngl.BLEND); s.V[s.bake].render(moderngl.TRIANGLES, 3)
        e.build_mipmaps(); e.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); s.env = e
        s.ref = g.target(g.w // 2, g.h // 2, depth=True)
        q = np.array([[x, y, z] for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)], "f4"); I = np.array([0, 1, 3, 0, 3, 2, 4, 6, 7, 4, 7, 5, 0, 4, 5, 0, 5, 1, 2, 3, 7, 2, 7, 6, 0, 2, 6, 0, 6, 4, 1, 5, 7, 1, 7, 3], "u4")
        s.vph = c.vertex_array(s.phone, [(c.buffer(q.tobytes()), "3f", "g")], c.buffer(I.tobytes()))
        # storage: strands, order, arc length; the last block holds the bundles' middle lines for the glow in the air
        m = h.n; nb = 25; p = h.rest(0); arc = np.concatenate([np.zeros((m, 1)), np.cumsum(np.linalg.norm(np.diff(p, axis=1), axis=2), axis=1)], 1).astype("f4"); s.L = arc[:, -1]
        S = np.zeros((m + nb, 3, 4), "f4"); S[:m, 0, :3], S[:m, 0, 3] = h.col, h.rad; S[:m, 1] = np.stack([h.seed, h.way, h.tds, s.L], -1); S[:m, 2] = np.stack([h.shade, (h.b == 24) * 1. + h.loose * 2., h.b, np.maximum(26., s.L / .42)], -1)
        td = np.append(h.td, 99.); s.bL = np.array([s.L[h.b == i].mean() for i in range(nb)]); S[m:, 0, :3], S[m:, 0, 3] = h.bcol, np.append(np.full(24, .23), .11); S[m:, 1] = np.stack([np.arange(nb) / nb, np.ones(nb), td + .03, s.bL], -1); S[m:, 2] = np.stack([np.append(np.full(24, .20), .60), np.append(np.zeros(24), 1), np.arange(nb), np.maximum(26., s.bL / .42)], -1)
        barc = np.stack([arc[h.b == i].mean(0) for i in range(nb)]); s.nd = c.buffer(reserve=(m + nb) * NN * 16); s.nd.bind_to_storage_buffer(0); s.st = s.buf(S, 1); s.od = c.buffer(reserve=m * (NN - 1) * 4); s.ar = s.buf(np.concatenate([arc, barc]).astype("f4"), 3)
        i = (np.arange(m)[:, None] * NN + np.arange(NN - 1)).ravel().astype("u4"); s.seg = i; s.bord = c.buffer((np.arange(nb)[:, None] * NN + np.arange(NN - 1) + m * NN).ravel().astype("u4").tobytes()); s.nh = nb * (NN - 1) * 6
        s.lb = c.buffer(reserve=(m + 26) * 32); s.vlamp = c.vertex_array(s.lamp, [(s.lb, "4f 4f/i", "lp", "lc")])
        s.rB = np.array([(*(h.rp[i]), 0, 0) for i in range(24)] + [(*h.root[-1], 0)], "f4")

    def flick(s, t):
        """The same flicker as the shader's: her line gutters once it is the only one left."""
        if t < 3.62: return 1.
        h = lambda x: math.modf(math.sin(x * 127.1) * 43758.5453)[0] % 1; x = t * 15; i = math.floor(x); f = x - i; v = mixf(h(i), h(i + 1), ss(.55, .95, f)); return .16 + .95 * ss(.22, .55, v)

    def draw(s, fbo, cam, t, jit, sub, focus, apert):
        g, c, h = s.g, s.g.c, s.H; asp = g.w / g.h; M = cam.mat(asp, jit).T.astype("f4").tobytes(); P = h.at(t); m = h.n
        mid = np.stack([P[h.b == i].mean(0) for i in range(25)]); s.nd.write(np.concatenate([P, mid]).astype("f4").tobytes())
        z = (P[..., :3] - cam.eye) @ cam.f; zs = (z[:, :-1] + z[:, 1:]).ravel(); s.od.write(s.seg[np.argsort(-zs, kind="stable")].tobytes())
        co, R = h.pose(t); alive = np.array([1 - ss(0, .16, t - x) for x in h.td] + [s.flick(t) * .8]); beat = np.array([.8 + .35 * math.sin(t * 9 + i * 1.7) for i in range(24)] + [1 + 2.6 * ss(3.5, 3.9, t)]); bC = h.bcol * (alive * beat)[:, None]
        root = co + np.vstack([np.c_[h.rp, np.zeros(24)], h.root[-1:]]) @ R.T; ends = np.vstack([h.anchor, h.end[-1:]]); glowC = bC.mean(0) * 3.2
        # lamps: each line's far light, and the points where the bundles leave the phone
        fr = (t - h.tds) * np.maximum(26., s.L / .42); hit = np.clip((fr - s.L) / 2.5, -9, 9); on = np.where(t < h.tds, 1., np.where(fr < s.L, 1., np.exp(-np.maximum(0, fr - s.L) / 3.2))); fl = 1 + 2.4 * np.exp(-hit ** 2) * (t > h.tds); on[-1] = s.flick(t - .5); fl[-1] = 2.6
        tw = 1 + .5 * np.sin(t * (3 + 5 * h.seed) + h.seed * 50); LP = np.concatenate([np.c_[h.end, np.append(.030 + .022 * h.seed[:-1], .07)], np.c_[root[:24], np.full(24, .030)], np.c_[root[24:], [.022]], [[0, 0, -9, 0]]]).astype("f4")
        LC = np.concatenate([np.c_[(h.col + .06) * (on * fl * tw * 5.5)[:, None], np.zeros(m)], np.c_[bC[:24] * 1.1, np.zeros(24)], np.c_[bC[24:] * 2.2, [0]], [[0, 0, 0, 0]]]).astype("f4"); s.lb.write(np.concatenate([LP, LC], 1).tobytes())
        com = dict(eye=cam.eye, fwd=cam.f, rt=cam.r, upv=cam.u, lens=cam.lens, aspect=asp, time=t, focus=focus, apert=apert, thrT=3.62, NN=NN, pxs=1., dtsub=.5 / FPS / sub, pR=R.T, pC=co, pH=PH, gain=.20, gainL=1., nf=(cam.near, cam.far), dawn=mixf(.80, 1.15, float(alive[:24].mean())), herP=ss(2.8, 3.7, t))
        s.nt.use(0); s.env.use(1); s.ref.color_attachments[0].use(2)
        bA = np.c_[root, np.zeros(25)].astype("f4"); bB = np.c_[ends, np.zeros(25)].astype("f4"); 
        for p in s.P.values():
            if "cam" in p: p["cam"].write(M)
            for n, i in (("noiseT", 0), ("envT", 1), ("refl", 2)):
                if n in p: p[n] = i
            s.put(p, **com, bA=bA, bB=bB, bC=bC.astype("f4"), rB=s.rB)
        def world(fb, mir, H):
            fb.use(); fb.clear(0, 0, 0, 1, depth=1.0); j = (0, 0) if mir else jit
            for p in s.P.values(): s.put(p, mir=float(mir), Hpx=float(H), jit=j)
            c.disable(moderngl.DEPTH_TEST | moderngl.BLEND | moderngl.CULL_FACE); s.V[s.sky].render(moderngl.TRIANGLES, 3)
            if not mir:
                k = h.H[(h.H[:, 2] < t) & (h.H[:, 2] > t - 1.3)]; k = k[np.argsort(-k[:, 3] * np.exp(-(t - k[:, 2]) * 1.5))][:24]; r = np.zeros((24, 4), "f4"); r[:len(k)] = k
                s.put(s.water, rip=r, nrip=len(k), glowC=glowC, glowP=co, herW=.60 * ss(2.7, 3.8, t)); s.V[s.water].render(moderngl.TRIANGLES, 3)
            c.enable(moderngl.DEPTH_TEST); s.vph.render(moderngl.TRIANGLES); fb.depth_mask = False; c.enable(moderngl.BLEND)
            c.blend_func = moderngl.ONE, moderngl.ONE; s.vlamp.render(moderngl.TRIANGLES, 6, instances=m + 25); s.bord.bind_to_storage_buffer(2); s.V[s.haze].render(moderngl.TRIANGLES, s.nh)
            fb.depth_mask = True; s.od.bind_to_storage_buffer(2); c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA; s.V[s.str].render(moderngl.TRIANGLES, len(s.seg) * 6)
            c.disable(moderngl.BLEND)
        world(s.ref, 1, g.h // 2); fbo.use(); world(fbo, 0, g.h)


def moments(t, sub, *keys):
    """Moments for this frame: keys = (until, count). Stills and tests keep the number they ask for."""
    return sub if sub != 6 else next((n for u, n in keys if t < u), keys[-1][1])


def reach(g, dur):
    R = Reach(g, dur)
    at = Track((0, (.05, 0, 2.18)), (.95, (.10, 0, 2.05)), (2.3, (.22, 0, 1.98)), (3.2, (.45, 0, 1.86)), (dur, (.62, 0, 1.92)))
    dist = Track((0, 1.75), (.35, 2.3), (.95, 4.7), (2.3, 5.1), (3.3, 5.0), (dur, 4.3)); head = Track((0, 34.), (.95, 8.), (2.3, -3.), (3.4, -9.), (dur, -13.)); pitch = Track((0, 7.), (.95, 4.), (2.3, 2.), (3.4, -1.), (dur, -3.)); roll = Track((0, -14.), (.95, 2.), (2.4, -1.), (dur, 0.))
    def shot(t, sub):
        def draw(fbo, t, j):
            kick = sum(math.exp(-(t - a) * 9) * math.sin((t - a) * 60) * (.18 if n < 5 else .5) for a, n in CUTS if t > a)
            cam = Camera(at(t) + np.array([0, 0, .012 * kick]), dist(t), head(t), pitch(t), 40, roll(t) + .5 * kick, near=.1, far=120.); R.draw(fbo, cam, t, j, sub, float(np.dot(R.H.pose(t)[0] - cam.eye, cam.f)), .0105)
        sub = moments(t, sub, (1.0, 7), (2.3, 6), (3.9, 6), (9, 4)); return dict(hdr=g.frame(draw, t, sub), finish=dict(glow=.10, exposure=mixf(1.0, 1.32, ss(2.6, 3.9, t))))
    return shot


# ------------------------------------------------------------------------------------------------------------------ 05-08
class Ring(Kit):
    """Ten pawns of coloured glass on a dark glass disc. Talk is light that jumps from head to head."""
    R = 2.6
    # going round from the far side: hers is 0 (far), the one with the dark back is 5 (near)
    COL = np.array([(.55, .30, .80), (.03, .70, 1.0), (1.0, .04, .40), (.98, .78, .07), (.05, .22, 1.0), (.03, .86, .36), (.42, .10, 1.0), (1.0, .10, .13), (.02, .82, .66), (.92, .36, 1.0)])

    def __init__(s, g, cold=0.):
        super().__init__(g, "lines_ring"); c = g.c; s.cold = cold; s.nt = g.tex(noise(), "f2", repeat=True, aniso=1.0)
        s.sky, s.star, s.bake, s.disc, s.pawn, s.arc = s.prog("SKY", z="1."), s.prog("STAR", z=".99999"), s.prog("BAKE"), s.prog("DISC"), s.prog("PAWNV", "PAWNF"), s.prog("ARCV", "ARCF"); s.blur, s.join = s.prog("BLUR"), s.prog("JOIN")
        s.V = {k: c.vertex_array(k, []) for k in (s.sky, s.star, s.bake, s.disc, s.arc, s.blur, s.join)}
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
            a, b = s.seat(t0)[i] + (0, 0, .99), s.seat(t0 + f)[j] + (0, 0, .99); c = SIGNAL if i == 0 and s.cold < .5 else s.COL[i]; A[k], B[k], C[k] = (*a, t0), (*b, f), (*c, up); u = (t - t0) / f
            if 0 <= u <= 1.0: p = a + (b - a) * u; p[2] += 4 * u * (1 - u) * up; D.append((*p, *(np.asarray(c) * 1.0)))
        D = (D + [(0, 0, -50, 0, 0, 0)] * 6)[:6]; D = np.array(D); return A, B, C, D

    def rings(s, hits, t):
        """A landing sends one ring of its colour out through the disc: hits = (time, pawn, strength)."""
        h = sorted((h for h in hits if 0 <= t - h[0] < .95), key=lambda h: -h[2] * math.exp(-3 * (t - h[0])))[:16]; V, W = np.zeros((16, 4)), np.zeros((16, 4)); V[:, 2] = 99
        for k, (a, j, c, w) in enumerate(((h[0], h[1], h[3], h[2]) for h in h)): V[k] = (*s.base[j][:2], a, 0); W[k] = (*c, w)
        return dict(wV=V, wC=W)

    def frame(s, view, state, t, sub):
        """view(t) -> Camera, focus distance, aperture; state(t) -> dict(glow (10,), talk, turn (yaw), dark, power)."""
        g, c = s.g, s.c; asp = g.w / g.h; s.a1.use(); s.a1.clear(); s.a2.use(); s.a2.clear()
        for i in range(sub):
            tt = t + ((i + .5) / sub - .5) * .5 / FPS; jit = ((halton(i + 1, 2) - .5) * 2 / g.w, (halton(i + 1, 3) - .5) * 2 / g.h); cam, focus, apert = view(tt); cm2 = view(tt + .5 / FPS / sub)[0]; st = state(tt)
            M = cam.mat(asp, jit).T.astype("f4").tobytes(); M0 = cam.mat(asp).T.astype("f4").tobytes(); P = s.seat(tt); A, B, C, D = s.arcs(st["talk"], tt); B1, B2 = np.stack([cam.r, cam.u, cam.f]), np.stack([cm2.r, cm2.u, cm2.f]); W = B2.T @ B1; mv = dict(dE=cm2.eye - cam.eye, dW=.5 * np.array([W[2, 1] - W[1, 2], W[0, 2] - W[2, 0], W[1, 0] - W[0, 1]]), mom=float(i)); kind = st.get("kind", np.array([1, 0, 0, 0, 0, 2, 0, 0, 0, 0])); yaw = np.broadcast_to(st["turn"], 10); col = s.COL.copy()
            com = dict(eye=cam.eye, fwd=cam.f, rt=cam.r, upv=cam.u, lens=cam.lens, aspect=asp, time=tt, focus=focus, apert=apert, cold=s.cold, nf=(cam.near, cam.far), pA=np.c_[P, yaw], pC=np.c_[col * st.get("power", 1.), st["glow"]], pK=np.c_[kind, np.full(10, st.get("dark", 1.)), np.zeros((10, 2))], dP=np.c_[D[:, :3], np.zeros(6)], dC=D[:, 3:] * 1.0, aA=A, aB=B, aC=C, nsub=float(sub), **mv, **s.rings(st.get('hits', []), tt))
            s.nt.use(0); s.env.use(1); s.rfT.use(2); s.put(s.star, B2=np.stack([cm2.r, cm2.u, cm2.f]), lens2=cm2.lens)
            for p in (s.sky, s.star, s.disc, s.pawn, s.arc):
                for n, k in (("noiseT", 0), ("envT", 1), ("refl", 2)):
                    if n in p: p[n] = k
                s.put(p, **com)
            hook = st.get("hook")
            if hook: hook.mv = mv
            if hook and hook.begin(cam, tt, jit, sub, s.sc):        # the camera is on the other side: nothing of the ring is left to draw
                s.ar.use(); s.ar.clear(0, 0, 0, 0, depth=1.); s._add(1 / sub); continue
            for mir, fb, H in ((1, s.rf, g.h // 2), (0, s.sc, g.h)):
                fb.use(); fb.clear(0, 0, 0, 0, depth=1.); 
                for p in (s.sky, s.star, s.disc, s.pawn, s.arc):
                    s.put(p, mir=float(mir), Hpx=float(H), jit=(0, 0) if mir else jit)
                    if "cam" in p: p["cam"].write(M0 if mir else M)
                c.disable(moderngl.DEPTH_TEST | moderngl.BLEND | moderngl.CULL_FACE); s.V[s.sky].render(moderngl.TRIANGLES, 3)
                if not mir: s.V[s.disc].render(moderngl.TRIANGLES, 3)
                c.enable(moderngl.DEPTH_TEST | moderngl.CULL_FACE); c.cull_face = "back" if mir else "front"; s.vp.render(moderngl.TRIANGLES, instances=10); c.disable(moderngl.CULL_FACE)
                if hook: hook.seam(mir, H)
                if not mir: s.ar.use(); s._wipe()  # the lights in the air go to their own picture, behind the same pawns
                c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE, moderngl.ZERO, moderngl.ONE; fb2 = fb if mir else s.ar; fb2.depth_mask = False; s.V[s.arc].render(moderngl.TRIANGLES, 44 * 6, instances=40)
                if not mir: s.V[s.star].render(moderngl.TRIANGLES, 3)
                if hook: hook.line(mir, H, near=True)
                fb2.depth_mask = True; c.disable(moderngl.BLEND)
            s._add(1 / sub)
        s.a1T.use(5); s.sf.use(); s.blur["src"] = 5; s.put(s.blur, px=(1 / g.w, 1 / g.h), maxr=30 * g.h / 1080); s.V[s.blur].render(moderngl.TRIANGLES, 3)
        g.acc.use(); s.sfT.use(6); s.a2T.use(7); s.join["src"], s.join["soft"], s.join["arcT"] = 5, 6, 7; s.V[s.join].render(moderngl.TRIANGLES, 3)
        return np.frombuffer(g.acc.read(components=4, dtype="f4"), np.float32).reshape(g.h, g.w, 4)[::-1, :, :3].copy()

    def _add(s, k):
        g, c = s.g, s.c; c.disable(moderngl.DEPTH_TEST | moderngl.CULL_FACE); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE; g.add["a"] = 5; g.add["k"] = k
        s.a1.use(); s.scT.use(5); g.vq.render(moderngl.TRIANGLES, 3); s.a2.use(); s.arT.use(5); g.vq.render(moderngl.TRIANGLES, 3); c.disable(moderngl.BLEND)

    def _wipe(s):
        """Clear the colour of the arc picture and keep the depth it shares with the pawns."""
        if not hasattr(s, "wp"): s.wp = s.c.program(vertex_shader=QV % "0.", fragment_shader="#version 450\nin vec2 uv;out vec4 o;void main(){o=vec4(0.);}"); s.vw = s.c.vertex_array(s.wp, [])
        s.c.disable(moderngl.DEPTH_TEST); s.ar.depth_mask = False; s.vw.render(moderngl.TRIANGLES, 3); s.ar.depth_mask = True; s.c.enable(moderngl.DEPTH_TEST)


def look(eye, at, fov, roll=0., near=.06, far=60.):
    d = np.asarray(at, float) - np.asarray(eye, float); n = float(np.linalg.norm(d)); return Camera(at, n, math.degrees(math.atan2(d[0], d[1])), -math.degrees(math.asin(d[2] / n)), fov, roll, near=near, far=far)


def ringed(g, dur):
    """playing .03  Among .57  Us .90 | game 2.18  crew 2.82  tries 3.10  figure out 3.72 (the shot ends on 'who's')."""
    R = Ring(g); hop = lambda *a: a
    talk = [hop(1.02, 1, 4, .30, .55), hop(1.30, 4, 8, .32, .7), hop(1.56, 8, 2, .32, .7), hop(1.80, 2, 6, .32, .75), hop(1.80, 9, 3, .34, .6), hop(2.00, 6, 9, .28, .5), hop(2.08, 3, 7, .30, .7), hop(2.24, 7, 1, .30, .7), hop(2.30, 9, 5, .30, .6), hop(2.42, 5, 2, .28, .55), hop(2.50, 1, 8, .28, .55), hop(2.58, 4, 7, .26, .5)]
    talk += [hop(2.80 + .012 * i, i, (i + 1) % 10, .24, .16) for i in range(10)] + [hop(2.84 + .015 * i, i, (i + 4) % 10, .34, .62) for i in range(1, 10)]
    lands = [(a + f, j, .9 if a < 2.7 else .55) for a, i, j, f, u in talk] + [(a, i, .5) for a, i, j, f, u in talk]
    # out from her light, round the inside of the ring, through the gap between two pawns, and on past their glass to the front
    ey = Track((0, (-.60, 2.24, .56)), (.45, (-1.00, 1.45, .54)), (.95, (-1.42, .10, .45)), (1.35, (-1.72, -.95, .41)), (1.70, (-2.02, -1.66, .47)), (2.05, (-2.13, -2.62, .74)), (2.5, (-1.62, -3.95, 1.04)), (3.1, (-1.18, -4.62, 1.10)), (dur, (-.62, -4.66, .92)))
    at = Track((0, (.02, 2.60, .46)), (.45, (-.03, 2.52, .47)), (.95, (-.78, 2.50, .46)), (1.35, (-1.38, 1.90, .44)), (1.70, (-1.44, 1.33, .42)), (2.05, (-1.30, .25, .40)), (2.5, (-.34, -.45, .36)), (3.1, (.13, -1.45, .46)), (dur, (-.10, -2.05, .60)))
    roll = Track((0, -9.), (.6, -2.), (1.35, 5.), (1.9, 3.), (2.6, -2.), (dur, -1.)); fov = Track((0, 40.), (.95, 46.), (1.7, 50.), (2.4, 48.), (3.1, 41.), (dur, 36.))
    hits = [(a + f, j, .9 if a < 2.7 else .30, SIGNAL if i == 0 else R.COL[i]) for a, i, j, f, u in talk[:22]]
    foc = Track((0, (0, 2.6)), (.95, (0, 2.6)), (1.9, (0, .2)), (3.0, (0, -2.5)), (dur, (0, -2.6))); ap = Track((0, .020), (.9, .020), (1.4, .017), (2.0, .026), (2.45, .026), (2.8, .013), (dur, .022))
    def view(t):
        c = look(ey(t), at(t), fov(t), roll(t)); return c, max(.3, float(np.dot(np.append(foc(t), .55) - c.eye, c.f))), ap(t)
    def state(t):
        gl = np.full(10, .16); 
        for a, j, k in lands:
            if t > a: gl[j] += k * math.exp(-(t - a) * 5.5) * ss(a, a + .04, t)
        gl[1:] = np.minimum(gl[1:], 1.5); calm = 1 - .45 * ss(3.1, 3.7, t); gl[1:] *= calm; gl[5] += .95 * ss(3.35, 3.95, t); on = (1 + .25 * math.exp(-t * 5) + .6 * ss(.52, .58, t) * math.exp(-max(0, t - .58) * 4)) * (.94 + .06 * math.sin(t * 7))
        # behind the dark one her light gutters, sinks to a third, and beats once more on the cut
        if t > 3.42: h = lambda x: math.modf(abs(math.sin(math.floor(x) * 127.1) * 43758.5))[0]; g_ = ss(3.42, 3.95, t); on *= mixf(1, .33, g_) * (1 - .62 * (h(t * 17) > .52) * (1 - ss(3.80, 3.95, t))) ; on += 1.15 * ss(dur - .17, dur - .05, t)
        gl[0] = .03 + on
        yaw = np.zeros(10); u = io((t - 3.12) / .78, 2.6); yaw[5] = math.radians(48 - 212 * u); return dict(glow=gl, talk=talk, turn=yaw, dark=1., hits=hits)
    def shot(t, sub): sub = moments(t, sub, (.95, 6), (1.4, 7), (2.75, 8), (3.95, 6), (9, 4)); return dict(hdr=R.frame(view, state, t, sub), finish=dict(glow=.11, exposure=1.15 + .20 * ss(3.2, 4.0, t)))
    return shot


# ------------------------------------------------------------------------------------------------------------------ 05-13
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
        # the far canyon, back to front: a few plates of soft glass and loose, empty bubbles. Nothing in it may look like a page or a line of text
        A_ = []
        for k in range(20): y = 17 + 52 * (k / 19) ** 1.25 + rng.uniform(-1, 1); sd = -1. if k % 2 else 1.; hh = rng.uniform(1.3, 2.5) * (1 + y * .012); A_.append((sd * (3.4 + rng.gamma(2., 1.5) + .06 * (y - 15)), y, rng.uniform(-3.6, 6.2), -sd * rng.uniform(.2, .8), hh * rng.uniform(.6, .85), hh, rng.uniform(.02, .98), rng.random()))
        for k in range(44): y = 15 + 55 * (k / 43) ** 1.3 + rng.uniform(-1, 1); sd = -1. if (k * 7) % 3 == 0 else (1. if (k * 7) % 3 == 1 else rng.choice((-1., 1.))); h = rng.uniform(.20, .46) * (1 + y * .014); A_.append((sd * (1.5 + rng.gamma(2., 1.6) + .05 * (y - 15)), y, rng.uniform(-4., 6.6), 0., h * rng.uniform(1.15, 1.75), h, 2 + rng.uniform(.02, .98), rng.random()))
        A_ = np.array(sorted(A_, key=lambda q: -q[1]), "f4"); s.nc = len(A_); s.cb = s.buf(A_.reshape(-1, 2, 4), 4)
        # the line: between the two heads, then away from hers, through the tear, in and out of the panes, into one bubble
        a = spline([(0, -2.6, 1.10), (.16, -1.3, 1.78), (.12, .5, 1.98), (.02, 1.9, 1.55), (0, 2.6, 1.10)], 110); b = spline([(0, 2.6, 1.10), (.14, 3.5, 1.62), (.30, 4.9, 1.74), (.12, 6.4, 1.28), (-.62, 8.0, 1.10), (-.52, 9.2, 1.72), (.18, 10.2, 2.12), (.86, 11.3, 2.02), (.86, 12.10, 1.86), (.72, 12.42, 1.80)], 260)
        P = np.vstack([a, b[1:]]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); s.P, s.L = P, L; s.np = len(P); s.tb = s.buf(np.c_[P, L].astype("f4"), 5); s.s1 = L[len(a) - 1]; s.sY = float(np.interp(s.SY, P[len(a):, 1], L[len(a):])); s.s2 = L[-1]; s.iY = int(np.searchsorted(L, s.sY))
        k = np.linspace(s.sY - .8, L[-1], 26); s.kP = np.stack([np.interp(k, L, P[:, j]) for j in range(3)], -1); s.kL = k
        # panes: centre, yaw, half width, half thickness, half height, corner | bubbles: across, up, half width, colour, appears at
        A, M, B = s.AQUA, s.MINT, s.BLUE; S_ = SIGNAL
        s.panes = [((.42, 12.75, 1.55, .16), (.98, .085, 1.42, .19), [(-.36, 1.04, .44, A, 0), (.42, .66, .36, B, 0), (.36, .24, .46, S_, 2.36), (-.34, -.20, .48, M, 2.92), (.44, -.64, .38, S_, 3.40), (-.44, -1.06, .36, M, 3.86)]),
                   ((3.05, 12.6, 1.75, -.60), (.60, .070, 1.08, .15), [(-.18, .62, .30, A, 0), (.16, .22, .32, M, 0), (-.20, -.20, .28, B, 0), (.20, -.62, .26, M, 0)]),
                   ((-1.32, 10.7, 1.20, .55), (.62, .070, 1.12, .15), [(-.20, .68, .30, M, 0), (.18, .26, .34, A, 0), (-.16, -.18, .36, A, 0), (.24, -.62, .26, B, 0)]),
                   ((1.86, 8.3, 2.78, -.85), (.52, .065, .85, .14), [(-.12, .40, .28, M, 0), (.14, .0, .28, A, 0), (-.14, -.40, .26, B, 0)]),
                   ((-1.18, 7.2, .95, .80), (.52, .065, .90, .14), [(.10, .42, .28, A, 0), (-.12, .02, .30, M, 0), (.14, -.38, .26, A, 0)])]

    def begin(s, cam, t, jit, sub, dst):
        """The far world for this moment; True when the camera has gone through and it is all there is."""
        g, c = s.g, s.c; v = s.st(t); s.v = v; asp = g.w / g.h; s.M, s.M0 = cam.mat(asp, jit).T.astype("f4").tobytes(), cam.mat(asp).T.astype("f4").tobytes(); s.jit = jit; past = cam.eye[1] > s.SY - .03
        if v["W"] <= 0: s.nt.use(0); s._com(cam, t, v); return False
        on = np.clip((v["head"] - s.kL) / .25, 0, 1) * (1 + .5 * np.sin(s.kL * 3.7 - t * 19)); s.kon = np.c_[s.kP, on]
        s.nt.use(0); s._com(cam, t, v); Q = lambda p, f: s.put(p, mir=0., Hpx=float(g.h), jit=f)
        for p in s.P_: Q(p, jit); (p["cam"].write(s.M) if "cam" in p else None)
        s.b.use(); c.disable(moderngl.DEPTH_TEST | moderngl.BLEND | moderngl.CULL_FACE); s.V[s.bg].render(moderngl.TRIANGLES, 3)
        c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA, moderngl.ZERO, moderngl.ONE; s.V[s.card].render(moderngl.TRIANGLES, 6, instances=s.nc); c.disable(moderngl.BLEND); last = s.np - 1
        for (x, y, z, a), hs, bubs in s.panes:
            if y < cam.eye[1] + .1: continue
            z = z + .035 * math.sin(t * .8 + x * 3); n = np.array([math.sin(a), -math.cos(a), 0.]); ax = np.array([math.cos(a), math.sin(a), 0.])
            q = []
            for u, w, hw, col, t0 in bubs:
                k = 1. if not t0 else (0. if t < t0 else 1 - math.exp(-(t - t0) * 11) * math.cos((t - t0) * 17) if t < t0 + 1.2 else 1.)
                if k < .05: continue
                h1 = abs(math.sin(u * 91.7 + w * 37.1 + x * 11.3)); lit = (.16 + .55 * max(0., math.sin(t * 1.3 + h1 * 40)) ** 6) if not t0 else (1.25 if col[0] > .9 else .80) + 1.6 * math.exp(-(t - t0) * 5) + .14 * math.sin((t - t0) * 6)
                p = np.array([x, y, z]) + ax * u * (hs[0] / .98 if hs[0] > .9 else 1.) + n * (.26 + .10 * h1) + (0, 0, w); q.append(((*p, a), (hw * k, .105 * k, .155 * k, .150 * k), (*col, lit), 1.))
            i = max(s.iY, int(np.searchsorted(s.P[s.iY:, 1], y)) + s.iY); last = s._run(i, last, s.b); bp = np.zeros((6, 4)); bl = np.zeros((6, 4)); m = len(q); bp[:m] = [b[0] for b in q]; bl[:m] = [b[2] for b in q]; s.put(s.slab, nB=m, bP=bp, bL=bl); s._pane((x, y, z, a), hs, (*s.TEALG, 1.0 if x < 3 else .10 + .90 * ss(1.92, 2.30, t) + .8 * math.exp(-((t - 2.24) / .12) ** 2)), 0.)     # the one on the right lights up on "different", when her line has passed it
            yb = y - .28; i = max(s.iY, int(np.searchsorted(s.P[s.iY:, 1], yb)) + s.iY) if yb > s.SY else s.iY; last = s._run(i, last, s.b)
            if q:
                s._copy()
                for b in q: s._pane(*b, copy=False)
        s._run(s.iY - 8, last, s.b)
        if past: dst.use(); c.disable(moderngl.BLEND | moderngl.DEPTH_TEST); s.bT.use(3); s.copy["src"] = 3; s.copy["gainC"] = 1.; s.V[s.copy].render(moderngl.TRIANGLES, 3); return True
        return False

    @property
    def P_(s): return (s.bg, s.card, s.slab, s.thr, s.tear)

    def _com(s, cam, t, v):
        asp = s.g.w / s.g.h
        for p in s.P_:
            for n, k in (("noiseT", 0), ("backT", 3)):
                if n in p: p[n] = k
            s.put(p, eye=cam.eye, fwd=cam.f, rt=cam.r, upv=cam.u, lens=cam.lens, aspect=asp, time=t, focus=v["fb"], apert=v["ab"], nf=(cam.near, cam.far), sY=s.SY, sW=max(v["W"], 1e-4), sH1=max(v["H"], 1e-3), sX=.27, sZ=1.55, heat=v["heat"], NP=s.np, head=v["head"], tail=v["tail"], rad=v["rad"], power=v["power"], hit=v["hit"], **s.mv)
        if v["W"] > 0 and hasattr(s, "kon"): s.put(s.slab, tP=s.kon)

    def _copy(s):
        c = s.c; s.k.use(); c.disable(moderngl.BLEND | moderngl.DEPTH_TEST | moderngl.CULL_FACE); s.bT.use(3); s.copy["src"] = 3; s.copy["gainC"] = 1.; s.V[s.copy].render(moderngl.TRIANGLES, 3); s.b.use(); s.kT.use(3)

    def _pane(s, C, H, E, kind, copy=True):
        if copy: s._copy()
        c = s.c; s.put(s.slab, sC=C, sH=H, sE=E, kindB=kind); c.disable(moderngl.BLEND | moderngl.DEPTH_TEST); c.enable(moderngl.CULL_FACE); c.cull_face = "front"; s.vs.render(moderngl.TRIANGLES); c.disable(moderngl.CULL_FACE)

    def _run(s, i, j, fb):
        """Her line from point i to point j."""
        if j > i:
            c = s.c; s.thr["fade"] = s.sY - .36, s.sY - .02, 1.; fb.use(); c.disable(moderngl.DEPTH_TEST); c.enable(moderngl.BLEND); c.blend_func = moderngl.ZERO, moderngl.ONE_MINUS_SRC_ALPHA; s.V[s.thr].render(moderngl.TRIANGLES, (j - i) * 6, first=i * 6)  # first it covers what is behind, so the orange stays deep over the teal
            c.blend_func = moderngl.ONE, moderngl.ONE, moderngl.ZERO, moderngl.ONE; c.blend_equation = moderngl.MAX, moderngl.FUNC_ADD; s.V[s.thr].render(moderngl.TRIANGLES, (j - i) * 6, first=i * 6); c.blend_equation = moderngl.FUNC_ADD; c.disable(moderngl.BLEND)
        return min(i, j)

    def seam(s, mir, H):
        if s.v["heat"] <= 0: return
        c = s.c; s.put(s.tear, mir=float(mir), Hpx=float(H), jit=(0, 0) if mir else s.jit); s.bT.use(3); s.nt.use(0); c.enable(moderngl.DEPTH_TEST | moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA, moderngl.ZERO, moderngl.ONE_MINUS_SRC_ALPHA; s.V[s.tear].render(moderngl.TRIANGLES, 3); c.disable(moderngl.BLEND)

    def line(s, mir, H, near):
        c = s.c; s.thr["fade"] = s.sY - .36, s.sY - .02, -1.; s.put(s.thr, mir=float(mir), Hpx=float(H), focus=s.v["fa"], apert=s.v["aa"], jit=(0, 0) if mir else s.jit); s.thr["cam"].write(s.M0 if mir else s.M); c.enable(moderngl.DEPTH_TEST | moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE, moderngl.ZERO, moderngl.ONE; c.blend_equation = moderngl.MAX, moderngl.FUNC_ADD; s.V[s.thr].render(moderngl.TRIANGLES, s.iY * 6); c.blend_equation = moderngl.FUNC_ADD; c.disable(moderngl.BLEND)


def crossing(g, dur):
    """Their 0  conversation .18  continued .78  on 1.54  a different 2.02  app 2.40, then the pause holds the new place."""
    R = Ring(g); B = Panes(g, R.nt)
    ey = Track((0, (-.92, -3.95, 1.22)), (.78, (-.80, -2.55, 1.40)), (1.25, (-.62, .10, 1.56)), (1.62, (-.40, 2.85, 1.68)), (1.88, (-.12, 4.95, 1.66)), (2.12, (-.10, 6.75, 1.52)), (2.5, (-.52, 8.35, 1.26)), (3.2, (-.86, 8.86, 1.08)), (dur, (-1.04, 9.06, 1.02)))
    at = Track((0, (.30, 1.6, .98)), (.78, (.14, 3.6, 1.24)), (1.25, (.16, 5.6, 1.46)), (1.62, (.16, 7.8, 1.55)), (1.88, (.12, 9.6, 1.52)), (2.12, (.16, 11.2, 1.52)), (2.5, (.34, 12.6, 1.56)), (dur, (.44, 12.7, 1.52)))
    roll = Track((0, 3.), (.78, -1.), (1.6, -7.), (2.1, 5.), (2.6, 0.), (dur, -.6)); fov = Track((0, 38.), (.78, 42.), (1.75, 54.), (2.5, 43.), (dur, 40.))
    head = Track((0, B.s1 - .03), (.72, B.s1 - .03), (1.12, B.sY), (1.6, B.sY + 3.0), (2.36, B.s2), (dur, B.s2 + .5)); W = Track((.80, .0), (.98, .035), (1.2, .16), (1.5, .62), (1.80, 1.75), (2.0, 2.2)); Hh = Track((.74, .05), (.92, 1.5), (1.2, 2.6), (1.8, 3.4))
    foc = Track((0, (0, .2)), (.7, (0, 2.6)), (1.2, (0, 4.9)), (3, (0, 4.9)))
    def st(t):
        f = lambda y: max(.3, float((y - ey(t)[1]) * 1.)); fb = max(.8, mixf(9., 12.6, ss(1.9, 2.4, t)) - float(ey(t)[1]))
        return dict(W=float(W(t)) if t > .80 else 0., H=float(Hh(t)), heat=0. if t < .74 else ss(.74, .84, t) * (1 + 1.3 * math.exp(-(t - .84) * 6)), head=float(head(t)), tail=mixf(-1., B.s1 - .2, ss(1.0, 1.5, t)), hit=2.38, rad=.0125, power=1. + .5 * math.exp(-abs(t - .80) * 9), fb=fb, ab=mixf(.012, .036, ss(2.1, 2.7, t)), fa=max(.4, float(np.dot((*foc(t), .9) - ey(t), (0, 1, 0)))), aa=.012)
    B.st = st
    def view(t): c = look(ey(t), at(t), float(fov(t)), float(roll(t)), near=.05, far=120.); return c, max(.3, float(np.dot(np.append(foc(t), .8) - c.eye, c.f))), .013
    col = R.COL.copy(); yaw = np.zeros(10); yaw[5] = math.radians(-176)
    def state(t):
        gl = np.full(10, .20) + .10 * np.sin(t * 2 + np.arange(10) * 1.9); back = .5 + .5 * math.sin(t * 9); gl[0] = 1.05 + .35 * back; gl[5] = .75 + .4 * (1 - back); h = B.v if hasattr(B, "v") else None
        return dict(glow=gl, talk=[(9, 0, 5, .3, .5)], turn=yaw, dark=1., hits=[(.74, 0, .9, SIGNAL), (.30, 5, .5, R.COL[5]), (.50, 0, .5, SIGNAL)], hook=B, sea=ss(.76, 1.3, t))
    def shot(t, sub): sub = moments(t, sub, (.8, 4), (1.3, 6), (2.15, 8), (2.52, 6), (2.90, 4), (3.05, 7), (3.38, 4), (3.53, 7), (3.84, 4), (3.99, 7), (9, 4)); return dict(hdr=R.frame(view, state, t, sub), finish=dict(glow=.11, exposure=1.15))    # more moments only where a bubble opens
    return shot


# ------------------------------------------------------------------------------------------------------------------ 07-02
def backs(g, dur):
    """How 0  could .18  they tell .56  who .84  was 1.04  sending 1.18  them 1.46. Go round them as you like: each one turns its dark back to you."""
    R = Ring(g, cold=1.); V, T, B, I = (.32, .06, 1.0), (.0, .60, .74), (.03, .20, 1.0), (.40, .06, 1.0); R.COL = np.array([V, T, B, V, T, I, V, T, B, T]); hop = lambda *a: a
    talk = [hop(-.10, 2, 7, .34, .6), hop(.12, 7, 3, .32, .7), hop(.40, 3, 9, .32, .7), hop(.62, 9, 5, .30, .6), hop(.86, 6, 1, .30, .75), hop(.95, 8, 4, .30, .6)]
    # sending: every one of them at once, all to the same place, and none shows its face
    talk += [hop(1.82, 2, 6, .34, .62)] + [hop(1.18 + .022 * k, i, (i + 5) % 10, .36, .80) for k, i in enumerate((4, 7, 2, 9, 1, 6, 3, 8, 5, 0))]
    lands = [(a + f, j, .8) for a, i, j, f, u in talk] + [(a, i, .9) for a, i, j, f, u in talk]; hits = [(a + f, j, .55, R.COL[i]) for a, i, j, f, u in talk]
    # polar path outside the ring: angle, radius, height; it ends on one of them, close, dark, with the colour of the sky behind
    an = Track((0, 122.), (.55, 134.), (.84, 150.), (1.18, 184.), (1.60, 206.), (dur, 212.)); rr = Track((0, 4.15), (.84, 4.35), (1.18, 4.55), (1.6, 4.15), (dur, 3.86)); hz = Track((0, .62), (.84, .86), (1.3, .98), (dur, .68))
    pol = lambda a, d, z: np.array([math.sin(math.radians(a)) * d, math.cos(math.radians(a)) * d, z])
    ey = lambda t: pol(float(an(t)), float(rr(t)), float(hz(t))); aa = Track((0, 60.), (.84, 90.), (1.25, 250.), (1.6, 250.), (dur, 248.)); ar = Track((0, .5), (.84, .15), (1.02, .0), (1.25, .5), (1.6, 1.0), (dur, 1.25))
    roll = Track((0, -3.), (.84, 2.), (1.15, 6.), (1.6, 1.), (dur, -1.)); fov = Track((0, 41.), (.84, 44.), (1.2, 48.), (1.7, 42.), (dur, 40.)); fd = Track((0, 1.7), (.7, 1.9), (1.3, 2.3), (dur, 1.45))
    def view(t): c = look(ey(t), pol(float(aa(t)), float(ar(t)), .52), float(fov(t)), float(roll(t))); return c, float(fd(t)), .020
    def state(t):
        gl = np.full(10, .62)
        for a, j, k in lands:
            if t > a: gl[j] += k * math.exp(-(t - a) * 6) * ss(a, a + .04, t)
        # half their light still shows; then, one after the other as we come round, they turn it away
        yaw = np.zeros(10); away = np.zeros(10)
        for i in range(10):
            lag = .035 + .05 * ((i * 7) % 10) / 10; d = ey(max(0., t - lag))[:2] - R.base[i][:2]; u = away[i] = io((t - .62 - .05 * ((i * 3) % 10)) / .42, 2.4); yaw[i] = math.atan2(d[0], d[1]) + math.radians((98 + 14 * ((i * 7) % 5) / 4) * (1 if (i * 3) % 10 % 2 else -1)) * (1 - u) * (1 - .1 * math.sin(t * 2 + i))
        return dict(glow=np.minimum(gl * (.42 + .58 * away), 1.6), talk=talk, turn=yaw, dark=1., hits=hits, kind=np.full(10, 2.))
    def shot(t, sub): sub = moments(t, sub, (.80, 5), (1.45, 8), (9, 5)); return dict(hdr=R.frame(view, state, t, sub), finish=dict(glow=.12, exposure=mixf(1.95, 1.75, ss(1.2, 1.7, t))))
    return shot


def make(shot, g, dur):
    return {"v2-05-05": reach, "v2-05-08": ringed, "v2-05-13": crossing, "v2-07-02": backs}[shot](g, dur)
