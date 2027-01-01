"""The outlines of the smaller rooms. Their cloths, mats and papers are bent and curled already; what was left are boxes with
edges that nobody ever touched. One function a place."""
import math

import bpy
import numpy as np

from detail import shape_tools as t
from detail.shape_tools import N3, Eyes, objects, reboard, rng, smooth


# ---------------------------------------------------------------- the friend's room
def books(eyes):
    """Cloth-bound books: a rounded back, a groove beside it, boards that stand out over the pages."""
    for n, ob in enumerate(sorted(objects("f_book_boards"), key=lambda o: o.name)):
        V = t.points(ob)
        if len(V) != 8:
            continue
        H = np.abs(V).max(0)                                                                # thick, deep, high; the back looks along -y
        w, d, h = H
        rs = rng("friend_room", ob.name)
        b = min(0.0021, w * 0.3)
        round_ = rs.uniform(0.16, 0.30) * w
        a = np.linspace(-1, 1, 13)
        back = np.stack([a * (w - 0.0004), -d + round_ * (1 - np.sqrt(1 - (0.94 * a) ** 2)) / (1 - math.sqrt(1 - 0.94 ** 2))], 1)
        side = np.array([(w - 0.0004, -d + round_ + 0.003), (w - 0.0011, -d + round_ + 0.0055), (w, -d + round_ + 0.0085), (w, d - 0.0006), (w - 0.0006, d)])
        inner = np.array([(w - b, d), (w - b, -d + round_ + 0.007)])
        left = np.concatenate([side, inner]) * (-1, 1)
        sec = np.concatenate([left[::-1], back, side, inner])                               # from the left board's inside round the back to the right board's
        inn = np.stack([a[::-1] * (w - b), np.full(13, -d + round_ + 0.007)], 1)[1:-1]
        sec = np.concatenate([sec, inn])
        m = len(sec)
        zs = np.array([-h, -h + 0.0006, h - 0.0006, h])
        g = np.array([0.0005, 0.0, 0.0, 0.0005])
        R = np.stack([np.column_stack([sec - np.sign(sec) * k, np.full(m, z)]) for z, k in zip(zs, g)])
        i, j = np.meshgrid(np.arange(3), np.arange(m), indexing="ij")
        jn = (j + 1) % m
        F = np.stack([i * m + j, i * m + jn, (i + 1) * m + jn, (i + 1) * m + j], -1).reshape(-1, 4)
        ar = 0.5 * np.sum(sec[:, 0] * np.roll(sec[:, 1], -1) - np.roll(sec[:, 0], -1) * sec[:, 1])
        L = [F if ar > 0 else F[:, ::-1]]
        caps = [np.arange(m)[::-1], 3 * m + np.arange(m)] if ar > 0 else [np.arange(m), 3 * m + np.arange(m)[::-1]]
        loops = np.concatenate([L[0].ravel(), *caps])
        S = np.concatenate([np.arange(len(F)) * 4, [F.size, F.size + m]])
        old = ob.data
        ob.data = t.build(old.name, R.reshape(-1, 3), loops, S, np.zeros(len(S), int), list(old.materials), None, None, 40)
        for q in [q for q in ob.modifiers if q.type in ("BEVEL", "WEIGHTED_NORMAL")]:
            ob.modifiers.remove(q)
        ob.rotation_euler.z += float(rs.normal(0, 0.006))


def friend_room(cam=None):
    eyes = Eyes("friend_room", cam, ("friend", "past"))
    books(eyes)
    for o in objects("f_shelf", "f_sill", "f_architrave", "f_architrave_top", "f_sash_low", "f_sash_up"):
        rs = rng("friend_room", o.name)
        sill = o.name.startswith(("f_sill", "f_shelf"))
        reboard(o, rs, eyes, 0.006 if o.name.startswith("f_sill") else 0.0035, int(rs.choice((4, 5, 6))) if sill else int(rs.choice((0, 1, 2))), (0.004, 0.010))


