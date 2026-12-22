"""The set for the desert road: a straight two-lane highway across the high desert of eastern Oregon.

Plan (metres, Z up). The road runs along +Y (the direction of travel, toward the horizon), centred on x = 0, dead
straight from y = -1500 to y = 9000. Cross-section by |x|: two 3.6 m lanes with a 2% crown; a 0.6 m paved shoulder
(rumble strip, worn white edge line at 3.66); a crushed-rock shoulder to 6.2; a foreslope down to a shallow ditch
(-0.88 at 9.6..11.4); a backslope up to the plain at 16 (z about -0.4); then the plain itself, gently rolling.
The right-of-way fence (steel T-posts every 5 m, wooden H-braces, four strands of barbed wire) stands at |x| = 20.
Delineators (white posts, blank reflectors) every 100 m at |x| = 5.6. A wooden pole line with three wires runs
along the east side at x = 32. Sagebrush and dry bunchgrass are geometry, instanced by geometry nodes, densest
round the cameras and thinning with distance (thin inside the fence and on a bladed 4 m strip outside it); beyond
them the ground carries a shrub speckle. Each sage is a gnarled woody base under 8-20 crumpled foliage clumps with a
fringe of leaf tufts. Three bands of smooth rolling hills ring the plain at about 3.5, 9 and 22 km (a low saddle
where the road goes; the old flat-topped rim is switched off, `mesa=None`). No sign, no number, no text anywhere.
"""
import math

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

import setkit as sk
import desert_road_mats as mt
import house_exterior_word as word

M = mt.M
OBJ = {}
ROAD_HW = 4.25          # paved half width (lanes 3.6 + paved shoulder 0.65)
FENCE_X = 20.0
DELIN_X = 5.6
POLE_X = 32.0
Y0, Y1 = -1500.0, 9000.0


# ---------------------------------------------------------------- noise (numpy, deterministic)
def _vnoise(x, y, seed):
    """Smooth value noise in [-1, 1] on an integer lattice."""
    xi, yi = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = x - xi, y - yi
    ux, uy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)

    def h(i, j):
        n = (i * 374761393 + j * 668265263 + seed * 144269) & 0xFFFFFFFF
        n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
        return (n & 0xFFFF) / 32767.5 - 1.0
    a, b = h(xi, yi), h(xi + 1, yi)
    c, d = h(xi, yi + 1), h(xi + 1, yi + 1)
    return (a + (b - a) * ux) + ((c + (d - c) * ux) - (a + (b - a) * ux)) * uy


def fbm(x, y, scale, octaves=4, seed=1):
    s, amp, tot, norm = 1.0 / scale, 1.0, 0.0, 0.0
    for o in range(octaves):
        tot = tot + amp * _vnoise(x * s, y * s, seed + o * 17)
        norm += amp
        s *= 2.03
        amp *= 0.5
    return tot / norm


def _smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def road_z(x):
    """Top of the asphalt (crowned), for |x| <= ROAD_HW."""
    return 0.08 * (1.0 - np.abs(x) / ROAD_HW)


def terrain_z(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    ax = np.abs(x)
    z = np.where(ax <= ROAD_HW, road_z(np.minimum(ax, ROAD_HW)) - 0.05, 0.0)
    sh = (ax > ROAD_HW) & (ax <= 6.2)
    z = np.where(sh, -0.025 - 0.06 * (ax - ROAD_HW) / (6.2 - ROAD_HW), z)
    fs = (ax > 6.2) & (ax <= 9.6)
    z = np.where(fs, -0.085 - 0.795 * _smooth((ax - 6.2) / 3.4), z)
    di = (ax > 9.6) & (ax <= 11.4)
    z = np.where(di, -0.88, z)
    bs = (ax > 11.4) & (ax <= 16.0)
    z = np.where(bs, -0.88 + 0.48 * _smooth((ax - 11.4) / 4.6), z)
    nat = ax > 16.0
    w = _smooth((ax - 16.0) / 50.0)
    n = 1.7 * fbm(x, y, 480.0, 3, 3) + 0.45 * fbm(x, y, 70.0, 3, 5) + 0.12 * fbm(x, y, 14.0, 2, 9)
    z = np.where(nat, -0.40 + w * n + 0.04 * fbm(x, y, 6.0, 2, 11), z)
    # the ditch and slopes carry a little roughness too
    z = np.where((ax > 6.2) & (ax <= 16.0), z + 0.035 * fbm(x, y, 3.0, 2, 13), z)
    return z


# ---------------------------------------------------------------- helpers
def _link(ob, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def mesh_obj(name, verts, faces, mats, smooth=False, coll=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]):
        me.materials.append(m)
    if smooth:
        me.shade_smooth()
    return _link(bpy.data.objects.new(name, me), coll)


def wire(name, pts, r, m, res=2):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", r, res
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    co = np.ones((len(pts), 4))
    co[:, :3] = np.asarray(pts)
    sp.points.foreach_set("co", co.ravel())
    ob = _link(bpy.data.objects.new(name, cu))
    ob.data.materials.append(m)
    return ob


def sag(a, b, droop, n=8):
    a, b = np.array(a, float), np.array(b, float)
    t = np.linspace(0, 1, n)[:, None]
    p = a + (b - a) * t
    p[:, 2] -= droop * 4 * t[:, 0] * (1 - t[:, 0])
    return p


def _grid_axis(segs):
    out = []
    for a, b, step in segs:
        out += list(np.arange(a, b, step))
    return np.array(sorted(set(np.round(out, 4))))


def _geom_axis(start, end, first, ratio):
    """From start toward end, steps growing by ratio."""
    vals, v, s = [], start, first
    sgn = 1 if end > start else -1
    while (end - v) * sgn > 0:
        vals.append(v)
        v += sgn * s
        s *= ratio
    vals.append(end)
    return vals


# ---------------------------------------------------------------- ground and road
def terrain():
    half = list(_grid_axis([(0.0, 4.0, 2.0), (4.0, 4.3, 0.25), (4.3, 6.2, 0.38), (6.2, 16.0, 0.45),
                            (16.0, 60.0, 1.1), (60.0, 300.0, 4.0)]))
    half += _geom_axis(300.0, 12000.0, 5.0, 1.09)
    half = np.array(sorted(set(np.round(half, 3))))
    xs = np.concatenate([-half[::-1], half[1:]])
    ys = _geom_axis(-150.0, -12000.0, 1.3, 1.045)[::-1] + list(np.arange(-150.0, 720.0, 1.3)) + \
        _geom_axis(720.0, 14000.0, 1.3, 1.04)
    ys = np.array(sorted(set(np.round(ys, 3))))
    X, Yg = np.meshgrid(xs, ys)
    Z = terrain_z(X, Yg)
    nx, ny = len(xs), len(ys)
    V = np.column_stack((X.ravel(), Yg.ravel(), Z.ravel()))
    i = np.arange(nx - 1)
    j = np.arange(ny - 1)
    I, J = np.meshgrid(i, j)
    a = (J * nx + I).ravel()
    F = np.column_stack((a, a + 1, a + nx + 1, a + nx))
    me = bpy.data.meshes.new("terrain")
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(len(F) * 4)
    me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, len(F) * 4, 4, dtype=np.int32))
    me.update(calc_edges=True)
    me.materials.append(M["ground"])
    me.materials.append(M["gravel"])
    cx = np.abs(V[F, 0].mean(axis=1))
    me.polygons.foreach_set("material_index", (cx < 6.3).astype(np.int32))
    me.shade_smooth()
    ob = _link(bpy.data.objects.new("terrain", me))
    OBJ["terrain"] = ob
    print(f"ROAD terrain {nx}x{ny} = {len(V)} verts", flush=True)


