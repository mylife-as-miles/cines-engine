"""Plain garments built in Blender on a Beyond Engine body, for clothes the editor's library lacks.

Each garment is a shell taken from the body's own surface (selected by the skin weights and cut at joint planes:
neck, waist, wrists, ankles), relaxed so it bridges the body's hollows instead of following every muscle, pushed
out to a minimum ease from the skin, given straight hems, then skinned with weights copied from the body so it
follows every pose. On top of the shell come the tailoring parts: a jacket skirt, a V opening with lapels, collars,
cuffs, a tie, pocket flaps, a placket, a waistband and belt, and shoes with flat soles. Plain fabric only: no
logos, prints, insignia or text.

All work happens in the export's bind pose (the editor pose at export), before any Blender posing.
"""
import math
import re

import bpy  # noqa: F401
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

SIDES = ("l", "r")


def srgb(hexstr):
    h = hexstr.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def _region(name):
    n = name
    side = n[-1] if re.search(r"_[lr]$", n) else ""
    if n.startswith(("head", "FACIAL", "neck_02")):
        return "head"
    if n.startswith("neck_01"):
        return "neck"
    if re.match(r"(hand|thumb|index|middle|ring|pinky|wrist)", n) and not n.startswith("ringtoe"):
        return "hand_" + side
    if n.startswith(("upperarm", "lowerarm")):
        return "arm_" + side
    if n.startswith(("thigh", "calf")):
        return "leg_" + side
    if n.startswith(("foot", "ball")) or "toe" in n:
        return "foot_" + side
    return "torso"


