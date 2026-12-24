"""Fit the raised hand to the phone: fingertips on its far edge, the thumb on its near edge, nothing through it or through the head.
   solve.py OUT.json [key=value ...]     the pose is a list of turns (radians) about joints, relative to the pose the figure stands in"""
import json, os, sys, time
os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
d = np.load("hand.npz"); P, W, J, seg = d["P"].astype(float), d["W"].astype(float), d["J"], list(d["seg"]); T = d["T"]
opt = {k: float(v) for k, v in (a.split("=") for a in sys.argv[2:])}; o = lambda k, v: opt.get(k, v)
nrm = lambda v: v / np.linalg.norm(v); deg = np.radians
FN = ("thumb", "index", "middle", "ring", "pinky"); sid = lambda f, i: 1 + 3 * FN.index(f) + i - 1
pos = P.sum(1)
vn = np.zeros_like(pos); fn = np.cross(pos[T[:, 1]] - pos[T[:, 0]], pos[T[:, 2]] - pos[T[:, 0]])
for k in range(3): np.add.at(vn, T[:, k], fn)
vn /= np.linalg.norm(vn, axis=1)[:, None] + 1e-12
# the hand's own frame: forward (wrist to middle knuckle), across (index to little finger), out of the palm
Fw = nrm(J[sid("middle", 1)] - J[0]); Ac = J[sid("pinky", 1)] - J[sid("index", 1)]; Np = nrm(np.cross(Fw, Ac)); Ac = nrm(np.cross(Np, Fw))
print("hand: forward", Fw.round(3), "across", Ac.round(3), "palm", Np.round(3))
# finger tips from the skin, hinge axes from the bend the fingers already have, pads on the palm side of the last joint
tip, hinge, pad, d3, side = {}, {}, {}, {}, {}
for f in FN:
    a, b, c = (J[sid(f, i)] for i in (1, 2, 3)); v = np.where(W[:, sid(f, 3)] > .6)[0]
    u = nrm(c - b); h = nrm(np.cross(b - a, c - b)); t = pos[v][np.argmax((pos[v] - c) @ u)]
    for _ in range(3): u = nrm(t - c); t = pos[v][np.argmax((pos[v] - c) @ u)]
    q = pos[v]; along = (q - c) @ u; mid = q[(along > .3 * along.max()) & (along < .7 * along.max())].mean(0); u = nrm(mid - c)
    tip[f], hinge[f], d3[f] = t, h, u; pn = np.cross(h, u); L = along.max()
    if f == "thumb": pn = nrm(np.cross(h, u))
    s = (q - c) @ pn; near = (along > .45 * L) & (along < .85 * L); m = v[near & (vn[v] @ pn > .80)]; pad[f] = m; side[f] = pn
    fl = lambda p, r: np.degrees(np.arccos(np.clip(nrm(p) @ nrm(r), -1, 1)))
    print(f"{f}: lengths {1000*np.linalg.norm(b-a):.0f} {1000*np.linalg.norm(c-b):.0f} {1000*L:.0f} mm, bends now {fl(Fw, b-a):.0f} {fl(b-a, c-b):.0f} {fl(c-b, u):.0f}, hinge.across {h@Ac:.2f}, pad {len(m)} points, thickness {1000*(s.max()-s.min()):.0f}")
hinge["thumb"] = nrm(hinge["thumb"])
def turn(h, a, t):
    a = a / (np.linalg.norm(a) + 1e-15); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); R = np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = h - R @ h; return M
def rotvec(h, w):
    t = np.linalg.norm(w); return turn(h, w, t) if t > 1e-12 else np.eye(4)
