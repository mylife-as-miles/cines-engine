"""Geometry shared by the lake_town sets: a mesh buffer for many small parts, lapped siding, shingles, bricks, planks,
trees with real leaves, shrubs, mown grass, and the small helpers (boxes, tubes, wires, lights, lamp halos).

Everything is metres, z up. Parts carry a per-vertex "tone" (0..1, random per part) that their materials read, so no two
boards, shingles, bricks or leaves are the same value.
"""
import math

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

import setkit as sk

LIGHTS = []        # dict(name, ob, power, group)
HALOS = []


# ---------------------------------------------------------------- meshes
def link(ob, group=None):
    col = bpy.context.scene.collection
    if group:
        c = bpy.data.collections.get(group)
        if c is None:
            c = bpy.data.collections.new(group)
            col.children.link(c)
        col = c
    col.objects.link(ob)
    if group:
        ob["group"] = group
    return ob


GROUP = [None]     # the collection new objects go to (see `into`)


class into:
    """with into("street"): every object made inside is linked to that collection."""
    def __init__(self, name):
        self.name = name

    def __enter__(self):
        self.old, GROUP[0] = GROUP[0], self.name
        self.before = set(bpy.context.scene.collection.objects)

    def __exit__(self, *a):
        # objects made by setkit go to the scene collection: move them
        c = bpy.data.collections.get(self.name)
        if c is None:
            c = bpy.data.collections.new(self.name)
            bpy.context.scene.collection.children.link(c)
        for ob in list(bpy.context.scene.collection.objects):
            if ob not in self.before:
                bpy.context.scene.collection.objects.unlink(ob)
                c.objects.link(ob)
        GROUP[0] = self.old


def put(ob):
    return link(ob, GROUP[0])


def fast_mesh(name, V, F, mats, tone=None, mi=None, uv=None, smooth=False):
    """F: (n, k) int array, all faces with k corners."""
    V, F = np.asarray(V, np.float32), np.asarray(F, np.int32)
    n, k = F.shape
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.ravel())
    me.loops.add(n * k)
    me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(n)
    me.polygons.foreach_set("loop_start", np.arange(0, n * k, k, dtype=np.int32))
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]):
        me.materials.append(m)
    if mi is not None:
        me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    me.update(calc_edges=True)
    if tone is not None:
        at = me.attributes.new("tone", "FLOAT", "POINT")
        at.data.foreach_set("value", np.asarray(tone, np.float32))
    if uv is not None:
        ul = me.uv_layers.new(name="UVMap")
        ul.data.foreach_set("uv", np.asarray(uv, np.float32)[F.ravel()].ravel())
    if smooth:
        me.shade_smooth()
    return me


def obj(name, me):
    return put(bpy.data.objects.new(name, me))


class Frame:
    """A local frame on a wall: u along it, d out of it, z up (from origin o)."""
    def __init__(self, o, u, d, up=(0, 0, 1)):
        self.o, self.u, self.d = np.array(o, float), np.array(u, float), np.array(d, float)
        self.w = np.array(up, float)

    def __call__(self, u, d, z):
        return self.o + self.u * u + self.d * d + self.w * z

    def pts(self, P):
        P = np.asarray(P, float)
        return self.o + P[:, :1] * self.u + P[:, 1:2] * self.d + P[:, 2:3] * self.w


WORLD = Frame((0, 0, 0), (1, 0, 0), (0, 1, 0))
_BOX_F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