def road():
    """The asphalt: crowned, its outer edge dropping 3 cm to the gravel; long, dense across, sparse along."""
    xs = [-ROAD_HW - 0.03, -ROAD_HW, -3.9, -3.66, -1.8, -0.2, 0.0, 0.2, 1.8, 3.66, 3.9, ROAD_HW, ROAD_HW + 0.03]
    ys = _geom_axis(-150.0, Y0, 4.0, 1.05)[::-1] + list(np.arange(-150.0, 720.0, 4.0)) + _geom_axis(720.0, Y1, 4.0, 1.05)
    ys = sorted(set(np.round(ys, 3)))
    V, F = [], []
    nx = len(xs)
    for y in ys:
        for x in xs:
            z = road_z(min(abs(x), ROAD_HW)) if abs(x) <= ROAD_HW + 1e-6 else -0.05
            V.append((x, y, z))
    for j in range(len(ys) - 1):
        for i in range(nx - 1):
            a = j * nx + i
            F.append((a, a + 1, a + nx + 1, a + nx))
    ob = mesh_obj("road", V, F, M["asphalt"])
    OBJ["road"] = ob


# ---------------------------------------------------------------- instancing (geometry nodes)
def _variants_collection(name, objs):
    coll = bpy.data.collections.new(name)
    for o in objs:
        coll.objects.link(o)
    return coll


