"""Find the angles of a pose from what the body should do: where hands, feet, seat and eyes are.

    $GFXPY posefit.py <character> [pose ...] [--write]     solve the poses of poses.py for this person's own skeleton
    $GFXPY posefit.py <character> --axes                   which way every joint turns

The editor turns each joint about its own axes from the A pose: first X (down the limb), then Y, then Z, in degrees. This
reads the skeleton from the exported A pose ($CAST_OUT/pkg/<character>-a/character.glb), does the same sums, and searches
for angles that meet the targets while staying near a natural posture and inside what joints can do. --write puts the
angles into cast_spec.json. Everything is numbers: no body is shown. World axes are Blender's: x to the person's left,
facing -y, z up, the floor at 0 under bare soles.
"""
import json
import os
import sys

import numpy as np
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from skeleton import OUT, Y_UP, Joints, accessor  # noqa: E402

unit = lambda v: np.asarray(v, float) / max(np.linalg.norm(v), 1e-12)          # noqa: E731


MAIN = {"pelvis", *(f"spine_0{i}" for i in range(1, 6)), "neck_01", "neck_02", "head",
        *(f"{n}_{s}" for s in "lr" for n in ("clavicle", "upperarm", "lowerarm", "hand", "index_01", "middle_01", "pinky_01", "thigh", "calf", "foot", "ball"))}


class Skeleton(Joints):
    """The A pose's joints and, for contacts, its skin with weights. shoe: how thick the sole is that they stand on."""

    def __init__(self, cid, pose="a"):
        super().__init__(cid, pose)
        (J, B), N = self.file, self.file[0]["nodes"]
        want, few = [i for i, n in enumerate(self.names) if n in MAIN], set()
        for i in want:
            while i >= 0:
                few.add(i)
                i = self.parent[i]
        self.few = sorted(few)
        body = next(x for x in N if "mesh" in x and "skin" in x and any(
            J["materials"][p["material"]]["name"] == "Character surface" for p in J["meshes"][x["mesh"]]["primitives"]))
        pr = J["meshes"][body["mesh"]]["primitives"][0]
        self.skin = accessor(J, B, pr["attributes"]["POSITION"]).astype(float)
        sets = sorted(k for k in pr["attributes"] if k.startswith("JOINTS_"))
        jt = np.hstack([accessor(J, B, pr["attributes"][k]) for k in sets]).astype(int)
        w = np.hstack([accessor(J, B, pr["attributes"][k.replace("JOINTS", "WEIGHTS")]) for k in sets]).astype(float)
        sk = J["skins"][body["skin"]]
        self.jt, self.w = np.array([self.node[j] for j in sk["joints"]])[jt], w / w.sum(1, keepdims=True)
        # sole points ride on the foot and the ball of the foot
        P = self.skin @ Y_UP.T
        self.sole, self.high = [], []                              # and how high each is above the lowest, standing in these shoes
        for sd, sg in (("l", 1), ("r", -1)):
            m = np.flatnonzero((P[:, 2] < 0.012) & (P[:, 0] * sg > 0))
            lead = self.jt[m, self.w[m].argmax(1)]
            for n in (f"foot_{sd}", f"ball_{sd}"):
                own = m[np.array([self.under(j, self.index[n]) and not (n[:4] == "foot" and self.under(j, self.index[f"ball_{sd}"]))
                                  for j in lead])]
                if len(own):
                    keep = own[np.unique(np.r_[P[own, 1].argmin(), P[own, 1].argmax(), P[own, 0].argmin(), P[own, 0].argmax()])]
                    self.sole.append((self.index[n], self.local(self.index[n], self.skin[keep])))
                    self.high.append(P[keep, 2] - P[:, 2].min())
        self.shoe, worn = 0.0, os.path.join(OUT, "cloth", f"{cid}-a-worn.npz")
        if os.path.exists(worn):
            d = np.load(worn)
            if "last_l:P" in d.files:
                self.shoe = float(P[:, 2].min() - d["last_l:P"][:, 2].min())

    def local(self, i, P):
        W, X = self.bind
        return (P - X[i]) @ W[i]

    def body(self, FK, only=None):
        """The skin carried by the joints (plain skinning: near enough for contacts), z up, not yet put on the floor."""
        (W, X), (W0, X0) = FK, self.bind
        s = slice(None) if only is None else only
        P, out = self.skin[s], 0.0
        for k in range(self.jt.shape[1]):
            j = self.jt[s][:, k]
            q = np.einsum("nji,nj->ni", W0[j], P - X0[j])
            out = out + self.w[s][:, k:k + 1] * (np.einsum("nij,nj->ni", W[j], q) + X[j])
        return out @ Y_UP.T