names = ["h_roll", "h_ext", "h_dev", "hx", "hy", "hz"] + [f"{f}_{k}" for f in FN[1:] for k in ("mcp", "abd", "pip", "dip")] + ["t_a", "t_b", "t_c", "t_mcp", "t_ip"] + ["px", "py", "pz", "pa", "pb", "pc"]
I = {n: i for i, n in enumerate(names)}
PW, PH, PT = o("pw", .0672), o("ph", .1385), o("pt", .0078)                                     # the phone: width, length, thickness
phi = deg(o("phi", 39)); lean = deg(o("lean", 4)); yaw = deg(o("yaw", 2))
# the phone's own frame at rest: Lw long side toward the ear, Ww toward its far edge (the finger tips), Nw toward the head
Lw = nrm(np.array([np.sin(lean), np.cos(phi), np.sin(phi)])); Nw = np.array([np.cos(yaw), -np.sin(yaw), 0.]); Nw = nrm(Nw - Lw * (Nw @ Lw)); Ww = np.cross(Lw, Nw)
if Ww[2] < 0: Ww = -Ww
C0 = np.array([o("cx", -.0925), o("cy", -.066), o("cz", 1.566)])
R0 = np.c_[Ww, Lw, Nw]; print("phone frame W", Ww.round(3), "L", Lw.round(3), "N", Nw.round(3), "det", round(np.linalg.det(R0), 3))
def transforms(x):
    X = [None] * 17; h = turn(J[0], Fw, x[0]) @ turn(J[0], Ac, x[1]) @ turn(J[0], Np, x[2]); h[:3, 3] += x[3:6]; X[0] = h; X[16] = np.eye(4)
    for f in FN[1:]:
        i = I[f + "_mcp"]; a = h @ turn(J[sid(f, 1)], hinge[f], x[i]) @ turn(J[sid(f, 1)], Np, x[i + 1]); X[sid(f, 1)] = a
        b = a @ turn(J[sid(f, 2)], hinge[f], x[i + 2]); X[sid(f, 2)] = b; X[sid(f, 3)] = b @ turn(J[sid(f, 3)], hinge[f], x[i + 3])
    i = I["t_a"]; a = h @ rotvec(J[1], x[i:i + 3]); X[1] = a; b = a @ turn(J[2], hinge["thumb"], x[i + 3]); X[2] = b; X[3] = b @ turn(J[3], hinge["thumb"], x[i + 4])
    return np.array(X)
def skin(X, idx): return np.einsum("sij,vsj->vi", X[:, :3, :3], P[idx]) + W[idx] @ X[:, :3, 3]
def pose_phone(x):
    i = I["px"]; w = x[i + 3:i + 6]; R = rotvec(np.zeros(3), R0 @ w)[:3, :3] @ R0; return C0 + x[i:i + 3], R
def sdf(q):
    r, e = .0105, .0022; a = np.abs(q[:, :2]) - (np.array([PW, PH]) / 2 - r); s2 = np.linalg.norm(np.maximum(a, 0), axis=1) + np.minimum(a.max(1), 0) - r
    w = np.c_[s2 + e, np.abs(q[:, 2]) - PT / 2 + e]; return np.minimum(w.max(1), 0) + np.linalg.norm(np.maximum(w, 0), axis=1) - e
handv = np.where(W[:, 16] < .5)[0]; rng = np.random.default_rng(1); sub = np.sort(rng.choice(handv, min(int(o("n", 900)), len(handv)), replace=False))
H, HT = d["head"], d["headT"]; hn = np.zeros_like(H); fn = np.cross(H[HT[:, 1]] - H[HT[:, 0]], H[HT[:, 2]] - H[HT[:, 0]])
for k in range(3): np.add.at(hn, HT[:, k], fn)
hn /= np.linalg.norm(hn, axis=1)[:, None] + 1e-12; hs = (H[:, 0] < -.02) & (H[:, 2] > 1.44); H, hn = H[hs], hn[hs]; tree = cKDTree(H)
print("head normals point out:", float((hn @ np.array([-1, 0, 0]))[H[:, 0] < -.07].mean()))
ear = np.where((H[:, 1] > -.015) & (H[:, 1] < .03) & (H[:, 2] > 1.515) & (H[:, 2] < 1.59) & (H[:, 0] < -.065))[0]; headclose = np.where((H[:, 0] < -.045) & (H[:, 1] < .03) & (H[:, 1] > -.13))[0][::3]
fing = np.where((W[:, [sid(f, i) for f in FN for i in (2, 3)]].sum(1) > .5))[0]; fing = np.intersect1d(fing, sub)
Lt = {"index": o("Li", .026), "middle": o("Lm", .008), "ring": o("Lr", -.0095), "pinky": o("Lp", -.0265), "thumb": o("Lt", .045)}
prior = {"h_roll": (o("roll", 20), 8), "h_ext": (o("ext", 6), 6), "h_dev": (o("dev", 0), 6)}
now = {f: {} for f in FN}
def absolute(x):                                                    # each finger's bends as they would be measured on the hand
    out = {}
    X = transforms(x); Q = {(f, i): (X[sid(f, i)] @ np.r_[J[sid(f, i)], 1])[:3] for f in FN for i in (1, 2, 3)}
    for f in FN: Q[(f, 4)] = (X[sid(f, 3)] @ np.r_[J[sid(f, 3)] + d3[f] * .02, 1])[:3]
    fw = X[0][:3, :3] @ Fw
    for f in FN:
        v = [Q[(f, 2)] - Q[(f, 1)], Q[(f, 3)] - Q[(f, 2)], Q[(f, 4)] - Q[(f, 3)]]; g = lambda a, b: np.degrees(np.arccos(np.clip(nrm(a) @ nrm(b), -1, 1)))
        out[f] = (g(fw, v[0]), g(v[0], v[1]), g(v[1], v[2]))
    return out, Q