def instance_field(name, coll, pts, rot, scale, index):
    """Instance the collection's children (in name order) on points: per-point variant index, Euler rotation and
    uniform scale, as attributes."""
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(pts))
    me.vertices.foreach_set("co", np.asarray(pts, np.float32).ravel())
    a = me.attributes.new("variant", "INT", "POINT")
    a.data.foreach_set("value", np.asarray(index, np.int32))
    r = me.attributes.new("rot", "FLOAT_VECTOR", "POINT")
    r.data.foreach_set("vector", np.asarray(rot, np.float32).ravel())
    s = me.attributes.new("scale", "FLOAT", "POINT")
    s.data.foreach_set("value", np.asarray(scale, np.float32))
    me.update()
    ob = _link(bpy.data.objects.new(name, me))
    ng = bpy.data.node_groups.new(name + " gn", "GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gi, go = ng.nodes.new("NodeGroupInput"), ng.nodes.new("NodeGroupOutput")
    ci = ng.nodes.new("GeometryNodeCollectionInfo")
    ci.transform_space = "ORIGINAL"
    ci.inputs["Collection"].default_value = coll
    ci.inputs["Separate Children"].default_value = True
    ci.inputs["Reset Children"].default_value = True
    iop = ng.nodes.new("GeometryNodeInstanceOnPoints")
    iop.inputs["Pick Instance"].default_value = True
    ng.links.new(gi.outputs[0], iop.inputs["Points"])
    ng.links.new(ci.outputs[0], iop.inputs["Instance"])
    for attr, typ, sock in (("variant", "INT", "Instance Index"), ("rot", "FLOAT_VECTOR", "Rotation"),
                            ("scale", "FLOAT", "Scale")):
        na = ng.nodes.new("GeometryNodeInputNamedAttribute")
        na.data_type = typ
        na.inputs["Name"].default_value = attr
        out = [o for o in na.outputs if o.enabled and o.name == "Attribute"][0]
        if sock == "Rotation":
            er = ng.nodes.new("FunctionNodeEulerToRotation")
            ng.links.new(out, er.inputs[0])
            out = er.outputs[0]
        ng.links.new(out, iop.inputs[sock])
    ng.links.new(iop.outputs[0], go.inputs[0])
    mod = ob.modifiers.new("instances", "NODES")
    mod.node_group = ng
    return ob


# ---------------------------------------------------------------- sagebrush and bunchgrass
def _tube(V, F, MI, a, b, ra, rb, mi, sides=5):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    L = np.linalg.norm(d)
    if L < 1e-5:
        return
    d /= L
    up = np.array([0, 0, 1.0]) if abs(d[2]) < 0.95 else np.array([1.0, 0, 0])
    u = np.cross(d, up)
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    k = len(V)
    for c, r in ((a, ra), (b, rb)):
        for s in range(sides):
            t = 2 * math.pi * s / sides
            V.append(tuple(c + r * (math.cos(t) * u + math.sin(t) * v)))
    for s in range(sides):
        s2 = (s + 1) % sides
        F.append((k + s, k + s2, k + sides + s2, k + sides + s))
        MI.append(mi)


_ICO = None


def _ico():
    """The unit icosphere (320 faces) the foliage clumps are cut from: vertices and triangles."""
    global _ICO
    if _ICO is None:
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        V = np.array([v.co[:] for v in bm.verts])
        F = np.array([[v.index for v in f.verts] for f in bm.faces])
        bm.free()
        _ICO = (V, F)
    return _ICO


def _lumpy(rng, dirs, amp):
    """Smooth random lumps over unit directions: a few random spherical waves."""
    d = np.zeros(len(dirs))
    for _ in range(5):
        k = rng.normal(0, 1, 3)
        k /= np.linalg.norm(k)
        f = rng.uniform(1.5, 4.0)
        d += np.sin(f * (dirs @ k) * math.pi + rng.uniform(0, 2 * math.pi)) / 5.0
    return 1.0 + amp * d


def sage_mesh(name, rng, H, W):
    """One big sagebrush, H tall and W across: a short gnarled woody base (3-5 bent stems from one crown, shredded
    grey bark) under 8-20 overlapping foliage clumps (noise-displaced icospheres, 0.15-0.35 m) on a lumpy dome, each
    clump its own silver grey-green (+/-15 %), darker underneath and inside, with a fringe of small leaf tufts so the
    silhouette is soft; a few bare dead twigs; a disc of dark litter underneath."""
    V, F, MI, TONE = [], [], [], []
    R = W / 2
    # woody base
    n_main = rng.randint(3, 6)
    lean0 = rng.uniform(0, 2 * math.pi)
    tops = []
    for k in range(n_main):
        ang = lean0 + 2 * math.pi * k / n_main + rng.normal(0, 0.35)
        rt = rng.uniform(0.015, 0.03) * (0.7 + 0.3 * H)
        p = np.array([rng.normal(0, 0.02), rng.normal(0, 0.02), -0.04])
        reach = rng.uniform(0.25, 0.6) * R
        zt = H * rng.uniform(0.3, 0.5)
        segs = 4
        for i in range(1, segs + 1):
            t = i / segs
            q = np.array([reach * t * math.cos(ang), reach * t * math.sin(ang), zt * t ** 0.8]) + rng.normal(0, 0.03, 3) * (0 < i < segs)
            _tube(V, F, MI, p, q, rt * (1 - 0.15 * (i - 1)), rt * (1 - 0.15 * i), 0, sides=5)
            TONE += [0.0] * 5
            p = q
        tops.append(p)
        # a fork or two out of each stem
        for _ in range(rng.randint(1, 3)):
            a2 = ang + rng.normal(0, 0.8)
            e = p + np.array([0.3 * R * math.cos(a2), 0.3 * R * math.sin(a2), H * rng.uniform(0.12, 0.3)])
            _tube(V, F, MI, p, e, rt * 0.45, rt * 0.2, 0, sides=4)
            TONE += [0.0] * 4
    for _ in range(rng.randint(2, 5)):
        a2 = rng.uniform(0, 2 * math.pi)
        s0 = np.array([0.35 * R * math.cos(a2), 0.35 * R * math.sin(a2), H * 0.5])
        e = np.array([1.05 * R * math.cos(a2 + 0.2), 1.05 * R * math.sin(a2 + 0.2), H * rng.uniform(0.75, 1.05)])
        _tube(V, F, MI, s0, e, 0.005, 0.0015, 0, sides=3)
        TONE += [0.0] * 3
    # foliage clumps
    IV, IF = _ico()
    n_cl = int(np.clip(round(8 + 12 * (W - 0.5) / 0.8 + rng.randint(-1, 2)), 8, 20))
    for c in range(n_cl):
        rc = rng.uniform(0.15, 0.35) * min(1.0, 0.55 + 0.45 * W / 1.3) * (0.75 if H < 0.6 else 1.0)
        th = rng.uniform(0, 2 * math.pi)
        rr = R - rc * 0.7
        rho = rr * math.sqrt(rng.uniform(0.0, 1.0))
        dome = math.sqrt(max(0.0, 1 - (rho / max(R, 1e-3)) ** 2))
        cz = H - rc * 0.8 - (H * 0.42) * (1 - dome) + rng.normal(0, 0.04)
        cz = max(cz, rc * 0.9 + H * 0.18)
        centre = np.array([rho * math.cos(th), rho * math.sin(th), cz])
        dirs = IV.copy()
        d = dirs * (_lumpy(rng, dirs, 0.3) * rng.uniform(0.86, 1.12, len(dirs)))[:, None] * rc   # crumpled, not a puff
        d[:, 2] *= rng.uniform(0.68, 0.85)
        verts = centre + d
        k0 = len(V)
        V += [tuple(v) for v in verts]
        base = float(np.clip(0.6 + rng.uniform(-0.15, 0.15) * 1.5, 0.3, 0.9))
        for tri in IF:
            F.append(tuple(int(k0 + i) for i in tri))
            MI.append(1)
            nz = dirs[tri].mean(axis=0)[2]
            zf = verts[tri][:, 2].mean() / max(H, 1e-3)
            TONE.append(float(np.clip(base - 0.32 * max(0.0, -nz) - 0.18 * max(0.0, 0.55 - zf), 0.0, 1.0)))
        # a fringe of small leaf tufts standing out of the clump
        for _ in range(int(80 + 380 * rc)):
            u = rng.normal(0, 1, 3)
            u /= np.linalg.norm(u)
            if u[2] < -0.4:
                continue
            p = centre + u * rc * rng.uniform(0.8, 1.08) * np.array([1, 1, 0.8])
            L = rng.uniform(0.04, 0.09)
            Wd = rng.uniform(0.01, 0.02)
            dvec = u + rng.normal(0, 0.45, 3)
            dvec[2] = abs(dvec[2]) + 0.2
            dvec /= np.linalg.norm(dvec)
            side = np.cross(dvec, rng.normal(0, 1, 3))
            side /= (np.linalg.norm(side) + 1e-9)
            k = len(V)
            V += [tuple(p - side * Wd * 0.25), tuple(p + side * Wd * 0.25), tuple(p + dvec * L + side * Wd * 0.5),
                  tuple(p + dvec * L - side * Wd * 0.5)]
            F.append((k, k + 1, k + 2, k + 3))
            MI.append(1)
            TONE.append(float(np.clip(base + rng.normal(-0.02, 0.1), 0.0, 1.0)))
    # litter disc
    k = len(V)
    nr = 14
    V.append((0, 0, 0.012))
    for s_ in range(nr):
        a = 2 * math.pi * s_ / nr
        rr = R * rng.uniform(0.7, 1.05)
        V.append((rr * math.cos(a), rr * math.sin(a), 0.01))
    for s_ in range(nr):
        F.append((k, k + 1 + s_, k + 1 + (s_ + 1) % nr))
        MI.append(2)
        TONE.append(0.0)
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.update()
    me.polygons.foreach_set("material_index", np.asarray(MI, np.int32))
    at = me.attributes.new("tone", "FLOAT", "FACE")
    at.data.foreach_set("value", np.asarray(TONE, np.float32))
    for m in (M["sage wood"], M["sage leaves"], M["litter"]):
        me.materials.append(m)
    me.shade_smooth()
    return bpy.data.objects.new(name, me)


def tuft_mesh(name, rng, per=(26, 52), h=(0.15, 0.5), spread=0.06, lean=0.7):
    """A dry bunchgrass tuft: tapered, curved blades from one crown (house_exterior's blades, one tuft)."""
    V, F, tone, root = [], [], [], []
    n = rng.randint(per[0], per[1] + 1)
    t0 = rng.uniform(0, 1)
    hh = rng.uniform(*h)
    for _ in range(n):
        ang = rng.uniform(0, 2 * math.pi)
        r = abs(rng.normal(0, spread))
        bx_, by_ = r * math.cos(ang), r * math.sin(ang)
        bh = hh * rng.uniform(0.55, 1.1)
        w = rng.uniform(0.0035, 0.0075) * (1 + bh)
        dirn = ang + rng.normal(0, 0.6)
        lx, ly = math.cos(dirn), math.sin(dirn)
        bend = rng.uniform(0.15, 0.6) * lean * bh
        px, py = -ly, lx
        k = len(V)
        pts = []
        for s in (0.0, 0.45, 0.8, 1.0):
            off = bend * s * s
            ww = w * (1 - s) ** 0.8 if s < 1 else 0.0
            x, y, z = bx_ + lx * off, by_ + ly * off, bh * s - 0.02 * (s == 0)
            pts.append(((x - px * ww, y - py * ww, z), (x + px * ww, y + py * ww, z)))
        for a, b in pts[:-1]:
            V += [a, b]
        V.append(pts[-1][0])
        F += [(k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 5, k + 4), (k + 4, k + 5, k + 6)]
        tv = min(1.0, max(0.0, t0 + rng.normal(0, 0.18)))
        tone += [tv] * 3
        root += [1.0, 0.4, 0.0]
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.update()
    at = me.attributes.new("tone", "FLOAT", "FACE")
    at.data.foreach_set("value", np.asarray(tone, np.float32))
    rt = me.attributes.new("root", "FLOAT", "FACE")
    rt.data.foreach_set("value", np.asarray(root, np.float32))
    me.materials.append(M["dry grass"])
    me.shade_smooth()
    return bpy.data.objects.new(name, me)


def rabbit_mesh(name, rng, H, W, stems):
    """A rabbitbrush in late-autumn flower: a rounded dome of thin green-gold stems from one crown, each ending in a
    ragged flat head of old-gold flowers."""
    V, F, tone, root, head = [], [], [], [], []
    t0 = rng.uniform(0.3, 0.7)

    def face(f, t, r, hd):
        F.append(f)
        tone.append(min(1.0, max(0.0, t)))
        root.append(r)
        head.append(hd)
    for _ in range(stems):
        a = rng.uniform(0, 2 * math.pi)
        u = math.sqrt(rng.uniform(0, 1))
        r1 = 0.5 * W * u * rng.uniform(0.85, 1.12)
        z1 = H * (0.52 + 0.48 * math.sqrt(max(0.0, 1.0 - u * u))) * rng.uniform(0.82, 1.08)
        lx, ly = math.cos(a), math.sin(a)
        r0 = 0.10 * W * u
        b = rng.uniform(0, 2 * math.pi)
        wx, wy = math.cos(b), math.sin(b)
        w = rng.uniform(0.0025, 0.0045)
        tv = t0 + rng.normal(0, 0.2)
        k = len(V)
        for s in (0.0, 0.5, 1.0):
            r = r0 + (r1 - r0) * s ** 1.25
            z = z1 * s - 0.02 * (s == 0)
            V.append((r * lx - wx * w, r * ly - wy * w, z))
            V.append((r * lx + wx * w, r * ly + wy * w, z))
        face((k, k + 1, k + 3, k + 2), tv, 1.0, 0.0)
        face((k + 2, k + 3, k + 5, k + 4), tv, 0.25, 0.0)
        hs = rng.uniform(0.014, 0.030)
        for q in range(3):                                        # the head: three small leaves of flower at odd angles
            n = rng.normal(0, 1, 3) + np.array([0.6 * lx, 0.6 * ly, 0.9])
            n /= np.linalg.norm(n)
            e1 = np.cross(n, rng.normal(0, 1, 3))
            e1 /= np.linalg.norm(e1) + 1e-9
            e2 = np.cross(n, e1)
            c = np.array([r1 * lx, r1 * ly, z1]) + rng.normal(0, 0.010, 3)
            k = len(V)
            V.extend(tuple(c + hs * p) for p in (e1, 0.8 * e2, -e1, -0.8 * e2))
            face((k, k + 1, k + 2, k + 3), rng.uniform(0, 1), 0.0, 1.0)
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.update()
    for key, vals in (("tone", tone), ("root", root), ("head", head)):
        at = me.attributes.new(key, "FLOAT", "FACE")
        at.data.foreach_set("value", np.asarray(vals, np.float32))
    me.materials.append(M["rabbitbrush"])
    return bpy.data.objects.new(name, me)


# where the cameras live: the field is densest round these stretches of road, and thins with distance from them
FOCI = [(-60.0, -200.0, 760.0, 1.0)]          # (x, y0, y1, weight): a segment of interest along the road


# the word that stands at the stop (house_exterior_word): capitals' height (m), the middle (x, y), the turn from +X
WORD_ONTARIO = ("ONTARIO, OREGON", 0.47, (-3.2, 507.0), -12.0)
STOP_EYE = (-5.3, 496.0)


def _clear_of_word(x, y):
    """False for plants between the stop's lens and the place of its word (in every plate, with the word or without)."""
    text, size, (cx, cy), yaw = WORD_ONTARIO
    half, a = word.layout(text)[1] * size / 2 + 0.3, math.radians(yaw)
    ends = [math.atan2(cx + s * half * math.cos(a) - STOP_EYE[0], cy + s * half * math.sin(a) - STOP_EYE[1]) for s in (-1, 1)]
    dx, dy = np.asarray(x) - STOP_EYE[0], np.asarray(y) - STOP_EYE[1]
    ang = np.arctan2(dx, dy)
    return ~((ang > ends[0]) & (ang < ends[1]) & (dy > 0.0) & (dy < cy - STOP_EYE[1] + 1.2))


def _density(x, y, near, far, r0, r1):
    d = np.full(x.shape, 1e9)
    for fx, y0, y1, _ in FOCI:
        yy = np.clip(y, y0, y1)
        d = np.minimum(d, np.hypot(np.maximum(0.0, np.abs(x) - 0.0) * 1.0, y - yy))
    fall = near * np.minimum(1.0, (r0 / np.maximum(d, 1e-3)) ** 1.5)
    return np.maximum(fall, far * (d < r1)), d


def _sample(rng, x0, x1, y0, y1, dmax, dens_fn):
    n = int((x1 - x0) * (y1 - y0) * dmax)
    x = rng.uniform(x0, x1, n)
    y = rng.uniform(y0, y1, n)
    keep = rng.uniform(0, dmax, n) < dens_fn(x, y)
    return x[keep], y[keep]


def _sample_grid(rng, x0, x1, y0, y1, dmax, dens_fn):
    """Poisson-like: a jittered grid at the top density, thinned by the density field (no clumping, no overlaps)."""
    step = 1.0 / math.sqrt(dmax)
    gx, gy = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step))
    x = gx.ravel() + rng.uniform(-0.32, 0.32, gx.size) * step
    y = gy.ravel() + rng.uniform(-0.32, 0.32, gy.size) * step
    keep = rng.uniform(0, dmax, x.size) < dens_fn(x, y)
    return x[keep], y[keep]