# ---------------------------------------------------------------- the hall with the suitcase
def suitcase_hall(cam=None):
    eyes = Eyes("suitcase_hall", cam, ("parcel", "case", "door_open"))
    for o in objects("bench_seat", "bench_apron", "bench_end", "bench_shelf"):
        rs = rng("suitcase_hall", o.name)
        seat = o.name.startswith("bench_seat")
        reboard(o, rs, eyes, 0.0045, 9 if seat else 3, (0.003, 0.010), ends=seat, rough=0.0005)


# ---------------------------------------------------------------- the teaching laboratory
def teaching_lab(cam=None):
    eyes = Eyes("teaching_lab", cam, ("bench", "stool", "him", "wide"))
    for o in objects("bench top"):
        reboard(o, rng("teaching_lab", o.name), eyes, 0.0035, 12, (0.004, 0.013), ends=True)
    for o in objects("front", "drawer"):                                                  # hinges give: no two doors of a class room hang alike
        rs = rng("teaching_lab", o.name)
        V = t.points(o)
        wide = np.ptp(V[:, 1]) / 2
        a = float(np.clip(rs.normal(0, 0.0022), -0.005, 0.005))
        o.rotation_euler.x += min(abs(a), 0.0016 / max(wide, 0.05)) * np.sign(a)
        o.location.z += float(np.clip(rs.normal(0, 0.0007), -0.0012, 0.0012))


# ---------------------------------------------------------------- the storage corridor
def lockers(cam=None):
    """Door frames of folded steel: trolleys have hit them, at the height of a trolley."""
    eyes = Eyes("lockers", cam, ("wide", "door", "lock"))
    for o in objects("jamb"):
        rs = rng("lockers", o.name)
        reboard(o, rs, eyes, 0.0028, int(rs.choice((0, 1, 2, 3))), (0.006, 0.016), (0.02, 0.36), 2, 0.0005, 0.30)


# ---------------------------------------------------------------- his room without him in it
def plain_room(cam=None):
    from detail import shape_hall as h
    eyes = Eyes("plain_room", cam, ("back_out", "wide", "bed", "window"))
    h.margins("land_woodwork", "room_woodwork")
    h.joinery(eyes, "plain_room", ("room_woodwork", "land_woodwork"))


def student_room(cam=None):
    eyes = Eyes("student_room", cam, ("day", "desk", "wide"))
    for o in objects("desk top", "shelf", "drawer", "desk side"):
        reboard(o, rng("student_room", o.name), eyes, 0.0028, 6 if o.name.startswith("desk top") else 2, (0.003, 0.009), ends=o.name.startswith("desk top"))


# ---------------------------------------------------------------- the hospital
def hospital_bay(cam=None):
    """The blankets were folded by somebody in a hurry, and the mattress has its seam all the way round. (A sewn hem along the
    curtain was tried and taken out: no camera of the film shows it.)"""
    blankets()
    piping()


