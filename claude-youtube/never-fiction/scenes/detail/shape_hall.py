"""The outlines of shared_hall: painted joinery with round, knocked arrises, the margin of every door lining showing as it
should, spindles not quite true, the carpet's pile standing up in the light under the door, a painted cable, screws, the mat."""
import math

import bpy
import numpy as np

from detail import shape_tools as t
from detail.shape_tools import N3, Eyes, board, objects, onto_box, rng, world

LAND, UP_DOOR = ("landing", "door_line"), (0.98, 1.742)


def margins(*names):
    """Every door lining lay exactly in the plane of the wall, so Cycles drew its 10 mm margin black. It stands out a little now."""
    for ob in objects(*(names or ("woodwork",))):
        e = t.Edit(ob)
        k = e.of(24)
        P, ids = e.stack(k, 24)
        c, H, R = t.boxes_back(P)
        for i in np.where((np.abs(H[:, 1] - 0.060) < 0.002) & (np.abs(H[:, (0, 2)].min(1) - 0.014) < 0.002))[0]:
            y = (P[i] - c[i]) @ R[i][:, 1]
            P[i] += np.where(y > 0, 0.0018, 0.0)[:, None] * R[i][:, 1]
        e.V[ids] = P
        t.put(ob, e.V)


def joinery(eyes, place="shared_hall", names=("woodwork", "stair_wood")):
    """Skirtings, architraves, stops, newels, spindles: arrises rounded by many coats of paint, knocked where cases and a
    vacuum cleaner go, mostly below the knee."""
    for ob in objects(*names):
        e, rs = t.Edit(ob), rng(place, ob.name)
        k = e.of(24)
        P, ids = e.stack(k, 24)
        c, H, R = t.boxes_back(P)
        rail = (np.abs(H[:, 0] - 0.0155) < 0.001) & (np.abs(H[:, 1] - 0.0155) < 0.001)         # spindles: each turned and leaning a little
        for i in np.where(rail)[0]:
            a = rs.normal(0, 0.045)
            lean = rs.normal(0, 0.0022, 2)
            r = np.array(((math.cos(a), -math.sin(a), 0), (math.sin(a), math.cos(a), 0), (0, 0, 1.0)))
            q = ((P[i] - c[i]) @ r.T)
            q[:, :2] += np.outer(q[:, 2] / H[i][2], lean)
            P[i] = q + c[i]
        e.V[ids] = P
        c, H, R = t.boxes_back(P)
        q = np.concatenate([c, c + R[:, :, 0] * H[:, :1] * 0.9, c - R[:, :, 0] * H[:, :1] * 0.9, c + R[:, :, 2] * H[:, 2:] * 0.9, c - R[:, :, 2] * H[:, 2:] * 0.9])
        s = eyes.scale(q).reshape(5, -1).max(0)
        for n, i in enumerate(np.where(s > 0.28)[0]):
            h, m = H[i], e.mat[k[i]]
            up = abs(R[i][2, int(np.argmax(h))]) > 0.8
            r = {2: 0.012}.get(m, 0.0042 if 0.010 < h.min() or h.max() > 0.3 else 0.003)
            r = min(r, h.min() * 0.6)
            knocks = int(rs.choice((0, 1, 2, 3))) + (1 if up and h.max() > 0.3 else 0)
            fine = float(np.clip(1.6 / s[i] / 1000, 0.0011, 0.004))
            V, Q = board(h, rs, r, fine, 0 if m == 2 else min(knocks, 4), (0.003, 0.010), (0.02, 0.45) if up else None, 0.00035, n, long_=None)
            e.gone[k[i]] = True
            e.add(*onto_box(V, Q, c[i], R[i]), m, like=k[i])
        e.done(32)


def pile(eyes):
    """The carpet's pile against the light: at the foot of the shut door upstairs the bright line stands on tufts, not on a ruler."""
    from shared_hall_mats import carpet
    from shared_hall_set import LONG, UP
    if not set(eyes.names) & {n for n in sys_cams() if n.startswith(LAND)}:
        return
    rs = rng("shared_hall", "pile")
    lines, rad = [], []
    n = 3600
    x = rs.uniform(UP_DOOR[0] + 0.001, UP_DOOR[1] - 0.001, n)
    y = LONG + 0.0665 - np.abs(rs.normal(0, 0.016, n))
    clump = 0.6 + 0.5 * (N3.at(np.stack([x, y, 0 * x], 1), 95.0) + 0.6 * N3.at(np.stack([x, y, 0 * x], 1), 23.0))
    h = np.clip(rs.normal(0.0040, 0.0009, n) * clump, 0.0012, 0.0068)
    far = rs.uniform(size=n) > 0.994
    h[far] = rs.uniform(0.006, 0.0085, far.sum())
    for i in range(n):
        a, k = rs.uniform(0, 2 * math.pi), rs.uniform(0.1, 0.8) * h[i]
        g = np.array((0.0, 0.5, 1.0))
        lines.append(np.stack([x[i] + math.cos(a) * k * g ** 1.7, y[i] + math.sin(a) * k * g ** 1.7, UP + 0.0002 + h[i] * g * (1 - 0.15 * g)], 1))
        rad.append(np.array((0.00055, 0.00050, 0.00022)) * rs.uniform(0.8, 1.5))
    V, Q = t.tubes("", lines, rad, None, sides=3)
    ob = t.new_object("carpet_pile", V, Q, [carpet(kind="hall")], 0, {"worn": ("FLOAT", np.full(len(V), 0.25)), "rnd": ("FLOAT_COLOR", np.full((len(V), 4), 0.5))}, None, objects("up_floor2")[0], flat_uv=True)
    ob.data.materials[0] = objects("up_floor2")[0].data.materials[0]