def vegetation():
    rng = np.random.RandomState(21)
    sages = [sage_mesh(f"v{k:03d}_sage", rng, H, W) for k, (H, W) in enumerate(
        [(0.55, 0.75), (0.75, 0.95), (0.95, 1.2), (0.62, 0.85), (1.1, 1.3), (0.42, 0.55), (0.85, 1.05), (0.7, 1.1)])]
    sage_coll = _variants_collection("sage variants", sages)
    tufts = [tuft_mesh(f"v{k:03d}_tuft", rng, h=hh) for k, hh in enumerate(
        [(0.15, 0.3), (0.2, 0.4), (0.25, 0.5), (0.12, 0.25), (0.3, 0.55), (0.18, 0.35)])]
    # and low loose cheatgrass, wider than it is tall, that fills between the bunches
    tufts += [tuft_mesh(f"v{k:03d}_tuft", rng, per=(40, 70), h=hh, spread=sp, lean=1.3) for k, hh, sp in
              ((6, (0.08, 0.16), 0.20), (7, (0.10, 0.20), 0.26), (8, (0.07, 0.14), 0.16))]
    tuft_coll = _variants_collection("tuft variants", tufts)

    def sage_d(x, y):
        dn, dist = _density(x, y, 0.34, 0.004, 140.0, 1800.0)
        ax = np.abs(x)
        row = np.where(ax < 11.5, 0.0, np.where(ax < FENCE_X - 0.6, 0.18,        # inside the fence: few, small
                       np.where(ax < FENCE_X + 4.0, 0.3, 1.0)))                  # a bladed strip along the fence
        patch = np.clip(0.75 + 0.6 * fbm(x, y, 35.0, 2, 41), 0.15, 1.3)
        return dn * row * patch

    def tuft_d(x, y):
        dn, dist = _density(x, y, 1.45, 0.0, 70.0, 500.0)
        ax = np.abs(x)
        row = np.where(ax < 5.9, 0.0, np.where(ax < 6.6, 0.5, np.where(ax < FENCE_X + 1.5, 1.35, 0.55)))
        patch = np.clip(0.7 + 0.7 * fbm(x, y, 20.0, 2, 43), 0.05, 1.4)
        return dn * row * patch

    # near box (dense sampling) and a far box (sparser) for each field
    xs, ys = [], []
    for (x0, x1, y0, y1) in ((-260, 260, -380, 1000), (-1800, 1800, -1600, 3200)):
        fn = _sample_grid if x0 > -300 else _sample
        x, y = fn(rng, x0, x1, y0, y1, 0.36, sage_d)
        if x0 < -300:
            inner = (np.abs(x) < 260) & (y > -380) & (y < 1000)
            x, y = x[~inner], y[~inner]
        xs.append(x)
        ys.append(y)
    x, y = np.concatenate(xs), np.concatenate(ys)
    n = len(x)
    z = terrain_z(x, y) - 0.035
    _, dist = _density(x, y, 1, 1, 1, 2)
    big = np.clip((dist - 300.0) / 1200.0, 0.0, 1.0)            # far ones a bit bigger: they read as the mass
    sc = rng.uniform(0.75, 1.2, n) * (1.0 + 0.35 * big) * np.where(np.abs(x) < FENCE_X, 0.7, 1.0)
    rot = np.column_stack((rng.normal(0, 0.05, n), rng.normal(0, 0.05, n), rng.uniform(0, 2 * math.pi, n)))
    idx = rng.randint(0, len(sages), n)
    OBJ["sage"] = instance_field("sage_field", sage_coll, np.column_stack((x, y, z)), rot, sc, idx)
    print(f"ROAD sage instances {n}", flush=True)

    # rabbitbrush: along the ditch and the fence, where the road's water runs, and scattered in drifts beyond
    gold = [rabbit_mesh(f"v{k:03d}_rabbit", rng, H, W, n) for k, (H, W, n) in enumerate(
        [(0.62, 0.80, 330), (0.80, 1.05, 460), (0.48, 0.62, 240), (0.70, 0.95, 380)])]
    gold_coll = _variants_collection("rabbitbrush variants", gold)

    def rabbit_d(x, y):
        dn, dist = _density(x, y, 1.0, 0.012, 160.0, 1500.0)
        ax = np.abs(x)
        row = np.where(ax < 7.2, 0.0, np.where(ax < 12.0, 0.085, np.where(ax < FENCE_X + 3.0, 0.11, 0.060)))
        patch = np.clip(0.35 + 1.5 * fbm(x, y, 26.0, 2, 47), 0.0, 1.5)
        return dn * row * patch
    x, y = _sample(rng, -420, 420, -380, 1500, 0.17, rabbit_d)
    keep = _clear_of_word(x, y)
    x, y = x[keep], y[keep]
    n = len(x)
    rot = np.column_stack((rng.normal(0, 0.06, n), rng.normal(0, 0.06, n), rng.uniform(0, 2 * math.pi, n)))
    OBJ["rabbit"] = instance_field("rabbit_field", gold_coll, np.column_stack((x, y, terrain_z(x, y) - 0.02)), rot,
                                   rng.uniform(0.7, 1.3, n), rng.randint(0, len(gold), n))
    print(f"ROAD rabbitbrush instances {n}", flush=True)

    x, y = _sample(rng, -240, 240, -300, 900, 2.0, tuft_d)
    keep = _clear_of_word(x, y)
    x, y = x[keep], y[keep]
    n = len(x)
    z = terrain_z(x, y) - 0.01
    rot = np.column_stack((rng.normal(0, 0.08, n), rng.normal(0, 0.08, n), rng.uniform(0, 2 * math.pi, n)))
    OBJ["grass"] = instance_field("grass_field", tuft_coll, np.column_stack((x, y, z)), rot,
                                  rng.uniform(0.7, 1.35, n), rng.randint(0, len(tufts), n))
    print(f"ROAD grass instances {n}", flush=True)


