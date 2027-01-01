"""The outlines of the pavement: the stone edging under the hedge has heaved and lost corners, grass grows over it, and the
hedge has thrown long shoots since it was last cut. Its slabs, kerbs and bricks are uneven already."""
import math

import bpy
import numpy as np

from detail import shape_tools as t
from detail.shape_tools import N3, Eyes, bite, block, flake, objects, rng, smooth


def blades(root, lean, length, width, rs):
    """Grass: a thin blade bent over by its own weight, folded along its middle (three points a row)."""
    n, rows = len(root), 6
    s = np.linspace(0, 1, rows)[None, :, None]
    lean = np.column_stack([lean, np.zeros(n)])
    bend = rs.uniform(0.25, 1.0, (n, 1, 1)) * np.minimum(length / 0.06, 1.3)[:, None, None]
    L = length[:, None, None]
    P = root[:, None] + lean[:, None] * L * (0.25 * s + 0.75 * bend * s ** 2.2) + np.array((0, 0, 1.0)) * L * (s - 0.42 * bend * s ** 2.4)
    d = lean / np.maximum(np.linalg.norm(lean, axis=1, keepdims=True), 1e-6)
    a = rs.normal(0, 0.9, n)
    side = np.stack([-d[:, 1] * np.cos(a) + d[:, 0] * np.sin(a), d[:, 0] * np.cos(a) + d[:, 1] * np.sin(a), 0 * a], 1)[:, None]
    w = width[:, None, None] * (1 - s ** 2.5) * 0.5 + 0.00012
    V = np.stack([P - side * w, P - np.array((0, 0, 1.0)) * w * 0.5, P + side * w], 2).reshape(-1, 3)
    return V, (t.grid(rows, 3)[None] + (np.arange(n) * rows * 3)[:, None, None]).reshape(-1, 4), np.repeat(s[0, :, 0][None], n, 0).repeat(3, 1).ravel()


def edging(rs, gap_y):
    """Concrete edging laid long ago: every length has settled by itself, one has cracked through."""
    E = objects("edging")
    for k, o in enumerate(sorted(E, key=lambda q: q.location.y)):
        V = t.points(o)
        H = np.abs(V).max(0)
        y = o.location.y
        near = math.exp(-((y - gap_y) / 0.7) ** 2)
        cuts = [flake(np.array((sx * H[0], sy * H[1], H[2])) - np.array((sx * 0.4, sy, 1.0)) * d, (sx * 0.6, sy, 0.9), 0.003, k * 7 + int(sy), 60.0)
                for sx, sy, d in [(rs.choice((-1, 1)), sy, rs.uniform(0.006, 0.030)) for sy in (-1, 1) if rs.uniform() < 0.45]]
        for _ in range(rs.randint(1, 4)):
            r = rs.uniform(0.012, 0.030)
            cuts.append(bite((rs.choice((-1, 1)) * (H[0] + 0.3 * r), rs.uniform(-0.9, 0.9) * H[1], H[2] + 0.2 * r), (r * 0.7, r * rs.uniform(0.9, 2.2), r * 0.6), 0.2, k * 5, 60.0))
        if k % 7 == 3 or near > 0.75:                                                      # broken across
            w = rs.uniform(-0.4, 0.4) * H[1]
            cuts.append(lambda P, w=w, k=k: P - np.array((0, 0, 1.0)) * (np.exp(-((P[:, 1] - w - 0.006 * N3.at(P + k, 60.0)) / 0.0035) ** 2) * smooth(0.0, 0.05, P[:, 2] + 0.02) * 0.030)[:, None]
                        - np.array((0, 0, 1.0)) * (0.010 * smooth(w, w + 0.25, P[:, 1]))[:, None])
        P, Q = block(H, 0.007, 0.0045, 0.02, 0.02, cuts, 0.0022, k)
        old = o.data
        o.data = t.build(old.name, P, Q.ravel(), np.arange(len(Q)) * 4, np.zeros(len(Q), int), list(old.materials), None, None, 40)
        o.location.x += float(np.clip(rs.normal(0, 0.0055), -0.011, 0.009))
        o.location.z += float(np.clip(rs.normal(-0.003, 0.007), -0.016, 0.009) - 0.010 * near)
        o.rotation_euler.x += float(rs.normal(0, 0.007))
        o.rotation_euler.y += float(rs.normal(-0.02, 0.035))
        o.rotation_euler.z += float(rs.normal(0, 0.006))


