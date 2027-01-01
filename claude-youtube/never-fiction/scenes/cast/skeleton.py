"""A person's joints, read from the editor's export in the A pose, and what every joint does in a posture of cast_spec.json.

The editor turns each joint about its own axes, in degrees: first x (down the limb), then y, then z, on top of the A pose.
Its helper joints follow by fixed shares of the main ones: forearm and shin share out the twist of hand and foot, upper arm
and thigh take their own twist back toward the shoulder and the hip, the corrective roots take back the twist and half the
swing, the half joints of the fingers half the bend. These rules were read off two exports of the same person and give the
second from the first exactly. What is left out are the few millimetres by which the editor then moves helper joints to keep
flesh from pinching (up to 10 mm at shoulder, hip and knee, under the clothes).

So one export a person is enough: any posture can be made from it, here as numbers and in Blender on the package's own rig.
Needs numpy only. Skeletons are read from files outside Git.
"""
import json
import os
import struct

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("CAST_OUT", "/home/user/cast/out")
Y_UP = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)                      # glTF's y up to z up
SHARE = {}                                                                       # helper: (the joint it follows, what of it, how much)
for _s in "lr":
    SHARE.update({f"upperarm_twist_01_{_s}": (f"upperarm_{_s}", "untwist", 0.8), f"upperarm_twist_02_{_s}": (f"upperarm_{_s}", "untwist", 0.2),
                  f"thigh_twist_01_{_s}": (f"thigh_{_s}", "untwist", 1.0), f"thigh_twist_02_{_s}": (f"thigh_{_s}", "untwist", 0.5),
                  f"lowerarm_twist_01_{_s}": (f"hand_{_s}", "twist", 0.8), f"lowerarm_twist_02_{_s}": (f"hand_{_s}", "twist", 0.2),
                  f"calf_twist_01_{_s}": (f"foot_{_s}", "twist", 1.0), f"calf_twist_02_{_s}": (f"foot_{_s}", "twist", 0.5)})
    for _n in ("upperarm", "lowerarm", "thigh", "calf"):
        SHARE[f"{_n}_correctiveRoot_{_s}"] = (f"{_n}_{_s}", "root", 0.5)
    for _f in ("index", "middle", "ring", "pinky", "thumb"):
        for _k in ((2, 3) if _f == "thumb" else (1, 2, 3)):
            SHARE[f"{_f}_0{_k}_half_{_s}"] = (f"{_f}_0{_k}_{_s}", "half", 0.49)


def glb(path):
    with open(path, "rb") as f:
        f.read(12)
        n, _ = struct.unpack("<II", f.read(8))
        head = json.loads(f.read(n))
        m, _ = struct.unpack("<II", f.read(8))
        return head, f.read(m)


def accessor(J, B, i):
    a = J["accessors"][i]
    v = J["bufferViews"][a["bufferView"]]
    dt = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
    k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
    size = np.dtype(dt).itemsize * k
    step, at = v.get("byteStride", size), v.get("byteOffset", 0) + a.get("byteOffset", 0)
    raw = np.frombuffer(B, np.uint8, step * (a["count"] - 1) + size, at)
    q = np.lib.stride_tricks.as_strided(raw, (a["count"], size), (step, 1)).copy().view(dt).reshape(a["count"], k)
    if a.get("normalized"):
        q = q / np.iinfo(np.dtype(dt)).max
    return q


def of_quat(q):
    x, y, z, w = np.asarray(q, float) / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def quat(a):
    """Quaternion (x, y, z, w) of a turn given as the editor does: Rz Ry Rx, degrees."""
    c, s = np.cos(np.radians(a) / 2), np.sin(np.radians(a) / 2)
    return np.array([s[0] * c[1] * c[2] - c[0] * s[1] * s[2], c[0] * s[1] * c[2] + s[0] * c[1] * s[2], c[0] * c[1] * s[2] - s[0] * s[1] * c[2],
                     c[0] * c[1] * c[2] + s[0] * s[1] * s[2]])


def times(a, b):
    (x, y, z, w), (X, Y, Z, W) = a, b
    return np.array([w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W, w * W - x * X - y * Y - z * Z])


def part(q, f):
    """A share of a turn, the short way."""
    q = q if q[3] >= 0 else -q
    n = np.linalg.norm(q[:3])
    if n < 1e-9:
        return np.array([0, 0, 0, 1.0])
    a = np.arctan2(n, q[3]) * f
    return np.r_[q[:3] / n * np.sin(a), np.cos(a)]


def helper(name, angles):
    """The turn of a helper joint, as a matrix, or None."""
    who, what, f = SHARE[name]
    a = angles.get(who)
    if a is None:
        return None
    if what == "half":
        return of_quat(quat((0, 0, -f * a[2])))
    q = quat(a)
    t = np.array([q[0], 0, 0, q[3]])
    n = np.linalg.norm(t)
    t = t / n if n > 1e-9 else np.array([0, 0, 0, 1.0])
    back = t * [-1, 1, 1, 1]
    if what == "twist":
        return of_quat(part(t, f))
    if what == "untwist":
        return of_quat(part(back, f))
    swing = times(q, back)
    return of_quat(times(back, part(swing * [-1, -1, -1, 1], f)))


def turn(a):
    c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
    return np.array([[c[1] * c[2], s[0] * s[1] * c[2] - c[0] * s[2], c[0] * s[1] * c[2] + s[0] * s[2]],
                     [c[1] * s[2], s[0] * s[1] * s[2] + c[0] * c[2], c[0] * s[1] * s[2] - s[0] * c[2]],
                     [-s[1], s[0] * c[1], c[0] * c[1]]])