# ---------------------------------------------------------------- the fence
def _tpost_mesh(name, h=1.12):
    """A studded steel T-post: flange and web, an anchor plate at the ground line; origin at the ground."""
    bm = bmesh.new()
    for size, loc in (((0.038, 0.007, h + 0.45), (0, 0, (h - 0.45) / 2)), ((0.007, 0.03, h + 0.45), (0, 0.015, (h - 0.45) / 2)),
                      ((0.1, 0.004, 0.17), (0, 0.004, -0.05))):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(loc) @ Matrix.Diagonal((*size, 1)))
    # studs on the face, every 5 cm up the upper half
    for k in range(int(h / 0.05)):
        z = 0.2 + k * 0.05
        if z > h - 0.03:
            break
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0.033, z)) @ Matrix.Diagonal((0.012, 0.006, 0.01, 1)))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(M["t-post"])
    ob = bpy.data.objects.new(name, me)
    return ob


def _barb_mesh(name):
    """Two short wires twisted round the strand: four points sticking out."""
    V, F, MI = [], [], []
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        d = np.array([0.006 * math.sin(k), math.cos(a), math.sin(a)])
        d /= np.linalg.norm(d)
        _tube(V, F, MI, (0, 0, 0), tuple(d * 0.016), 0.0011, 0.0004, 0, sides=3)
    _tube(V, F, MI, (-0.006, 0, 0), (0.006, 0, 0), 0.0024, 0.0024, 0, sides=5)
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.update()
    me.materials.append(M["barb"])
    return bpy.data.objects.new(name, me)