class Seen:
    """One set of angles, as joint places in world axes with the lowest sole on the floor."""

    def __init__(self, sk, angles, floor=True, few=False):
        self.sk, self.angles = sk, angles
        self.W, self.X = self.fk = sk.forward(angles, few)
        self.down = 0.0
        if floor is True:
            self.down = min(((q @ self.W[i].T + self.X[i])[:, 1] - h).min() for (i, q), h in zip(sk.sole, sk.high)) - sk.shoe
        elif floor is not False:                                   # feet off the ground: the height of the pelvis instead
            self.down = self.X[sk.index["pelvis"]][1] - floor

    def at(self, name, off=None):
        i = self.sk.index[name]
        p = self.X[i] if off is None else self.X[i] + self.W[i] @ np.asarray(off, float)
        return Y_UP @ (p - [0, self.down, 0])

    def turn(self, name, v):
        """Where a direction that was `v` in the A pose (world axes) points now, carried by a joint."""
        i = self.sk.index[name]
        return Y_UP @ (self.W[i] @ (self.sk.bind[0][i].T @ (Y_UP.T @ np.asarray(v, float))))

    def skin(self, only=None):
        return self.sk.body(self.fk, only) - [0, 0, self.down]

    # --- hands
    def along(self, sd):
        return unit(self.at(f"middle_01_{sd}") - self.at(f"hand_{sd}"))

    def palm(self, sd):
        """The way the palm faces."""
        a, b = self.along(sd), self.at(f"index_01_{sd}") - self.at(f"pinky_01_{sd}")
        return unit(np.cross(a, b) if sd == "l" else np.cross(b, a))

    def grip(self, sd):
        """The middle of the palm, a little in front of it."""
        return 0.45 * self.at(f"hand_{sd}") + 0.55 * self.at(f"middle_01_{sd}") + 0.022 * self.palm(sd)

    def face(self):
        """Where the nose points."""
        return self.turn("head", (0, -1, 0))


# what joints can do, in degrees from the A pose (its elbows are bent by 37 already): lowest and highest X, Y, Z
LIMITS = {
    "pelvis": ((-30, -12, -30), (30, 12, 35)), "spine": ((-9, -9, -16), (9, 9, 9)), "neck": ((-25, -14, -32), (25, 14, 22)),
    "head": ((-40, -16, -34), (40, 16, 26)), "clavicle": ((-6, -34, -20), (6, 9, 14)), "upperarm": ((-88, -98, -92), (62, 48, 46)),
    "lowerarm": ((-8, -4, -110), (8, 4, 35)), "hand": ((-88, -24, -60), (74, 24, 70)), "thigh": ((-38, -42, -28), (38, 26, 122)),
    "calf": ((-8, -5, -142), (8, 5, 2)), "foot": ((-16, -14, -48), (16, 14, 24)), "ball": ((0, 0, -10), (0, 0, 45))}
# how far each may leave the posture it starts from before it looks forced
LOOSE = {"pelvis": 4, "spine": 3, "neck": 4, "head": 7, "clavicle": 7, "upperarm": 28, "lowerarm": 35, "hand": 20, "thigh": 22, "calf": 30, "foot": 14, "ball": 10}
kind = lambda n: n.split("_")[0]                                                # noqa: E731
HANG = {"clavicle": (0, 2, -3), "upperarm": (-6, 29, 9), "lowerarm": (0, 0, 20), "hand": (-7, 0, -4)}     # an arm at rest


class Pose:
    """What is wanted of a posture. start: angles to begin from and stay near. free: joints that may move. want: functions
    of a Seen that return residuals, 1 being the tolerance. seat: height of what the person sits on."""

    def __init__(self, start=None, free=(), want=(), digits=None, seat=None, feet="floor", note="", props=None, more=None):
        self.start, self.free, self.want = dict(start or {}), list(free), list(want)
        self.digits, self.seat, self.feet, self.note, self.props = digits or {}, seat, feet, note, props or {}
        self.more = more or {}                                      # goes into cast_spec.json as it is: holds, dressing


def arms(sd, **change):
    return {f"{n}_{sd}": change.get(n, a) for n, a in HANG.items()}