def grass(rs, E, gap_y, ph, eyes):
    """Tufts where no broom gets to: against the edging on both sides of it, thinner where people cross."""
    x0 = float(np.median([o.location.x for o in E]))
    zs = float(np.median([o.location.z for o in E])) + 0.045                                # the pavement at the back
    ys = np.array([o.location.y for o in E])
    root, lean, length, width, tone = [], [], [], [], []
    for _ in range(190):
        y = rs.uniform(ys.min() - 0.4, ys.max() + 0.4)
        thick = 0.5 + 0.5 * N3.at(np.array([(y, 0.0, 4.0)]), 1.1)[0]
        front = rs.uniform() < 0.42
        x = x0 + (-0.031 if front else 0.036) + rs.normal(0, 0.004)
        p = (x, y, zs - (0.006 if front else -0.008))
        if rs.uniform() > thick ** 1.5 * 1.5 or abs(y - gap_y) < 0.30 or eyes.scale(p)[0] < 0.05:
            continue
        n = rs.randint(7, 22)
        h = rs.uniform(0.025, 0.060) if front else rs.uniform(0.045, 0.115)
        a = rs.uniform(0, 2 * math.pi, n)
        root.append(np.column_stack([x + rs.normal(0, 0.004, n), y + rs.normal(0, 0.016, n), np.full(n, p[2])]))
        lean.append(np.column_stack([np.cos(a) * 0.9 - (0.05 if front else 0.45), np.sin(a) * 0.9]))
        length.append(h * rs.uniform(0.45, 1.15, n))
        width.append(rs.uniform(0.0016, 0.0032, n))
        tone.append(np.clip(rs.normal(0.55, 0.22, n), 0.05, 0.93))
    root, lean, length, width, tone = (np.concatenate(q) for q in (root, lean, length, width, tone))
    V, Q, s = blades(root, lean, length, width, rs)
    sway = np.column_stack([np.zeros(len(V)), np.ones(len(V)), 0.012 * s ** 1.5])
    o = t.new_object("edging_grass", V, Q, [bpy.data.materials["privet"]], attrs={"tone": ("FLOAT", np.repeat(tone, 18)), "sway": ("FLOAT_VECTOR", sway)}, like=E[0], sharp=None)
    return o


def shoots(rs, ph, eyes):
    """Long young shoots above the cut: a few together, then none for a metre."""
    H = objects("hedge")
    if not H:
        return
    up = np.array([(*o.matrix_world.translation, o.matrix_world[2][2]) for o in H])        # the patches of the top look up
    up = up[up[:, 3] > 0.75]
    gen = np.random.default_rng(rs.randint(1 << 30))
    root, way, length = [], [], []
    for x, y, z, _ in up:
        if eyes.scale((x, y, z))[0] < 0.05:
            continue
        k = N3.at(np.array([(y, x, 9.0)]), 1.7)[0]
        for _ in range(rs.poisson(max(0.0, 0.5 + 2.2 * k))):
            root.append((x + rs.uniform(-0.18, 0.18), y + rs.uniform(-0.19, 0.19), z - 0.10))
            way.append((rs.normal(-0.05, 0.16), rs.normal(0, 0.18), 1.0))
            length.append(0.10 + rs.uniform(0.05, 0.13) + (rs.uniform() < 0.22) * rs.uniform(0.05, 0.14))
    V, F, idx, tone, sway = ph.shoots(gen, np.array(root), np.array(way), np.array(length))
    o = t.new_object("hedge_shoots", V, F, [bpy.data.materials["privet"], bpy.data.materials["privet stem"]], idx, {"tone": ("FLOAT", tone), "sway": ("FLOAT_VECTOR", sway)}, 60, like=H[0])
    return o


def dress(cam=None):
    import pavement_hedge as ph
    eyes = Eyes("pavement", cam, ("hedge", "empty"))
    gap_y = ph.GAP["y"]
    edging(rng("pavement", "edging"), gap_y)
    grass(rng("pavement", "grass"), objects("edging"), gap_y, ph, eyes)
    shoots(rng("pavement", "shoots"), ph, eyes)