STRANDS = (0.42, 0.67, 0.92, 1.12)


def fences(barb_windows):
    rng = np.random.RandomState(5)
    posts = [_tpost_mesh(f"v{k:03d}_tpost", h) for k, h in enumerate((1.1, 1.13, 1.08))]
    for p in posts:
        p["paint_top"] = 0.0
    painted = _tpost_mesh("v003_tpost_painted", 1.12)
    painted["paint_top"] = 1.0
    coll = _variants_collection("tpost variants", posts + [painted])
    barb = _barb_mesh("v000_barb")
    barb_coll = _variants_collection("barb variants", [barb])
    P, R, S, I = [], [], [], []
    BP, BR = [], []
    for side in (-1, 1):
        ys = np.arange(-600.0, 3200.0, 5.0) + rng.uniform(-0.25, 0.25, 760)
        x = side * FENCE_X + rng.uniform(-0.08, 0.08, len(ys))
        kk = np.arange(len(ys))
        brace = ((kk + (0 if side > 0 else 13)) % 40 == 20) | ((kk + (0 if side > 0 else 13)) % 40 == 21)
        tops = []
        for k, (xx, yy) in enumerate(zip(x, ys)):
            zg = float(terrain_z(xx, yy))
            if brace[k]:
                # a wooden brace post (two make an H-brace with a rail between)
                sk.cyl(f"fence_wood_{side}_{k}", 0.075, 2.0, (xx, yy, zg + 0.35), M["post wood"], verts=10, r2=0.068)
                tops.append((xx, yy, zg, 0.0))
                continue
            P.append((xx, yy, zg - 0.01))
            lean = (rng.normal(0, 0.03), rng.normal(0, 0.03))
            R.append((lean[0], lean[1], (0 if side > 0 else math.pi) + rng.normal(0, 0.15)))
            S.append(1.0)
            I.append(3 if rng.uniform() < 0.25 else rng.randint(0, 3))
            tops.append((xx + lean[1] * 0.6, yy - lean[0] * 0.6, zg, 0.0))
        # H-brace rails between consecutive wooden posts
        for k in range(len(ys) - 1):
            if brace[k] and brace[k + 1]:
                a, b = tops[k], tops[k + 1]
                d = Vector((b[0] - a[0], b[1] - a[1], 0))
                rail = sk.cyl(f"fence_rail_{side}_{k}", 0.045, d.length, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2,
                                                                         (a[2] + b[2]) / 2 + 1.0), M["post wood"], verts=8)
                rail.rotation_mode = "QUATERNION"
                rail.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
                wire(f"fence_bracewire_{side}_{k}", [(a[0], a[1], a[2] + 1.05), (b[0], b[1], b[2] + 0.12)], 0.002, M["fence wire"])
        for wk, hz in enumerate(STRANDS):
            pts = []
            for k in range(len(tops) - 1):
                a = (tops[k][0], tops[k][1], tops[k][2] + hz)
                b = (tops[k + 1][0], tops[k + 1][1], tops[k + 1][2] + hz)
                seg = sag(a, b, 0.012 + 0.02 * rng.uniform(), n=5)
                pts.append(seg if not pts else seg[1:])
            pts = np.concatenate(pts)
            wire(f"fence_wire_{side}_{wk}", pts, 0.0013, M["fence wire"], res=1)
            # barbs where a camera is close to the wire
            for (ws, wy0, wy1) in barb_windows:
                if ws != side:
                    continue
                sel = pts[(pts[:, 1] > wy0) & (pts[:, 1] < wy1)]
                if len(sel) < 2:
                    continue
                seglen = np.linalg.norm(np.diff(sel, axis=0), axis=1)
                cum = np.concatenate([[0], np.cumsum(seglen)])
                ts = np.arange(rng.uniform(0, 0.12), cum[-1], 0.127)
                bx = np.interp(ts, cum, sel[:, 0])
                by = np.interp(ts, cum, sel[:, 1])
                bz = np.interp(ts, cum, sel[:, 2])
                BP += list(zip(bx, by, bz))
                BR += [(rng.uniform(0, 6.28), 0.0, math.pi / 2) for _ in ts]
    OBJ["tposts"] = instance_field("tpost_field", coll, P, R, S, I)
    if BP:
        OBJ["barbs"] = instance_field("barb_field", barb_coll, BP, BR, [1.0] * len(BP), [0] * len(BP))
    print(f"ROAD fence: {len(P)} T-posts, {len(BP)} barbs", flush=True)