class Buf:
    """Many small parts in one object. Materials by slot index."""
    def __init__(self, seed=0):
        self.V, self.F, self.M, self.T, self.n = [], [], [], [], 0
        self.rs = np.random.RandomState(seed)

    def add(self, V, F, m=0, tone=None):
        V = np.asarray(V, float)
        t = self.rs.uniform() if tone is None else tone
        self.V.append(V)
        self.F += [tuple(int(i) + self.n for i in f) for f in F]
        self.M += [m] * len(F)
        self.T += [t] * len(V)
        self.n += len(V)

    def box(self, a, b, m=0, fr=WORLD, tone=None, twist=None):
        """An axis-aligned box in the frame, from corner a to corner b (u, d, z)."""
        x0, x1 = sorted((a[0], b[0]))
        y0, y1 = sorted((a[1], b[1]))
        z0, z1 = sorted((a[2], b[2]))
        P = np.array([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                      (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], float)
        if twist is not None:
            c = P.mean(0)
            R = np.array(Matrix.Rotation(twist[0], 3, "X") @ Matrix.Rotation(twist[1], 3, "Y") @ Matrix.Rotation(twist[2], 3, "Z"))
            P = (P - c) @ R.T + c
        self.add(fr.pts(P), _BOX_F, m, tone)

    def beam(self, p0, p1, w, h, m=0, tone=None, up=(0, 0, 1)):
        """A square-section stick from p0 to p1 (w across, h along up)."""
        p0, p1 = np.array(p0, float), np.array(p1, float)
        t = p1 - p0
        t /= np.linalg.norm(t)
        s = np.cross(t, np.array(up, float))
        s /= np.linalg.norm(s)
        n = np.cross(s, t)
        P = []
        for p in (p0, p1):
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                P.append(p + s * a * w / 2 + n * b * h / 2)
        self.add(P, _BOX_F, m, tone)

    def taper(self, c0, c1, h0, h1, m=0, tone=None):
        """A square post tapering from half width h0 at c0 to h1 at c1."""
        P = []
        for c, h in ((c0, h0), (c1, h1)):
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                P.append((c[0] + a * h, c[1] + b * h, c[2]))
        self.add(P, _BOX_F, m, tone)

    def cyl(self, p0, p1, r0, r1=None, m=0, tone=None, n=12, caps=True):
        r1 = r0 if r1 is None else r1
        p0, p1 = np.array(p0, float), np.array(p1, float)
        t = p1 - p0
        t /= np.linalg.norm(t)
        a = np.array((0, 0, 1.0)) if abs(t[2]) < 0.9 else np.array((1.0, 0, 0))
        s = np.cross(t, a)
        s /= np.linalg.norm(s)
        q = np.cross(t, s)
        P, F = [], []
        for p, r in ((p0, r0), (p1, r1)):
            for i in range(n):
                g = 2 * math.pi * i / n
                P.append(p + (s * math.cos(g) + q * math.sin(g)) * r)
        for i in range(n):
            j = (i + 1) % n
            F.append((i, n + i, n + j, j))
        if caps:
            F += [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
        self.add(P, F, m, tone)

    def obj(self, name, mats, bevel=0.0, segs=2, smooth=False, angle=35):
        V = np.concatenate(self.V)
        me = bpy.data.meshes.new(name)
        me.from_pydata(V.tolist(), [], self.F)
        for m in (mats if isinstance(mats, (list, tuple)) else [mats]):
            me.materials.append(m)
        me.polygons.foreach_set("material_index", np.asarray(self.M, np.int32))
        bm = bmesh.new()                       # parts laid in a left-handed wall frame come out inside out
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        at = me.attributes.new("tone", "FLOAT", "POINT")
        at.data.foreach_set("value", np.asarray(self.T, np.float32))
        ob = obj(name, me)
        if smooth or bevel:
            me.shade_smooth()
        if bevel:
            bv = ob.modifiers.new("bevel", "BEVEL")
            bv.width, bv.segments, bv.limit_method = bevel, segs, "ANGLE"
            bv.angle_limit = math.radians(angle)
            ob.modifiers.new("wn", "WEIGHTED_NORMAL")
        elif smooth:
            try:
                me.set_sharp_from_angle(angle=math.radians(angle))
            except AttributeError:
                pass
        me.update()
        return ob


def bx(name, x0, x1, y0, y1, z0, z1, m, bevel=0.0, segs=3):
    b = Buf()
    b.box((x0, y0, z0), (x1, y1, z1), tone=0.5)
    return b.obj(name, m, bevel=bevel, segs=segs)


def tube(name, p0, p1, r, m, verts=12, r2=None):
    b = Buf()
    b.cyl(p0, p1, r, r2, n=verts, tone=0.5)
    return b.obj(name, m, smooth=True)


def bevel(ob, w, segs=3, angle=35):
    bv = ob.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method = w, segs, "ANGLE"
    bv.angle_limit = math.radians(angle)
    return ob


def lathe(name, prof, loc, m, n=32, smooth=True, rot=None):
    """Turn a profile [(r, z), ...] about z."""
    prof = np.asarray(prof, float)
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    k = len(prof)
    V = np.stack([np.outer(prof[:, 0], np.cos(a)), np.outer(prof[:, 0], np.sin(a)), np.repeat(prof[:, 1:2], n, 1)], -1).reshape(-1, 3)
    F = []
    for i in range(k - 1):
        for j in range(n):
            jn = (j + 1) % n
            F.append((i * n + j, i * n + jn, (i + 1) * n + jn, (i + 1) * n + j))
    me = fast_mesh(name, V, F, m, tone=np.full(len(V), 0.5), smooth=smooth)
    ob = obj(name, me)
    ob.location = loc
    if rot:
        ob.rotation_euler = rot
    return ob


def curve(name, pts, r, m, closed=False, res=3, taper=None):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", r, res
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    co = np.ones((len(pts), 4))
    co[:, :3] = np.asarray(pts)
    sp.points.foreach_set("co", co.ravel())
    if taper is not None:
        sp.points.foreach_set("radius", np.asarray(taper, float))
    sp.use_cyclic_u = closed
    ob = put(bpy.data.objects.new(name, cu))
    ob.data.materials.append(m)
    return ob


def span(a, b, sag, n=22):
    a, b = np.array(a, float), np.array(b, float)
    t = np.linspace(0, 1, n + 1)
    p = a + (b - a) * t[:, None]
    p[:, 2] -= sag * 4 * t * (1 - t)
    return p


def light(name, kind, loc, power, colour, group, rot=(0, 0, 0), size=0.1, spot=None, blend=0.5, camera=False, falloff=None):
    """falloff: metres. Beyond it the light falls off as 1/d rather than 1/d2, so one lamp can light its wall and still
    reach the yard (a camera's eye, not a bulb's inverse square)."""
    li = bpy.data.lights.new(name, kind)
    li.energy, li.color = power, colour
    if kind == "SPOT":
        li.spot_size, li.spot_blend = math.radians(spot or 120), blend
        li.shadow_soft_size = size
    elif kind == "AREA":
        li.shape, li.size, li.size_y = "RECTANGLE", size[0], size[1]
    elif kind == "SUN":
        li.angle = math.radians(size)
    else:
        li.shadow_soft_size = size
    if falloff:
        li.use_nodes = True
        nt = li.node_tree
        em = next(n for n in nt.nodes if n.type == "EMISSION")
        lf = nt.nodes.new("ShaderNodeLightFalloff")
        lp = nt.nodes.new("ShaderNodeLightPath")
        # strength = 1 + d / falloff on the quadratic law
        dv = nt.nodes.new("ShaderNodeMath")
        dv.operation = "DIVIDE"
        dv.inputs[1].default_value = falloff
        ad = nt.nodes.new("ShaderNodeMath")
        ad.operation = "ADD"
        ad.inputs[1].default_value = 1.0
        nt.links.new(lp.outputs["Ray Length"], dv.inputs[0])
        nt.links.new(dv.outputs[0], ad.inputs[0])
        nt.nodes.remove(lf)
        nt.links.new(ad.outputs[0], em.inputs["Strength"])
    ob = put(bpy.data.objects.new(name, li))
    ob.location, ob.rotation_euler = loc, rot
    ob.visible_camera = camera
    LIGHTS.append(dict(name=name, ob=ob, power=power, group=group))
    return ob


def halo(name, loc, r, m):
    ob = sk.sphere(name, r, loc, m, segs=32)
    for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
        setattr(ob, a, False)
    HALOS.append(ob)
    return ob


# ---------------------------------------------------------------- walls: lapped boards, trim openings
def _minus(iv, holes):
    out = [iv]
    for a, b in holes:
        nxt = []
        for u0, u1 in out:
            if b <= u0 or a >= u1:
                nxt.append((u0, u1))
                continue
            if a > u0:
                nxt.append((u0, a))
            if b < u1:
                nxt.append((b, u1))
        out = nxt
    return [(a, b) for a, b in out if b - a > 0.012]


def lap_wall(buf, fr, u0, u1, z0, z1, holes=(), top=None, expo=0.118, thick=0.013, m=0):
    """Lapped siding as real boards: each course a board whose foot stands `thick` proud over the course below. holes:
    [(u0, u1, z0, z1)] openings (their edges hide under casings). top(z) -> (ua, ub) limits a course under a gable."""
    rs = buf.rs
    k = 0
    z = z0
    while z < z1 - 0.01:
        zt = min(z + expo + 0.012, z1)
        zm = z + expo * 0.5
        a, b = (u0, u1) if top is None else top(z + expo * 0.9)
        a, b = max(a, u0), min(b, u1)
        hs = [(h[0], h[1]) for h in holes if h[2] < zm < h[3]]
        if b - a > 0.05:
            for s, e in _minus((a, b), hs):
                cuts = [s]
                c = s + rs.uniform(0.9, 3.8)
                while c < e - 0.6:
                    cuts.append(c)
                    c += rs.uniform(2.4, 4.6)
                cuts.append(e)
                for i in range(len(cuts) - 1):
                    p, q = cuts[i] + (0.0012 if i else 0), cuts[i + 1] - (0.0012 if i < len(cuts) - 2 else 0)
                    j = rs.uniform(-0.0012, 0.0012)
                    P = [(p, thick + j, z), (q, thick + j, z), (q, 0.003, zt), (p, 0.003, zt), (p, 0.0, z), (q, 0.0, z)]
                    buf.add(fr.pts(P), [(0, 1, 2, 3), (4, 5, 1, 0), (4, 0, 3), (1, 5, 2)], m)
        z += expo
        k += 1


def shingle_plane(buf, o, u, s, n, wid, length, expo=0.142, tab=0.29, m=0, clip=None, starter=True):
    """Laminated asphalt shingles on a plane: o the lower left corner, u along the eave, s up the slope, n out."""
    rs = buf.rs
    o, u, s, n = (np.array(v, float) for v in (o, u, s, n))
    rows = int(math.ceil(length / expo))
    for r in range(rows):
        v0 = r * expo
        v1 = min(v0 + expo * 1.12, length)
        x = -rs.uniform(0, tab)
        while x < wid:
            w = tab * rs.uniform(0.55, 1.25)
            a, b = max(x, 0.0), min(x + w - 0.004, wid)
            x += w
            if b - a < 0.02:
                continue
            if clip is not None and not clip((a + b) / 2, (v0 + v1) / 2):
                continue
            t = rs.choice([0.006, 0.0105], p=[0.55, 0.45]) + rs.uniform(-0.001, 0.0015)
            d = rs.uniform(-0.004, 0.004)
            P = []
            for (uu, vv, h) in ((a, v0 + d, t), (b, v0 + d, t), (b, v1, 0.0015), (a, v1, 0.0015), (a, v0 + d, -0.004), (b, v0 + d, -0.004)):
                P.append(o + u * uu + s * vv + n * h)
            buf.add(P, [(0, 1, 2, 3), (4, 5, 1, 0), (4, 0, 3), (1, 5, 2)], m)


def brick_face(buf, fr, u0, u1, z0, z1, m=0, bw=0.200, bh=0.0605, joint=0.010, depth=0.095, proud=0.0, offset=0):
    """Running-bond bricks laid on a frame (front faces at d = proud, `depth` deep), ends cut to the edges."""
    rs = buf.rs
    r = 0
    z = z0
    while z + bh * 0.6 < z1:
        zt = min(z + bh, z1)
        u = u0 - ((r + offset) % 2) * (bw + joint) / 2
        while u < u1 - 0.004:
            a, b = max(u, u0), min(u + bw, u1)
            u += bw + joint
            if b - a < 0.02:
                continue
            j = rs.normal(0, 0.0012, 3)
            buf.box((a + j[0] * 0.6, proud - depth, z), (b + j[1] * 0.6, proud + j[2], zt), m, fr,
                    twist=tuple(rs.normal(0, 0.004, 3)))
        z += bh + joint
        r += 1


# ---------------------------------------------------------------- leaves, shrubs, trees, grass
def leaf_quads(P, D, size, rs, droop=0.3):
    """Leaves as bent kites: P (n, 3) bases, D (n, 3) unit directions, size (n,). -> V (n * 4), F (n, 4)"""
    n = len(P)
    up = rs.normal(0, 1, (n, 3))
    S = np.cross(D, up)
    S /= np.linalg.norm(S, axis=1)[:, None] + 1e-9
    size = np.broadcast_to(size, (n,))[:, None]
    mid = P + D * size * 0.5
    tip = P + D * size
    tip[:, 2] -= droop * size[:, 0]
    V = np.stack([P, mid + S * size * 0.34, tip, mid - S * size * 0.34], 1).reshape(-1, 3)
    F = np.arange(4 * n).reshape(-1, 4)
    return V, F


def leaves_obj(name, P, D, size, m, seed, droop=0.3):
    rs = np.random.RandomState(seed)
    V, F = leaf_quads(P, D, size, rs, droop)
    tone = np.repeat(rs.uniform(0, 1, len(P)), 4)
    return fast_mesh(name, V, F, m, tone=tone)


def _unit(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)


def shrub_mesh(name, r, h, m, seed, n=2600, leaf=0.045, lumps=5, bloom=None):
    """A leafy mound: leaves on the shell of several merged lumps, thinner inside; optional pale bloom heads."""
    rs = np.random.RandomState(seed)
    C = np.stack([rs.uniform(-0.55, 0.55, lumps) * r, rs.uniform(-0.55, 0.55, lumps) * r, rs.uniform(0.35, 0.62, lumps) * h], 1)
    R = rs.uniform(0.5, 0.75, lumps)[:, None] * np.array([r, r, h * 0.62])
    k = rs.randint(0, lumps, n)
    N = _unit(rs.normal(0, 1, (n, 3)))
    N[:, 2] = np.where(N[:, 2] < -0.3, -N[:, 2], N[:, 2])
    P = C[k] + N * R[k] * rs.uniform(0.72, 1.06, (n, 1))
    P[:, 2] = np.maximum(P[:, 2], 0.01)
    D = _unit(N * 0.7 + rs.normal(0, 0.55, (n, 3)) + np.array([0, 0, 0.35]))
    V, F = leaf_quads(P, D, leaf * rs.uniform(0.6, 1.35, n), rs)
    tone = np.repeat(np.clip(rs.uniform(0, 1, n) * 0.7 + 0.3 * (P[:, 2] / h), 0, 1), 4)
    mi = np.zeros(n, int)
    mats = [m]
    if bloom is not None:
        # heads of small pale petals standing on the outer shell
        heads = rs.choice(n, bloom[1], replace=False)
        BV, BF, BT = [], [], []
        base = len(V)
        for h_i in heads:
            c = P[h_i] + N[h_i] * leaf * 0.5
            q = 70
            NN = _unit(rs.normal(0, 1, (q, 3)))
            NN[:, 2] = np.abs(NN[:, 2]) - 0.25
            pv, pf = leaf_quads(c + NN * bloom[2] * 0.75, _unit(NN + rs.normal(0, 0.6, (q, 3))), bloom[2] * 0.42, rs, 0.1)
            BV.append(pv)
            BF.append(pf + base)
            base += len(pv)
            BT += list(np.repeat(rs.uniform(0.2, 1.0, q), 4))
        V = np.concatenate([V] + BV)
        F = np.concatenate([F] + BF)
        tone = np.concatenate([tone, BT])
        mi = np.concatenate([mi, np.ones(sum(len(f) for f in BF), int)])
        mats.append(bloom[0])
    return fast_mesh(name, V, F, mats, tone=tone, mi=mi)


def tree_meshes(name, seed, height=11.0, spread=0.36, trunk=0.2, m_wood=None, m_leaf=None, leaf=0.085, per_twig=16,
                kids=(9, 6, 5), clear=0.22, up=0.45):
    """A broadleaf tree grown by recursion: trunk, limbs, branches, twigs, leaves on the twigs. -> (wood, leaves)"""
    rs = np.random.RandomState(seed)
    V, F, twigs = [], [], []

    def ring(p, t, r, n):
        a = np.array((1.0, 0, 0)) if abs(t[2]) > 0.8 else np.array((0, 0, 1.0))
        s = np.cross(t, a)
        s /= np.linalg.norm(s)
        q = np.cross(t, s)
        g = np.linspace(0, 2 * math.pi, n, endpoint=False)
        return p + np.outer(np.cos(g), s) * r + np.outer(np.sin(g), q) * r

    def grow(p, d, L, r, lev):
        n = (9, 7, 5, 4)[lev]
        seg = (9, 6, 5, 3)[lev]
        pts = [p.copy()]
        dd = d.copy()
        for i in range(seg):
            dd = dd + rs.normal(0, (0.045, 0.11, 0.16, 0.2)[lev], 3) + np.array((0, 0, (0.05, 0.06, 0.03, -0.02)[lev]))
            dd /= np.linalg.norm(dd)
            pts.append(pts[-1] + dd * L / seg)
        rad = r * (1 - np.linspace(0, 1, seg + 1) ** 1.15 * (0.72 if lev == 0 else 0.8))
        base = sum(len(v) for v in V)
        for i in range(seg + 1):
            t = pts[min(i + 1, seg)] - pts[max(i - 1, 0)]
            t /= np.linalg.norm(t)
            rr = rad[i] * (1.55 if (lev == 0 and i == 0) else 1.0)
            V.append(ring(pts[i], t, rr, n))
        for i in range(seg):
            for j in range(n):
                a, b = base + i * n + j, base + i * n + (j + 1) % n
                F.append((a, b, b + n, a + n))
        if lev == len(kids):
            twigs.append((np.array(pts), dd))
            return
        K = kids[lev]
        for c in range(K):
            f = (clear + (1 - clear) * ((c + rs.uniform(0.2, 0.8)) / K)) if lev == 0 else rs.uniform(0.25, 1.0)
            x = f * seg
            i = min(int(x), seg - 1)
            q = pts[i] + (pts[i + 1] - pts[i]) * (x - i)
            t = pts[i + 1] - pts[i]
            t /= np.linalg.norm(t)
            az = c * 2.39996 + rs.uniform(-0.5, 0.5)
            a = np.array((math.cos(az), math.sin(az), 0.0))
            side = a - t * a.dot(t)
            side /= np.linalg.norm(side)
            ang = rs.uniform(0.6, 1.0) if lev == 0 else rs.uniform(0.45, 0.95)
            dn = t * math.cos(ang) + side * math.sin(ang) + np.array((0, 0, up * (0.6 if lev == 0 else 0.25)))
            dn /= np.linalg.norm(dn)
            if lev == 0:
                Ln = height * spread * rs.uniform(0.85, 1.2) * (1.15 - 0.75 * f)
            else:
                Ln = L * rs.uniform(0.42, 0.62) * (1.1 - 0.4 * f)
            grow(q, dn, Ln, max(0.006, rad[i] * rs.uniform(0.42, 0.6)), lev + 1)

    grow(np.zeros(3), np.array((rs.normal(0, 0.03), rs.normal(0, 0.03), 1.0)), height * 0.86, trunk, 0)
    wood = fast_mesh(f"{name}_wood", np.concatenate(V), F, m_wood, smooth=True)
    if m_leaf is None:
        return wood, None
    P, D = [], []
    for pts, d in twigs:
        k = per_twig
        f = rs.uniform(0.15, 1.05, k) * (len(pts) - 1)
        i = np.clip(f.astype(int), 0, len(pts) - 2)
        q = pts[i] + (pts[i + 1] - pts[i]) * (f - i)[:, None]
        P.append(q + rs.normal(0, 0.035, (k, 3)))
        D.append(_unit(d + rs.normal(0, 0.8, (k, 3))))
    P, D = np.concatenate(P), np.concatenate(D)
    lv = leaves_obj(f"{name}_leaves", P, D, leaf * rs.uniform(0.65, 1.3, len(P)), m_leaf, seed + 1, droop=0.45)
    return wood, lv


def spruce_mesh(name, seed, height, m_wood, m_leaf):
    """A blue spruce: whorls of drooping boughs, each bough a flat spray of needle shoots. -> (wood, needles)"""
    rs = np.random.RandomState(seed)
    b = Buf(seed)
    b.cyl((0, 0, 0), (0, 0, height * 0.97), height * 0.017, 0.012, n=9)
    P, D, S = [], [], []
    z = height * 0.05
    while z < height * 0.985:
        f = z / height
        L = height * 0.235 * (1 - f) ** 0.85 + 0.1
        nb = 9 if f < 0.75 else 6
        ph = rs.uniform(0, 6.28)
        for k in range(nb):
            a = ph + k / nb * 6.283 + rs.uniform(-0.22, 0.22)
            l = L * rs.uniform(0.7, 1.12)
            sl = 0.32 * (1 - f) + rs.uniform(-0.08, 0.08) - 0.25 * f
            n = max(10, int(l * 34))
            t = np.sort(rs.uniform(0.12, 1.0, n))
            dr = np.array((math.cos(a), math.sin(a), 0))
            side = np.array((-math.sin(a), math.cos(a), 0))
            w = l * 0.30 * (1 - t) ** 0.8 * np.where(rs.uniform(size=n) < 0.5, -1, 1) * rs.uniform(0.2, 1.0, n)
            q = dr * (t * l)[:, None] + side * w[:, None]
            q[:, 2] = z - sl * l * t + 0.16 * l * t ** 2.5 - np.abs(w) * 0.25
            P.append(q)
            D.append(_unit(dr * 0.75 + side * np.sign(w)[:, None] * 0.55 + rs.normal(0, 0.2, (n, 3)) + np.array((0, 0, -0.18))))
            S.append(rs.uniform(0.12, 0.24, n) * (0.7 + 0.3 * (1 - f)) * height / 9)
        z += height * 0.030 * (1 - 0.45 * f)
    P, D, S = np.concatenate(P), np.concatenate(D), np.concatenate(S)
    # three crossed narrow blades to a shoot
    PP, DD, SS = np.repeat(P, 3, 0), _unit(np.repeat(D, 3, 0) + rs.normal(0, 0.28, (len(P) * 3, 3))), np.repeat(S, 3)
    V = np.concatenate(b.V)
    me = bpy.data.meshes.new(f"{name}_wood")
    me.from_pydata(V.tolist(), [], b.F)
    me.materials.append(m_wood)
    V, F = leaf_quads(PP, DD, SS, rs, 0.2)
    V = V.reshape(-1, 4, 3)
    mid = (V[:, 1] + V[:, 3]) / 2
    V[:, 1] = mid + (V[:, 1] - mid) * 0.38
    V[:, 3] = mid + (V[:, 3] - mid) * 0.38
    lv = fast_mesh(f"{name}_needles", V.reshape(-1, 3), F, m_leaf, tone=np.repeat(rs.uniform(0, 1, len(PP)), 4))
    return me, lv


def grass_mesh(name, seed, size, count, hgt, m, blade=0.0032, lean=0.55):
    """A square patch of blades, each three segments, with "tone" and "root" for the shader."""
    rs = np.random.RandomState(seed)
    n = count
    x, y = rs.uniform(0, size, n), rs.uniform(0, size, n)
    a = rs.uniform(0, 6.283, n)
    # tufts: height and tone drift together across the patch
    drift = 0.5 + 0.5 * np.sin(x / size * 6.283 * 2 + seed) * np.sin(y / size * 6.283 * 2 + seed * 1.7)
    h = rs.uniform(*hgt, n) * (0.72 + 0.5 * drift)
    ln = rs.uniform(0.08, lean, n) * h
    dx, dy = np.cos(a), np.sin(a)
    px, py = -dy * blade, dx * blade
    z = np.zeros(n)
    P = np.stack([
        np.stack([x - px, y - py, z], 1), np.stack([x + px, y + py, z], 1),
        np.stack([x + dx * ln * 0.35 + px * 0.85, y + dy * ln * 0.35 + py * 0.85, h * 0.6], 1),
        np.stack([x + dx * ln * 0.35 - px * 0.85, y + dy * ln * 0.35 - py * 0.85, h * 0.6], 1),
        np.stack([x + dx * ln + px * 0.15, y + dy * ln + py * 0.15, h], 1),
        np.stack([x + dx * ln - px * 0.15, y + dy * ln - py * 0.15, h], 1)], 1)
    V = P.reshape(-1, 3)
    b = np.arange(n)[:, None] * 6
    F = np.concatenate([b + np.array([[0, 1, 2, 3]]), b + np.array([[3, 2, 4, 5]])])
    tone = np.repeat(np.clip(drift * 0.55 + rs.uniform(0, 0.5, n), 0, 1), 6)
    me = fast_mesh(name, V, F, m, tone=tone)
    at = me.attributes.new("root", "FLOAT", "POINT")
    at.data.foreach_set("value", np.tile(np.array([1, 1, 0.35, 0.35, 0, 0], np.float32), n))
    return me


def grass_field(name, patches, size, regions, zfun, seed=1, keep=None):
    """Lay the patches over rectangles [(x0, x1, y0, y1)] as linked copies, turned by quarter turns."""
    rs = np.random.RandomState(seed)
    k = 0
    for (x0, x1, y0, y1) in regions:
        nx, ny = max(1, int(round((x1 - x0) / size))), max(1, int(round((y1 - y0) / size)))
        sx, sy = (x1 - x0) / nx, (y1 - y0) / ny
        for i in range(nx):
            for j in range(ny):
                cx, cy = x0 + (i + 0.5) * sx, y0 + (j + 0.5) * sy
                if keep is not None and not keep(cx, cy):
                    continue
                ob = put(bpy.data.objects.new(f"{name}{k}", patches[rs.randint(len(patches))]))
                q = rs.randint(4)
                ob.rotation_euler = (0, 0, q * math.pi / 2)
                off = np.array([(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)][q]) * size
                ob.location = (cx + off[0] * sx / size, cy + off[1] * sy / size, zfun(cx, cy))
                ob.scale = (sx / size, sy / size, rs.uniform(0.85, 1.15)) if q % 2 == 0 else (sy / size, sx / size, rs.uniform(0.85, 1.15))
                k += 1
    return k


def instance(name, me, loc, rot_z=0.0, scale=1.0, tilt=(0.0, 0.0)):
    ob = put(bpy.data.objects.new(name, me))
    ob.location = loc
    ob.rotation_euler = (tilt[0], tilt[1], rot_z)
    ob.scale = (scale, scale, scale) if isinstance(scale, (int, float)) else scale
    return ob


def ribbon(name, centre, v_edges, zfun, m, crown=0.0, hw=None):
    """A strip along a centre line (list of (x, y)) across v in v_edges (metres, left of travel positive); UV is
    (u along, v across) in metres. z = zfun(x, y) plus an optional crown."""
    C = np.array(centre, float)
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    Nl = np.stack([-T[:, 1], T[:, 0]], 1)
    seg = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    V, UV = [], []
    for k, c in enumerate(C):
        for v in v_edges:
            p = c + Nl[k] * v
            z = zfun(p[0], p[1])
            if crown and hw:
                z += crown * max(0.0, 1.0 - (v / hw) ** 2)
            V.append((p[0], p[1], z))
            UV.append((seg[k], v))
    nv = len(v_edges)
    F = [(k * nv + j, (k + 1) * nv + j, (k + 1) * nv + j + 1, k * nv + j + 1) for k in range(len(C) - 1) for j in range(nv - 1)]
    # face up
    a, b, c = (np.array(V[i]) for i in F[0][:3])
    if np.cross(b - a, c - a)[2] < 0:
        F = [f[::-1] for f in F]
    return obj(name, fast_mesh(name, V, F, m, tone=np.full(len(V), 0.5), uv=UV))


def grid(name, x0, x1, y0, y1, step, zfun, m, smooth=True):
    xs = np.linspace(x0, x1, max(2, int(round((x1 - x0) / step)) + 1))
    ys = np.linspace(y0, y1, max(2, int(round((y1 - y0) / step)) + 1))
    X, Y = np.meshgrid(xs, ys)
    Z = zfun(X, Y)
    nx = len(xs)
    I, J = np.meshgrid(np.arange(nx - 1), np.arange(len(ys) - 1))
    a = (J * nx + I).ravel()
    F = np.stack([a, a + 1, a + nx + 1, a + nx], 1)
    V = np.stack([X.ravel(), Y.ravel(), np.broadcast_to(Z, X.shape).ravel()], 1)
    return obj(name, fast_mesh(name, V, F, m, uv=V[:, :2], smooth=smooth))