def solve(sk, pose, seed=0, tries=6, floor=True):
    free = [(n, k) for n in pose.free for k in range(3) if not (kind(n) in ("lowerarm", "calf") and k < 2) and not (kind(n) == "ball" and k < 2)]
    x0 = np.array([pose.start.get(n, (0, 0, 0))[k] for n, k in free], float)
    lo = np.array([LIMITS[kind(n)][0][k] for n, k in free], float)
    hi = np.array([LIMITS[kind(n)][1][k] for n, k in free], float)
    sg = np.array([LOOSE[kind(n)] for n, _ in free], float)
    x0 = np.clip(x0, lo + 0.5, hi - 0.5)

    def angles(x):
        a = {n: list(v) for n, v in pose.start.items()}
        for (n, k), v in zip(free, x):
            a.setdefault(n, [0.0, 0.0, 0.0])[k] = v
        return a

    def cost(x):
        s = Seen(sk, angles(x), floor, few=True)
        r = [np.atleast_1d(w(s)).ravel() for w in pose.want]
        return np.concatenate([*r, 0.30 * (x - x0) / sg])
    rng, best = np.random.default_rng(seed), None
    for t in range(tries):
        b = np.clip(x0 + (rng.normal(0, 0.8, len(x0)) * sg if t else 0), lo + 0.4, hi - 0.4)
        f = least_squares(cost, b, bounds=(lo, hi), x_scale=sg, max_nfev=120)
        if best is None or f.cost < best.cost - 1e-6:
            best = f
    a = {n: [round(float(q), 2) for q in v] for n, v in angles(best.x).items() if np.abs(v).max() > 0.005}
    return a, best


# ------------------------------------------------------------------------------------------------ what can be wanted
def point(what, where, tol=0.006):
    """A place of the body at a place in the world. what: a function of Seen. where: a point or a function of Seen."""
    return lambda s: (what(s) - (where(s) if callable(where) else np.asarray(where, float))) / tol


def pointing(what, way, deg=5.0):
    return lambda s: (what(s) - unit(way(s) if callable(way) else way)) / np.radians(deg)


def flat_feet(l, r, out=(8, 8), tol=0.004):
    """Both soles on the floor, ankles over the given points (left, back), toes turned out by degrees."""
    def w(s):
        res = []
        for sd, at, o, sg in (("l", l, out[0], 1), ("r", r, out[1], -1)):
            a = s.at(f"foot_{sd}")
            res += list((a[:2] - at) / tol)
            for (i, q), h in zip(s.sk.sole, s.sk.high):
                n = s.sk.names[i]
                if n.endswith(f"_{sd}"):
                    res += list(0.7 * ((Y_UP @ (q @ s.W[i].T + s.X[i] - [0, s.down, 0]).T)[2] - s.sk.shoe - h) / tol)
            d = (s.at(f"ball_{sd}") - a)[:2]
            res.append((np.degrees(np.arctan2(sg * d[0], -d[1])) - o) / 3.0)
        return np.array(res)
    return w


def near_angle(name, axis, deg, tol=4.0):
    return lambda s: (s.angles.get(name, (0, 0, 0))[axis] - deg) / tol


def pelvis_height(z, tol=0.004):
    return lambda s: (s.at("pelvis")[2] - z) / tol


def sits_at(sk, s):
    """Height of the lowest flesh under the hips."""
    lead = sk.jt[np.arange(len(sk.w)), sk.w.argmax(1)]
    if not hasattr(sk, "_rump"):
        top = [sk.index[n] for n in ("pelvis", "thigh_l", "thigh_r")]
        sk._rump = np.flatnonzero([any(sk.under(j, t) for t in top) and not any(sk.under(j, sk.index[c]) for c in ("calf_l", "calf_r", "spine_01")) for j in lead])
    P = s.skin(sk._rump)
    hip = (s.at("thigh_l") + s.at("thigh_r")) / 2
    m = P[:, 1] > hip[1] - 0.16
    return float(P[m, 2].min())


def fit(sk, pose, log=print):
    """Solve; for somebody sitting, again until the flesh under the hips rests on the seat. Returns the angles, the fit
    and what to measure heights from."""
    if pose.seat is None:
        return (*solve(sk, pose), True)
    z, start = pose.seat + 0.085, dict(pose.start)
    for k in range(5):
        w = list(pose.want)
        if pose.feet == "floor":
            pose.want = w + [pelvis_height(z)]
        floor = True if pose.feet == "floor" else z
        a, f = solve(sk, pose, tries=4 if k == 0 else 1, floor=floor)
        pose.want = w
        gap = pose.seat - 0.012 - sits_at(sk, Seen(sk, a, floor))
        if abs(gap) < 0.002:
            break
        z += gap
        pose.start = {**start, **a}
    pose.start = start
    return a, f, floor