# ---------------------------------------------------------------- delineators
DELINEATORS = []


def delineators():
    """White flexible posts with a blank reflector near the top, every 100 m both sides. Each reflector is its own
    object with a 'glint' property (set per camera)."""
    post_me = None
    refl_me = None
    rng = np.random.RandomState(8)
    for side in (-1, 1):
        for y in np.arange(-500.0, 6000.0, 100.0) + (0.0 if side > 0 else 50.0):
            x = side * DELIN_X + rng.uniform(-0.1, 0.1)
            zg = float(terrain_z(x, y))
            post = sk.box(f"delin_{side}_{int(y)}", (0.085, 0.022, 1.25), (x, y, zg + 1.25 / 2 - 0.12), M["delineator"], bevel=0.008)
            if post_me is None:
                post_me = post.data
            else:
                old = post.data
                post.data = post_me
                bpy.data.meshes.remove(old)
            post.rotation_euler = (rng.normal(0, 0.03), rng.normal(0, 0.03), rng.normal(0, 0.05))
            # reflector on the face toward the traffic of that side (and a smaller one on the back)
            ry = -1 if side > 0 else 1
            refl = sk.box(f"delin_refl_{side}_{int(y)}", (0.072, 0.006, 0.16), (0, ry * 0.0125, 0.94), M["reflector"], bevel=0.003)
            if refl_me is None:
                refl_me = refl.data
            else:
                old = refl.data
                refl.data = refl_me
                bpy.data.meshes.remove(old)
            refl.parent = post
            refl.location = (0, ry * 0.0125, 0.47)          # 0.9-1.06 m above the ground
            refl["glint"] = 0.0
            DELINEATORS.append((side, y, refl))
    print(f"ROAD delineators {len(DELINEATORS)}", flush=True)


def set_glints(car_xy=None, strength=0.0):
    """Reflectors catch a vehicle's headlights ahead of it (night): bright near, falling off with distance."""
    for side, y, refl in DELINEATORS:
        g = 0.0
        if car_xy is not None and strength > 0:
            d = y - car_xy[1]
            if 12.0 < d < 520.0 and side > 0:
                g = strength * min(1.0, (40.0 / d) ** 1.3)
            elif 12.0 < d < 260.0:
                g = 0.25 * strength * min(1.0, (40.0 / d) ** 1.6)
        refl["glint"] = g


# ---------------------------------------------------------------- the pole line
def _pole_mesh(name, rng, h=9.5):
    bm = bmesh.new()
    def cyl(r1, r2, depth, loc, rot=None, segs=12):
        mtx = Matrix.Translation(loc)
        if rot is not None:
            mtx = mtx @ rot
        bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r1, radius2=r2, depth=depth, matrix=mtx)
    cyl(0.15, 0.11, h + 1.8, (0, 0, h / 2 - 0.9), segs=14)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, h - 0.55)) @ Matrix.Diagonal((0.1, 2.3, 0.1, 1)))
    for dy in (-0.95, -0.3, 0.95):
        cyl(0.042, 0.035, 0.15, (0, dy, h - 0.42), segs=10)
    for s in (-1, 1):
        a, b = Vector((0.07, s * 0.7, h - 0.58)), Vector((0.07, 0, h - 1.25))
        d = b - a
        cyl(0.012, 0.012, d.length, (a + b) / 2, Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4(), 6)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(M["pole wood"])
    me.shade_smooth()
    return bpy.data.objects.new(name, me)