def finger_angles(digits):
    """The editor's finger settings (degrees; opposition and fingerSpread in per cent) as joint angles."""
    out = {}
    for side, sd in (("left", "l"), ("right", "r")):
        c = digits.get(side) or digits.get("both") or {}
        g = lambda k: float(c.get(k, 0))                                         # noqa: B023, E731
        opp, spread = g("opposition") / 100, g("fingerSpread") / 100
        out[f"hand_{sd}"] = [g("wristTurn"), g("wristDeviation"), g("wristFlex")]
        out[f"thumb_01_{sd}"] = [g("thumbRoll") - 24 * opp, g("thumbSpread") + 19 * opp, g("thumbBase") + 14 * opp]
        out[f"thumb_02_{sd}"] = [0, 0, g("thumbMcp") + 13 * opp]
        out[f"thumb_03_{sd}"] = [0, 0, g("thumbIp") + 5 * opp]
        for i, n in enumerate(("index", "middle", "ring", "pinky")):
            out[f"{n}_01_{sd}"] = [g(n + "Roll"), g(n + "Spread") + (11, 3, -5, -15)[i] * spread, g(n + "Mcp")]
            out[f"{n}_02_{sd}"] = [0, 0, g(n + "Pip")]
            out[f"{n}_03_{sd}"] = [0, 0, g(n + "Dip")]
    return {k: v for k, v in out.items() if np.abs(v).max() > 0}


def joint_angles(pose):
    """Every joint's angles of a posture of cast_spec.json that starts from the A pose."""
    assert pose.get("base") == "a", "only postures built on the A pose can be made here"
    out = {n: list(map(float, a)) for n, a in pose.get("angles", {}).items()}
    for n, a in finger_angles(pose.get("digits", {})).items():
        out[n] = [p + q for p, q in zip(out.get(n, (0, 0, 0)), a)]
    return out


class Joints:
    """The skeleton alone."""

    def __init__(self, cid, pose="a"):
        self.file = J, B = glb(os.path.join(OUT, "pkg", f"{cid}-{pose}", "character.glb"))
        N = J["nodes"]
        par = {c: i for i, x in enumerate(N) for c in x.get("children", [])}
        self.names, self.parent, self.t, self.r, self.node = [], [], [], [], {}

        def add(i):
            x = N[i]
            self.node[i] = len(self.names)
            self.names.append(x.get("name", str(i)))
            self.parent.append(self.node.get(par.get(i), -1))
            self.t.append(x.get("translation", [0, 0, 0]))
            self.r.append(of_quat(x.get("rotation", [0, 0, 0, 1])))
            for c in x.get("children", []):
                add(c)
        for i in J["scenes"][0]["nodes"]:
            add(i)
        self.t, self.r = np.array(self.t, float), np.array(self.r)
        self.index = {n: i for i, n in enumerate(self.names)}
        self.few = range(len(self.names))
        self.bind = self.forward({})

    def under(self, j, top):
        while j >= 0:
            if j == top:
                return True
            j = self.parent[j]
        return False

    def forward(self, angles, few=False):
        """World rotation and position (glTF axes) of every joint. few: only of those a posture is judged by."""
        n = len(self.names)
        W, X = np.full((n, 3, 3), np.nan), np.full((n, 3), np.nan)
        for i in self.few if few else range(n):
            q, name = self.r[i], self.names[i]
            a = angles.get(name)
            m = turn(a) if a is not None else helper(name, angles) if name in SHARE else None
            if m is not None:
                q = q @ m
            p = self.parent[i]
            if p < 0:
                W[i], X[i] = q, self.t[i]
            else:
                W[i], X[i] = W[p] @ q, X[p] + W[p] @ self.t[i]
        return W, X

    def moves(self, angles, pelvis=None):
        """What each joint does to what hangs on it: 4 x 4 matrices, z up. pelvis: the height to put the pelvis at."""
        (W, X), (W0, X0) = self.forward(angles), self.bind
        up = 0.0 if pelvis is None else pelvis - X[self.index["pelvis"]][1]
        out = {}
        for i, n in enumerate(self.names):
            R = W[i] @ W0[i].T
            m = np.eye(4)
            m[:3, :3] = Y_UP @ R @ Y_UP.T
            m[:3, 3] = Y_UP @ (X[i] - R @ X0[i]) + [0, 0, up]
            out[n] = m
        return out


def pose_rig(arm, moves):
    """Put Blender's rig of the package (its rest is the A pose) into a posture. moves: from Joints.moves."""
    from mathutils import Matrix
    A = np.array(arm.matrix_world)
    Ai = np.linalg.inv(A)
    rest = {b.name: np.array(b.matrix_local) for b in arm.data.bones}
    now = {n: Ai @ moves[n] @ A @ m if n in moves else None for n, m in rest.items()}
    for b in arm.data.bones:                                       # parents come before children
        p, n = b.parent.name if b.parent else None, b.name
        own = np.linalg.inv(rest[p]) @ rest[n] if p else rest[n]
        if now[n] is None:
            now[n] = (now[p] if p else np.eye(4)) @ own
        arm.pose.bones[n].matrix_basis = Matrix(np.linalg.inv(own) @ (np.linalg.inv(now[p]) if p else np.eye(4)) @ now[n])
    arm.data.pose_position = "POSE"
    missing = [n for n in rest if n not in moves]
    if missing:
        print("joints without a posture:", missing[:8])