def report(sk, a, f, floor=True, log=print):
    s = Seen(sk, a, floor)
    log(f"    cost {f.cost:.2f}; pelvis {np.round(s.at('pelvis'), 3)} hip flesh {sits_at(sk, s):.3f} head {np.round(s.at('head'), 3)} face {np.round(s.face(), 2)}")
    for sd in "lr":
        log(f"    {sd}: shoulder {np.round(s.at('upperarm_' + sd), 2)} elbow {np.round(s.at('lowerarm_' + sd), 2)} wrist {np.round(s.at('hand_' + sd), 3)} palm at {np.round(s.grip(sd), 3)} faces {np.round(s.palm(sd), 2)} fingers {np.round(s.along(sd), 2)}"
            f" | knee {np.round(s.at('calf_' + sd), 2)} ankle {np.round(s.at('foot_' + sd), 3)}")
    P = s.skin()
    lead = sk.jt[np.arange(len(sk.w)), sk.w.argmax(1)]
    of = lambda n: np.array([sk.under(j, sk.index[n]) for j in lead])           # noqa: E731
    from scipy.spatial import cKDTree
    arm_l, arm_r, hd = of("lowerarm_l"), of("lowerarm_r"), of("head")
    rest = ~(of("upperarm_l") | of("upperarm_r"))
    for n, m in (("left", arm_l), ("right", arm_r)):
        d = cKDTree(P[rest & ~hd]).query(P[m])[0].min()
        e = cKDTree(P[hd]).query(P[m])[0].min()
        g = cKDTree(P[arm_r if n == "left" else arm_l]).query(P[m])[0].min()
        log(f"    {n} forearm and hand: {d * 1000:.0f} mm from the trunk and legs, {e * 1000:.0f} from the head, {g * 1000:.0f} from the other one")
    near = {n: [round(v) for v in a[n]] for n in a if kind(n) not in ("spine",)}
    log("    " + json.dumps(near))
    for n, v in a.items():
        L = LIMITS.get(kind(n))
        if L and any(v[k] < L[0][k] + 1 and L[0][k] < 0 or v[k] > L[1][k] - 1 and L[1][k] > 0 for k in range(3)):
            log(f"    at its limit: {n} {v}")


if __name__ == "__main__" and "--axes" in sys.argv:
    sk = Skeleton(sys.argv[1])
    o = Seen(sk, {})
    for n, far in (("clavicle_l", "upperarm_l"), ("upperarm_l", "lowerarm_l"), ("lowerarm_l", "hand_l"), ("hand_l", "middle_01_l"), ("thigh_l", "calf_l"), ("calf_l", "foot_l"), ("foot_l", "ball_l"),
                   ("spine_03", "neck_01"), ("neck_01", "head"), ("pelvis", "neck_01"), ("clavicle_r", "upperarm_r"), ("upperarm_r", "lowerarm_r"), ("lowerarm_r", "hand_r"), ("thigh_r", "calf_r"), ("hand_r", "middle_01_r")):
        for k in range(3):
            a = np.zeros(3)
            a[k] = 20
            s = Seen(sk, {n: a}, floor=False)
            d = (s.at(far) - Seen(sk, {}, floor=False).at(far)) * 100
            extra = ""
            if n.startswith("hand") or n.startswith("lowerarm") or n.startswith("upperarm"):
                sd = n[-1]
                extra = f"palm {np.round(o.palm(sd), 2)} -> {np.round(s.palm(sd), 2)}"
            print(f"{n:11s} {'xyz'[k]} +20: {far} moves (left, back, up) {np.round(d, 1)} cm  {extra}")

def main(argv):
    cid, *want = [a for a in argv if not a.startswith("--")]
    import poses
    sk = Skeleton(cid)
    spec_path = os.path.join(HERE, "cast_spec.json")
    done = {}
    for name in want or list(poses.OF.get(cid, {})):
        p = poses.OF[cid][name](sk)
        a, f, floor = fit(sk, p)
        print(f"{cid} {name}: {p.note}")
        report(sk, a, f, floor)
        done[name] = {"base": "a", "pelvis": round(float(Seen(sk, a, floor).at("pelvis")[2]), 4), "angles": a, "digits": p.digits, "props": p.props, **({"feet_off": True} if p.feet != "floor" and p.seat is not None else {}), **p.more}
    if "--write" in argv:
        spec = json.load(open(spec_path))
        for name, v in done.items():
            spec["characters"][cid].setdefault("poses", {})[name] = v
        text = json.dumps(spec, indent=1, ensure_ascii=False)
        import re
        text = re.sub(r"\[\s+((?:-?[\d.]+,?\s*)+)\]", lambda m: "[" + " ".join(m.group(1).split()) + "]", text)
        open(spec_path, "w").write(text + "\n")
        print("written to", spec_path)


if __name__ == "__main__" and "--axes" not in sys.argv:
    main(sys.argv[1:])