def pole_line():
    rng = np.random.RandomState(13)
    poles = [_pole_mesh(f"v{k:03d}_pole", rng, h) for k, h in enumerate((9.4, 9.8, 9.2))]
    coll = _variants_collection("pole variants", poles)
    ys = np.arange(-700.0, 7000.0, 92.0) + rng.uniform(-3, 3, len(np.arange(-700.0, 7000.0, 92.0)))
    P, R, S, I, tops = [], [], [], [], []
    hs = (9.4, 9.8, 9.2)
    for y in ys:
        x = POLE_X + rng.uniform(-0.3, 0.3)
        zg = float(terrain_z(x, y))
        k = rng.randint(0, 3)
        lean = (rng.normal(0, 0.012), rng.normal(0, 0.012))
        P.append((x, y, zg))
        R.append((lean[0], lean[1], math.pi / 2 + rng.normal(0, 0.03)))
        S.append(1.0)
        I.append(k)
        h = hs[k]
        # the crossarm runs along the pole's local Y; turned 90 degrees, local Y is world -X
        tops.append([(x + 0.95, y, zg + h - 0.34), (x + 0.3, y, zg + h - 0.34), (x - 0.95, y, zg + h - 0.34)])
    OBJ["poles"] = instance_field("pole_field", coll, P, R, S, I)
    for w in range(3):
        pts = []
        for a, b in zip(tops[:-1], tops[1:]):
            seg = sag(a[w], b[w], 0.9 + 0.15 * w, n=14)
            pts.append(seg if not pts else seg[1:])
        wire(f"line_{w}", np.concatenate(pts), 0.007, M["power line"], res=1)
    print(f"ROAD pole line {len(P)} poles", flush=True)


# ---------------------------------------------------------------- the hills
def _profile(ang, seed, comps):
    rng = np.random.RandomState(seed)
    p = np.zeros_like(ang)
    for f, a in comps:
        p += a * np.sin(f * ang + rng.uniform(0, 2 * math.pi))
    return (p - p.min()) / (p.max() - p.min())


def hill_band(name, r0, rc, r1, hmin, hmax, seed, mat, mesa=None, saddle=None, na=1400, nr=30, relief=0.35, rscale=900.0):
    """A ring of hills: rises from below the plain at r0 to a crest near rc, falls back toward r1. The skyline is a
    few long, smooth waves (no teeth); the body carries 2D relief (spurs and draws) so the overcast and the low sun
    shade its slopes."""
    ang = np.linspace(0, 2 * math.pi, na, endpoint=False)
    prof = _profile(ang, seed, ((2, 1.0), (3, 0.8), (5, 0.5), (8, 0.28), (13, 0.12)))
    h = hmin + (hmax - hmin) * prof ** 1.1
    if saddle is not None:
        c, w, depth = saddle
        da = np.angle(np.exp(1j * (ang - c)))
        h = h * (1 - depth * np.exp(-(da / w) ** 2))
    mesa_m = np.zeros_like(ang)
    if mesa is not None:
        c, w, mh = mesa
        da = np.abs(np.angle(np.exp(1j * (ang - c))))
        mesa_m = 1 - _smooth((da - w) / 0.06)
        h = np.maximum(h, mesa_m * mh)
    rs = np.concatenate([np.linspace(r0, rc, nr // 2, endpoint=False), np.linspace(rc, r1, nr - nr // 2)])
    V = []
    for i, r in enumerate(rs):
        if r <= rc:
            t = (r - r0) / (rc - r0)
            env_s = _smooth(t) ** 0.85
            env_m = np.clip(t * 5.0, 0, 1)
        else:
            t = (r - rc) / (r1 - rc)
            env_s = 1 - 0.5 * _smooth(t)
            env_m = np.full_like(ang, 1 - 0.12 * t)
        env = env_s * (1 - mesa_m) + env_m * mesa_m
        x, y = r * np.cos(ang), r * np.sin(ang)
        rel = 1.0 + relief * (fbm(x, y, rscale, 4, seed + 7) + 0.5 * fbm(x, y, rscale * 0.3, 3, seed + 9)) * (1 - 0.6 * mesa_m)
        z = np.where(i == 0, -6.0, h * env * rel)
        V += list(zip(x, y, z))
    F = []
    for i in range(nr - 1):
        for j in range(na):
            a, b = i * na + j, i * na + (j + 1) % na
            F.append((a, b, b + na, a + na))
    ob = mesh_obj(name, V, F, mat, smooth=True)
    OBJ[name] = ob
    return ob


def hills():
    # theta from +X anticlockwise: the road heads up +Y (90 degrees)
    n = math.radians
    hill_band("hills_a", 3000.0, 3900.0, 5400.0, 20.0, 80.0, 31, M["hills near"],
              mesa=None, saddle=(n(90.0), n(10.0), 0.75), relief=0.4, rscale=700.0)
    hill_band("hills_b", 7400.0, 9300.0, 11800.0, 90.0, 280.0, 37, M["hills far"], saddle=(n(92.0), n(7.0), 0.55),
              relief=0.35, rscale=1500.0)
    hill_band("hills_c", 16500.0, 21500.0, 27000.0, 330.0, 700.0, 41, M["hills far"], relief=0.3, rscale=3000.0)


# ---------------------------------------------------------------- all of it
def build(barb_windows):
    OBJ.clear()
    DELINEATORS.clear()
    terrain()
    road()
    fences(barb_windows)
    delineators()
    pole_line()
    hills()
    vegetation()
    print(f"ROAD set: {len(bpy.data.objects)} objects", flush=True)
