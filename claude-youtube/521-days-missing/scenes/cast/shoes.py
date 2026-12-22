"""Plain leather shoes from the CC0 MakeHuman set (noir-kit/assets/makehuman, shoes01-04), set on the character's own
feet: scaled to the foot's length and width in the A pose, then carried by the foot's own movement into the film pose."""
import os

import numpy as np

from finish import FAR, loop_subdivide, part

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, "../../../noir-kit/assets/makehuman/clothes")


def read(name):
    V, F = [], []
    for l in open(os.path.join(KIT, name, f"{name}.obj")):
        p = l.split()
        if p and p[0] == "v":
            V.append([float(x) for x in p[1:4]])
        elif p and p[0] == "f":
            q = [int(x.split("/")[0]) - 1 for x in p[1:]]
            F += [(q[0], q[i], q[i + 1]) for i in range(1, len(q) - 1)]
    V, F = np.array(V) * 0.1, np.array(F)
    par = np.arange(len(V))

    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for a, b, c in F:
        par[find(b)] = find(a)
        par[find(c)] = find(a)
    root = np.array([find(i) for i in range(len(V))])
    out = []
    for r in np.unique(root):
        m = root == r
        if V[m, 0].mean() < 0:
            continue                                             # the left shoe is enough: the right one is its mirror
        i = np.cumsum(m) - 1
        P = np.stack([V[m, 0], -V[m, 2], V[m, 1]], 1)             # z up, toes toward -y, as the cast stands
        out.append((P, i[F[m[F].all(1)]]))
    return out


def rigid(A, B):
    a, b = A.mean(0), B.mean(0)
    U, _, Vt = np.linalg.svd((A - a).T @ (B - b))
    R = Vt.T @ np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]) @ U.T
    return R, b - R @ a


def flat_feet(w, skin, skin_t, spread=6.0):
    """The A-pose skin with the legs' spread (cloth_body.py) taken out again, and which points are each foot's."""
    out = {}
    for sd, sg in (("l", 1), ("r", -1)):
        h = w.J[f"thigh_{sd}"]
        a = np.radians(sg * spread)
        c, s = np.cos(a), np.sin(a)
        R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
        Q = (skin - h) @ R.T + h
        an = (w.J[f"foot_{sd}"] - h) @ R.T + h
        near = (np.linalg.norm((Q - an)[:, :2], axis=1) < 0.24) & (Q[:, 2] < an[2] + 0.02) & (Q[:, 0] * sg > 0)
        out[sd] = (Q, near, an)
    return out


def shoes(w, skin_a, skin_t, skin_pose, model="shoes03", socks=True, toe=0.022, heel=0.006, side=0.014, sole=0.020, key="shoes", low=1.0):
    parts, sole_z = [], []
    src = read(model)
    src.sort(key=lambda q: -len(q[0]))
    S = src[0][0]
    for sd, (Q, foot, an) in flat_feet(w, skin_a, skin_t).items():
        sg = 1 if sd == "l" else -1
        P = Q[foot]
        low_ = P[P[:, 2] < P[:, 2].min() + 0.05]
        c = low_[:, :2].mean(0)
        u, s_, vt = np.linalg.svd(low_[:, :2] - c, full_matrices=False)
        f = vt[0] if vt[0][1] < 0 else -vt[0]                     # toward the toes
        r = np.array([-f[1], f[0]])
        r = r if r[0] > 0 else -r
        a, b = (low_[:, :2] - c) @ f, (low_[:, :2] - c) @ r
        L = np.ptp(a) + toe + heel
        W = np.percentile(b, 99.5) - np.percentile(b, 0.5) + side
        ks, kw = L / np.ptp(S[:, 1]), W / np.ptp(S[:, 0])
        kh = 0.5 * (ks + kw) * low
        mid = (np.percentile(b, 99.5) + np.percentile(b, 0.5)) / 2
        R, t = rigid(Q[foot], skin_pose[foot])
        shin = (np.linalg.norm((Q - an)[:, :2], axis=1) < 0.12) & (Q[:, 2] > an[2] + 0.08) & (Q[:, 2] < an[2] + 0.24) & (Q[:, 0] * sg > 0)
        Rs, ts = rigid(Q[shin], skin_pose[shin])                  # a sock's leg goes with the shin
        for i, (V, T) in enumerate(src):
            sock = np.ptp(V[:, 2]) > 0.13 and i > 0
            if sock and not socks:
                continue
            X = np.stack([(V[:, 0] - (S[:, 0].min() + S[:, 0].max()) / 2) * kw * sg,
                          (V[:, 1] - S[:, 1].max()) * ks, (V[:, 2] - S[:, 2].min()) * kh], 1)
            back = a.min() - heel
            Y = np.zeros_like(X)
            Y[:, :2] = c + np.outer(back - X[:, 1], f) + np.outer(X[:, 0] + mid, r)
            Y[:, 2] = P[:, 2].min() - sole + X[:, 2]
            T2 = T if sg > 0 else T[:, ::-1]
            n = np.cross(Y[T2[:, 1]] - Y[T2[:, 0]], Y[T2[:, 2]] - Y[T2[:, 0]])
            if (n * (Y[T2].mean(1) - Y.mean(0))).sum() < 0:
                T2 = T2[:, ::-1]
            K = np.concatenate([Y[T2][:, :, 1:], np.full((len(T2), 3, 2), FAR)], 2)
            Y, T2, K = loop_subdivide(Y, T2, K)
            u_ = np.clip((Y[:, 2:] - an[2] - 0.01) / 0.07, 0, 1) * sock
            u_ = u_ * u_ * (3 - 2 * u_)
            Y = (Y @ R.T + t) * (1 - u_) + (Y @ Rs.T + ts) * u_
            parts.append(part(f"{'sock' if sock else 'shoe'}_{sd}{i}", "socks" if sock else key, "jersey" if sock else "leather", Y, T2, K))
        sole_z.append(min(p["P"][:, 2].min() for p in parts))
    return parts, min(sole_z)