cur, _ = absolute(np.zeros(len(names)))
for f in FN[1:]:
    v = J[sid(f, 2)] - J[sid(f, 1)]; cur[f] = (np.degrees(np.arctan2(v @ Np, v @ Fw)), cur[f][1], cur[f][2])
def bend(x, f):
    i = I[f + "_mcp"]; return cur[f][0] + np.degrees(x[i]), cur[f][1] + np.degrees(x[i + 2]), cur[f][2] + np.degrees(x[i + 3])
press = [1.0]
from scipy.spatial.transform import Rotation as Rt
Rh = (turn(J[0], Fw, deg(prior["h_roll"][0])) @ turn(J[0], Ac, deg(prior["h_ext"][0])))[:3, :3]; aim = nrm(Rh.T @ nrm(np.array([o("tx", .20), o("ty", .34), o("tz", .92)]))); dn = nrm(J[3] - J[1])
flat = Rt.align_vectors([aim, nrm(Rh.T @ Ww)], [dn, nrm(side["thumb"] - dn * (side["thumb"] @ dn))], weights=[10, 1])[0].as_rotvec(); print("thumb at its root turns by %.0f deg" % np.degrees(np.linalg.norm(flat)))
want = {"mcp": o("mcp", 14), "pip": o("pip", 36), "dip": o("dip", 30)}
def residuals(x, parts=False):
    X = transforms(x); c, R = pose_phone(x); r = {}
    V = skin(X, sub); s = sdf((V - c) @ R); r["hand in phone"] = np.maximum(0, -s - .0006) / .0010 * press[0]
    for f in FN:
        m = skin(X, pad[f]); q = (m - c) @ R; n3 = X[sid(f, 3)][:3, :3] @ side[f]; k = q.mean(0); sg = -1 if f == "thumb" else 1
        near = np.sort(sdf(q))[:max(3, len(q) // 3)].mean(); r[f"{f} touch"] = np.array([(near + .0004) / .0006, (k[0] - sg * (PW / 2 + .001)) / .0035, (k[2] - o("grip_n", -.0005)) / .003, (k[1] - Lt[f]) / (.022 if f == "thumb" else .005), ((n3 @ R[:, 0]) * sg + 1) / .45]) * (o("thumb", .35) if f == "thumb" else 1.)
    e = sdf((H[ear] - c) @ R); r["ear"] = np.array([(np.sort(e)[:12].mean() + .001) / .0015]); s = sdf((H[headclose] - c) @ R); r["head in phone"] = np.maximum(0, -s - .0015) / .001
    q = skin(X, fing); dist, i = tree.query(q); sd = np.einsum("ij,ij->i", q - H[i], hn[i]); r["fingers in head"] = np.where(dist < .03, np.maximum(0, .0002 - sd), 0) / .0012
    ab, Q = absolute(x)
    chain = {f: np.array([Q[(f, 2)], (Q[(f, 2)] + Q[(f, 3)]) / 2, Q[(f, 3)], (Q[(f, 3)] + Q[(f, 4)]) / 2, Q[(f, 4)]]) for f in FN[1:]}
    for a, b in zip(FN[1:], FN[2:]):
        dd = np.linalg.norm(chain[a][:, None] - chain[b][None], axis=2).min(1); r[f"{a}-{b}"] = np.r_[np.maximum(0, o("gap", .0158) - dd) / .0010, np.maximum(0, dd - .0185) / .004]
    pr = [(np.degrees(x[I[n]]) - m) / s for n, (m, s) in prior.items()] + list(x[3:6] / .0025)
    for k, f in enumerate(FN[1:]):
        i = I[f + "_mcp"]; b3 = bend(x, f); pr += [(b3[0] - want["mcp"] - 3 * (k - 1)) / 9, np.degrees(x[i + 1]) / 5, (b3[1] - want["pip"] - 3 * (k - 1)) / 10, (b3[2] - want["dip"]) / 8]
    i = I["t_a"]; pr += list(np.degrees(x[i:i + 3] - flat) / 12) + [(cur["thumb"][1] + np.degrees(x[i + 3]) - 18) / 14, (cur["thumb"][2] + np.degrees(x[i + 4]) - 12) / 14]
    i = I["px"]; pr += list(x[i:i + 3] / np.array([.003, .007, .007])) + list(np.degrees(x[i + 3:i + 6]) / o("turn", 3.5)); r["natural"] = np.array(pr) * o("natural", .55)
    return r if parts else np.concatenate(list(r.values()))
best = None; t0 = time.time()
for start in range(int(o("starts", 3))):
    x0 = np.zeros(len(names)) + (0 if start == 0 else 1) * rng.normal(0, 1, len(names)) * np.array([deg(6)] * 3 + [.001] * 3 + [deg(6)] * 16 + [deg(6)] * 5 + [.003] * 3 + [deg(4)] * 3)
    x0[I["t_a"]:I["t_a"] + 3] += flat
    x0[:2] += [deg(prior["h_roll"][0]), deg(prior["h_ext"][0])]
    for f in FN[1:]:
        for k, j in (("mcp", 0), ("pip", 1), ("dip", 2)): x0[I[f + "_" + k]] += deg(want[k] - cur[f][j])
    lo, hi = np.full(len(names), -np.inf), np.full(len(names), np.inf)
    for f in FN[1:]:
        for k, (a, b) in enumerate(((-12, 65), (4, 80), (2, 60))): j = I[f + "_" + ("mcp", "pip", "dip")[k]]; lo[j], hi[j] = deg(a - cur[f][k]), deg(b - cur[f][k])
    lo[I["t_mcp"]], hi[I["t_mcp"]] = deg(2 - cur["thumb"][1]), deg(60 - cur["thumb"][1]); lo[I["t_ip"]], hi[I["t_ip"]] = deg(-12 - cur["thumb"][2]), deg(60 - cur["thumb"][2])
    x0 = np.clip(x0, lo + 1e-4, hi - 1e-4)
    for press[0], n_ in ((.12, 25), (.4, 25), (1.0, int(o("it", 45)))): s = least_squares(residuals, x0, bounds=(lo, hi), method="trf", loss="linear", max_nfev=n_, x_scale=np.array([.1] * 3 + [.002] * 3 + [.15] * 16 + [.15] * 5 + [.005] * 3 + [.1] * 3)); x0 = np.clip(s.x, lo + 1e-6, hi - 1e-6)
    print(f"start {start}: cost {s.cost:.2f}, {s.nfev} steps, {time.time() - t0:.0f} s", flush=True)
    if best is None or s.cost < best.cost: best = s
x = best.x; r = residuals(x, True); print({k: round(float((v ** 2).sum()) / 2, 2) for k, v in r.items()})
X = transforms(x); c, R = pose_phone(x); V = skin(X, np.arange(len(P))); s = sdf((V - c) @ R)
print("deepest skin in the phone %.2f mm (%d points deeper than 1 mm)" % (-1000 * s[handv].min(), (s[handv] < -.001).sum()))
for f in FN:
    q = (skin(X, pad[f]) - c) @ R; seg3 = np.where(W[:, sid(f, 3)] > .5)[0]; print(f"{f}: pad at W {1000*q[:,0].mean():.1f} L {1000*q[:,1].mean():.1f} N {1000*q[:,2].mean():.1f}, nearest {1000*sdf(q).min():.2f} mm; last joint deepest {1000*s[seg3].min():.2f}")
q = V[fing]; dist, i = tree.query(q); sd = np.einsum("ij,ij->i", q - H[i], hn[i]); print("finger skin inside the head: deepest %.1f mm, points %d of %d" % (-1000 * sd[dist < .03].min(), (sd[dist < .03] < -.001).sum(), len(q)))
e = sdf((H[ear] - c) @ R); print("ear to phone %.1f mm, deepest head point in it %.1f" % (1000 * e.min(), 1000 * sdf((H - c) @ R).min()))
ab, Q = absolute(x); print("bends", {f: tuple(round(float(v)) for v in (bend(x, f) if f != "thumb" else ab[f])) for f in FN}, "spread", {f: round(float(np.degrees(x[I[f + "_abd"]]))) for f in FN[1:]}); print("skin deeper than .8 mm in the phone by part:", {seg[k]: (int(((s < -.0008) & (W[:, k] > .5)).sum()), round(1000 * float(s[W[:, k] > .5].min()), 1)) for k in range(16) if ((s < -.0008) & (W[:, k] > .5)).any()}); print("hand turned (roll, bend back, sideways)", np.degrees(x[:3]).round(1), "moved mm", (1000 * x[3:6]).round(1)); print("phone at", c.round(4), "long side", R[:, 1].round(3), "face", R[:, 2].round(3), "slope %.0f deg" % np.degrees(np.arcsin(R[2, 1])))
steps = []                                                         # what the stage has to do: turns about joints, root first
def S(name, joint, axis, ang): steps.append([name, [round(float(v), 6) for v in np.array(axis) * ang]])
Hrot = X[0][:3, :3]
out = {"segments": {seg[k] if k < 16 else "still": X[k].round(7).tolist() for k in range(16)}, "phone": np.r_[np.c_[-R[:, 0], R[:, 1], R[:, 2], c], [[0, 0, 0, 1]]].round(6).tolist(), "size": [PW, PH, PT], "x": dict(zip(names, x.round(5).tolist())), "opt": opt}
json.dump(out, open(sys.argv[1], "w")); print("saved", sys.argv[1], "%.0f s" % (time.time() - t0))
