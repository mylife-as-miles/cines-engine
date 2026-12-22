"""Real strand hair for the cast, on the posed character, in Blender.

    import hair
    objs = hair.attach_hair(cid, armature, body, look, pose=None)

cid        "teen", "parent", "agent_a", "agent_b", "agent_c", "deputy", "mother" (hair/<cid>.json is its haircut)
armature   the character's rig object (<cid>_rig from beyond_rig.load), already in its final pose
body       the skinned body mesh object (<cid>_Fitted_body), or anything with it as .obj (tailor.Body)
look       "editor" (hair colour, hair shader) or "stone" (the channel's matte stone tone)
pose       the pose name, only to pick per-pose settings in the haircut file; the hair itself falls according to
           where the armature, the body and the clothes are NOW

Call it LAST: after the pose, after the garments are draped, after ground(). Hair rooted while she stood would not
hang right once she bows. It rests on the visible meshes named <cid>_* and on props with a "phone" in their name;
pass colliders=[objects] to name them yourself. Calling it again replaces the hair it made before, and it removes the
editor's hair cards (<cid>_Baked_hair_cards) and the old groom.py curves and cap.

Makes  <cid>_hair          CURVES, parented to the bone "head" so it follows small later moves of the head
       <cid>_hair_scalp    a feathered tint on the scalp under the hair, skinned like the body
       <cid>_hair_tie      the band of a ponytail or bun, on the bone "head"
       <cid>_hair_stubble  a day's beard, where the haircut file has "stubble"
The editor's own brows and lashes (<cid>_Individual_brow_hairs, <cid>_Articulated_lashes) stay: they are strands too.
Every material carries both looks: hair.set_look(cid, "stone") switches a built character without regrowing it.

Needs  bones: head (and neck_01, neck_02, spine_05 for long hair); the bind pose must be the editor pose it was
       exported in, as beyond_rig.load leaves it
       files: $HAIR_OUT/<cid>-<editor pose>.strands.bin and scalp_radius.json (default
       /home/user/BeyondEngine/Projects/521-cast/hair), written by hair_editor.cjs in Beyond Engine from the recipes
       in hair/design.py. They are bound to Epic-derived heads and never go into Git.
       numpy only. About 10 seconds a character for short or tied hair, 30 to 70 for long hair.

In hair/<cid>.json, "poses": {"<pose>": {...}} holds what one pose needs: "sim" overrides the fall (friction, close,
lift, behind, steps, over_mm, face_mm) and "tuck" keeps the hair of the back of the head on the neck and puts it under
the garments whose names contain one of "under".
"""
import glob
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector, kdtree
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "hair"))
import design as D  # noqa: E402

DATA = os.environ.get("HAIR_OUT", "/home/user/BeyondEngine/Projects/521-cast/hair")
ORIGIN = np.array([0.0, 1.61, 0.01])
GLTF = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])      # Y up to Z up
smooth, unit = D.smooth, D.unit


