"""Body measurements for cutting, taken from the collision body in the A pose (cloth_body.py). Nothing here stores a
measurement: it is read from the private export each time."""
import json
import os

import numpy as np
from scipy.spatial import ConvexHull

OUT = os.environ.get("CAST_OUT", "/home/user/cast/out")


def hull(P):
    return P[ConvexHull(P).vertices]


def perimeter(P):
    return float(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1).sum())


def unit2(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


class Wearer:
    def __init__(self, cid):
        d = np.load(os.path.join(OUT, "cloth", f"{cid}-a.npz"))
        self.cid = cid
        self.P, self.F = d["form"].astype(float), d["faces"].astype(int)
        self.arm, self.leg, self.head = d["arm"], d["leg"], d["head"]
        self.shod = bool(d["shod"]) if "shod" in d.files else False          # the form already stands in its shoes
        self.J = {k: np.array(v) for k, v in json.loads(str(d["joints"])).items()}
        J, P = self.J, self.P
        self.shoulder = J["upperarm_l"]
        # the wrist hangs partly on small helper joints: whatever is that far out to the side is arm (Maria's waist once took her wrists in)
        self.arm = np.where(np.abs(P[:, 0]) > self.shoulder[0] + 0.09, 1.0, self.arm)
        # the lowest skin between chest and inner arm
        sx, sz = self.shoulder[0], self.shoulder[2]
        pit = (np.abs(self.arm - 0.5) < 0.2) & (np.abs(P[:, 0] - sx + 0.02) < 0.05) & (P[:, 2] < sz) & (P[:, 2] > sz - 0.2)
        self.armpit = float(np.percentile(P[pit, 2], 3))
        for z in np.arange(J["calf_l"][2] + 0.1, J["pelvis"][2], 0.005):       # above where the thighs merely touch
            y = P[(np.abs(P[:, 0]) < 0.012) & (np.abs(P[:, 2] - z) < 0.01), 1]
            if len(y) and np.ptp(y) > 0.1:
                break
        self.crotch = float(z)
        zs = np.arange(self.crotch + 0.03, self.armpit, 0.01)
        g = np.array([self.girth(z) for z in zs])
        low = zs < J["pelvis"][2] + 0.03
        self.seat = float(zs[low][g[low].argmax()])
        mid = (zs > J["spine_01"][2] - 0.02) & (zs < J["spine_03"][2])
        self.waist = float(zs[mid][g[mid].argmin()])
        self.neck = float(J["neck_01"][2])
        self.pit = self.neck - 0.05                            # the pit of the neck, in front

    def torso(self, z, h=0.007, arm=0.5):
        s = (np.abs(self.P[:, 2] - z) < h) & (self.arm < arm)
        return self.P[s]

    def section(self, z, **k):
        return hull(self.torso(z, **k)[:, :2])

    def girth(self, z, **k):
        return perimeter(self.section(z, **k))

    def limb(self, a, b, t, r=0.12, pad=0.008):
        """Girth of a limb at a fraction t between joints a and b."""
        a_name, a, b = a, self.J[a], self.J[b]
        d = (b - a) / np.linalg.norm(b - a)
        c = a + t * (b - a)
        q = self.P - c
        s = (np.abs(q @ d) < pad) & (np.linalg.norm(q, axis=1) < r)
        if "arm" in a_name:
            s &= self.arm > 0.6
        else:
            s &= self.P[:, 0] * np.sign(a[0]) > 0.004
        u = np.cross(d, [0, 1, 0])
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        return perimeter(hull(np.stack([q[s] @ u, q[s] @ v], 1)))

    def over_shoulder(self, x, z0):
        """Tape lengths from height z0 at the front, up over the shoulder at distance x from the middle, and down to
        z0 at the back: (front, back, ridge height, ridge y)."""
        s = (np.abs(self.P[:, 0] - x) < 0.007) & (self.P[:, 2] > z0 - 0.01) & (self.arm < 0.97) & (self.head < 0.5) & \
            (self.P[:, 2] < self.neck + 0.05)
        H = hull(self.P[s][:, 1:])
        top = H[:, 1].argmax()
        if H[:, 1].min() > z0 + 0.004 or np.ptp(H[H[:, 1] < z0 + 0.02, 0]) < 0.08:      # out past the armpit: only arm here
            a, b, z, y = self.over_shoulder(x - 0.005, z0)
            return a + H[top, 1] - z, b + H[top, 1] - z, float(H[top, 1]), y
        H = np.roll(H, -top, 0)
        if H[1, 0] > H[-1, 0]:              # walk toward the front first
            H = np.r_[H[:1], H[1:][::-1]]
        out = []
        for path in (H, np.r_[H[:1], H[1:][::-1]]):
            L, prev = 0.0, path[0]
            for q in path[1:]:
                if q[1] <= z0:
                    f = (prev[1] - z0) / max(prev[1] - q[1], 1e-9)
                    L += f * np.linalg.norm(q - prev)
                    break
                L += np.linalg.norm(q - prev)
                prev = q
            out.append(L)
        return out[0], out[1], float(H[0, 1]), float(H[0, 0])

    def down_front(self, z0, z1):
        """Tape length down the middle of the front between two heights."""
        s = (np.abs(self.P[:, 0]) < 0.008) & (self.P[:, 2] > z0 - 0.01) & (self.P[:, 2] < z1 + 0.01) & (self.arm < 0.5)
        Q = self.P[s]
        zs = np.arange(z0, z1 + 1e-9, 0.008)
        y = np.array([Q[np.abs(Q[:, 2] - z) < 0.008, 1].min() for z in zs])
        H = hull(np.vstack([np.stack([y, zs], 1), [[y.max() + 0.2, z0], [y.max() + 0.2, z1]]]))
        H = H[(H[:, 0] <= y.max() + 1e-6)]
        H = H[np.argsort(H[:, 1])]
        return float(np.linalg.norm(np.diff(H, axis=0), axis=1).sum())

    def neck_ring(self, off=0.009, low=0.012, rise=0.0, lean=0.0):
        """Where a collar sits: a tube round the neck, let down along it until it rests on nape, shoulders and chest.
        low: least height over the pit of the neck in front. rise: this far up the tube, drawn in by lean. Returns
        (at, half length): at(s) -> points, s from the middle back (0) to the middle front, + on the wearer's left."""
        from finish import Solid
        J = self.J
        ax = J["head"] - J["neck_01"]
        ax[0] = 0
        ax /= np.linalg.norm(ax)
        c = J["neck_01"] + ax * 0.055
        e1, e2 = np.array([1.0, 0, 0]), np.cross(ax, [1.0, 0, 0])
        e2 *= np.sign(e2[1])                                     # toward the back
        q = self.P - c
        s = (np.abs(q @ ax) < 0.006) & (np.linalg.norm(q, axis=1) < 0.12) & (self.arm < 0.35)
        Q = np.stack([q[s] @ e1, q[s] @ e2], 1)
        H = hull(Q)
        m = np.array([0.0, (Q[:, 1].min() + Q[:, 1].max()) / 2])
        a = np.linspace(0, 2 * np.pi, 361)[:-1]
        n = np.stack([np.sin(a), np.cos(a)], 1)

        def even(v, k):
            ft = np.fft.rfft(v)
            ft[k:] = 0
            v = np.fft.irfft(ft, len(a))
            return (v + v[(-np.arange(len(a))) % len(a)]) / 2
        sup = even(np.array([((H - m) @ v).max() for v in n]), 5) + off
        der = np.gradient(np.r_[sup[-1], sup, sup[0]])[1:-1] / (a[1] - a[0])
        C = m + sup[:, None] * n + der[:, None] * np.stack([np.cos(a), -np.sin(a)], 1)
        X = c + C[:, :1] * e1 + C[:, 1:] * e2
        t, _ = Solid(self.P, self.F).ray(X, np.tile(-ax, (len(X), 1)), 0.25)
        t = np.where(t < 0, 0.12, t)
        stop = (X[:, 2] - self.pit - low) / ax[2]                # not down onto the chest
        t = even(np.minimum(t, stop), 3) - 0.004
        X = X - ax * (t - rise)[:, None]
        if lean:
            X[:, :2] -= unit2(X[:, :2] - (c + ax * 0)[:2]) * lean
        half = X[:181]
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(half, axis=0), axis=1))]

        def at(s):
            q = np.stack([np.interp(np.abs(s), L, half[:, i]) for i in range(3)], -1)
            q[..., 0] *= np.where(np.asarray(s) < 0, -1, 1)
            return q
        return at, float(L[-1])

    def tube(self, z0, z1, half, centre=None):
        """The arrangement ring for torso pieces: the outline of everything the torso covers between two heights,
        let out until half of it equals `half`. Returns f(s) -> (x, y), s from the middle of the back (0) round the
        wearer's left (+x) to the middle of the front (half), and on past it."""
        s = (self.P[:, 2] > z0) & (self.P[:, 2] < z1) & (self.arm < 0.35)
        H = hull(self.P[s][:, :2])
        c = (H.min(0) + H.max(0)) / 2 if centre is None else np.asarray(centre)
        a = np.linspace(0, 2 * np.pi, 721)[:-1]
        n = np.stack([np.sin(a), np.cos(a)], 1)           # a = 0 is the back (+y), pi/2 the left (+x)
        sup = np.array([((H - c) @ m).max() for m in n])
        ft = np.fft.rfft(sup)
        ft[9:] = 0
        sup = np.fft.irfft(ft, len(a))
        sup = (sup + sup[(-np.arange(len(a))) % len(a)]) / 2      # even left to right
        t = np.stack([np.cos(a), -np.sin(a)], 1)
        k = np.arange(len(a) // 2 + 1)
        bend = np.fft.irfft(np.fft.rfft(sup) * (1 - k ** 2), len(a))        # radius of curvature
        for _ in range(8):                                # never folding back on itself, and closed
            bend = np.maximum(bend, 0.012)
            ft = np.fft.rfft(bend)
            ft[1] = 0
            bend = np.fft.irfft(ft, len(a))
        da = a[1] - a[0]
        base = np.cumsum((bend[:, None] * t + np.roll(bend[:, None] * t, 1, 0)) / 2 * da, axis=0)
        base += c + np.array([0, ((sup[:, None] * n)[0] - (base[0]))[1]])
        base[:, 1] += ((c + sup[:, None] * n)[:, 1].max() + (c + sup[:, None] * n)[:, 1].min() - base[:, 1].max() - base[:, 1].min()) / 2
        base[:, 0] -= (base[:, 0].max() + base[:, 0].min()) / 2 - c[0]

        def ring(out):
            return base + out * n
        lo, hi = -0.1, 0.4
        for _ in range(40):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if perimeter(ring(m)) < 2 * half else (lo, m)
        R = ring(lo)
        C = np.vstack([R, R, R, R[:1]])
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
        L -= L[len(R)]
        N = np.vstack([n, n, n, n[:1]])

        def at(s, off=0.0):
            q = np.stack([np.interp(s, L, C[:, k]) for k in (0, 1)], -1)
            m = np.stack([np.interp(s, L, N[:, k]) for k in (0, 1)], -1)
            return q + m / np.linalg.norm(m, axis=-1, keepdims=True) * np.asarray(off)[..., None]
        at.let_out = lo
        return at

    # -------------------------------------------------------------------------------------------- what is worn under
    def edges(self):
        E = np.vstack([self.F[:, [0, 1]], self.F[:, [1, 2]], self.F[:, [2, 0]]])
        return np.unique(np.sort(E, 1), axis=0)

    def smooth(self, d, rounds=10):
        E = self.edges()
        n = np.bincount(E.ravel(), minlength=len(d)).astype(float)
        for _ in range(rounds):
            s = np.zeros(len(d))
            np.add.at(s, E[:, 0], d[E[:, 1]])
            np.add.at(s, E[:, 1], d[E[:, 0]])
            d = 0.5 * d + 0.5 * s / n
        return d

    def hollows(self, lo, hi, most=0.03):
        """How far each point of the torso sits inside its own cross section: the spine's groove, the dip between
        the breasts. Outer cloth is cut to bridge these; padding by this much makes it do so."""
        d = np.zeros(len(self.P))
        for z in np.arange(lo, hi, 0.01):
            s = np.flatnonzero((np.abs(self.P[:, 2] - z) < 0.0055) & (self.arm < 0.35))
            if len(s) < 20:
                continue
            H = hull(self.torso(z, h=0.009, arm=0.35)[:, :2])
            e = np.roll(H, -1, 0) - H
            n = np.stack([e[:, 1], -e[:, 0]], 1) / np.linalg.norm(e, axis=1, keepdims=True)
            gap = ((H[None] - self.P[s][:, None, :2]) * n[None]).sum(-1).min(1)
            d[s] = np.clip(gap, 0, most)
        return self.smooth(d, 6)

    def shoulder_pads(self, thick=0.017, inner=0.075, tip=None):
        """A tailored shoulder: wadding that makes the line from the neck to the shoulder point straight and flatter
        than the body's, and stops short there, where the sleeve is set in. thick: its height at the point."""
        tip = self.shoulder[0] + 0.010 if tip is None else tip
        P = self.P
        x = np.abs(P[:, 0])
        xs = np.linspace(inner, tip, 9)
        up = (self.arm < 0.9) & (self.head < 0.5) & (P[:, 2] < self.neck + 0.06)
        ridge = np.array([P[up & (np.abs(x - q) < 0.008), 2].max() for q in xs])
        line_ = ridge[0] + (ridge[-1] + thick - ridge[0]) * (xs - inner) / (tip - inner)
        need = np.clip(np.interp(x, xs, line_ - ridge), 0, thick * 1.4) * np.clip((x - inner + 0.02) / 0.02, 0, 1)
        need *= np.clip((tip + 0.014 - x) / 0.014, 0, 1)
        z = P[:, 2] - (np.interp(x, xs, ridge) - 0.075)
        y = P[:, 1] - self.shoulder[1]
        return self.smooth(need * np.exp(-(np.abs(y) / 0.085) ** 3) * np.clip(z / 0.045, 0, 1), 2)

    def over_shoes(self, q, gap=0.007, reach=0.034, high=0.19):
        """A trouser leg laid out round a foot with a shoe on: the hem rests on the instep and toe cap instead of starting
        inside the shoe, and the length above is pushed together. That spare length makes the break."""
        if not self.shod:
            return q
        from scipy.spatial import cKDTree
        foot = self.P[self.P[:, 2] < high - 0.02]
        low = np.flatnonzero(q[:, 2] < high)
        if not len(low):
            return q
        q, z0 = q.copy(), q[:, 2].min()
        for i, near in zip(low, cKDTree(foot[:, :2]).query_ball_point(q[low, :2], reach)):
            if near:
                d = np.linalg.norm(foot[near, :2] - q[i, :2], axis=1)
                up = min((foot[near, 2] - 2.0 * np.maximum(d - 0.008, 0)).max() + gap, high - 0.012)
                if up > z0:
                    q[i, 2] = up + (q[i, 2] - z0) / (high - z0) * (high - up)
        return q

    def shoe_pads(self, thick=0.011):
        """Room for shoes: the hem of a trouser leg breaks on these, not on bare feet."""
        d = np.zeros(len(self.P))
        if self.shod:
            return d + 0.0
        for sd, sg in (("l", 1), ("r", -1)):
            a = self.J[f"foot_{sd}"]
            q = self.P - a
            m = (np.hypot(q[:, 0], q[:, 1]) < 0.25) & (self.P[:, 0] * sg > 0) & (self.leg > 0.5)
            low = self.P[m, 2].min()
            d[m] = np.clip((0.115 - (self.P[m, 2] - low)) / 0.03, 0, 1)
        return self.smooth(d * thick, 4)

    def neck_wrap(self, thick=0.007):
        """The shirt collar a jacket collar rests on."""
        P = self.P
        r = np.hypot(P[:, 0], P[:, 1] - self.J["neck_01"][1] - 0.01)
        z = P[:, 2] - self.neck
        return self.smooth(thick * (r < 0.095) * np.clip((z + 0.03) / 0.03, 0, 1) * np.clip((0.09 - z) / 0.02, 0, 1), 3)