class Body:
    """The body in bind pose: world positions, normals, polygons, regions, joints and a BVH."""

    def __init__(self, body, arm):
        self.obj, self.arm = body, arm
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        ev = body.evaluated_get(dg)
        me = ev.to_mesh()
        mw = body.matrix_world
        n = len(me.vertices)
        co = np.empty(n * 3, np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        M = np.array(mw, np.float32)
        self.co = co @ M[:3, :3].T + M[:3, 3]
        self.polys = [tuple(p.vertices) for p in me.polygons]
        ev.to_mesh_clear()
        # glTF splits vertices along UV seams (shoulders, neck, waist...): weld them by position so garment shells
        # taken from the body are one piece
        key = np.round(self.co * 1e5).astype(np.int64)
        _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        self.weld = first[inv.ravel()]
        self.polys_welded = [tuple(int(self.weld[v]) for v in p) for p in self.polys]
        self.bvh = BVHTree.FromPolygons([Vector(p) for p in self.co], self.polys)
        names = {g.index: g.name for g in body.vertex_groups}
        self.weights = []
        dom = []
        for v in body.data.vertices:
            ws = sorted(((g.weight, names[g.group]) for g in v.groups if g.weight > 0.001), reverse=True)[:6]
            self.weights.append(ws)
            dom.append(ws[0][1] if ws else "pelvis")
        self.region = np.array([_region(d) for d in dom])
        self.kd = KDTree(len(self.co))
        for i, p in enumerate(self.co):
            self.kd.insert(Vector(p), i)
        self.kd.balance()
        self.j = {b.name: arm.matrix_world @ arm.pose.bones[b.name].head for b in arm.pose.bones}
        self.t = {b.name: arm.matrix_world @ arm.pose.bones[b.name].tail for b in arm.pose.bones}
        self.mid_x = float(self.j["pelvis"].x)
        # the centre line of the chest: an editor 'sitting' export leans the upper body sideways (up to 15 cm at
        # the neck), so front details (V, lapels, placket, tie) follow the spine, not the pelvis
        chain = [self.j[n] for n in ("pelvis", "spine_01", "spine_02", "spine_03", "spine_04", "spine_05", "neck_01")]
        self._mid_z = np.array([c.z for c in chain])
        self._mid_xs = np.array([c.x for c in chain])
        legs = self.co[np.isin(self.region, ["leg_l", "leg_r"])]
        torso = self.co[self.region == "torso"]
        # crotch: the highest point where the inner thighs meet (the lowest torso point near the centre line)
        near = torso[np.abs(torso[:, 0] - self.mid_x) < 0.03]
        self.crotch_z = float(near[:, 2].min()) if len(near) else float(self.j["pelvis"].z - 0.08)
        self.legs_present = len(legs) > 0

    @property
    def torso_bvh(self):
        """BVH of the torso and neck only (bands measured round the waist must not land on arms or thighs)."""
        if getattr(self, "_torso_bvh", None) is None:
            ok = np.isin(self.region, ["torso", "neck"])
            polys = [p for p in self.polys if all(ok[v] for v in p)]
            self._torso_bvh = BVHTree.FromPolygons([Vector(p) for p in self.co], polys)
        return self._torso_bvh

    def neck_radius_at(self, h, direction):
        """Distance from the neck axis to the skin at height h along it, in a direction (unit, across the axis)."""
        o, sp = neck_axis(self)
        start = Vector(o + sp * h)
        hit = self.bvh.ray_cast(start, Vector(direction), 0.2)
        return hit[3] if hit[0] is not None else 0.06

    def neck_radius(self, h=0.01):
        o, sp = neck_axis(self)
        a = np.cross(sp, [1.0, 0, 0])
        a /= np.linalg.norm(a)
        b = np.cross(sp, a)
        rs = [self.neck_radius_at(h, math.cos(t) * a + math.sin(t) * b) for t in np.linspace(0, 2 * math.pi, 16, False)]
        return float(np.median(rs))

    def spine_y(self, z):
        """y of the body's mid-plane (between front and back) at height z, from the torso points."""
        t = self.co[self.region == "torso"]
        band = t[np.abs(t[:, 2] - z) < 0.02]
        if not len(band):
            return float(self.j["spine_03"].y)
        return float((band[:, 1].min() + band[:, 1].max()) / 2)

    def mid_x_at(self, z):
        return float(np.interp(z, self._mid_z, self._mid_xs))

    def front_y(self, z):
        t = self.co[self.region == "torso"]
        band = t[(np.abs(t[:, 2] - z) < 0.015) & (np.abs(t[:, 0] - self.mid_x_at(z)) < 0.04)]
        return float(band[:, 1].min()) if len(band) else float(self.j["spine_03"].y - 0.1)


# ------------------------------------------------------------------------------------------------ mesh plumbing
class Shell:
    """A garment mesh being built: numpy positions, faces, edges, boundary information."""

    def __init__(self, co, faces, src=None):
        self.co = np.array(co, np.float64)
        self.faces = [tuple(f) for f in faces]
        # src: the body vertex each garment vertex was taken from (-1 for added ones), so it can wear exactly
        # that vertex's skin weights
        self.src = np.full(len(self.co), -1, np.int64) if src is None else np.asarray(src, np.int64)
        self._topology()

    def _topology(self):
        edges = {}
        for fi, f in enumerate(self.faces):
            for a, b in zip(f, f[1:] + f[:1]):
                k = (a, b) if a < b else (b, a)
                edges.setdefault(k, []).append(fi)
        self.edges = np.array(list(edges.keys()), np.int64).reshape(-1, 2)
        self.boundary_edges = np.array([k for k, v in edges.items() if len(v) == 1], np.int64).reshape(-1, 2)
        self.boundary = np.zeros(len(self.co), bool)
        self.boundary[self.boundary_edges.ravel()] = True

    def loops(self):
        """Ordered boundary loops (lists of vertex indices)."""
        nb = {}
        for a, b in self.boundary_edges:
            nb.setdefault(a, []).append(b)
            nb.setdefault(b, []).append(a)
        seen, out = set(), []
        for s in nb:
            if s in seen:
                continue
            loop, prev, cur = [s], None, s
            seen.add(s)
            while True:
                nxt = [x for x in nb[cur] if x != prev and x not in seen]
                if not nxt:
                    break
                prev, cur = cur, nxt[0]
                loop.append(cur)
                seen.add(cur)
            out.append(loop)
        return out

    def relax(self, iters=10, lam=0.5, fixed=None, boundary_lam=0.0):
        co = self.co
        e0, e1 = self.edges[:, 0], self.edges[:, 1]
        b0, b1 = self.boundary_edges[:, 0], self.boundary_edges[:, 1]
        n = len(co)
        deg = np.zeros(n)
        np.add.at(deg, e0, 1)
        np.add.at(deg, e1, 1)
        bdeg = np.zeros(n)
        np.add.at(bdeg, b0, 1)
        np.add.at(bdeg, b1, 1)
        for _ in range(iters):
            s = np.zeros_like(co)
            np.add.at(s, e0, co[e1])
            np.add.at(s, e1, co[e0])
            delta = s / np.maximum(deg, 1)[:, None] - co
            bs = np.zeros_like(co)
            np.add.at(bs, b0, co[b1])
            np.add.at(bs, b1, co[b0])
            bdelta = bs / np.maximum(bdeg, 1)[:, None] - co
            delta[self.boundary] = bdelta[self.boundary] * (boundary_lam / lam)
            if fixed is not None:
                delta[fixed] = 0
            co += lam * delta

    def push_out(self, body, ease, mask=None):
        """Keep every vertex at least `ease` (scalar or per-vertex array) outside the body surface."""
        ease = np.broadcast_to(np.asarray(ease, np.float64), (len(self.co),))
        for i, p in enumerate(self.co):
            if mask is not None and not mask[i]:
                continue
            loc, nrm, _, _ = body.bvh.find_nearest(Vector(p))
            if loc is None:
                continue
            d = Vector(p) - loc
            h = d.dot(nrm)
            if h < ease[i]:
                # move along the surface normal only: snapping to the nearest point would slide the cloth sideways
                # over curved parts (it drifts off the small of the back and over the seat, tearing at the waist)
                q = Vector(p) + nrm * (ease[i] - h) if h > -0.03 else loc + nrm * ease[i]
                self.co[i] = (q.x, q.y, q.z)

    def normals(self):
        co = self.co
        vn = np.zeros_like(co)
        for f in self.faces:
            a, b, c = co[f[0]], co[f[1]], co[f[2]]
            n = np.cross(b - a, c - a)
            for v in f:
                vn[v] += n
        return vn / (np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12)

    def keep_faces(self, keep):
        """Drop faces where keep[face] is False, then unused vertices."""
        faces = [f for f, k in zip(self.faces, keep) if k]
        used = sorted({v for f in faces for v in f})
        remap = {v: i for i, v in enumerate(used)}
        self.co = self.co[used]
        self.src = self.src[used]
        self.faces = [tuple(remap[v] for v in f) for f in faces]
        self._topology()
        return np.array(used)

    def add_strip(self, loop, new_ring):
        """Append a ring of new vertices joined to an ordered boundary loop; returns the new indices."""
        base = len(self.co)
        self.co = np.vstack([self.co, np.asarray(new_ring, np.float64)])
        self.src = np.concatenate([self.src, np.full(len(new_ring), -1, np.int64)])
        n = len(loop)
        closed = n > 2 and (np.linalg.norm(self.co[loop[0]] - self.co[loop[-1]]) < 0.05)
        rng = range(n) if closed else range(n - 1)
        for i in rng:
            j = (i + 1) % n
            self.faces.append((loop[i], loop[j], base + j, base + i))
        self._topology()
        return list(range(base, base + n))


def from_body(body, vert_mask):
    """A Shell from the body polygons whose vertices all pass vert_mask."""
    keep = [all(vert_mask[v] for v in p) and len(set(p)) == len(p) for p in body.polys_welded]
    faces = [p for p, k in zip(body.polys_welded, keep) if k]
    used = sorted({v for f in faces for v in f})
    remap = {v: i for i, v in enumerate(used)}
    return Shell(body.co[used], [tuple(remap[v] for v in f) for f in faces], src=np.array(used))


def _largest_component(s):
    parent = list(range(len(s.co)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for a, b in s.edges:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    roots = np.array([find(i) for i in range(len(s.co))])
    return roots


def keep_components(s, min_verts=200, largest=False):
    roots = _largest_component(s)
    counts = {r: c for r, c in zip(*np.unique(roots, return_counts=True))}
    if largest:
        big = max(counts, key=counts.get)
        keep = [roots[f[0]] == big for f in s.faces]
    else:
        keep = [counts[roots[f[0]]] >= min_verts for f in s.faces]
    s.keep_faces(keep)


# ------------------------------------------------------------------------------------------------ objects
def to_object(shell, name, body, material, thickness=0.003, smooth=True, collection=None, regions=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in shell.co], [], shell.faces)
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    ob.data.materials.append(material)
    if thickness:
        # before the armature, so the cloth keeps its thickness when posed
        so = ob.modifiers.new("Thickness", "SOLIDIFY")
        so.thickness = thickness
        so.offset = 1.0
        so.use_rim = True
        so.use_even_offset = False
    _skin(ob, body, src=getattr(shell, "src", None), regions=regions)
    return ob


def clear_over(body, outer_obs, inner_obs, gap=0.004, reach=0.04, z_min=None, smooth=6, max_lift=0.012):
    """Lift an outer layer (jacket, cardigan, coat) clear of the layer under it (trousers, waistband, belt) in the
    rest pose, so the two never share a surface. Each inner object's own Solidify thickness is counted. Each vertex
    moves along its own normal by a lift that is smoothed over its neighbours, so the cloth swells, never folds."""
    inner = []
    for ob in inner_obs:
        so = ob.modifiers.get("Thickness")
        thk = so.thickness if so else 0.0
        mw = ob.matrix_world
        me = ob.data
        tree = BVHTree.FromPolygons([mw @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
        inner.append((tree, thk))
    moved = 0
    for ob in outer_obs:
        me = ob.data
        me.update()
        mw = ob.matrix_world
        inv = mw.inverted()
        n = len(me.vertices)
        lift = np.zeros(n)
        nrm = np.zeros((n, 3))
        for v in me.vertices:
            w = mw @ v.co
            vn = (mw.to_3x3() @ v.normal).normalized()
            q = body.bvh.find_nearest(w, 0.3)[0]
            if q is not None and vn.dot(w - q) < 0:
                vn = -vn
            nrm[v.index] = vn[:]
            if z_min is not None and w.z < z_min:
                continue
            for tree, thk in inner:
                hit = tree.find_nearest(w, reach)
                if hit[0] is None:
                    continue
                pt, inn = hit[0], hit[1].normalized()
                q = body.bvh.find_nearest(pt, 0.2)[0]
                if q is not None and inn.dot(pt - q) < 0:
                    inn = -inn
                d = (w - pt).dot(inn)
                lift[v.index] = min(max_lift, max(lift[v.index], thk + gap - d))
        nb = [[] for _ in range(n)]
        for e in me.edges:
            a, b = e.vertices
            nb[a].append(b)
            nb[b].append(a)
        for _ in range(smooth):
            avg = np.array([lift[k].mean() if k else 0.0 for k in nb])
            lift = np.maximum(lift, 0.5 * lift + 0.5 * avg)
        for v in me.vertices:
            if lift[v.index] > 0:
                w = mw @ v.co + Vector(nrm[v.index]) * float(lift[v.index])
                v.co = inv @ w
                moved += 1
        me.update()
    return moved


GARMENT_REGIONS = ("torso", "neck", "arm_l", "arm_r", "leg_l", "leg_r")


def _skin(ob, body, k=4, src=None, regions=None):
    """Skin weights for a garment, then an Armature modifier. A vertex taken from the body wears that body vertex's
    own weights; an added one (a skirt, collar, hem, belt, shoe) borrows them from the nearest such vertex of its
    own garment, or else from the nearest body vertices of the allowed regions (never a hand or a face: a hand
    resting on a thigh in the export pose must not carry the cloth off with it when the arm is posed)."""
    arm = body.arm
    groups = {}
    mw = ob.matrix_world
    n = len(ob.data.vertices)
    have = src is not None and len(src) == n and (np.asarray(src) >= 0).any()
    if have:
        src = np.asarray(src)
        own = np.where(src >= 0)[0]
        kd_own = KDTree(len(own))
        for i in own:
            kd_own.insert(Vector(ob.data.vertices[i].co), int(i))
        kd_own.balance()
    allowed = np.isin(body.region, regions or GARMENT_REGIONS)
    idx_allowed = np.where(allowed)[0]
    kd = KDTree(len(idx_allowed))
    for i in idx_allowed:
        kd.insert(Vector(body.co[i]), int(i))
    kd.balance()

    def body_weights(p):
        acc = {}
        for co, idx, dist in kd.find_n(p, k):
            w = 1.0 / max(dist, 1e-4)
            for gw, gn in body.weights[idx]:
                acc[gn] = acc.get(gn, 0.0) + gw * w
        return acc

    for vi, v in enumerate(ob.data.vertices):
        if have and src[vi] >= 0:
            acc = {gn: gw for gw, gn in body.weights[int(src[vi])]}
        elif have:
            acc = {}
            for co, j, dist in kd_own.find_n(v.co, 3):
                w = 1.0 / max(dist, 1e-4)
                for gw, gn in body.weights[int(src[j])]:
                    acc[gn] = acc.get(gn, 0.0) + gw * w
        else:
            acc = body_weights(mw @ v.co)
        s = sum(acc.values()) or 1.0
        for gn, gw in acc.items():
            if gw / s < 0.01:
                continue
            g = groups.get(gn)
            if g is None:
                g = groups[gn] = ob.vertex_groups.new(name=gn)
            g.add([vi], gw / s, "REPLACE")
    ob.parent = arm
    ob.matrix_parent_inverse = arm.matrix_world.inverted()
    m = ob.modifiers.new("Armature", "ARMATURE")
    m.object = arm


def fabric(name, hexstr, rough=0.82, sheen=0.25, weave=0.0025, knit=False):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(hexstr), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.25
    if "Sheen Weight" in b.inputs:
        b.inputs["Sheen Weight"].default_value = sheen
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if knit:
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.wave_type, wv.bands_direction = "BANDS", "X"
        wv.inputs["Scale"].default_value = 160.0
        wv.inputs["Distortion"].default_value = 0.3
        src = wv.outputs["Fac"]
        nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    else:
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 900.0
        nz.inputs["Detail"].default_value = 2.0
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        src = nz.outputs["Fac"]
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.15
    bp.inputs["Distance"].default_value = weave
    nt.links.new(src, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    m["fabric"] = True
    return m


# ------------------------------------------------------------------------------------------------ cuts
def _limb_keep(body, region, a, b, cut_before_b):
    """Mask: vertices of `region` whose projection on segment a->b is at least cut_before_b short of b."""
    d = (np.array(b) - np.array(a))
    d /= np.linalg.norm(d)
    t = (body.co - np.array(b)) @ d
    return (body.region == region) & (t < -cut_before_b)


def neck_axis(body):
    j = body.j
    sp = np.array((j["neck_01"] - j["spine_05"]).normalized())
    return np.array(j["neck_01"]), sp


def neck_dist(body, pts):
    """(height along the neck axis above neck_01, distance from the axis) for points."""
    o, sp = neck_axis(body)
    rel = pts - o
    h = rel @ sp
    return h, np.linalg.norm(rel - np.outer(h, sp), axis=1)


def masks(body, neck_up=0.0, wrist=0.01, waist_z=None, ankle=0.0, arms=True, legs=False, torso_below=None,
          torso_above=None, neck_r=None):
    """Combine region masks for a garment. neck_r: cut the neckline as a cylinder of that radius round the neck
    axis (a clean line across the sloping tops of the shoulders), instead of the plane at neck_up."""
    j = body.j
    m = np.zeros(len(body.co), bool)
    torso = (body.region == "torso") | (body.region == "neck")
    if neck_r is not None:
        h, r = neck_dist(body, body.co)
        torso &= ~((r < neck_r) & (h > -0.09)) & (h < 0.05)
    else:
        sp = (j["neck_01"] - j["spine_05"]).normalized()
        base = j["neck_01"] + sp * neck_up
        below_neck = (body.co - np.array(base)) @ np.array(sp) < 0
        torso &= below_neck
    if torso_below is not None:
        torso &= body.co[:, 2] < torso_below
    if torso_above is not None:
        torso &= body.co[:, 2] > torso_above
    m |= torso
    if arms:
        for s in SIDES:
            m |= _limb_keep(body, "arm_" + s, j[f"lowerarm_{s}"], j[f"hand_{s}"], wrist)
    if legs:
        for s in SIDES:
            m |= _limb_keep(body, "leg_" + s, j[f"calf_{s}"], j[f"foot_{s}"], ankle)
    return m


def snap_boundary(shell, body, neck_up=0.0, wrist=0.01, ankle=0.0, z_top=None, z_bottom=None):
    """Put each boundary vertex on the plane of the cut it belongs to (straight hems)."""
    j = body.j
    # (origin, normal, reach): a loop only snaps to a joint's plane when its centre is within reach of the joint,
    # so a hem at hand height is never pulled onto a wrist plane (the planes themselves are unbounded)
    planes = []
    if neck_up is not None:
        sp = (j["neck_01"] - j["spine_05"]).normalized()
        planes.append((np.array(j["neck_01"] + sp * neck_up), np.array(sp), 0.12))
    for s in SIDES:
        d = (j[f"hand_{s}"] - j[f"lowerarm_{s}"]).normalized()
        planes.append((np.array(j[f"hand_{s}"] - d * wrist), np.array(d), 0.08))
        d = (j[f"foot_{s}"] - j[f"calf_{s}"]).normalized()
        planes.append((np.array(j[f"foot_{s}"] - d * ankle), np.array(d), 0.1))
    if z_top is not None:
        planes.append((np.array([body.mid_x, 0, z_top]), np.array([0, 0, 1.0]), None))
    if z_bottom is not None:
        planes.append((np.array([body.mid_x, 0, z_bottom]), np.array([0, 0, -1.0]), None))
    for loop in shell.loops():
        pts = shell.co[loop]
        cen = pts.mean(axis=0)
        best, bd = None, 1e9
        for o, n, reach in planes:
            if reach is not None:
                off = cen - o
                if np.linalg.norm(off - (off @ n) * n) > reach:
                    continue
            dist = np.abs((pts - o) @ n).mean()
            if dist < bd:
                best, bd = (o, n), dist
        if bd > 0.05:
            continue
        o, n = best
        for v in loop:
            shell.co[v] -= ((shell.co[v] - o) @ n) * n


def fit(shell, body, ease, rounds=4, relax_iters=8, lam=0.5):
    """Relax and push out, alternately, ending outside the body."""
    vn = shell.normals()
    shell.co += vn * np.broadcast_to(np.asarray(ease, np.float64), (len(shell.co),))[:, None]
    shell.push_out(body, ease)
    for _ in range(rounds):
        # hems stay on their cut planes: smoothing them along the loop shrinks them, and the push back out over a
        # sloping surface (the hips) walks them up the body round after round
        shell.relax(relax_iters, lam, boundary_lam=0.0)
        shell.push_out(body, ease)


def straighten_legs(shell, body, ease_knee=0.02, hem_radius=None):
    """Trouser legs hang straight below the knee: push leg vertices out to a radius that never narrows below the
    knee's, measured from each cross-section's own centre, blending in from mid-thigh so there is no step."""
    j = body.j
    for s in SIDES:
        hip, knee, ank = np.array(j[f"thigh_{s}"]), np.array(j[f"calf_{s}"]), np.array(j[f"foot_{s}"])
        d = ank - knee
        L = np.linalg.norm(d)
        d /= L
        t = (shell.co - knee) @ d
        side_sign = 1 if s == "l" else -1
        inleg = (t > -0.18) & (t < L + 0.05) & (np.sign(shell.co[:, 0] - body.mid_x) == side_sign) & \
                (shell.co[:, 2] < body.crotch_z - 0.02)
        idx = np.where(inleg)[0]
        if not len(idx):
            continue
        bins = np.round(t[idx] / 0.03).astype(int)
        cen = {b: shell.co[idx[bins == b]].mean(axis=0) for b in np.unique(bins)}
        kb = 0 if 0 in cen else min(cen, key=lambda b: abs(b))
        knee_pts = shell.co[idx[bins == kb]]
        rel = knee_pts - cen[kb]
        r_knee = np.median(np.linalg.norm(rel - np.outer(rel @ d, d), axis=1))
        r_hem = max(r_knee + ease_knee, hem_radius or 0)
        for k, i in enumerate(idx):
            tt = t[i]
            if tt < 0:   # thigh: blend from no push at mid-thigh to the knee radius
                target = (r_knee + ease_knee) * max(0.0, 1 + tt / 0.18)
            else:        # below the knee: straight, easing toward the hem radius
                target = (r_knee + ease_knee) + (r_hem - r_knee - ease_knee) * min(1.0, tt / L)
            c = cen[bins[k]]
            v = shell.co[i] - c
            v_perp = v - (v @ d) * d
            r = np.linalg.norm(v_perp)
            if 1e-5 < r < target:
                shell.co[i] = c + (v @ d) * d + v_perp / r * target


def skirt(shell, body, loop, drop, flare=0.05, steps=4, front_open=0.0):
    """Extrude an ordered bottom loop straight down by `drop` with a slight outward flare."""
    pts = shell.co[loop]
    c = pts.mean(axis=0)
    cur = loop
    for k in range(1, steps + 1):
        f = k / steps
        ring = []
        for v in loop:
            p = shell.co[v]
            r = p - c
            r[2] = 0
            q = c + r * (1 + flare * f)
            q[2] = p[2] - drop * f
            ring.append(q)
        cur = shell.add_strip(cur, ring)
    return cur


def bottom_loop(shell, body=None):
    """The hem loop round the torso: the lowest loop whose centre is near the body's centre line (a sleeve cuff
    can hang lower than the hem in an A pose)."""
    loops = shell.loops()
    def key(lp):
        c = shell.co[lp].mean(axis=0)
        off = 0 if body is None or abs(c[0] - body.mid_x) < 0.06 else 10
        return c[2] + off + (0 if len(lp) > 40 else 10)
    return min(loops, key=key)


def top_loop(shell, near):
    loops = shell.loops()
    return min(loops, key=lambda lp: np.linalg.norm(shell.co[lp].mean(axis=0) - np.array(near)))


def v_cut(shell, body, z_bottom, z_top, w_top, w_bottom=0.0, open_below=None):
    """Remove the front faces inside a V (|x| < w(z)) between z_bottom and z_top; open_below keeps a straight gap
    of that half-width below z_bottom (a cardigan)."""
    keep = []
    for f in shell.faces:
        p = shell.co[list(f)].mean(axis=0)
        x = abs(p[0] - body.mid_x_at(p[2]))
        front = p[1] < body.spine_y(p[2])
        if not front:
            keep.append(True)
            continue
        if z_bottom <= p[2] <= z_top + 0.05:
            w = w_bottom + (w_top - w_bottom) * (p[2] - z_bottom) / max(z_top - z_bottom, 1e-3)
            keep.append(x > w)
        elif open_below is not None and p[2] < z_bottom:
            keep.append(x > open_below)
        else:
            keep.append(True)
    shell.keep_faces(keep)
    # straighten the cut: put the opening's edge vertices on the V lines (whole faces leave a sawtooth)
    for v in np.where(shell.boundary)[0]:
        p = shell.co[v]
        if p[1] > body.spine_y(p[2]) or p[2] > z_top + 0.05:
            continue
        mx = body.mid_x_at(p[2])
        sgn = 1.0 if p[0] >= mx else -1.0
        if z_bottom <= p[2]:
            w = w_bottom + (w_top - w_bottom) * (p[2] - z_bottom) / max(z_top - z_bottom, 1e-3)
        elif open_below is not None:
            w = open_below
        else:
            continue
        if abs(abs(p[0] - mx) - w) < 0.03:
            shell.co[v][0] = mx + sgn * w


def band(shell, body, sel, lift):
    """A raised copy of the faces whose centre passes sel(p): lapels, plackets, pocket flaps."""
    faces = [f for f in shell.faces if sel(shell.co[list(f)].mean(axis=0))]
    used = sorted({v for f in faces for v in f})
    if not used:
        return None
    remap = {v: i for i, v in enumerate(used)}
    s = Shell(shell.co[used], [tuple(remap[v] for v in f) for f in faces], src=shell.src[used])
    s.co += s.normals() * lift
    return s


def collar(shell, body, height, ease, fold=0.0, min_h=None):
    """A collar standing round the neck from the shell's neckline: it rises `height` along the neck axis, hugging
    the neck at `ease` from the skin, then (fold > 0) turns down outward by `fold`. min_h: build it only on the
    part of the neckline at least that high on the axis (the back and sides of an open V front)."""
    o, sp = neck_axis(body)
    loop = top_loop(shell, o)
    h, _ = neck_dist(body, shell.co[loop])
    if min_h is not None:
        ok = h > min_h
        if ok.all() or not ok.any():
            chain = loop
        else:
            k = int(np.argmin(ok))                      # start just after a gap so the chain is contiguous
            rot = loop[k:] + loop[:k]
            okr = np.concatenate([ok[k:], ok[:k]])
            start = int(np.argmax(okr))
            chain = []
            for v, good in zip(rot[start:], okr[start:]):
                if not good:
                    break
                chain.append(v)
    else:
        chain = loop
    if len(chain) < 6:
        return
    tops, folds = [], []
    for v in chain:
        rel = shell.co[v] - o
        hv = rel @ sp
        rad = rel - hv * sp
        d = rad / (np.linalg.norm(rad) + 1e-9)
        ht = max(hv, -0.02) + height
        r = body.neck_radius_at(ht, d) + ease
        tops.append(o + sp * ht + d * r)
        folds.append(o + sp * (ht - fold) + d * (r + 0.007))
    new = shell.add_strip(chain, tops)
    if fold:
        shell.add_strip(new, folds)


def ring_band(body, z, height, ease, mid_x=None, n=96):
    """A belt-like band around the body at height z, ease outside the skin (measured per angle)."""
    c = np.array([body.mid_x, body.spine_y(z), z])
    rings = []
    for dz in (0.0, height):
        ring = []
        for k in range(n):
            a = 2 * math.pi * k / n
            dvec = Vector((math.sin(a), math.cos(a), 0))
            origin = Vector((c[0], c[1], z + dz)) + dvec * 0.5
            hit = body.torso_bvh.ray_cast(origin, -dvec, 0.6)
            p = hit[0] if hit[0] is not None else Vector((c[0], c[1], z + dz)) + dvec * 0.15
            ring.append(np.array(p + dvec * ease))
        rings.append(ring)
    co = rings[0] + rings[1]
    faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    return Shell(co, faces)


def box(name, center, size, material, parent_rig=None, body=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])) + Vector(center)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(material)
    bev = ob.modifiers.new("Bevel", "BEVEL")
    bev.width = min(size) * 0.3
    bev.segments = 2
    if body is not None:
        _skin(ob, body)
    return ob


# ------------------------------------------------------------------------------------------------ garments
def trousers(body, name, material, ease=0.012, waist_z=None, hem=0.0, straight=0.02, hem_radius=0.075,
             belt_material=None):
    j = body.j
    if waist_z is None:
        waist_z = float(j["spine_01"].z + 0.03)
    m = masks(body, arms=False, legs=True, torso_below=waist_z, ankle=-hem)
    s = from_body(body, m)
    keep_components(s)
    snap_boundary(s, body, ankle=-hem, z_top=waist_z)
    fit(s, body, ease, rounds=3)
    if straight:
        straighten_legs(s, body, ease_knee=straight, hem_radius=hem_radius)
        s.relax(4, 0.4)
        s.push_out(body, ease)
    # the legs end at the ankle joint; let the hems fall over the shoe tops (never below the sole)
    floor = float(body.co[:, 2].min())
    for sd in SIDES:
        lp = top_loop(s, j[f"foot_{sd}"])
        pts = s.co[lp]
        c = pts.mean(axis=0)
        drop = max(0.0, min(0.04, pts[:, 2].min() - floor - 0.012))
        if drop > 0.005:
            ring = []
            for p in pts:
                r = p - c
                r[2] = 0
                q = c + r * 1.06
                q[2] = p[2] - drop
                ring.append(q)
            s.add_strip(lp, ring)
    tr = to_object(s, name, body, material, thickness=0.003)
    hem_follows_shin(tr)
    obs = [tr]
    # waistband
    # waistband: a band measured round the body, so it also closes any notch the cut leaves at the back
    wb = ring_band(body, waist_z - 0.04, 0.042, ease + 0.004)
    obs.append(to_object(wb, name + "_waistband", body, material, thickness=0.003, regions=("torso",)))
    if belt_material is not None:
        bl = ring_band(body, waist_z - 0.038, 0.034, ease + 0.009)
        obs.append(to_object(bl, name + "_belt", body, belt_material, thickness=0.004, regions=("torso",)))
        fz = waist_z - 0.021
        fy = body.front_y(fz) - ease - 0.016
        obs.append(box(name + "_buckle", (body.mid_x, fy, fz), (0.05, 0.008, 0.038), belt_material, body=body))
    return obs


def hem_follows_shin(ob):
    """A trouser hem hangs from the shin: move every foot and toe weight onto the calf of that side, so a heel that
    lifts (a bent standing leg) cannot pull the back of the hem up off the ankle."""
    names = {g.index: g.name for g in ob.vertex_groups}
    calf = {sd: ob.vertex_groups.get(f"calf_{sd}") or ob.vertex_groups.new(name=f"calf_{sd}") for sd in SIDES}
    foot = {i: n[-1] for i, n in names.items()
            if re.match(r"(foot|ball|\w*toe\w*)_[lr]$", n) and n[-1] in SIDES}
    for v in ob.data.vertices:
        moved = {}
        for g in v.groups:
            if g.group in foot and g.weight > 0:
                moved[foot[g.group]] = moved.get(foot[g.group], 0.0) + g.weight
        for sd, w in moved.items():
            for i, n in names.items():
                if i in foot and foot[i] == sd:
                    ob.vertex_groups[i].remove([v.index])
            cur = 0.0
            for g in v.groups:
                if g.group == calf[sd].index:
                    cur = g.weight
            calf[sd].add([v.index], cur + w, "REPLACE")


def top(body, name, material, ease=0.004, hem_z=None, neck_up=None, wrist=0.0, collar=None, v=None, neck_ease=0.012,
        placket=None, pockets=None, tie_material=None, tie_material_knot=None, sleeves=True):
    """A shirt, blouse or plain top. collar: (height, fold) or None. v: (z_bottom, w_top) neck opening."""
    j = body.j
    if hem_z is None:
        hem_z = float(j["pelvis"].z - 0.02)
    m = masks(body, wrist=wrist, torso_above=hem_z, arms=sleeves, neck_r=body.neck_radius() + neck_ease)
    s = from_body(body, m)
    keep_components(s, largest=True)
    snap_boundary(s, body, neck_up=None, wrist=wrist, z_bottom=hem_z)
    fit(s, body, ease, rounds=3)
    neck_c = j["neck_01"]
    if v:
        v_cut(s, body, v[0], float(neck_c.z + 0.05), v[1])
        s.relax(3, 0.3)
        s.push_out(body, ease)
    obs = []
    if collar:
        h, fold = collar
        globals()["collar"](s, body, h, 0.007, fold=fold, min_h=-0.035 if v else None)
    obs.append(to_object(s, name, body, material, thickness=0.0025))
    if placket:
        z0, z1 = placket
        pl = band(s, body, lambda p: abs(p[0] - body.mid_x_at(p[2])) < 0.013 and z0 < p[2] < z1 and p[1] < body.spine_y(p[2]),
                  0.002)
        if pl:
            obs.append(to_object(pl, name + "_placket", body, material, thickness=0.0015))
    if pockets:
        zc, dx, w, hgt = pockets
        for sgn in (-1, 1):
            cx = sgn * dx
            pk = band(s, body, lambda p, cx=cx: abs(p[0] - body.mid_x_at(p[2]) - cx) < w / 2 and zc - hgt < p[2] < zc and
                      p[1] < body.spine_y(p[2]), 0.0025)
            if pk:
                obs.append(to_object(pk, f"{name}_pocket_{'l' if sgn > 0 else 'r'}", body, material, thickness=0.002))
            fl = band(s, body, lambda p, cx=cx: abs(p[0] - body.mid_x_at(p[2]) - cx) < w / 2 + 0.004 and zc - 0.045 < p[2] < zc + 0.004 and
                      p[1] < body.spine_y(p[2]), 0.005)
            if fl:
                obs.append(to_object(fl, f"{name}_flap_{'l' if sgn > 0 else 'r'}", body, material, thickness=0.002))
    if tie_material is not None:
        obs.append(tie(body, s, name + "_tie", tie_material))
    return obs, s


def tie(body, shirt, name, material):
    """A plain tie lying on the shirt front from the collar to the belt line."""
    j = body.j
    z_top = float(j["neck_01"].z - 0.005)
    z_bot = float(j["spine_01"].z + 0.02)
    def sel(p):
        if p[1] > body.spine_y(p[2]) or not (z_bot < p[2] < z_top):
            return False
        f = (z_top - p[2]) / (z_top - z_bot)
        w = 0.016 + 0.028 * min(1, f * 1.6)
        return abs(p[0] - body.mid_x_at(p[2])) < w
    t = band(shirt, body, sel, 0.006)
    return to_object(t, name, body, material, thickness=0.004)


def jacket(body, name, material, ease=0.016, length=0.06, flare=0.06, wrist=0.02, v=(None, 0.075), lapel=0.055,
           collar=0.035, open_below=None, neck_ease=0.026, seated=False, lapel_material=None):
    """A suit jacket, blazer, cardigan or coat. length: how far the skirt drops below the crotch (negative: shorter).
    v: (button height or None for the default, half-width at the neck). open_below: half-gap of an open front."""
    j = body.j
    ring_z = body.crotch_z + 0.08
    m = masks(body, wrist=wrist, torso_above=ring_z, neck_r=body.neck_radius() + neck_ease)
    s = from_body(body, m)
    keep_components(s, largest=True)
    snap_boundary(s, body, neck_up=None, wrist=wrist, z_bottom=ring_z)
    fit(s, body, ease, rounds=3, relax_iters=10)
    drop = (ring_z - body.crotch_z) + length
    if seated:
        drop = min(drop, 0.05)
    loop = bottom_loop(s, body)
    skirt(s, body, loop, drop, flare=flare, steps=max(2, int(drop / 0.03)))
    s.push_out(body, ease)
    s.relax(4, 0.4)
    s.push_out(body, ease)
    z_btn = v[0] if v[0] is not None else float(j["spine_02"].z)
    z_neck = float(j["neck_01"].z + 0.03)
    v_cut(s, body, z_btn, z_neck, v[1], 0.0, open_below=open_below)
    s.relax(2, 0.3)
    s.push_out(body, ease)
    obs = []
    if collar:
        globals()["collar"](s, body, collar, 0.02, fold=collar * 0.8, min_h=-0.04)
    obs.append(to_object(s, name, body, material, thickness=0.004))
    if lapel:
        def sel(p):
            if p[1] > body.spine_y(p[2]) or not (z_btn - 0.01 < p[2] < z_neck + 0.02):
                return False
            f = (p[2] - z_btn) / max(z_neck - z_btn, 1e-3)
            w = v[1] * f
            lw = 0.018 + (lapel - 0.018) * min(1, f * 1.4) * (1 - max(0, f - 0.8) * 2.5)
            return w < abs(p[0] - body.mid_x_at(p[2])) < w + lw
        lp = band(s, body, sel, 0.0045)
        if lp:
            obs.append(to_object(lp, name + "_lapels", body, lapel_material or material, thickness=0.003))
    return obs


def shoes(body, name, material, kind="dress", sole=0.012):
    """Plain shoes lofted around each foot: dress (slim, longer toe), plain (rounded) or house (low slipper).
    Cross-sections from heel to toe follow the foot's own width and height plus ease, on a flat sole."""
    j = body.j
    obs = []
    floor = float(body.co[np.isin(body.region, ["foot_l", "foot_r"])][:, 2].min())
    for sd in SIDES:
        ankle, ball = np.array(j[f"foot_{sd}"]), np.array(j[f"ball_{sd}"])
        fwd = ball - ankle
        fwd[2] = 0
        fwd /= np.linalg.norm(fwd)
        side = np.cross(fwd, [0, 0, 1.0])
        pts = body.co[(body.region == "foot_" + sd) | ((body.region == "leg_" + sd) & (body.co[:, 2] < ankle[2]))]
        pts = pts[pts[:, 2] < ankle[2] + 0.01]
        u = (pts - ankle) @ fwd
        u0, u1 = u.min() - 0.008, u.max() + {"dress": 0.028, "plain": 0.02, "house": 0.018}[kind]
        top_open = ankle[2] - (0.045 if kind == "house" else 0.025)
        n_sec, n_ring = 28, 24
        rings = []
        for k in range(n_sec):
            f = k / (n_sec - 1)
            uu = u0 + (u1 - u0) * f
            slab = pts[np.abs(u - min(max(uu, u.min() + 0.01), u.max() - 0.01)) < 0.012]
            if len(slab):
                w = (slab - ankle) @ side
                wl, wr = w.min() - 0.007, w.max() + 0.007
                h = min(slab[:, 2].max() + 0.008, top_open)
            else:
                wl, wr, h = -0.03, 0.03, floor + 0.04
            # round the toe and the heel in plan and in height
            tip = max(0.0, (f - 0.82) / 0.18)
            heel = max(0.0, (0.1 - f) / 0.1)
            shrink = 1 - 0.6 * tip ** 2 - 0.35 * heel ** 2
            cw = (wl + wr) / 2
            hw = (wr - wl) / 2 * shrink
            z0 = floor - sole
            ztop = z0 + (h - z0) * (1 - 0.42 * tip ** 1.5)
            ring = []
            for m in range(n_ring):
                a = 2 * math.pi * m / n_ring
                ca, sa = math.cos(a), math.sin(a)
                # superellipse: flat sole, rounded upper
                ex = 0.5 if sa > 0 else 0.25
                x = cw + hw * math.copysign(abs(ca) ** ex, ca)
                zz = (z0 + ztop) / 2 + (ztop - z0) / 2 * math.copysign(abs(sa) ** (0.6 if sa > 0 else 0.15), sa)
                p = ankle + fwd * (uu - 0.0) + side * x
                p[2] = zz
                ring.append(p)
            rings.append(ring)
        co = [p for r in rings for p in r]
        faces = []
        for k in range(n_sec - 1):
            for m in range(n_ring):
                a, b = k * n_ring + m, k * n_ring + (m + 1) % n_ring
                faces.append((a, b, b + n_ring, a + n_ring))
        last = (n_sec - 1) * n_ring
        faces.append(tuple(range(n_ring))[::-1])
        faces.append(tuple(range(last, last + n_ring)))
        sh = Shell(co, faces)
        sh.push_out(body, 0.004, mask=sh.co[:, 2] > floor + 0.004)
        obs.append(to_object(sh, f"{name}_{sd}", body, material, thickness=0.0, regions=(f"foot_{sd}", f"leg_{sd}")))
    return obs