def sys_cams():
    import sys
    return sys.modules["shared_hall"].CAMERAS


def cable(eyes):
    """A telephone cable tacked along the top of the skirting upstairs and round the door frame, painted over with the rest."""
    from shared_hall_mats import gloss
    from shared_hall_set import LONG, UP
    rs = rng("shared_hall", "cable")
    r = 0.0026
    y, z = LONG - 0.010 - r * 0.2, UP + 0.095 + r * 0.9
    xe = UP_DOOR[0] - 0.072 - r * 1.05
    xs = np.linspace(0.03, xe - 0.012, 70)
    clips = np.arange(0.11, xe - 0.03, 0.265) + rs.normal(0, 0.014, len(np.arange(0.11, xe - 0.03, 0.265)))
    away = np.abs(xs[:, None] - clips).min(1)
    lift = 0.0030 * t.smooth(0.02, 0.13, away) * (1 + N3.at(np.stack([xs, 0 * xs, 0 * xs], 1), 6.0))
    A = np.stack([xs, np.full(70, y) - lift * 0.5, z + lift], 1)
    zs = np.linspace(z + 0.016, UP + 1.93, 90)
    hold = np.arange(UP + 0.30, UP + 1.9, 0.33)
    away = np.abs(zs[:, None] - hold).min(1)
    off = 0.0026 * t.smooth(0.02, 0.15, away) * (1 + N3.at(np.stack([zs, 0 * zs, 0 * zs], 1), 5.0))
    B = np.stack([xe - off, np.full(90, LONG - r * 1.02) - 0.3 * off, zs], 1)
    bend = np.array([(xe - 0.006, y + 0.002, z + 0.0015), (xe - 0.0012, LONG - 0.006, z + 0.007)])
    V, Q = t.tubes("", [np.concatenate([A, bend, B])], r, None, sides=10)
    VV, QQ, n = [V], [Q], len(V)
    for p, flat in [((x, y, z), True) for x in clips] + [((xe, LONG - r, q), False) for q in hold]:
        v, q = t.block((0.0016, 0.0042, 0.0038) if flat else (0.0038, 0.0042, 0.0016), 0.001, 0.002)
        VV.append(v + np.array(p) + ((0, 0.0008, 0) if flat else (-0.0004, 0.0008, 0)))
        QQ.append(q + n)
        n += len(v)
    V = np.concatenate(VV)
    t.new_object("skirting_cable", V, np.concatenate(QQ), [gloss("#D3CDBA", 0.15)], 0, {"rnd": ("FLOAT_COLOR", np.tile(rs.uniform(0, 1, 4), (len(V), 1)))}, 40, objects("woodwork")[0])


def screws():
    """Four small screws in the plate of every lever."""
    for ob in [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("door_") and len(o.data.materials) == 4]:
        e, rs = t.Edit(ob), rng("shared_hall", ob.name)
        k = e.of(24, [1])
        if not len(k):
            continue
        P, _ = e.stack(k, 24)
        c, H, R = t.boxes_back(P)
        for i in np.where((np.abs(H[:, 2] - 0.085) < 0.002) & (np.abs(H[:, 0] - 0.021) < 0.002))[0]:
            out = R[i][:, 1]
            mine = e.V[np.isin(e.isl, np.where(e.mat == 1)[0])]
            out = out * np.sign(((mine - c[i]) @ out).sum() or 1.0)                         # the lever's side
            for x in (-0.012, 0.012):
                for z in (-0.073, 0.073):
                    for (V, Q), m in zip(t.screw(c[i] + R[i][:, 0] * x + np.array((0, 0, z)) + out * H[i][1], out, (0, 0, 1.0), 0.0033, rs.uniform(0, 3)), (1, 3)):
                        e.add(V, Q, m, like=k[i])
        e.done(32)


def doormat():
    """The mat's corner has been kicked up and its edge has crept: base and bristles lift together."""
    base, hair = objects("mat_base"), bpy.data.objects.get("mat")
    if not base or hair is None:
        return
    V = t.points(base[0])
    lo, hi = V.min(0), V.max(0)

    def lift(P):
        d = np.hypot(np.maximum(P[:, 0] - (hi[0] - 0.13), 0) / 0.13, np.maximum(P[:, 1] - (hi[1] - 0.10), 0) / 0.10)
        both = np.clip((P[:, 0] - (hi[0] - 0.16)) / 0.16, 0, 1) * np.clip((P[:, 1] - (hi[1] - 0.13)) / 0.13, 0, 1)
        q = P.copy()
        q[:, 2] += 0.016 * both ** 1.3 * (d > 0)
        edge = np.stack([P[:, 0], P[:, 1] * 0, P[:, 2] * 0], 1)
        q[:, 1] += N3.at(edge + 2.2, 7.0) * 0.0035 * t.smooth(hi[1] - 0.12, hi[1], P[:, 1])
        return q

    n = base[0].data
    W, Q = t.block((hi - lo) / 2, 0.0025, 0.012, 0.16, 0.05)
    W = lift(W + (lo + hi) / 2)
    base[0].data = t.build(n.name, W, Q.ravel(), np.arange(len(Q)) * 4, np.zeros(len(Q), int), list(n.materials), {"rnd": ("FLOAT_COLOR", np.full((len(W), 4), 0.5))})
    at = hair.data.attributes["position"].data
    P = np.empty(len(at) * 3, np.float32)
    at.foreach_get("vector", P)
    at.foreach_set("vector", lift(P.reshape(-1, 3).astype(float)).astype(np.float32).ravel())
    hair.data.update_tag()


def dress(cam=None):
    eyes = Eyes("shared_hall", cam, ("landing", "door_line", "stairs", "mat", "front_door", "guest"))
    margins()
    joinery(eyes)
    pile(eyes)
    cable(eyes)
    screws()
    doormat()