def srgb(h):
    c = np.array([int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def apply(M, p):
    return p @ M[:3, :3].T + M[:3, 3]


def mat(m):
    return np.array(m, float)


FAMILY = {                                   # what a haircut file leaves out
    "short": {"strands": 90000, "width_mm": 0.07, "points": 9, "tip": 0.45,
              "clumps": [{"size": 120, "strength": 0.4, "from": 0.3}, {"size": 30, "strength": 0.5, "from": 0.2},
                         {"size": 8, "strength": 0.4, "from": 0.15}],
              "frizz": {"mm": 0.55, "loose": 0.015, "loose_gain": 3.0}},
    "long": {"strands": 80000, "width_mm": 0.075, "tip": 0.4,
             "clumps": [{"size": 60, "strength": 0.4, "from": 0.2}, {"size": 12, "strength": 0.4, "from": 0.1}],
             "frizz": {"mm": 0.45, "loose": 0.015, "loose_gain": 6},
             "sim": {"strands": 1500, "thick": [1.5, 10], "root": 0.4, "root_mm": [3, 26]}},
    "gathered": {"strands": 80000, "width_mm": 0.075, "tip": 0.4, "tie_color": "#0b0b0c",
                 "clumps": [{"size": 70, "strength": 0.35, "from": 0.15}, {"size": 12, "strength": 0.3, "from": 0.1}],
                 "frizz": {"mm": 0.3, "loose": 0.012, "loose_gain": 7},
                 "sim": {"thick": [0, 0]}},
}


def haircut(cid):
    """The haircut file with the family's defaults under it, and the stone tone from cast_spec.json."""
    own = D.spec(cid)
    s = dict(FAMILY.get(own["family"], FAMILY["long"]))
    if "sim" in own and "sim" in s:
        own["sim"] = {**s["sim"], **own["sim"]}
    s.update(own)
    if "stone" not in s:
        cast = json.load(open(os.path.join(HERE, "cast_spec.json")))["characters"]
        s["stone"] = cast[cid]["stone"]["hair"]
    # the cold grey of the stone clothes at the brightness cast_spec.json asks for: a warm grey reads as olive on hair
    s["stone"] = (np.array([0.96, 1.0, 1.075]) * float(np.dot(s["stone"], [0.2126, 0.7152, 0.0722]))).round(4).tolist()
    return s


# ------------------------------------------------------------------------------------------------ the head
class Head:
    """The exported head in three frames: the editor's scalp millimetres (haircut recipes), the rig's bind pose,
    and the world as posed now."""

    def __init__(self, cid, arm, body):
        self.cid, self.arm, self.body = cid, arm, body
        me = body.data
        n = len(me.vertices)
        co = np.empty(n * 3, np.float32)
        me.vertices.foreach_get("co", co)
        to_arm = mat(arm.matrix_world.inverted() @ body.matrix_world)
        self.rest = apply(to_arm, co.reshape(-1, 3).astype(float))                  # bind pose, armature space
        self.skull = self._frame()
        inv = np.linalg.inv(self.skull)
        self.mm = apply(inv, self.rest) * 1000 - ORIGIN * 1000                       # editor scalp frame, mm
        bone = arm.data.bones["head"]
        self.rest_head = mat(bone.matrix_local)
        self.posed_head = mat(arm.pose.bones["head"].matrix)
        self.world = mat(arm.matrix_world)
        tri = np.empty(len(me.loop_triangles) * 3, np.int32)
        me.calc_loop_triangles()
        tri = np.empty(len(me.loop_triangles) * 3, np.int32)
        me.loop_triangles.foreach_get("vertices", tri)
        self.tri = tri.reshape(-1, 3)
        self.posed = self._posed(n)
        self.scale = np.linalg.norm(self.skull[:3, 0])
        gi = {g.name: g.index for g in body.vertex_groups}
        self.w_head = np.zeros(n)
        hi = gi["head"]
        for v in me.vertices:
            for g in v.groups:
                if g.group == hi:
                    self.w_head[v.index] = g.weight

    def _frame(self):
        """The editor's head transform for this bind pose: the strands file whose landmarks lie on this very mesh."""
        best = (1e9, None)
        for path in sorted(glob.glob(os.path.join(DATA, self.cid + "-*.strands.bin"))):
            raw = open(path, "rb").read()
            n = np.frombuffer(raw, "<u4", 5)
            f = np.frombuffer(raw, "<f4", offset=20)
            at = np.cumsum(np.r_[0, n])
            marks = apply(GLTF, f[at[4]:at[5]].reshape(4, 3).astype(float))
            far = max(np.linalg.norm(self.rest - m, axis=1).min() for m in marks)
            if far < best[0]:
                best = (far, path, n, f, at)
        if best[1] is None or best[0] > 5e-4:
            raise RuntimeError(f"no strands fitted to this head and bind pose for {self.cid} (closest is "
                               f"{best[0] * 1000:.1f} mm off): run hair_editor.cjs for it")
        _, self.file, n, f, at = best
        M = f[at[0]:at[1]].reshape(4, 4).T.astype(float)
        self.guides = f[at[1]:at[2]].reshape(-1, D.N, 3).astype(float) * 1000 - ORIGIN * 1000
        self.fibers = f[at[2]:at[3]].reshape(-1, D.N, 3).astype(float) * 1000 - ORIGIN * 1000
        return GLTF @ M

    def _posed(self, n):
        """World positions of every vertex in the current pose (a MASK modifier would change the count)."""
        off = [m for m in self.body.modifiers if m.type != "ARMATURE" and m.show_viewport]
        for m in off:
            m.show_viewport = False
        dg = bpy.context.evaluated_depsgraph_get()
        ev = self.body.evaluated_get(dg)
        me = ev.to_mesh()
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        ev.to_mesh_clear()
        for m in off:
            m.show_viewport = True
        bpy.context.view_layer.update()
        assert len(co) == n * 3, "the body's posed mesh does not match its bind mesh"
        return apply(mat(self.body.matrix_world), co.reshape(-1, 3).astype(float))

    def mm_to_rest(self, p):
        return apply(self.skull, (p + ORIGIN * 1000) / 1000)

    def head_to_world(self, posed_head=None):
        """Bind pose (armature space) to world, for things that ride the head bone."""
        return self.world @ (self.posed_head if posed_head is None else posed_head) @ np.linalg.inv(self.rest_head)

    def mm_to_world(self, p, posed_head=None):
        return apply(self.head_to_world(posed_head), self.mm_to_rest(p))


class Skin:
    """The character's own cranium as a radius by direction about the scalp centre (mm), ears left out."""

    def __init__(self, head):
        near = np.linalg.norm(head.mm, axis=1) < 190
        ok = near[head.tri].all(1)
        tri = head.tri[ok]
        bvh = BVHTree.FromPolygons([Vector(p) for p in head.mm], tri.tolist())
        self.na, self.ne = 240, 121
        self.e0 = -1.15
        base = D.skull()
        r = np.zeros((self.ne, self.na))
        for j in range(self.ne):
            e = self.e0 + j * (math.pi / 2 - self.e0) / (self.ne - 1)
            for i in range(self.na):
                a = -math.pi + 2 * math.pi * i / self.na
                d = Vector((math.cos(e) * math.sin(a), math.sin(e), math.cos(e) * math.cos(a)))
                hit = bvh.ray_cast(Vector((0, 0, 0)) + d * 40, d)
                r[j, i] = (hit[3] + 40) if hit[0] is not None else np.nan
        az = -np.pi + np.arange(self.na) * 2 * np.pi / self.na
        el = self.e0 + np.arange(self.ne) * (np.pi / 2 - self.e0) / (self.ne - 1)
        A, E = np.meshgrid(az, el)
        dirs = np.stack([np.cos(E) * np.sin(A), np.sin(E), np.cos(E) * np.cos(A)], -1)
        mean = base.radius(dirs)
        diff = r - mean
        diff[~np.isfinite(diff)] = 0
        # the first hit can still be the ear or the mouth's inside: keep differences a head can have, fill the rest
        a = np.degrees(np.abs(A))
        bad = (np.abs(diff) > 14) | ((a > 66) & (a < 116) & (np.degrees(E) < 16) & (diff > 4))
        good = np.where(bad, 0, 1.0)
        d0, g0 = diff * good, good
        for _ in range(40):
            f = lambda x: (np.roll(x, 1, 1) + np.roll(x, -1, 1) + np.vstack([x[1:], x[-1:]]) + np.vstack([x[:1], x[:-1]]) + x) / 5  # noqa: E731
            d0, g0 = f(d0), f(g0)
            fill = d0 / np.maximum(g0, 1e-6)
            d0 = np.where(bad, fill * np.maximum(g0, 1e-6), diff * good)
            g0 = np.where(bad, g0, good)
        diff = np.where(bad, d0 / np.maximum(g0, 1e-6), diff)
        self.r = mean + diff
        self.bvh = bvh

    _at = D.Skull._at

    def radius(self, p):
        return self._at(p, self.r)


def tuck_ears(head):
    """Long hair presses the ears to the head: under it they may stand off the skull 6 mm, not 19. Moves the ear
    vertices of the body's own mesh, once (body["hair_ears_tucked"])."""
    if head.body.get("hair_ears_tucked") or head.body.data.shape_keys:
        return False
    skin, mm = Skin(head), head.mm
    r = np.linalg.norm(mm, axis=1)
    a = np.degrees(np.abs(D.angles(mm)[0]))
    i = np.where((a > 70) & (a < 125) & (mm[:, 1] > -62) & (mm[:, 1] < 35) & (r < 130))[0]
    off = r[i] - skin.radius(mm[i])
    i, off = i[off > 3], off[off > 3]
    new = mm[i] * (1 - ((off - 3) * 0.82) / r[i])[:, None]
    me = head.body.data
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    to_body = np.linalg.inv(mat(head.arm.matrix_world.inverted() @ head.body.matrix_world))
    co[i] = apply(to_body, head.mm_to_rest(new))
    me.vertices.foreach_set("co", co.ravel())
    me.update()
    head.body["hair_ears_tucked"] = True
    bpy.context.view_layer.update()
    return True


# ------------------------------------------------------------------------------------------------ colliders
class Field:
    """A signed distance grid (metres). Built from triangle soups: cavities and cloth folds narrower than `close`
    count as solid, so hair lies over a hood or collar and never drops into its folds."""

    def __init__(self, lo, hi, cell):
        self.lo, self.cell = np.array(lo, float), cell
        self.n = np.ceil((np.array(hi) - self.lo) / cell).astype(int) + 1
        self.v = np.full(tuple(self.n), 1.0)

    def axes(self):
        return [self.lo[k] + np.arange(self.n[k]) * self.cell for k in range(3)]

    def fill(self, bvh, reach=0.05, signed=False):
        """Distance to the surface at every node: a coarse pass finds the nodes worth asking about."""
        X, Y, Z = self.axes()
        st = 4
        for i in range(0, self.n[0], st):
            for j in range(0, self.n[1], st):
                for k in range(0, self.n[2], st):
                    c = Vector((X[i] + self.cell * 1.5, Y[j] + self.cell * 1.5, Z[k] + self.cell * 1.5))
                    hit = bvh.find_nearest(c, reach + self.cell * 3)
                    if hit[0] is None:
                        continue
                    for a in range(i, min(i + st, self.n[0])):
                        for b in range(j, min(j + st, self.n[1])):
                            for e in range(k, min(k + st, self.n[2])):
                                q = Vector((X[a], Y[b], Z[e]))
                                loc, nor, _, dist = bvh.find_nearest(q)
                                if signed and (q - loc).dot(nor) < 0:
                                    dist = -dist
                                if signed or dist < self.v[a, b, e]:
                                    self.v[a, b, e] = dist
        return self

    def solidify(self, close):
        """Turn unsigned distance into signed: what a ball of radius `close` cannot reach from outside is inside."""
        free = self.v > close
        seen = np.zeros_like(free)
        seen[0], seen[-1], seen[:, 0], seen[:, -1], seen[:, :, -1] = free[0], free[-1], free[:, 0], free[:, -1], free[:, :, -1]
        for _ in range(4 * max(self.n)):
            g = seen.copy()
            g[1:] |= seen[:-1]
            g[:-1] |= seen[1:]
            g[:, 1:] |= seen[:, :-1]
            g[:, :-1] |= seen[:, 1:]
            g[:, :, 1:] |= seen[:, :, :-1]
            g[:, :, :-1] |= seen[:, :, 1:]
            g &= free
            if (g == seen).all():
                break
            seen = g
        # distance from everything the ball reached, less its radius: positive outside, negative inside
        big = 9.0
        d = np.where(seen, 0.0, big)
        c = self.cell
        for _ in range(int(0.09 / c)):
            p = np.pad(d, 1, constant_values=big)
            m = d
            for ax in range(3):
                for s in (0, 2):
                    sl = [slice(1, -1)] * 3
                    sl[ax] = slice(s, s + d.shape[ax])
                    m = np.minimum(m, p[tuple(sl)] + c)
            for ax, bx in ((0, 1), (0, 2), (1, 2)):
                for s in (0, 2):
                    for t in (0, 2):
                        sl = [slice(1, -1)] * 3
                        sl[ax], sl[bx] = slice(s, s + d.shape[ax]), slice(t, t + d.shape[bx])
                        m = np.minimum(m, p[tuple(sl)] + c * 1.41)
            if (m == d).all():
                break
            d = m
        self.v = np.where(seen, self.v, np.minimum(close - d, self.v))
        return self

    def soften(self, times):
        """Blur the grid: rounds off what sticks out of a head, the ears above all."""
        v = np.clip(self.v, -0.03, 0.06)
        for _ in range(times):
            for ax in range(3):
                p = np.pad(v, [(1, 1) if k == ax else (0, 0) for k in range(3)], mode="edge")
                a, b, c = (np.take(p, np.arange(v.shape[ax]) + i, ax) for i in (0, 1, 2))
                v = (a + 2 * b + c) / 4
        self.v = v
        return self

    def sample(self, p):
        """Trilinear value and gradient at points (..., 3)."""
        q = (p - self.lo) / self.cell
        inside = ((q >= 0) & (q < self.n - 1.001)).all(-1)
        q = np.clip(q, 0, self.n - 1.001)
        i = q.astype(int)
        f = q - i
        x, y, z = i[..., 0], i[..., 1], i[..., 2]
        fx, fy, fz = f[..., 0], f[..., 1], f[..., 2]
        v = self.v
        c000, c100 = v[x, y, z], v[x + 1, y, z]
        c010, c110 = v[x, y + 1, z], v[x + 1, y + 1, z]
        c001, c101 = v[x, y, z + 1], v[x + 1, y, z + 1]
        c011, c111 = v[x, y + 1, z + 1], v[x + 1, y + 1, z + 1]
        a00, a10 = c000 + (c100 - c000) * fx, c010 + (c110 - c010) * fx
        a01, a11 = c001 + (c101 - c001) * fx, c011 + (c111 - c011) * fx
        b0, b1 = a00 + (a10 - a00) * fy, a01 + (a11 - a01) * fy
        val = b0 + (b1 - b0) * fz
        gx = ((c100 - c000) * (1 - fy) + (c110 - c010) * fy) * (1 - fz) + ((c101 - c001) * (1 - fy) + (c111 - c011) * fy) * fz
        gy = (a10 - a00) * (1 - fz) + (a11 - a01) * fz
        g = np.stack([gx, gy, b1 - b0], -1)
        g /= np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-9)
        return np.where(inside, val, 1.0), g

    def push(self, p, margin):
        """Points nearer than margin moved out along the gradient; also which were touched."""
        d, g = self.sample(p)
        need = np.clip(margin - d, 0, 0.02)             # a deep one comes out over several calls, never in one jump
        return p + g * need[..., None], need > 0


def vertex_normals(co, tri):
    nor = np.zeros_like(co)
    fn = np.cross(co[tri[:, 1]] - co[tri[:, 0]], co[tri[:, 2]] - co[tri[:, 0]])
    for k in range(3):
        np.add.at(nor, tri[:, k], fn)
    return unit(nor)


def soup(objs):
    """World-space triangles of evaluated objects."""
    dg = bpy.context.evaluated_depsgraph_get()
    V, T, at = [], [], 0
    for o in objs:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        t = np.empty(len(me.loop_triangles) * 3, np.int32)
        me.loop_triangles.foreach_get("vertices", t)
        ev.to_mesh_clear()
        V.append(apply(mat(o.matrix_world), co.reshape(-1, 3).astype(float)))
        T.append(t.reshape(-1, 3) + at)
        at += len(V[-1])
    return np.concatenate(V), np.concatenate(T)


def default_colliders(cid, body):
    skip = ("hair", "eye", "brow", "lash", "Teeth", "rig", "shoes", "trousers", "_cap")
    out = []
    for o in bpy.data.objects:
        if o.type != "MESH" or o == body or o.hide_render:
            continue
        if o.name.startswith(cid + "_") and not any(k in o.name for k in skip):
            out.append(o)
        elif o.get("cast_prop") and "phone" in o.name:
            out.append(o)
    return out


# ------------------------------------------------------------------------------------------------ falling hair
TUCKED = 5                                 # the label of hair that stays on the neck and goes into the collar


def fall_sides(spec, root, pose):
    """Which way each root's hair goes: -1 / 1 to its side of the parting, 0 straight back, and with "tuck" in the
    pose's settings the hair of the back of the head stays on the neck while the rest falls left or right of it."""
    side = D.side_of(spec, root)
    tuck = spec.get("poses", {}).get(pose or "", {}).get("tuck")
    if not tuck:
        return side
    a = np.degrees(np.abs(D.angles(root)[0])) + tuck.get("uneven", 7) * D.noise3(root, 26, 31)
    a = a + tuck.get("mixed", 7) * D.noise3(root, 5.0, 32)                  # the two lots mingle where they part
    side = np.where(side == 0, np.where(root[:, 0] > 0, 1, -1), side)
    lo, hi = np.broadcast_to(tuck["from"], 2)            # [under the ear, higher up]: the under layer stays on the neck
    start = lo + (hi - lo) * smooth(*tuck.get("over", (5, 35)), root[:, 1] + 6 * D.noise3(root, 14, 33))
    return np.where((a > start) & (root[:, 1] < tuck.get("below", 74)), TUCKED, side)


def tuck_in(head, S, spec, colliders, tuck):
    """The hair of the back of the head on a bowed neck: combed down the neck and into the collar. Each strand is
    carried by the skin below it into the pose, laid back on the surface at its own height, and kept under the garment
    it goes into ("under": parts of the names). Returns the strands and the surface they lie on."""
    n, K = len(S), S.shape[1]
    root = D.on_scalp(S[:, 0])
    rest = head.mm_to_rest(S)
    seg = np.linalg.norm(np.diff(rest, axis=1), axis=2)
    arc = np.concatenate([np.zeros((n, 1)), np.cumsum(seg, 1)], 1)
    under = [o for o in colliders if any(k in o.name for k in tuck["under"])]
    base = [o for o in colliders if o not in under]
    # carried by the skin
    box = (rest.min((0, 1)) - 0.06, rest.max((0, 1)) + 0.06)
    near = np.where(((head.rest > box[0]) & (head.rest < box[1])).all(1))[0]
    kd = kdtree.KDTree(len(near))
    for j, v in enumerate(near):
        kd.insert(head.rest[v], j)
    kd.balance()
    names = {g.index: g.name for g in head.body.vertex_groups}
    M = {}
    for g, name in names.items():
        b = head.arm.pose.bones.get(name)
        M[g] = head.world @ mat(b.matrix) @ np.linalg.inv(mat(b.bone.matrix_local)) if b else None
    vm = {}

    def carry(v):
        if v not in vm:
            A, w = np.zeros((4, 4)), 0
            for g in head.body.data.vertices[int(v)].groups:
                if M.get(g.group) is not None:
                    A, w = A + M[g.group] * g.weight, w + g.weight
            vm[v] = A / max(w, 1e-9)
        return vm[v]
    x = np.zeros_like(rest)
    H = head.head_to_world()
    for i in range(n):
        for j in range(K):
            hits = kd.find_n(rest[i, j], 6)
            w = np.array([1 / (h[2] + 0.004) ** 2 for h in hits])
            A = sum(carry(near[h[1]]) * q for h, q in zip(hits, w / w.sum()))
            on = float(smooth(0.03, 0.09, arc[i, j]))
            x[i, j] = (A * on + H * (1 - on))[:3, :3] @ rest[i, j] + (A * on + H * (1 - on))[:3, 3]
    # fanned out over the shoulders, so it fills the garment's neck opening
    b = head.arm.pose.bones["spine_05"]
    across = unit((head.world @ mat(b.matrix) @ np.linalg.inv(mat(b.bone.matrix_local)))[:3, :3] @ head.skull[:3, 0])
    fan = np.clip(root[:, 0] / 70, -1, 1) * tuck.get("fan_mm", 0) / 1000
    x = x + (fan[:, None] * smooth(0.04, 0.17, arc))[..., None] * across
    V, T = soup(base) if base else (np.zeros((0, 3)), np.zeros((0, 3), int))
    V, T = np.concatenate([head.posed, V]), np.concatenate([head.tri, T + len(head.posed)])
    lo, hi = x.min((0, 1)) - 0.05, x.max((0, 1)) + 0.05
    keep = ((V[T] > lo - 0.03).all(2) & (V[T] < hi + 0.03).all(2)).any(1)
    skin = Field(lo, hi, 0.0045).fill(BVHTree.FromPolygons([Vector(p) for p in V], T[keep].tolist()), 0.05)
    skin.solidify(0.018).soften(2)
    cloth = None
    if under:
        cv, ct = soup(under)
        cloth = BVHTree.FromPolygons([Vector(p) for p in cv], ct.tolist())
    lay = D.layer_of(spec, root)
    thick = (spec["sim"]["thick"][0] + (spec["sim"]["thick"][1] - spec["sim"]["thick"][0]) * lay)[:, None] / 1000
    want = np.minimum(thick, 0.0005 + arc * 0.45)
    r0 = x[:, 0].copy()
    room = np.full((n, K), 9.0)
    for it in range(60):
        x[:, 1:-1] += 0.35 * ((x[:, :-2] + x[:, 2:]) / 2 - x[:, 1:-1])
        x[:, 0] = r0
        for j in range(1, K):
            d = x[:, j] - x[:, j - 1]
            x[:, j] = x[:, j - 1] + d * (seg[:, j - 1] / np.maximum(np.linalg.norm(d, axis=1), 1e-9))[:, None]
        d, g = skin.sample(x)
        if cloth is not None and it in (25, 45):         # how much room the garment leaves over the skin here
            foot = x - g * np.clip(d - 0.0005, -0.03, 0.05)[..., None]
            for i in range(n):
                for j in range(1, K):
                    h = cloth.ray_cast(Vector(foot[i, j]), Vector(g[i, j]), 0.09)
                    room[i, j] = h[3] if h[0] is not None else 9.0
            tight = np.minimum(want, np.maximum(room * 0.62 - 0.002, 0.0008))
            for _ in range(3):                           # it narrows toward the collar, not at it
                tight[:, :-1] = np.minimum(tight[:, :-1], tight[:, 1:] + 0.0028)
            want = tight
        x[:, 1:] += (g * np.clip(want - d, -0.012, 0.012)[..., None])[:, 1:] * (0.8 if it < 55 else 1)
    print("HAIR tucked", head.cid, "strands", n, "under", [o.name for o in under],
          "reach the collar", round(float((room.min(1) < 1).mean()), 2))
    return x, skin


def together(X, root, side, far=0.03):
    """Hair falls in sheets: a strand that ended up elsewhere than its neighbours (caught on a collar) is left out, and
    the rest are drawn a little toward each other. Returns the strands and which to keep."""
    idx, _ = nearest(root, side, root, side, 9)
    off = np.linalg.norm(X - np.median(X[idx[:, 1:]], 1), axis=2).max(1)
    keep = off < np.maximum(far, 2.5 * np.median(off))
    for _ in range(2):
        w = keep[idx].astype(float)
        w[:, 0] += 2
        X = (X[idx] * (w / w.sum(1, keepdims=True))[..., None, None]).sum(1)
    print("HAIR left out", int((~keep).sum()), "of", len(X), "that did not follow their neighbours")
    return X, keep


def uncross(P, objs, solid, room=0.0025, passes=4):
    """Strand segments that cut through the cloth itself (a hood's rim is thinner than the field's cells): lifted out."""
    V, T = soup(objs)
    if not len(T):
        return P
    bvh = BVHTree.FromPolygons([Vector(p) for p in V], T.tolist())
    todo = np.arange(len(P))
    for it in range(passes):
        d, g = solid.sample(P[todo])
        near = np.argwhere((d[:, :-1] < 0.025) & (np.arange(P.shape[1] - 1) > 2))
        lift = np.zeros((len(todo), P.shape[1]))
        for i, j in near:
            a = Vector(P[todo[i], j])
            v = Vector(P[todo[i], j + 1]) - a
            L = v.length
            if L > 1e-6 and bvh.ray_cast(a, v / L, L)[0] is not None:
                lift[i, j] = lift[i, j + 1] = room
        hit = lift.any(1)
        n = int(hit.sum())
        if not n:
            break
        lift[:, 1:-1] = np.maximum(lift[:, 1:-1], 0.6 * np.maximum(lift[:, :-2], lift[:, 2:]))
        lift[:, :2] = 0
        P[todo] += g * lift[..., None]
        todo = todo[hit]
    print("HAIR lifted out of the cloth: passes", it + 1, "strands still crossing", n)
    return P


def drape(head, S, spec, colliders, rng, pose):
    """Let the fitted strands S (n x 24 x 3, scalp mm) fall in the current pose. The head starts upright over the
    posed body, the hair settles, then the head bows into its pose with the hair on it. Position based dynamics:
    fixed lengths, roots that keep their direction, friction and contact with head, body and clothes."""
    sim = dict(spec["sim"])
    sim.update(spec.get("poses", {}).get(pose or "", {}).get("sim", {}))
    n, K = len(S), S.shape[1]
    root = D.on_scalp(S[:, 0])
    lay = D.layer_of(spec, root) if spec["family"] == "long" else rng.random(n)
    rest = head.mm_to_rest(S)                                             # bind pose, metres
    seg = np.linalg.norm(np.diff(rest, axis=1), axis=2)
    arc = np.concatenate([np.zeros((n, 1)), np.cumsum(seg, 1)], 1)
    # where the head goes from and to
    arm = head.arm
    end = head.posed_head
    s5 = arm.pose.bones["spine_05"]
    up = mat(s5.matrix) @ np.linalg.inv(mat(s5.bone.matrix_local)) @ head.rest_head
    Rw = np.eye(4)
    start = up.copy()
    # stand it level: the scalp's own up axis (editor +y) turned to the world's
    ax = head.head_to_world(up)[:3, :3] @ head.skull[:3, 1]
    ax /= np.linalg.norm(ax)
    q = Vector(ax).rotation_difference(Vector((0, 0, 1)))
    Rw[:3, :3] = mat(q.to_matrix())
    W = head.world @ start
    piv = W[:3, 3].copy()
    W[:3, :3] = Rw[:3, :3] @ W[:3, :3]
    W[:3, 3] = piv
    start = np.linalg.inv(head.world) @ W
    qa = Matrix(start.tolist()).to_quaternion()
    qb = Matrix(end.tolist()).to_quaternion()
    ta, tb = start[:3, 3], end[:3, 3]

    face = head.head_to_world(start)[:3, :3] @ head.skull[:3, 2]
    face[2] = 0
    away = np.linalg.inv(head.world[:3, :3]) @ (np.array([0, 0, sim.get("lift", 0.24)]) - unit(face) * sim.get("behind", 0.11))
    steps = sim.get("steps", [110, 90, 110])

    def bone(st):
        """The head's path: let down from above and behind, so the hair lands over the collar, then bowed."""
        t = float(smooth(steps[0], steps[0] + steps[1], st))
        M = np.eye(4)
        M[:3, :3] = mat(qa.slerp(qb, t).to_matrix())
        M[:3, 3] = ta * (1 - t) + tb * t + away * (1 - float(smooth(10, steps[0] * 0.8, st)))
        return M

    # colliders: the skull rides the head bone, everything else stands still. Each is drawn in where the other takes
    # over (the top of the neck), so neither shows a rim for the hair to catch on; the hollow behind the ear is filled.
    ht = head.tri[(head.w_head[head.tri] > 0.45).all(1)]
    vn = vertex_normals(head.rest, ht)
    shell = head.rest - vn * (0.016 * (1 - smooth(0.5, 0.82, head.w_head)))[:, None]
    P = shell[np.unique(ht)]
    skull = Field(P.min(0) - 0.035, P.max(0) + 0.035, 0.0045)
    skull.fill(BVHTree.FromPolygons([Vector(p) for p in shell], ht.tolist()), 0.034, signed=True).solidify(0.02).soften(3)
    V, T = soup(colliders) if colliders else (np.zeros((0, 3)), np.zeros((0, 3), int))
    # the whole posed body, its head drawn in a little: the neck stays a closed tube, and the skull field above, which
    # moves with the bone, is the one the hair feels on the head itself
    sunk = head.posed - vertex_normals(head.posed, head.tri) * (0.014 * smooth(0.78, 0.98, head.w_head))[:, None]
    V = np.concatenate([sunk, V])
    T = np.concatenate([head.tri, T + len(sunk)])
    H0 = head.mm_to_world(np.zeros((1, 3)))[0]
    R = arc[:, -1].max() + 0.12
    lo = np.minimum(H0, apply(head.world, start[None, :3, 3])[0]) - [0.32, 0.36, min(R, 0.62)]
    hi = np.maximum(H0, apply(head.world, start[None, :3, 3])[0]) + [0.32, 0.36, 0.16]
    keep = ((V[T] > lo - 0.03).all(2) & (V[T] < hi + 0.03).all(2)).any(1)
    # the bottom must be closed for the solid test: hair never gets there
    solid = Field(lo, hi, 0.006).fill(BVHTree.FromPolygons([Vector(p) for p in V], T[keep].tolist()), 0.04)
    solid.solidify(sim.get("close", 0.03))

    thick = (sim["thick"][0] + (sim["thick"][1] - sim["thick"][0]) * lay)[:, None] / 1000
    margin = np.minimum(thick, 0.0005 + arc * 0.45)
    # hair at the front keeps the way it is brushed for longer than the rest, or it would drop over the face
    a = np.degrees(np.abs(D.angles(root)[0]))
    front = (1 - smooth(35, 75, a)) * smooth(0, 40, root[:, 1])
    reach = sim["root_mm"][1] + (sim.get("front_mm", 170) - sim["root_mm"][1]) * front
    k_root = (sim["root"] + 0.2 * front)[:, None] * (1 - smooth(0.12, 1, arc * 1000 / reach[:, None]))
    k_body = sim.get("hold", 0.0) * (1 - smooth(0.02, 0.3, arc))
    k = np.clip(k_root + k_body, 0, 1)
    k[:, 0] = 1
    # hair is kept out of the eyes: in front of the face it stays this far (mm) to its own side of the middle
    clear_mm = sim.get("face_mm", 0)
    to_mm, from_mm = np.linalg.inv(head.skull), head.skull
    way = np.where(D.side_of(spec, root) == 0, np.sign(root[:, 0]), D.side_of(spec, root))[:, None]

    def off_face(y, share):
        """y (n x k x 3, bind space): moved sideways where it hangs in front of the face."""
        if not clear_mm:
            return y
        q = apply(to_mm, y) * 1000 - ORIGIN * 1000
        down = smooth(38, 8, q[..., 1])                         # from the hairline down to the brows
        want = clear_mm * down * smooth(35, 62, q[..., 2])
        lack = np.maximum(want - q[..., 0] * way, 0)
        q[..., 0] += np.minimum(lack, 25) * way * share
        return apply(from_mm, (q + ORIGIN * 1000) / 1000)

    g = np.array([0, 0, -9.8])
    dt = 1 / 60
    M0 = head.head_to_world(bone(0))
    x = apply(M0, rest)
    prev = x.copy()
    curv = np.zeros_like(rest)
    curv[:, 1:-1] = rest[:, 1:-1] - (rest[:, :-2] + rest[:, 2:]) / 2
    bend = sim.get("bend", 0.12)
    mean = None
    wind = np.array(sim.get("lean", [0, 0, 0]), float)
    for st in range(sum(steps)):
        M = head.head_to_world(bone(st))
        Mi = np.linalg.inv(M)
        target = apply(M, rest)
        damp = 0.93 if st < steps[0] + steps[1] else 0.88
        new = x + (x - prev) * damp + (g + wind) * dt * dt
        prev = x
        x = new
        rc = curv @ M[:3, :3].T
        for it in range(4):
            x = x + (target - x) * (k / (1.0 if it == 0 else 2.0))[..., None]
            x[:, 0] = target[:, 0]
            mid = (x[:, :-2] + x[:, 2:]) / 2 + rc[:, 1:-1]
            x[:, 1:-1] += bend * (mid - x[:, 1:-1])
            for j in range(1, K):
                d = x[:, j] - x[:, j - 1]
                x[:, j] = x[:, j - 1] + d * (seg[:, j - 1] / np.maximum(np.linalg.norm(d, axis=1), 1e-9))[:, None]
            y = off_face(apply(Mi, x[:, 1:]), 0.25)
            y, a = skull.push(y, margin[:, 1:])
            x[:, 1:] = apply(M, y)
            y, b = solid.push(x[:, 1:], margin[:, 1:])
            x[:, 1:] = y
            touch = a | b
        # friction: what touches gives up most of its slide
        fr = np.where(b, sim.get("friction_body", 0.9), sim.get("friction", 0.55))[..., None]
        # contact with the head moves with the head
        carry = apply(M @ np.linalg.inv(head.head_to_world(bone(st - 1))), prev[:, 1:])
        still = np.where(a[..., None], carry, prev[:, 1:])
        moved = x[:, 1:] - still
        x[:, 1:] -= np.where(touch[..., None], moved * fr * 0.6, 0)
        prev[:, 1:] = np.where(touch[..., None], prev[:, 1:] + (x[:, 1:] - prev[:, 1:]) * fr, prev[:, 1:])
        if st >= sum(steps) - 30:
            mean = x / 30 if mean is None else mean + x / 30
    speed = np.linalg.norm(x - prev, axis=2)
    x = mean
    M = head.head_to_world(bone(1e6))
    Mi = np.linalg.inv(M)
    for it in range(12):                                # lengths back, nothing inside anything
        for j in range(1, K):
            d = x[:, j] - x[:, j - 1]
            x[:, j] = x[:, j - 1] + d * (seg[:, j - 1] / np.maximum(np.linalg.norm(d, axis=1), 1e-9))[:, None]
        x[:, 1:] = apply(M, skull.push(off_face(apply(Mi, x[:, 1:]), 0.5), margin[:, 1:])[0])
        x[:, 1:] = solid.push(x[:, 1:], margin[:, 1:])[0]
        x[:, 1:-1] += 0.15 * ((x[:, :-2] + x[:, 2:]) / 2 - x[:, 1:-1])
    stretch = np.linalg.norm(np.diff(x, axis=1), axis=2) / np.maximum(seg, 1e-9)
    print("HAIR drape", head.cid, "strands", n, "mm/step median, 99%", (np.percentile(speed, [50, 99]) * 1000).round(2),
          "stretch median, 99%, max", np.percentile(stretch, [50, 99, 100]).round(3))
    return x, skull, solid, stretch.max(1) < 1.3


# ------------------------------------------------------------------------------------------------ full density
def scalp_faces(head, line, skin):
    """Triangles of the character's own scalp that may carry hair, and how far each vertex is inside the hairline."""
    mm = head.mm
    r = np.linalg.norm(mm, axis=1)
    near = np.where((r < 175) & (mm[:, 1] > -120))[0]
    edge = np.full(len(mm), -99.0)
    edge[near] = line.edge(mm[near])
    off = np.full(len(mm), 99.0)
    off[near] = r[near] - skin.radius(mm[near])
    ok = (edge > -16) & (np.abs(off) < 3.2)
    f = head.tri[ok[head.tri].all(1)]
    a, b, c = mm[f[:, 0]], mm[f[:, 1]], mm[f[:, 2]]
    nor = np.cross(b - a, c - a)
    out = np.sum(unit(nor) * unit(a), 1) > 0.3
    return f[out], edge


def band(spec, p):
    """Width in mm over which the hair thickens from the hairline inward: by azimuth, front to nape."""
    e = spec.get("edge", {})
    a, _ = D.angles(p)
    return np.interp(np.degrees(np.abs(a)), [0, 45, 70, 100, 135, 180],
                     e.get("band", [9, 12, 7, 6, 12, 15]))


def roots(head, spec, faces, line, count, rng):
    """Follicles: uniform over the skin's area, thinned toward the hairline with a natural, uneven edge."""
    mm = head.mm
    a, b, c = mm[faces[:, 0]], mm[faces[:, 1]], mm[faces[:, 2]]
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    got, have = [], 0
    while have < count:
        m = int(count * 1.6)
        i = rng.choice(len(faces), m, p=area / area.sum())
        r1, r2 = np.sqrt(rng.random(m)), rng.random(m)
        w = np.stack([1 - r1, r1 * (1 - r2), r1 * r2], 1)
        p = (mm[faces[i]] * w[..., None]).sum(1)
        rag = np.interp(np.degrees(np.abs(D.angles(p)[0])), [0, 45, 70, 100, 135, 180],
                        spec.get("edge", {}).get("ragged", [1] * 6))        # how uneven the line is, front to nape
        e = line.edge(p) + rag * (1.6 * D.noise3(p, 14, 3) + 1.1 * D.noise3(p, 5, 4))
        dens = 0.06 + 0.94 * smooth(-1.0, band(spec, p), e)
        dens = np.where(e < -1.0, 0, dens)
        if "thin" in spec:
            for t in spec["thin"]:                  # e.g. a crown or temples that have thinned with age
                dens = dens * (1 - t["amount"] * np.exp(-np.sum(((p - np.array(t["at"])) / np.array(t["size"])) ** 2, 1)))
        ok = rng.random(m) < dens
        got.append((i[ok], w[ok], p[ok], e[ok]))
        have += ok.sum()
    i, w, p, e = (np.concatenate(x)[:count] for x in zip(*got))
    return faces[i], w, p, e


def nearest(src, side_src, dst, side_dst, k):
    """k nearest source roots on the same side of the parting for each new root: indices and weights."""
    idx = np.zeros((len(dst), k), int)
    dist = np.zeros((len(dst), k))
    for s in np.unique(side_dst):
        want = np.where(side_dst == s)[0]
        use = np.where((side_src == s) | (side_src == 0) | (s == 0))[0]
        t = kdtree.KDTree(len(use))
        for j, u in enumerate(use):
            t.insert(src[u], j)
        t.balance()
        for i in want:
            h = t.find_n(dst[i], k)
            for m, (_, j, d) in enumerate(h):
                idx[i, m], dist[i, m] = use[j], d
    w = 1 / (dist + 1.2) ** 2
    return idx, w / w.sum(1, keepdims=True)


def cut(P, f):
    """Shorten each polyline to the fraction f of its length (evenly parametrised points)."""
    n, K, _ = P.shape
    t = np.linspace(0, 1, K)[None] * f[:, None] * (K - 1)
    i = np.minimum(t.astype(int), K - 2)
    u = (t - i)[..., None]
    r = np.arange(n)[:, None]
    return P[r, i] * (1 - u) + P[r, i + 1] * u


def clump(P, root, side, size, strength, start, rng, shape=1.3):
    """Gather strands into locks: each follows the strand at its lock's centre more and more toward the tip."""
    n, K, _ = P.shape
    m = max(4, int(n / size))
    cen = rng.choice(n, m, replace=False)
    idx, _ = nearest(root[cen], side[cen], root, side, 1)
    c = cen[idx[:, 0]]
    t = np.linspace(0, 1, K)[None]
    amt = strength * (0.55 + 0.9 * rng.random(m))[idx[:, 0]][:, None]
    if size > 100:                                      # hair lying on the neck closes over it: no gap between big locks
        amt = np.where((side == TUCKED)[:, None], amt * 0.15, amt)
    amt = amt * smooth(2, 16, np.linalg.norm(np.diff(P, axis=1), axis=2).sum(1))[:, None]    # stubble does not lock
    k = np.clip(amt * np.clip((t - start) / (1 - start), 0, 1) ** shape, 0, 0.92)[..., None]
    return P + (P[c] - P) * k, idx[:, 0]


def grow(head, spec, pose, colliders, count, rng):
    """Every strand of the head, world space, m x K x 3, with the per-strand values the shader reads."""
    line = D.Hairline(spec)
    skin = Skin(head)
    faces, edge = scalp_faces(head, line, skin)
    if not len(faces):
        raise RuntimeError("no scalp found for " + head.cid)
    count = int(count or spec["strands"])
    f, w, p, e = roots(head, spec, faces, line, count, rng)
    side_c = D.side_of(spec, p)
    inner = smooth(-1.0, 1.0, e / band(spec, p))
    world_root = (head.posed[f] * w[..., None]).sum(1)
    fam = spec["family"]
    skull = solid = None
    if fam == "short":
        S = head.fibers
        s_root = D.on_scalp(S[:, 0])
        side_s = D.side_of(spec, s_root)
        idx, wt = nearest(s_root, side_s, D.on_scalp(p), side_c, 3)
        K = spec.get("points", 9)
        take = np.linspace(0, D.N - 1, K)
        i0 = np.minimum(take.astype(int), D.N - 2)
        S = S[:, i0] * (1 - (take - i0))[None, :, None] + S[:, i0 + 1] * (take - i0)[None, :, None]
        hs = D.height(S)
        O = (S - S[:, :1])
        P = (O[idx] * wt[..., None, None]).sum(1) + p[:, None]
        h = (hs[idx] * wt[..., None]).sum(1)
        frac = spec.get("edge", {}).get("short", 0.4)
        keep = (frac + (1 - frac) * inner) * (1 + spec.get("length_vary", 0.07) * rng.normal(0, 1, count))
        P = cut(P, np.clip(keep, 0.15, 1))
        h = cut(h[..., None], np.clip(keep, 0.15, 1))[..., 0]
        root_h = np.linalg.norm(p, axis=1) - skin.radius(p)
        P, gid = style(P, D.on_scalp(p), side_c, spec, rng, mm=True)
        # lay the strands back on this character's own skull at the designed height
        relief = 1 + 0.2 * rng.normal(0, 1, count) + 0.3 * D.noise3(p, 13, 12) + 0.25 * D.noise3(p, 6, 13)
        h = np.maximum(h * np.maximum(relief, 0.3)[:, None], 0.25 * smooth(0, 0.3, np.linspace(0, 1, K)))
        R = skin.radius(P) + h
        fly = spec["_fly"]
        P2 = unit(P) * R[..., None]
        P = np.where(fly[:, None, None], P, P2)
        P += (p[:, None] - P[:, :1]) * (1 - smooth(0, 0.4, np.linspace(0, 1, K)))[None, :, None]
        X = head.mm_to_world(P)
        X += (world_root - X[:, 0])[:, None] * (1 - smooth(0, 0.6, np.linspace(0, 1, K)))[None, :, None]
    elif fam == "gathered":
        X, gid, tie = gather(head, spec, p, e, inner, side_c, skin, colliders, rng)
        spec["_tie"] = tie
    else:
        m = int(spec["sim"].get("strands", 1500))
        pick = np.linspace(0, len(head.fibers) - 1, m).astype(int)
        S = head.fibers[pick]
        s_root = D.on_scalp(S[:, 0])
        side_s, side_c = fall_sides(spec, s_root, pose), fall_sides(spec, D.on_scalp(p), pose)
        tuck = side_s == TUCKED
        X = np.zeros_like(S)
        X[~tuck], skull, solid, ok_ = drape(head, S[~tuck], spec, colliders, rng, pose)
        ok = np.ones(m, bool)
        ok[~tuck] = ok_                                      # a strand still caught on something is left out
        neck = None
        if tuck.any():
            X[tuck], neck = tuck_in(head, S[tuck], spec, colliders, spec["poses"][pose]["tuck"])
        X, s_root, side_s = X[ok], s_root[ok], side_s[ok]
        X, keep = together(X, s_root, side_s)
        X, s_root, side_s = X[keep], s_root[keep], side_s[keep]
        fr = side_s != TUCKED
        if colliders and fr.any():                           # over the cloth's edges here, so whole locks go over them
            X[fr] = uncross(X[fr], colliders, solid, 0.003, 12)
            X[fr], _ = together(X[fr], s_root[fr], side_s[fr], 9)
        idx, wt = nearest(s_root, side_s, D.on_scalp(p), side_c, 4)
        P = ((X - X[:, :1])[idx] * wt[..., None, None]).sum(1) + world_root[:, None]
        frac = spec.get("edge", {}).get("short", 0.3)
        keep = frac + (1 - frac) * smooth(0, 1, inner + 0.25 * rng.random(count))
        tips = 1 - spec.get("tips", 0.12) * rng.random(count) ** 2.2
        P = cut(P, np.clip(keep * tips, 0.08, 1))
        P, gid = style(P * 1000, D.on_scalp(p), side_c, spec, rng)
        if "wave" in spec:
            P = wave_on(P, p, spec["wave"], head)
        P = P / 1000
        # nothing through skin or cloth
        Mi = np.linalg.inv(head.head_to_world())
        M = head.head_to_world()
        ramp = 0.0006 * smooth(0, 0.2, np.linspace(0, 1, P.shape[1]))[None]
        # hair over a hem or a hood's rim needs more room than one point's: the strand is straight between its points
        over = {**spec["sim"], **spec.get("poses", {}).get(pose or "", {}).get("sim", {})}.get("over_mm", 1.2) / 1000
        for _ in range(2):
            y, _ = skull.push(apply(Mi, P[:, 1:]), np.broadcast_to(ramp[:, 1:], P[:, 1:].shape[:2]))
            P[:, 1:] = apply(M, y)
            free = side_c != TUCKED
            y, _ = solid.push(P[free, 1:], np.full((int(free.sum()), P.shape[1] - 1), over))
            P[free, 1:] = y
            if neck is not None:
                P[~free, 1:] = neck.push(P[~free, 1:], np.full((int((~free).sum()), P.shape[1] - 1), 0.0006))[0]
        if colliders:
            P[free] = uncross(P[free], colliders, solid, 0.002, 3)
        X = P
    seg = np.linalg.norm(np.diff(X, axis=1), axis=2)
    ok = seg.max(1) < np.maximum(4.5 * np.median(seg, 1), 0.012 if fam == "short" else 0.032)                  # nothing shoots off through the air
    if not ok.all():
        print("HAIR dropped", int((~ok).sum()), "strands with a jump in them")
        X, inner, gid = X[ok], inner[ok], gid[ok]
    vals = {"edge": inner, "lock": (gid * 0.61803) % 1.0}
    return X, vals, faces, edge


def wave_on(P, root, W, head):
    """The wave of the haircut put back on hair that has fallen straight: side to side and a little in and out,
    building down the length; neighbours keep in step, so it reads as locks."""
    q = D.on_scalp(root)
    seg = np.linalg.norm(np.diff(P, axis=1), axis=2)
    arc = np.concatenate([np.zeros((len(P), 1)), np.cumsum(seg, 1)], 1)
    ph = 3.0 * D.noise3(q, W.get("patch", 85), 5) + np.sign(q[:, 0]) * 0.8 + 0.7 * D.noise3(q, 22, 6)
    amp = W["amplitude"] * smooth(W["from"], W["from"] + 110, arc) * (1 + 0.3 * D.noise3(q, 40, 8))[:, None]
    u = 2 * np.pi * arc / W["length"] + ph[:, None]
    T = unit(np.gradient(P, axis=1))
    out = P - head.mm_to_world(np.zeros((1, 3)))[0] * 1000
    out[..., 2] = 0
    A = unit(np.cross(T, unit(out)))
    B = np.cross(A, T)
    return P + A * (amp * np.sin(u))[..., None] + B * (amp * 0.45 * np.cos(u))[..., None]


TIED = 13                                  # points of a gathered strand from its root to the tie


def gather(head, spec, p, e, inner, side, skin, colliders, rng):
    """Hair drawn back to a tie: laid on this skull along the fitted strands, then a ponytail that hangs from the tie
    under gravity, or a bun that rides with the head. World space, m x K x 3."""
    m = len(p)
    S = head.fibers
    s_root = D.on_scalp(S[:, 0])
    idx, wt = nearest(s_root, D.side_of(spec, s_root), D.on_scalp(p), side, 3)
    A = S[:, :TIED]
    hs = D.height(A)
    P = (A[idx] * wt[..., None, None]).sum(1)
    h = (hs[idx] * wt[..., None]).sum(1)
    P += (p - P[:, 0])[:, None] * (1 - smooth(0, 0.5, np.linspace(0, 1, TIED)))[None, :, None]
    P, gid = style(P, D.on_scalp(p), side, spec, rng)
    # the tie, where the fitted strands meet
    c = np.median(A[:, -1], 0)
    lift = c - np.array(spec["tie"]["at"], float)
    s2 = dict(spec, tie=dict(spec["tie"], at=c.tolist()))
    print("HAIR tie", head.cid, "fitted", c.round(1), "moved", lift.round(1), "mm")
    t = np.linspace(0, 1, TIED)[None]
    lay = 0.35 + (np.maximum(h, 0) + 0.25) * (1 + 0.3 * rng.normal(0, 1, m))[:, None] * smooth(0, 0.25, t) * (1 + 0.22 * D.noise3(p, 16, 12))[:, None]
    on = unit(P) * (skin.radius(P) + np.maximum(lay, 0.3 * smooth(0, 0.1, t)))[..., None]
    near = smooth(26, 60, np.linalg.norm(P - c, axis=2))[..., None]          # free of the skull close to the tie
    P = on * near + P * (1 - near)
    o = P[:, -2] - c
    ang = np.arctan2(o[:, 1], o[:, 0]) + rng.normal(0, 0.2, m)
    rr = np.sqrt(rng.random(m))
    disc = np.stack([np.cos(ang) * rr, np.sin(ang) * rr], 1)
    R = spec["tie"]["radius"]
    hold = c + np.concatenate([disc * R, np.zeros((m, 1))], 1)
    P += (hold - P[:, -1])[:, None] * smooth(0.55, 1, t)[..., None]
    P[:, 0] = p
    # shorter, finer hair at the hairline that does not reach the tie
    baby = (inner < 0.55) & (rng.random(m) < spec.get("edge", {}).get("baby", 0.35))
    body = head.mm_to_world(P)
    if spec["tie"]["kind"] == "bun":
        F = D.bun_paths(s2, hold, rng, 44)
        free = head.mm_to_world(F)
    else:
        free = hang(head, s2, disc, colliders, rng)
    X = np.concatenate([body, free], 1)
    f = np.where(baby, rng.uniform(0.1, 0.3, m), 1.0)
    if baby.any():
        X[baby] = cut(X[baby], f[baby])
    return X, gid, c


def hang(head, spec, disc, colliders, rng):
    """The free length of a ponytail: its middle line falls as one heavy strand, the bundle is built round it."""
    n = 18
    line = head.mm_to_world(D.tail_line(spec, n))
    V, T = soup(colliders) if colliders else (np.zeros((0, 3)), np.zeros((0, 3), int))
    V = np.concatenate([head.posed, V])
    T = np.concatenate([head.tri, T + len(head.posed)])
    lo, hi = line.min(0) - 0.13, line.max(0) + 0.13
    keep = ((V[T] > lo - 0.03).all(2) & (V[T] < hi + 0.03).all(2)).any(1)
    fld = Field(lo, hi, 0.006).fill(BVHTree.FromPolygons([Vector(q) for q in V], T[keep].tolist()), 0.05)
    fld.solidify(0.02)
    seg = np.linalg.norm(np.diff(line, axis=0), axis=1)
    R = spec["tie"]["radius"] / 1000
    u = np.linspace(0, 1, n)
    fat = R * (1 + spec["tail"]["swell"] * smooth(0, 0.3, u)) * (1 - spec["tail"].get("tip", 0.5) * smooth(0.45, 1, u)) * 0.8
    fat[:4] *= [0, 0.2, 0.5, 0.8]
    x, prev, rest = line.copy(), line.copy(), line.copy()
    for st in range(260):
        new = x + (x - prev) * 0.93 + np.array([0, 0, -9.8]) / 3600
        prev, x = x, new
        for _ in range(6):
            x[:2] = rest[:2]
            x[2:4] += (rest[2:4] - x[2:4]) * np.array([[0.4], [0.12]])       # the band holds the first stretch out
            x[1:-1] += 0.2 * ((x[:-2] + x[2:]) / 2 - x[1:-1])
            for j in range(1, n):
                d = x[j] - x[j - 1]
                x[j] = x[j - 1] + d * seg[j - 1] / max(np.linalg.norm(d), 1e-9)
            y, hit = fld.push(x[2:], fat[2:])
            x[2:] = y
        prev[2:][hit] += (x[2:][hit] - prev[2:][hit]) * 0.7
    x_axis = head.head_to_world()[:3, :3] @ head.skull[:3, 0]
    s = dict(spec, tie=dict(spec["tie"], radius=R))
    X = D.bundle(s, x, x_axis, disc, rng)[:, 1:]
    return fld.push(X, np.full(X.shape[:2], 0.001))[0]


def tie_object(head, spec, c):
    """The band: a plain ring round the hair at the tie."""
    R, r = (spec["tie"]["radius"] + 1.6) / 1000, 0.0021
    axis = D.tail_line(dict(spec, tie=dict(spec["tie"], at=c.tolist())), 18)
    a = unit(axis[1] - axis[0])
    x = np.array([1.0, 0, 0])
    y = np.cross(a, x)
    V, F, n, k = [], [], 40, 10
    for i in range(n):
        u = 2 * math.pi * i / n
        for j in range(k):
            v = 2 * math.pi * j / k
            w = R + r * math.cos(v)
            V.append((c + 1000 * (x * math.cos(u) * w + y * math.sin(u) * w * 0.86 + a * (r * 1.9 * math.sin(v) + 0.002))))
            F.append((i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j))
    me = bpy.data.meshes.new(head.cid + "_hair_tie")
    me.from_pydata([tuple(q) for q in head.mm_to_world(np.array(V))], [], F)
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    m = bpy.data.materials.new(head.cid + " hair tie")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(spec["tie_color"]), 1)
    b.inputs["Roughness"].default_value = 0.8
    me.materials.append(m)
    ob = bpy.data.objects.new(head.cid + "_hair_tie", me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def style(P, root, side, spec, rng, mm=True):
    """Locks, small strand differences and a few loose hairs (P in mm)."""
    n, K, _ = P.shape
    t = np.linspace(0, 1, K)
    seg = np.linalg.norm(np.diff(P, axis=1), axis=2)
    L = seg.sum(1)
    gid = np.zeros(n, int)
    for c in spec.get("clumps", []):
        P, g = clump(P, root, side, c["size"], c["strength"], c.get("from", 0.1), rng, c.get("shape", 1.3))
        gid = g if c is spec["clumps"][0] else gid
    F = spec.get("frizz", {})
    T = unit(np.gradient(P, axis=1))
    A = unit(np.cross(T, unit(root)[:, None] + 1e-4))
    B = np.cross(A, T)
    amp = F.get("mm", 0.5) * np.minimum(1, L / 60)
    u1, u2 = rng.uniform(0, 6.28, (2, n, 1))
    f1, f2 = rng.uniform(0.5, 1.2, (n, 1)), rng.uniform(1.2, 2.6, (n, 1)) * np.minimum(1.8, 0.6 + L / 160)[:, None]
    f2 = np.minimum(f2, (K - 1) / 5)
    env = smooth(0, 0.35, t)[None] * (0.6 + 0.6 * t[None])
    da = (np.sin(f1 * 6.28 * t + u1) - np.sin(u1) + 0.35 * np.sin(f2 * 6.28 * t + u2)) * env
    db = (np.sin(f1 * 5.5 * t + u2) - np.sin(u2)) * env
    fly = rng.random(n) < F.get("loose", 0.012)
    amp = np.where(fly, amp * F.get("loose_gain", 5), amp * rng.uniform(0.4, 1.4, n))[:, None]
    P = P + A * (da * amp)[..., None] + B * (np.abs(db) * amp * np.where(fly, 1.1, 0.4)[:, None])[..., None]
    spec["_fly"] = fly
    return P, gid


# ------------------------------------------------------------------------------------------------ materials
def _look_switch(nt, name):
    v = nt.nodes.new("ShaderNodeValue")
    v.name = v.label = "cast_look"
    return v


def strand_material(name, spec, stone):
    """Hair: the hair shader in the hair's colour, or the stone tone, by the node "cast_look" (0 editor, 1 stone).
    Colour varies a little strand to strand and lock to lock, never as pale streaks."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, Lk = nt.nodes.new, nt.links.new
    out = N("ShaderNodeOutputMaterial")
    info = N("ShaderNodeHairInfo")
    look = _look_switch(nt, name)

    def math_(op, a, b=None, clamp=False):
        n = N("ShaderNodeMath")
        n.operation, n.use_clamp = op, clamp
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                Lk(v, n.inputs[i])
        return n.outputs[0]

    lock = N("ShaderNodeAttribute")
    lock.attribute_name = "lock"
    lock.attribute_type = "GEOMETRY"
    v = spec.get("vary", 0.22)
    val = math_("ADD", 1 - v, math_("MULTIPLY", info.outputs["Random"], v * 0.8))
    val = math_("ADD", val, math_("MULTIPLY", lock.outputs["Fac"], v * 1.2))
    # light going from strand to strand lifts and warms the colour: start a little darker and greyer than the swatch
    def pigment(c):
        c = srgb(c) * spec.get("depth", 0.62)
        return c + (c.mean() - c) * spec.get("ash", 0.22)
    base = pigment(spec["color"])
    col = N("ShaderNodeRGB")
    col.outputs[0].default_value = (*base, 1)
    src = col.outputs[0]
    if "grey" in spec:                                   # pepper and salt: whole strands, not streaks
        G = spec["grey"]
        r2 = N("ShaderNodeTexWhiteNoise")
        r2.noise_dimensions = "1D"
        Lk(math_("MULTIPLY", info.outputs["Random"], 91.7), r2.inputs["W"])
        ramp = N("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = "CONSTANT"
        el = ramp.color_ramp.elements
        el[0].position, el[0].color = 0, (*pigment(G["dark"]), 1)
        el[1].position, el[1].color = G["dark_share"], (*base, 1)
        e = el.new(1 - G["light_share"])
        e.color = (*pigment(G["light"]), 1)
        Lk(r2.outputs["Value"], ramp.inputs["Fac"])
        src = ramp.outputs["Color"]
    mul = N("ShaderNodeVectorMath")
    mul.operation = "SCALE"
    Lk(src, mul.inputs[0])
    Lk(val, mul.inputs["Scale"])
    h = N("ShaderNodeBsdfHairPrincipled")
    h.parametrization = "COLOR"
    Lk(mul.outputs[0], h.inputs["Color"])
    h.inputs["Roughness"].default_value = spec.get("roughness", 0.24)
    h.inputs["Radial Roughness"].default_value = spec.get("radial", 0.45)
    h.inputs["Coat"].default_value = 0.0
    h.inputs["Random Roughness"].default_value = 0.15
    p = N("ShaderNodeBsdfPrincipled")
    s = N("ShaderNodeVectorMath")
    s.operation = "SCALE"
    s.inputs[0].default_value = tuple(stone)
    Lk(math_("ADD", 0.86, math_("MULTIPLY", val, 0.16)), s.inputs["Scale"])
    Lk(s.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.6
    p.inputs["Specular IOR Level"].default_value = 0.25
    mix = N("ShaderNodeMixShader")
    Lk(look.outputs[0], mix.inputs[0])
    Lk(h.outputs[0], mix.inputs[1])
    Lk(p.outputs[0], mix.inputs[2])
    Lk(mix.outputs[0], out.inputs["Surface"])
    m["cast_kind"] = "hair"
    return m


def scalp_material(name, spec, stone):
    """The tint on the skin under the hair: hair colour let down with skin, opacity from the density attribute."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    look = _look_switch(nt, name)
    c = nt.nodes.new("ShaderNodeMix")
    c.data_type = "RGBA"
    nt.links.new(look.outputs[0], c.inputs[0])
    c.inputs[6].default_value = (*(srgb(spec["color"]) * spec.get("scalp", {}).get("tone", 0.9)), 1)
    c.inputs[7].default_value = (*(np.array(stone) * 0.9), 1)
    nt.links.new(c.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.75
    p.inputs["Specular IOR Level"].default_value = 0.15
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_name = "scalp"
    nt.links.new(a.outputs["Fac"], p.inputs["Alpha"])
    m["cast_kind"] = "hair"
    return m


def stubble(head, spec, rng):
    """A day or two of beard: hairs of about a millimetre on the lip, cheeks, chin and jaw, thin at every edge and
    leaving the lips bare. "stubble" in the haircut file: mm, count, mouth_y (height of the mouth line, scalp mm)."""
    s = spec["stubble"]
    mm = head.mm
    my = s["mouth_y"]
    a, _ = D.angles(mm)
    a = np.degrees(np.abs(a))
    ok = (a < 88) & (mm[:, 1] < my + 70) & (mm[:, 1] > my - 75) & (mm[:, 2] > 5) & (head.w_head > 0.2)
    nv = vertex_normals(mm, head.tri)
    f = head.tri[ok[head.tri].all(1)]
    e1, e2, e3 = mm[f[:, 0]], mm[f[:, 1]], mm[f[:, 2]]
    cr = np.cross(e2 - e1, e3 - e1)
    keep = (unit(cr) * unit(e1 + e2 + e3 - np.array([0, 3.0 * my, 60.0]))).sum(1) > 0.1       # not the inside of the mouth
    f, area = f[keep], np.linalg.norm(cr[keep], axis=1)
    m = int(s.get("count", 9000)) * 5
    i = rng.choice(len(f), m, p=area / area.sum())
    r1, r2 = np.sqrt(rng.random(m)), rng.random(m)
    w = np.stack([1 - r1, r1 * (1 - r2), r1 * r2], 1)
    q = (mm[f[i]] * w[..., None]).sum(1)
    a = np.degrees(np.abs(D.angles(q)[0]))
    y = q[:, 1] - my + 2.5 * D.noise3(q, 9, 51)
    top = np.interp(a, [0, 6, 16, 26, 34, 46, 60, 72, 82], [17, 16, 14, 9, 12, 20, 38, 56, 64])
    low = np.interp(a, [0, 30, 50, 65, 78, 88], [-52, -48, -36, -18, 2, 25])
    dens = smooth(0, 11, top - y) * smooth(0, 16, y - low)
    dens = dens * (1 - 0.45 * np.exp(-((a - 42) / 14) ** 2 - ((y - 4) / 16) ** 2))            # thinner on the cheek
    lips = ((np.abs(q[:, 0]) / 29) ** 2 + ((q[:, 1] - my) / np.where(q[:, 1] > my, 12.0, 14.5)) ** 2)
    dens = dens * smooth(0.95, 1.25, lips) * (0.75 + 0.5 * D.noise3(q, 22, 52))
    k = np.where(rng.random(m) < dens)[0][:int(s.get("count", 9000))]
    f, w, q, dens = f[i[k]], w[k], q[k], dens[k]
    n = len(k)
    P = (head.posed[f] * w[..., None]).sum(1)
    N = unit((vertex_normals(head.posed, head.tri)[f] * w[..., None]).sum(1))
    down = np.tile(np.array([0, -1.0, 0]), (n, 1)) + rng.normal(0, 0.45, (n, 3)) + np.array([0, 0, -0.25])
    d = down @ (head.head_to_world()[:3, :3] @ head.skull[:3, :3]).T
    d = unit(d - N * (d * N).sum(1, keepdims=True))
    L = (s.get("mm", 1.0) * rng.uniform(0.45, 1.25, n) * (0.55 + 0.45 * dens) / 1000)[:, None]
    X = np.stack([P - N * 0.0001, P + (d * 0.45 + N * 0.42) * L * 0.55, P + (d * 0.92 + N * 0.55) * L], 1)
    R = strand_radius(n, 3, s.get("width_mm", 0.06), np.ones(n), rng, 0.6)
    own = {**spec, **{k_: s[k_] for k_ in ("color", "grey") if k_ in s}}
    ob = curves_object(head.cid + "_hair_stubble", X, R, {"lock": rng.random(n), "edge": np.ones(n)},
                       strand_material(head.cid + " hair stubble", own, spec["stone"]))
    on_head_bone(ob, head.arm)
    print("HAIR stubble", head.cid, n)
    return ob


def set_look(cid, look):
    """Switch a built character's hair between "editor" and "stone"."""
    for o in bpy.data.objects:
        if o.name.startswith(cid + "_hair") and getattr(o.data, "materials", None):
            for m in o.data.materials:
                v = m and m.node_tree and m.node_tree.nodes.get("cast_look")
                if v:
                    v.outputs[0].default_value = 1.0 if look == "stone" else 0.0


# ------------------------------------------------------------------------------------------------ objects
def curves_object(name, X, radius, values, material):
    n, K, _ = X.shape
    cv = bpy.data.hair_curves.new(name)
    cv.add_curves([K] * n)
    cv.position_data.foreach_set("vector", X.reshape(-1).astype(np.float32))
    a = cv.attributes.get("radius") or cv.attributes.new("radius", "FLOAT", "POINT")
    a.data.foreach_set("value", radius.reshape(-1).astype(np.float32))
    for k, v in values.items():
        t = cv.attributes.new(k, "FLOAT", "CURVE")
        t.data.foreach_set("value", v.astype(np.float32))
    cv.materials.append(material)
    ob = bpy.data.objects.new(name, cv)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def on_head_bone(ob, arm):
    mw = ob.matrix_world.copy()
    ob.parent, ob.parent_type, ob.parent_bone = arm, "BONE", "head"
    ob.matrix_world = mw


def strand_radius(n, K, mm, edge, rng, tip=0.35, root=0.8):
    t = np.linspace(0, 1, K)[None]
    prof = np.where(t < 0.12, root + (1 - root) * t / 0.12, 1 - (1 - tip) * np.clip((t - 0.45) / 0.55, 0, 1) ** 1.6)
    return mm / 1000 / 2 * prof * (0.6 + 0.4 * edge)[:, None] * rng.uniform(0.8, 1.15, n)[:, None]


def scalp_object(head, spec, faces, edge, material):
    """The scalp's own skin, 0.25 mm out, carrying the hair's shadow; feathered to nothing past the hairline."""
    used = np.unique(faces)
    new = np.full(len(head.rest), -1)
    new[used] = np.arange(len(used))
    body = head.body
    inv = np.linalg.inv(mat(head.arm.matrix_world.inverted() @ body.matrix_world))
    co = head.rest[used] * 1.0
    co = co + vertex_normals(head.rest, faces)[used] * 0.00025
    me = bpy.data.meshes.new(head.cid + "_hair_scalp")
    me.from_pydata([tuple(p) for p in apply(inv, co)], [], new[faces].tolist())
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    sc = spec.get("scalp", {})
    q = head.mm[used]
    e = edge[used] + 1.2 * D.noise3(q, 12, 9)
    al = sc.get("opacity", 0.8) * smooth(0, 1, (e + 4) / (4 + 1.3 * band(spec, q))) ** 1.15
    if spec["family"] == "short":                       # clipped close, the skin shows through: that is what a fade is
        al = al * (0.42 + 0.58 * smooth(1.0, 7.0, D.short_length(spec, D.on_scalp(q))))
    t = me.attributes.new("scalp", "FLOAT", "POINT")
    t.data.foreach_set("value", al.astype(np.float32))
    me.materials.append(material)
    ob = bpy.data.objects.new(head.cid + "_hair_scalp", me)
    bpy.context.scene.collection.objects.link(ob)
    names = {g.index: g.name for g in body.vertex_groups}
    groups = {}
    for i, v in enumerate(used):
        for g in body.data.vertices[int(v)].groups:
            if g.weight > 0:
                groups.setdefault(names[g.group], []).append((i, g.weight))
    for nme, items in groups.items():
        vg = ob.vertex_groups.new(name=nme)
        for i, wt in items:
            vg.add([i], wt, "REPLACE")
    ob.parent = body.parent
    ob.matrix_parent_inverse = body.matrix_parent_inverse.copy()
    ob.matrix_basis = body.matrix_basis.copy()
    mod = ob.modifiers.new("Armature", "ARMATURE")
    mod.object = head.arm
    return ob


def clear(cid):
    for o in list(bpy.data.objects):
        if o.name.startswith(cid + "_hair") or o.name.startswith(cid + "_Baked_hair_cards"):
            d = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            if d and d.users == 0:
                (bpy.data.meshes if isinstance(d, bpy.types.Mesh) else bpy.data.hair_curves).remove(d)


def attach_hair(cid, armature, body, look="editor", pose=None, colliders=None, count=None):
    body = getattr(body, "obj", body)
    spec = haircut(cid)
    clear(cid)
    bpy.context.view_layer.update()
    rng = np.random.default_rng(spec.get("seed", 21) + 1)
    head = Head(cid, armature, body)
    if spec.get("tuck_ears", spec["family"] == "long") and tuck_ears(head):
        head = Head(cid, armature, body)
    stone = spec["stone"]
    cols = default_colliders(cid, body) if colliders is None else list(colliders)
    X, vals, faces, edge = grow(head, spec, pose, cols, count, rng)
    n, K, _ = X.shape
    R = strand_radius(n, K, spec["width_mm"], vals["edge"], rng, spec.get("tip", 0.35))
    hair = curves_object(cid + "_hair", X, R, vals, strand_material(cid + " hair strands", spec, stone))
    on_head_bone(hair, armature)
    objs = [hair, scalp_object(head, spec, faces, edge, scalp_material(cid + " hair scalp", spec, stone))]
    if spec["family"] == "gathered" and spec["tie"]["kind"] != "bun":
        band_ = tie_object(head, spec, spec["_tie"])
        on_head_bone(band_, armature)
        objs.append(band_)
    if "stubble" in spec:
        objs.append(stubble(head, spec, rng))
    set_look(cid, look)
    print("HAIR", cid, pose, "strands", n, "points", K, "from", os.path.basename(head.file))
    return objs