def piping():
    """The mattress's welded seams ran along its sides only and stopped at the corners; they go round the foot end as well."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    for ob in objects("mattress"):
        old = objects("piping")
        if not old:
            continue
        V = t.points(ob)
        T = BVHTree.FromPolygons(V.tolist(), [tuple(f.vertices) for f in ob.data.polygons])
        hw, foot, top = np.abs(V[:, 0]).max(), V[:, 1].min(), V[V[:, 1] < V[:, 1].min() + 0.25][:, 2].max()
        low = V[V[:, 1] < foot + 0.25][:, 2].min()
        L = np.concatenate([t.points(o) for o in old])
        start = L[:, 1].min() + 0.02
        m, lines, rad = 0.10, [], []
        q = np.linspace(0, math.pi / 2, 12)
        ys, xs = np.arange(start, foot + m, -0.02), np.linspace(hw - m, m - hw, 48)
        path = [(hw - m, y, 1.0, 0.0) for y in ys] + [(hw - m, foot + m, math.cos(a), -math.sin(a)) for a in q] + [(x, foot + m, 0.0, -1.0) for x in xs]
        path += [(m - hw, foot + m, -math.sin(a), -math.cos(a)) for a in q] + [(m - hw, y, -1.0, 0.0) for y in ys[::-1]]
        for z in (top - 0.018, low + 0.018):
            P = []
            for x, y, dx, dy in path:
                hit, n, _, _ = T.ray_cast(Vector((x, y, z)), Vector((dx, dy, 0)))
                if hit is not None:
                    P.append(np.array(hit) - 0.0016 * np.array((dx, dy, 0)))
            P = np.array(P)
            P = P[np.concatenate([[True], np.linalg.norm(np.diff(P, axis=0), axis=1) > 0.004])]
            s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
            P[:, 2] += 0.0012 * N3.at(np.column_stack([s, 0 * s + z * 50, 0 * s]), 9.0)
            lines.append(P)
            rad.append(0.0032 + 0.0003 * N3.at(np.column_stack([s, 0 * s, 0 * s + z * 50]), 30.0))
        V, Q = t.tubes("", lines, rad, None, sides=8)
        new = t.new_object("piping_foot", V, Q, list(ob.data.materials), sharp=180, like=ob)
        new.matrix_world = ob.matrix_world.copy()


def blankets():
    """Each leaf of the pile a little out of line with the one below, one corner of the top one turned up, the ends bound."""
    for ob in objects("blanket"):
        me, V = ob.data, t.points(ob)
        m = 64
        if len(V) % m:
            continue
        P, rs = V.reshape(-1, m, 3).copy(), rng("hospital_bay", ob.name)
        turn = np.cumsum(np.abs(np.diff(np.sign(np.gradient(P[:, m // 2, 1])), prepend=0)) > 1)   # which leaf a row belongs to
        n = int(turn.max()) + 1
        dx, dy, a = np.clip(rs.normal(0, 0.010, n), -0.018, 0.018), np.clip(rs.normal(0, 0.006, n), -0.010, 0.010), rs.normal(0, 0.018, n)
        k = np.ones(9) / 9
        soft = lambda q: np.convolve(np.pad(q[turn], 4, mode="edge"), k, "valid")           # noqa: E731
        sx, sy, sa = soft(dx), soft(dy), soft(a)
        x, y = P[..., 0].copy(), P[..., 1].copy()
        P[..., 0] = x + sx[:, None] - y * sa[:, None]
        P[..., 1] = y + sy[:, None] + x * sa[:, None]
        h = P[..., 2] / P[..., 2].max()
        end = np.abs(x) / np.abs(x).max()
        lead = np.stack([x, turn[:, None] * 1.7 + 0 * x, y], -1)
        P[..., 2] += h * (0.0050 * N3.at(lead, 11.0) * smooth(0.45, 1.0, end) + 0.0022 * N3.at(lead + 4, 26.0) * smooth(0.6, 1.0, end))
        P[..., 0] += np.sign(x) * 0.004 * N3.at(lead + 9, 20.0) * smooth(0.8, 1.0, end)
        top = turn == n - 1
        for sg, lift in ((-1, 0.020), (1, 0.007)):
            d = np.hypot(np.clip(np.abs(x).max() - sg * x, 0, None), y - y[top].min())
            P[..., 2] += np.where(top[:, None], lift * (1 - smooth(0.0, 0.085, d)) ** 1.5, 0)
        t.put(ob, P.reshape(-1, 3))


# ---------------------------------------------------------------- the table with the evidence
def evidence_table(cam=None):
    """Paper has an edge: a tenth of a millimetre that catches the lamp."""
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith(("slip_", "row_", "card")) and not any(m.type == "SOLIDIFY" for m in o.modifiers):
            m = o.modifiers.new("paper", "SOLIDIFY")
            m.thickness, m.offset = 0.00011, 1.0
