"""The lake_town set: Garden City, Utah, on the west shore of Bear Lake (generic: no real building, sign or address).

World axes: x east (toward and across the lake), y north, z up; the lake surface is z = 0. The west shore runs north
and south at x = xs(y) (gently curving). Along it, 30 m inland, the two-lane shore road; the main street comes down
the bench from the west at y = 0 and meets it at a T; a residential cross street runs north-south at x = -300.

Built here: the near ground (one height function, a fine mesh round the town), the far ring of land (the east-shore
range across the water, the low hills at the lake's ends, the Bear River Range behind the town), the lake, the roads
with their lines, power poles and lines, cobra-head street lamps, the commercial strip (motel, store, cafe, shops,
cabins, all signs blank), sage and dry grass, trees, the beach with its dock and rocks, a few cold lights on the far
shore. The family house is lake_town_house.py; the parked cars lake_town_cars.py.
"""
import math
import random

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

import setkit as sk
import lake_town_mats as mt

M = mt.M
LIGHTS = []        # dict(name, ob, power, group)
OBJ = {}
HALOS = []

ROAD_S = -30.0     # the shore road's centre line, metres from the waterline (negative: inland)
NEAR = (-760.0, 30.0, -650.0, 650.0)     # the fine near-ground rectangle (x0, x1, y0, y1)


# ---------------------------------------------------------------- the ground function
def xs(y):
    """The west shore's waterline (x) at y."""
    return 2.0e-5 * np.asarray(y, float) ** 2


def bank_w(y):
    """The bench's front slope is drawn out where the main street climbs it (at y = 0)."""
    return 10.0 + 50.0 * np.exp(-(np.asarray(y, float) / 40.0) ** 2)


def _smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def h_base(x, y):
    """Ground height without noise: lake floor, beach, bank, the road's level bench, then the town's bench rising
    west (concave, steeper inland)."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    x, y = np.broadcast_arrays(x, y)
    s = x - xs(y)
    d = -s - 35.6
    inland = 3.0 + 2.4 * _smooth(d / bank_w(y)) + 0.012 * np.maximum(d, 0) + 8.0e-5 * np.maximum(d, 0) ** 2
    h = np.where(s >= 0, -np.minimum(2.5, 0.06 * s),
        np.where(s > -19.0, 1.4 * (np.maximum(-s, 0.0) / 19.0) ** 1.3,
        np.where(s > -24.4, 1.4 + (-s - 19.0) / 5.4 * 1.6,
        np.where(s >= -35.6, 3.0, inland))))
    return h


def noise_mask(x, y):
    """Where the ground may be lumpy: not on the beach, the roads, the lots or the house's yard."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    s = x - xs(y)
    m = _smooth((-s - 40.0) / 20.0)
    m = m * _smooth((np.abs(y) - 13.0) / 14.0 + (x > -34) * 5.0)                  # main street
    m = m * _smooth((np.abs(x + 300.0) - 8.0) / 10.0)                              # cross street
    lot = ((x > -310) & (x < -245) & (y > 118) & (y < 182))
    m = np.where(lot, 0.0, m)
    strip = ((x > -440) & (x < -40) & (np.abs(y) < 48))
    m = np.where(strip, m * 0.25, m)
    return m


def h_noise(x, y):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    return (0.45 * np.sin(x / 23.0 + 0.7) * np.sin(y / 31.0 + 1.1) + 0.25 * np.sin((x * 0.6 + y) / 13.7)
            + 0.12 * np.sin((x - y * 0.4) / 7.3 + 2.0) + 0.9 * np.sin(x / 61.0 + 2.3) * np.cos(y / 83.0))


def h_near(x, y):
    return h_base(x, y) + h_noise(x, y) * noise_mask(x, y)


def ground_z(x, y):
    return float(h_near(x, y))


def flat_z(x, y):
    return float(h_base(x, y))


# ---------------------------------------------------------------- the far ring of land
def xe(y):
    return 12500.0 - 1.5e-5 * np.asarray(y, float) ** 2


def _smax(terms, k):
    t = np.stack(terms)
    mx = t.max(0)
    return mx + k * np.log(np.exp((t - mx) / k).sum(0))


def h_far(x, y):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    tw = xs(y) - x
    te = x - xe(y)
    tn = y - 14000.0
    ts = -17000.0 - y
    d = _smax([tw, te, tn, ts], 450.0)
    T = np.stack([tw, te, tn, ts])
    w = np.exp((T - T.max(0)) / 450.0)
    w = w / w.sum(0)
    # the east range: long and low, its crest drifting up and down along its length, cut by draws
    Hy = (820.0 + 150.0 * np.sin(y / 4100.0 + 0.6) + 85.0 * np.sin(y / 1700.0 + 2.1) + 45.0 * np.sin(y / 640.0 + 0.3)
          + 18.0 * np.sin(y / 233.0))
    dd = np.maximum(d, 0.0)
    draws = 1.0 - 0.12 * np.maximum(0.0, np.sin(y / 380.0 + 1.3)) ** 6 * _smooth((dd - 600.0) / 1500.0)
    east = 14.0 * _smooth(dd / 140.0) + Hy * _smooth((dd - 120.0) / 3900.0) ** 0.8 * draws
    north = 12.0 * _smooth(dd / 140.0) + (360.0 + 60.0 * np.sin(x / 1900.0 + 1.0) + 20.0 * np.sin(x / 520.0)) * _smooth((dd - 200.0) / 3500.0) ** 0.8
    south = 12.0 * _smooth(dd / 140.0) + (420.0 + 70.0 * np.sin(x / 2300.0 + 0.4)) * _smooth((dd - 200.0) / 3800.0) ** 0.8
    west = np.where(dd < 1500.0, 3.0 + 2.4 + 0.012 * dd + 8.0e-5 * dd ** 2,
                    5.4 + 18.0 + 180.0 + (dd - 1500.0) * 0.22)
    west = np.minimum(west, 2300.0)
    h = w[0] * west + w[1] * east + w[2] * north + w[3] * south
    h = h + (8.0 * np.sin(x / 97.0) * np.sin(y / 133.0) + 14.0 * np.sin((x + y) / 410.0)) * _smooth(dd / 600.0)
    h = np.where(d < 0, np.maximum(-30.0, 0.05 * d), h)
    # the near rectangle is drawn by the fine mesh: sink this one below it there
    x0, x1, y0, y1 = NEAR
    inside = (x > x0 + 2) & (x < x1 - 2) & (y > y0 + 2) & (y < y1 - 2)
    h = np.where(inside, h_near(x, y) - 25.0, h)
    return h


# ---------------------------------------------------------------- mesh helpers
def _link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def mesh_obj(name, verts, faces, mats, smooth=False, mat_index=None, uvs=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(int(i) for i in f) for f in faces])
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]):
        me.materials.append(m)
    if mat_index is not None:
        me.polygons.foreach_set("material_index", np.asarray(mat_index, np.int32))
    if uvs is not None:
        uvl = me.uv_layers.new(name="UVMap")
        loops_v = np.zeros(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", loops_v)
        uv = np.asarray(uvs, np.float32)[loops_v]
        uvl.data.foreach_set("uv", uv.ravel())
    if smooth:
        me.shade_smooth()
    me.update()
    return _link(bpy.data.objects.new(name, me))


def grid_faces(nx, ny):
    i = np.arange(nx - 1)
    j = np.arange(ny - 1)
    I, J = np.meshgrid(i, j, indexing="xy")
    a = (J * nx + I).ravel()
    return np.stack([a, a + 1, a + nx + 1, a + nx], 1)


def bx(name, x0, x1, y0, y1, z0, z1, m, bevel=0.0, segs=3):
    ob = sk.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m)
    if bevel:
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments = bevel, segs
        bv.limit_method = "ANGLE"
        ob.modifiers.new("wn", "WEIGHTED_NORMAL")
        for p in ob.data.polygons:
            p.use_smooth = True
    return ob


def tube(name, p0, p1, r, m, verts=12, r2=None):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    ob = sk.cyl(name, r, d.length, (p0 + p1) / 2, m, verts=verts, r2=r2)
    ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return ob


def bevel(ob, w, segs=3, angle=35):
    bv = ob.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method = w, segs, "ANGLE"
    bv.angle_limit = math.radians(angle)
    return ob


def wire(name, pts, r, m):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", r, 2
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, co in zip(sp.points, pts):
        p.co = (*co, 1.0)
    ob = _link(bpy.data.objects.new(name, cu))
    ob.data.materials.append(m)
    return ob


def span(a, b, sag, n=18):
    a, b = np.array(a, float), np.array(b, float)
    pts = []
    for i in range(n + 1):
        t = i / n
        p = a + (b - a) * t
        p[2] -= sag * 4 * t * (1 - t)
        pts.append(tuple(p))
    return pts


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
    F = []
    for k in range(len(C) - 1):
        for j in range(nv - 1):
            a = k * nv + j
            F.append((a, a + nv, a + nv + 1, a + 1))
    return mesh_obj(name, V, F, m, uvs=UV)


def light(name, kind, loc, power, colour, group, rot=(0, 0, 0), size=0.1, spot=None, blend=0.5, camera=False):
    li = bpy.data.lights.new(name, kind)
    li.energy, li.color = power, colour
    if kind == "SPOT":
        li.spot_size, li.spot_blend = math.radians(spot or 120), blend
        li.shadow_soft_size = size
    elif kind == "AREA":
        li.shape, li.size, li.size_y = "RECTANGLE", size[0], size[1]
    else:
        li.shadow_soft_size = size
    ob = _link(bpy.data.objects.new(name, li))
    ob.location, ob.rotation_euler = loc, rot
    ob.visible_camera = camera
    LIGHTS.append(dict(name=name, ob=ob, power=power, group=group))
    return ob


def halo(name, loc, r, m=None):
    ob = sk.sphere(name, r, loc, m or M["halo"], segs=24)
    for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
        setattr(ob, a, False)
    HALOS.append(ob)
    return ob


# ---------------------------------------------------------------- ground, lake, far land
def build_ground():
    x0, x1, y0, y1 = NEAR
    xsamp = np.unique(np.r_[np.arange(x0, -480, 6.0), np.arange(-480, -80, 3.0), np.arange(-80, x1 + 0.01, 1.0)])
    ysamp = np.unique(np.r_[np.arange(y0, -250, 6.0), np.arange(-250, 250, 2.5), np.arange(250, y1 + 0.01, 6.0)])
    X, Y = np.meshgrid(xsamp, ysamp, indexing="xy")
    Z = h_near(X, Y)
    s = X - xs(Y)
    # the road benches sit 4 cm under the road meshes
    Z = np.where((s >= -35.7) & (s <= -24.3), Z - 0.04, Z)
    mainst = (np.abs(Y) < 9.8) & (X < -33.9)
    Z = np.where(mainst, Z - 0.04, Z)
    cross = (np.abs(X + 300.0) < 5.9)
    Z = np.where(cross, Z - 0.04, Z)
    V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    F = grid_faces(len(xsamp), len(ysamp))
    fc = V[F].mean(1)
    sc = fc[:, 0] - xs(fc[:, 1])
    lawn = (fc[:, 0] > -296) & (fc[:, 0] < -262) & (fc[:, 1] > 128) & (fc[:, 1] < 172)
    idx = np.where(sc > -19.6, 1, np.where(lawn, 2, 0))
    ob = mesh_obj("ground_near", V, F, [M["ground"], M["sand"], M["lawn"]], smooth=True, mat_index=idx)
    OBJ["ground"] = ob
    return ob


def build_far():
    cx, cy = -300.0, 0.0
    radii = 520.0 * 1.024 ** np.arange(0, 200)
    radii = radii[radii < 70000.0]
    ang = np.radians(np.arange(0.0, 360.0, 0.8))
    R, A = np.meshgrid(radii, ang, indexing="xy")
    X = cx + R * np.sin(A)
    Y = cy + R * np.cos(A)
    Z = h_far(X, Y)
    nr, na = len(radii), len(ang)
    V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    F = []
    for j in range(na):
        jn = (j + 1) % na
        for i in range(nr - 1):
            a, b = j * nr + i, j * nr + i + 1
            c, d = jn * nr + i + 1, jn * nr + i
            F.append((a, b, c, d))
    ob = mesh_obj("ground_far", V, F, M["hills"], smooth=True)
    OBJ["far"] = ob
    return ob


def build_lake():
    ob = mesh_obj("lake", [(-60000, -60000, 0), (60000, -60000, 0), (60000, 60000, 0), (-60000, 60000, 0)],
                  [(0, 1, 2, 3)], M["water"])
    OBJ["lake"] = ob
    return ob


# ---------------------------------------------------------------- roads
def shore_line(y0, y1, step=6.0, s=ROAD_S):
    ys_ = np.arange(y0, y1 + 0.01, step)
    return [(float(xs(y)) + s, float(y)) for y in ys_]


def build_roads():
    flat = lambda x, y: flat_z(x, y)
    # the shore road, travelling north: v positive is west (inland)
    def road_z(x, y):
        return 3.0
    for k, (ya, yb) in enumerate(((-650.0, 650.0),)):
        ribbon("shore_road", shore_line(ya, yb), np.linspace(-4.0, 4.0, 9), lambda x, y: road_z(x, y), M["asphalt_shore"],
               crown=0.07, hw=4.0)
    # shoulders: the lake side the whole way; the inland side broken where the main street comes in
    ribbon("shore_shoulder_lake", shore_line(-650, 650), (-5.6, -4.0), lambda x, y: 2.99, M["gravel"])
    ribbon("shore_shoulder_in_s", shore_line(-650, -9.6, 4.0), (4.0, 5.6), lambda x, y: 2.99, M["gravel"])
    ribbon("shore_shoulder_in_n", shore_line(9.6, 650, 4.0), (4.0, 5.6), lambda x, y: 2.99, M["gravel"])
    # the main street, travelling west from the T (v positive is south)
    xs_main = np.r_[np.arange(-34.0, -60.0, -1.0), np.arange(-60.0, -760.01, -4.0)]
    cl = [(float(x), 0.0) for x in xs_main]
    ribbon("main_street", cl, np.linspace(-7.0, 7.0, 15), flat, M["asphalt_main"], crown=0.09, hw=7.0)
    ribbon("main_shoulder_n", cl, (-9.6, -7.0), lambda x, y: flat_z(x, y) - 0.01, M["gravel"])
    ribbon("main_shoulder_s", cl, (7.0, 9.6), lambda x, y: flat_z(x, y) - 0.01, M["gravel"])
    # the cross street (north-south at x = -300), in two halves either side of the main street
    for nm, ya, yb in (("cross_n", 9.7, 640.0), ("cross_s", -640.0, -9.7)):
        cl = [(-300.0, float(y)) for y in np.arange(ya, yb + 0.01, 3.0)]
        ribbon(nm, cl, np.linspace(-4.5, 4.5, 7), flat, M["asphalt_side"], crown=0.06, hw=4.5)
        ribbon(nm + "_sh_w", cl, (4.5, 5.8), lambda x, y: flat_z(x, y) - 0.01, M["gravel"])
        ribbon(nm + "_sh_e", cl, (-5.8, -4.5), lambda x, y: flat_z(x, y) - 0.01, M["gravel"])


def lot(name, x0, x1, y0, y1, m, step=2.0, lift=0.03):
    xsamp = np.arange(x0, x1 + 0.01, step)
    ysamp = np.arange(y0, y1 + 0.01, step)
    X, Y = np.meshgrid(xsamp, ysamp, indexing="xy")
    Z = h_near(X, Y) + lift
    V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    UV = np.stack([X.ravel(), Y.ravel()], 1)
    return mesh_obj(name, V, grid_faces(len(xsamp), len(ysamp)), m, uvs=UV)


# ---------------------------------------------------------------- poles, lines and lamps
def wood_pole(name, x, y, height=10.6, cross_dir=(0.0, 1.0), arm=None):
    """A creosoted distribution pole with a crossarm and three insulators; returns the wire points."""
    z0 = ground_z(x, y) - 0.6
    top = z0 + 0.6 + height
    tube(f"{name}_pole", (x, y, z0), (x, y, top), 0.15, M["pole"], verts=14, r2=0.115)
    cd = Vector((*cross_dir, 0)).normalized()
    ca = top - 0.45
    p0 = Vector((x, y, ca)) - cd * 1.2
    p1 = Vector((x, y, ca)) + cd * 1.2
    arm_ob = tube(f"{name}_xarm", p0, p1, 0.055, M["pole"], verts=6)
    arm_ob.rotation_euler.rotate_axis("Z", math.radians(45))
    pts = []
    for k, t in enumerate((-1.05, 0.0, 1.05)):
        c = Vector((x, y, ca)) + cd * t + (Vector((0, 0, 0)) if t else Vector((0, 0, 0)))
        if t == 0.0:
            c = Vector((x, y, top + 0.05))
            sk.cyl(f"{name}_ins{k}", 0.045, 0.16, (c.x, c.y, c.z + 0.02), M["insulator"], verts=10)
            pts.append(tuple(c + Vector((0, 0, 0.12))))
        else:
            sk.cyl(f"{name}_ins{k}", 0.045, 0.16, (c.x, c.y, c.z + 0.13), M["insulator"], verts=10)
            pts.append(tuple(c + Vector((0, 0, 0.22))))
    # a lower neutral/telecom line
    pts.append((x, y, top - 2.0))
    sk.cyl(f"{name}_bolt", 0.04, 0.06, (x, y, top - 2.0), M["dark_metal"], verts=8)
    if arm is not None:
        cobra(f"{name}_lamp", Vector((x, y, top - 2.6)), arm)
    return pts


def cobra(name, base, aim_xy, reach=2.5, power=2200.0, group="street"):
    """A cobra-head LED street lamp on a rising arm: dark housing, a flat cold lens underneath, a spot light down."""
    d = Vector((*aim_xy, 0)).normalized()
    p1 = base + d * reach + Vector((0, 0, 0.35))
    tube(f"{name}_arm", base, p1, 0.035, M["galv"], verts=10)
    tube(f"{name}_arm2", base + Vector((0, 0, -0.45)), base + d * 1.1 + Vector((0, 0, 0.12)), 0.022, M["galv"], verts=8)
    head = sk.box(f"{name}_head", (0.72, 0.3, 0.14), (0, 0, 0), M["lamp_body"])
    head.location = p1 + d * 0.3 + Vector((0, 0, 0.0))
    head.rotation_euler = (0, 0, math.atan2(d.y, d.x))
    bevel(head, 0.05, 3, 30)
    lens = sk.box(f"{name}_lens", (0.46, 0.22, 0.012), (0, 0, 0), M["lens"])
    lens.location = head.location + d * 0.06 + Vector((0, 0, -0.073))
    lens.rotation_euler = head.rotation_euler
    # a cobra head throws its light wide along and across the street (to about 75 degrees off the nadir)
    light(f"{name}_spot", "SPOT", lens.location + Vector((0, 0, -0.03)), power, mt.COLD, group, rot=(0, 0, 0),
          size=0.14, spot=150, blend=0.6)
    halo(f"{name}_halo", lens.location + Vector((0, 0, -0.06)), 0.55)
    return lens


def lamp_standard(name, x, y, height=8.0, aim_xy=(-1.0, 0.0), power=2400.0, group="street"):
    z0 = ground_z(x, y) - 0.3
    bx(f"{name}_base", x - 0.22, x + 0.22, y - 0.22, y + 0.22, z0, z0 + 0.65, M["concrete"], bevel=0.03)
    tube(f"{name}_pole", (x, y, z0 + 0.6), (x, y, z0 + 0.3 + height), 0.09, M["galv"], verts=14, r2=0.06)
    return cobra(f"{name}", Vector((x, y, z0 + 0.3 + height - 0.4)), aim_xy, reach=1.6, power=power, group=group)


def line_run(name, poles, sags=(0.55, 0.55, 0.55, 0.75), r=0.009):
    for k in range(len(poles) - 1):
        for w in range(len(poles[k])):
            wire(f"{name}_{k}_{w}", span(poles[k][w], poles[k + 1][w], sags[w], n=20), r, M["wire"])


def build_poles():
    # main street: poles on the south side, each with a lamp over the street
    pts = []
    for k, x in enumerate([-492.0, -446.0, -400.0, -354.0, -308.0, -262.0, -216.0, -170.0, -124.0, -78.0, -42.0]):
        lamp = (0.0, 1.0) if x > -470 else None
        pts.append(wood_pole(f"mpole{k}", x, -11.2, height=10.4 + 0.3 * math.sin(k * 1.7), cross_dir=(1.0, 0.0), arm=lamp))
    line_run("mline", pts)
    # service drops to a few buildings on the north side
    for k, (xa, ya, za) in enumerate(((-392.0, 34.0, 4.6), (-283.0, 17.0, 5.6), (-238.0, 23.0, 6.0))):
        z = ground_z(xa, ya) + za
        src = min(pts, key=lambda p: abs(p[3][0] - xa))
        wire(f"drop{k}", span(src[3], (xa, ya, z), 0.35, 14), 0.007, M["wire"])
    # the shore road's line runs inland, out of the lake view
    spts = []
    for k, y in enumerate(np.arange(-640.0, 641.0, 48.0)):
        x = float(xs(y)) - 49.0
        if abs(y) < 14:
            continue
        spts.append(wood_pole(f"spole{k}", x, float(y), height=10.2, cross_dir=(1.0, 0.0)))
    line_run("sline", spts)
    # the cross street: poles on its west side, with lamps at a few
    cpts = []
    cys = np.arange(-130.0, 420.0, 45.0)
    cys[6] = 150.0          # the lamp across the street from the family house's walk
    for k, y in enumerate(cys):
        lamp = (1.0, 0.0) if k in (2, 4, 6, 8) else None
        cpts.append(wood_pole(f"cpole{k}", -307.0, float(y), height=10.0, cross_dir=(0.0, 1.0), arm=lamp))
    line_run("cline", cpts)
    # the T junction's lamps, on the lake side of the shore road
    for k, y in enumerate((-13.0, 13.0)):
        lamp_standard(f"tlamp{k}", float(xs(y)) - 24.6, y, height=8.4, aim_xy=(-1.0, 0.0), power=2600.0)
    # further along the shore road, north and south, the road's lamps receding
    for k, y in enumerate((-170.0, -330.0, 160.0, 320.0, 480.0)):
        lamp_standard(f"slamp{k}", float(xs(y)) - 24.6, y, height=8.4, aim_xy=(-1.0, 0.0), power=2400.0)


# ---------------------------------------------------------------- buildings
def gable(name, x0, x1, y0, y1, z_eave, rise, ridge="x", over=0.45, thick=0.14, m=None, trim=None):
    """A gable roof (two slabs with thickness and overhangs) over the rectangle; ridge along x or y."""
    m = m or M["roof_dark_x"]
    if ridge == "x":
        a0, a1, b0, b1 = x0 - over * 0.7, x1 + over * 0.7, y0 - over, y1 + over
        mid = (y0 + y1) / 2
        half = (y1 - y0) / 2 + over
        run = (y1 - y0) / 2
    else:
        a0, a1, b0, b1 = y0 - over * 0.7, y1 + over * 0.7, x0 - over, x1 + over
        mid = (x0 + x1) / 2
        half = (x1 - x0) / 2 + over
        run = (x1 - x0) / 2
    slope = rise / run
    z_low = z_eave - over * slope
    V, F = [], []

    def P(a, b, z):
        return (a, b, z) if ridge == "x" else (b, a, z)
    for side in (-1, 1):
        lo = mid + side * half
        base = len(V)
        for a in (a0, a1):
            V += [P(a, lo, z_low), P(a, mid, z_eave + rise), P(a, mid, z_eave + rise + thick), P(a, lo, z_low + thick)]
        F += [(base + 0, base + 4, base + 5, base + 1), (base + 3, base + 2, base + 6, base + 7),
              (base + 0, base + 3, base + 7, base + 4), (base + 0, base + 1, base + 2, base + 3),
              (base + 4, base + 7, base + 6, base + 5)]
    ob = mesh_obj(name, V, F, m)
    bevel(ob, 0.02, 2, 30)
    if trim is not None:
        # fascia along both eaves, a ridge cap
        for side in (-1, 1):
            lo = mid + side * half
            if ridge == "x":
                bx(f"{name}_fascia{side}", a0, a1, lo - 0.03, lo + 0.03, z_low - 0.16, z_low + thick, trim, bevel=0.01)
            else:
                bx(f"{name}_fascia{side}", lo - 0.03, lo + 0.03, a0, a1, z_low - 0.16, z_low + thick, trim, bevel=0.01)
        if ridge == "x":
            bx(f"{name}_ridge", a0, a1, mid - 0.12, mid + 0.12, z_eave + rise + thick - 0.04, z_eave + rise + thick + 0.05, m, bevel=0.02)
        else:
            bx(f"{name}_ridge", mid - 0.12, mid + 0.12, a0, a1, z_eave + rise + thick - 0.04, z_eave + rise + thick + 0.05, m, bevel=0.02)
    # gable end walls (triangles) are part of the body: fill them
    return ob


def gable_ends(name, x0, x1, y0, y1, z_eave, rise, ridge, m):
    """The attic as a closed triangular prism over the wall block (its two ends are the gable walls)."""
    if ridge == "x":
        mid = (y0 + y1) / 2
        V = [(x0, y0, z_eave), (x0, y1, z_eave), (x0, mid, z_eave + rise),
             (x1, y0, z_eave), (x1, y1, z_eave), (x1, mid, z_eave + rise)]
    else:
        mid = (x0 + x1) / 2
        V = [(x0, y0, z_eave), (x1, y0, z_eave), (mid, y0, z_eave + rise),
             (x0, y1, z_eave), (x1, y1, z_eave), (mid, y1, z_eave + rise)]
    F = [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]
    return mesh_obj(name, V, F, m)


def opening(name, face, u, z0, w, h, kind="dark", depth=0.06, trim=None, mullion=True):
    """A window or door laid on a wall face. face = (axis, coord, outward sign, along-axis): e.g. ("y", 16.0, -1)
    is a wall facing -y at y = 16 whose along-coordinate is x. kind: dark | lit | dim | door | shop."""
    axis, c, sgn = face
    trim = trim or M["trim"]

    def B(nm, a0, a1, zz0, zz1, n0, n1, m, bv=0.0):
        if axis == "y":
            return bx(nm, a0, a1, c + sgn * n0, c + sgn * n1, zz0, zz1, m, bevel=bv) if sgn > 0 else \
                bx(nm, a0, a1, c + sgn * n1, c + sgn * n0, zz0, zz1, m, bevel=bv)
        return bx(nm, c + sgn * n0, c + sgn * n1, a0, a1, zz0, zz1, m, bevel=bv) if sgn > 0 else \
            bx(nm, c + sgn * n1, c + sgn * n0, a0, a1, zz0, zz1, m, bevel=bv)
    a0, a1 = u - w / 2, u + w / 2
    pane = {"dark": M["glass"], "lit": M["room"], "dim": M["room_dim"], "door": M["door"], "shop": M["glass_shop"],
            "sign": M["sign_lit"]}[kind]
    B(f"{name}_pane", a0, a1, z0, z0 + h, -0.01, depth * 0.4, pane)
    t = 0.09
    B(f"{name}_head", a0 - t, a1 + t, z0 + h, z0 + h + t, -0.01, depth, trim, 0.008)
    B(f"{name}_sill", a0 - t - 0.03, a1 + t + 0.03, z0 - 0.05, z0, -0.01, depth + 0.04, trim, 0.008)
    B(f"{name}_jl", a0 - t, a0, z0, z0 + h, -0.01, depth, trim, 0.006)
    B(f"{name}_jr", a1, a1 + t, z0, z0 + h, -0.01, depth, trim, 0.006)
    if mullion and kind in ("dark", "lit", "dim"):
        B(f"{name}_rail", a0, a1, z0 + h * 0.5 - 0.02, z0 + h * 0.5 + 0.02, -0.01, depth * 0.6, trim, 0.004)
    if kind == "lit" or kind == "dim":
        # the room's light falls out of the window onto what is in front of it
        out = 0.5
        if axis == "y":
            loc = (u, c + sgn * out, z0 + h * 0.5)
            rot = (math.radians(-90 * sgn), 0, 0)
        else:
            loc = (c + sgn * out, u, z0 + h * 0.5)
            rot = (0, math.radians(90 * sgn), 0)
        light(f"{name}_spill", "AREA", loc, 9.0 if kind == "lit" else 2.5, mt.ROOM, "window", rot=rot, size=(w, h))


def box_building(name, x0, x1, y0, y1, h, wall, roof="gable_x", rise=1.6, roof_m=None, trim=None, z=None, plinth=0.6):
    """Walls as one bevelled block from below grade to the eave; a roof (gable along x or y, or flat with a parapet)."""
    z = flat_z((x0 + x1) / 2, (y0 + y1) / 2) if z is None else z
    trim = trim or M["trim"]
    bx(f"{name}_walls", x0, x1, y0, y1, z - plinth, z + h, wall, bevel=0.02)
    bx(f"{name}_found", x0 - 0.04, x1 + 0.04, y0 - 0.04, y1 + 0.04, z - plinth, z + 0.25, M["foundation"], bevel=0.015)
    if roof in ("gable_x", "gable_y"):
        ridge = roof[-1]
        gable_ends(f"{name}_gables", x0, x1, y0, y1, z + h, rise, ridge, wall)
        gable(f"{name}_roof", x0, x1, y0, y1, z + h, rise, ridge=ridge, m=roof_m, trim=trim)
    elif roof == "flat":
        bx(f"{name}_parapet", x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, z + h, z + h + 0.12, M["dark_metal"], bevel=0.01)
    return z


def gravel_pad(name, x0, x1, y0, y1):
    return lot(name, x0, x1, y0, y1, M["gravel"], step=2.0, lift=0.03)


def build_town():
    rnd = random.Random(7)
    # ---- north side of the main street (facing south, toward the street: faces at y = y0)
    # N1 motel: a long low block, doors and windows in a row under a covered walk, the lot in front
    z = box_building("motel", -428.0, -372.0, 28.0, 38.0, 3.0, M["siding_grey"], roof="gable_x", rise=1.0,
                     roof_m=M["roof_dark_x"])
    gravel_pad("motel_lot", -430.0, -370.0, 9.8, 27.9)
    bx("motel_walk", -428.0, -372.0, 26.2, 28.0, z - 0.3, z + 0.12, M["concrete"], bevel=0.02)
    bx("motel_canopy", -428.4, -371.6, 26.0, 28.0, z + 2.7, z + 2.9, M["dark_metal"], bevel=0.02)
    for k, x in enumerate(np.arange(-425.0, -373.0, 4.6)):
        tube(f"motel_post{k}", (x + 2.3, 26.25, z + 0.1), (x + 2.3, 26.25, z + 2.7), 0.05, M["galv"], verts=8)
        opening(f"motel_door{k}", ("y", 28.0, -1), x + 0.6, z + 0.12, 0.9, 2.05, kind="door", trim=M["trim_dark"])
        opening(f"motel_win{k}", ("y", 28.0, -1), x + 2.2, z + 0.95, 1.3, 1.05,
                kind="dim" if k in (3, 8) else "dark", trim=M["trim_dark"])
        if k in (1, 4, 6, 9):
            # small cold lamp over the door
            lp = (x + 0.6, 27.9, z + 2.35)
            sk.box(f"motel_lampbox{k}", (0.16, 0.08, 0.16), lp, M["lamp_body"])
            sk.box(f"motel_lamplens{k}", (0.12, 0.012, 0.12), (lp[0], lp[1] - 0.045, lp[2]), M["town_light"])
            light(f"motel_lamp{k}", "POINT", (lp[0], lp[1] - 0.25, lp[2] - 0.05), 35.0, mt.COLD, "motel", size=0.05)
    # its pole sign at the road: a blank lit box on two steel posts
    gz = ground_z(-398.0, 11.6)
    for k, dx in enumerate((-1.3, 1.3)):
        tube(f"msign_post{k}", (-398.0 + dx, 11.6, gz - 0.5), (-398.0 + dx, 11.6, gz + 6.0), 0.11, M["galv"], verts=12)
    bx("msign_box", -399.9, -396.1, 11.2, 12.0, gz + 4.6, gz + 6.6, M["lamp_body"], bevel=0.04)
    bx("msign_face_s", -399.7, -396.3, 11.18, 11.2, gz + 4.75, gz + 6.45, M["sign_lit"])
    bx("msign_face_n", -399.7, -396.3, 12.0, 12.02, gz + 4.75, gz + 6.45, M["sign_lit"])
    light("msign_glow_s", "AREA", (-398.0, 10.7, gz + 5.6), 70.0, mt.COLD, "sign", rot=(math.radians(90), 0, 0), size=(3.4, 1.6))
    # N3 a little drive-in stand with a flat canopy toward the road
    z = box_building("stand", -352.0, -344.0, 16.0, 22.0, 3.0, M["batten_pale"], roof="flat")
    bx("stand_canopy", -353.0, -343.0, 11.5, 16.2, z + 2.9, z + 3.12, M["dark_metal"], bevel=0.02)
    for k, (cx, cy) in enumerate(((-352.7, 11.8), (-343.3, 11.8))):
        tube(f"stand_post{k}", (cx, cy, z - 0.2), (cx, cy, z + 2.9), 0.06, M["galv"], verts=8)
    opening("stand_win", ("y", 16.0, -1), -348.0, z + 1.0, 3.6, 1.3, kind="shop", trim=M["trim_dark"], mullion=False)
    gravel_pad("stand_lot", -358.0, -338.0, 9.8, 15.9)
    # N4 a general store with a false front and a porch roof across it
    z = box_building("store", -286.0, -270.0, 15.0, 33.0, 4.2, M["batten_pale"], roof="gable_y", rise=1.4, roof_m=M["roof_y"])
    bx("store_front", -286.3, -269.7, 14.7, 15.0, z - 0.6, z + 6.4, M["batten_pale"], bevel=0.02)
    bx("store_cornice", -286.6, -269.4, 14.5, 15.05, z + 6.25, z + 6.55, M["trim"], bevel=0.02)
    bx("store_sign", -284.0, -272.0, 14.55, 14.7, z + 4.7, z + 5.9, M["sign_face"], bevel=0.01)
    bx("store_porchroof", -286.3, -269.7, 12.4, 14.7, z + 3.05, z + 3.2, M["roof_dark_y"], bevel=0.02)
    for k, x in enumerate((-285.9, -281.0, -275.0, -270.1)):
        bx(f"store_post{k}", x - 0.07, x + 0.07, 12.45, 12.59, z, z + 3.05, M["trim"], bevel=0.01)
    bx("store_deck", -286.3, -269.7, 12.3, 14.8, z - 0.4, z + 0.16, M["porch_floor"], bevel=0.015)
    opening("store_win_a", ("y", 14.7, -1), -282.5, z + 0.7, 3.0, 1.9, kind="shop", trim=M["trim"], mullion=False)
    opening("store_win_b", ("y", 14.7, -1), -273.5, z + 0.7, 3.0, 1.9, kind="dim", trim=M["trim"], mullion=False)
    opening("store_door", ("y", 14.7, -1), -278.0, z + 0.16, 1.1, 2.2, kind="door")
    gravel_pad("store_lot", -292.0, -264.0, 9.8, 12.2)
    # N5 a two-storey lodge, gable along the street, one window lit upstairs
    z = box_building("lodge", -250.0, -226.0, 22.0, 34.0, 6.0, M["batten"], roof="gable_x", rise=3.2, roof_m=M["roof_x"])
    for k, x in enumerate(np.arange(-247.0, -228.0, 3.8)):
        opening(f"lodge_up{k}", ("y", 22.0, -1), x, z + 3.7, 1.0, 1.3, kind="lit" if k == 2 else "dark", trim=M["trim_dark"])
        if k not in (2, 3):
            opening(f"lodge_dn{k}", ("y", 22.0, -1), x, z + 0.9, 1.0, 1.4, kind="dark", trim=M["trim_dark"])
    opening("lodge_door", ("y", 22.0, -1), -236.6, z + 0.1, 1.8, 2.3, kind="door", mullion=False)
    bx("lodge_sign", -241.0, -233.0, 21.85, 22.0, z + 2.6, z + 3.25, M["sign_face"], bevel=0.01)
    gravel_pad("lodge_lot", -254.0, -222.0, 9.8, 21.9)
    # N6 two cabins
    for k, x in enumerate((-188.0, -170.0)):
        z = box_building(f"cabin{k}", x, x + 7.0, 20.0 + 3 * k, 27.0 + 3 * k, 2.8, M["siding_dark"], roof="gable_y", rise=2.2,
                         roof_m=M["roof_y"])
        opening(f"cabin{k}_win", ("y", 20.0 + 3 * k, -1), x + 2.0, z + 0.9, 1.0, 1.1, kind="dim" if k == 1 else "dark", trim=M["trim_dark"])
        opening(f"cabin{k}_door", ("y", 20.0 + 3 * k, -1), x + 4.8, z + 0.05, 0.9, 2.0, kind="door")
    # N7 a rental shop of painted block with a lit blank wall sign
    z = box_building("rental", -120.0, -100.0, 16.0, 30.0, 4.0, M["block"], roof="flat")
    bx("rental_sign", -116.0, -104.0, 15.85, 16.0, z + 2.9, z + 3.7, M["sign_lit"])
    light("rental_sign_glow", "AREA", (-110.0, 15.3, z + 3.3), 40.0, mt.COLD, "sign", rot=(math.radians(90), 0, 0), size=(12.0, 0.8))
    opening("rental_win", ("y", 16.0, -1), -113.0, z + 0.7, 4.0, 1.7, kind="shop", mullion=False, trim=M["dark_metal"])
    opening("rental_door", ("y", 16.0, -1), -106.0, z + 0.05, 1.8, 2.3, kind="door", mullion=False, trim=M["dark_metal"])
    gravel_pad("rental_lot", -124.0, -96.0, 9.8, 15.9)
    # N8 a small house set back
    z = box_building("nhouse", -80.0, -66.0, 22.0, 32.0, 2.9, M["siding_grey"], roof="gable_x", rise=2.0, roof_m=M["roof_dark_x"])
    opening("nhouse_win", ("y", 22.0, -1), -76.0, z + 0.9, 1.2, 1.2, kind="dark")
    opening("nhouse_win2", ("y", 22.0, -1), -70.0, z + 0.9, 1.2, 1.2, kind="dim")
    # ---- south side of the main street (facing north: faces at y = y1)
    z = box_building("cafe", -412.0, -392.0, -30.0, -16.0, 3.6, M["stucco"], roof="gable_x", rise=1.5, roof_m=M["roof_x"])
    bx("cafe_awning", -411.0, -393.0, -16.0, -14.0, z + 2.55, z + 2.7, M["dark_metal"], bevel=0.02)
    opening("cafe_win_a", ("y", -16.0, 1), -407.0, z + 0.8, 3.0, 1.5, kind="dim", mullion=False)
    opening("cafe_win_b", ("y", -16.0, 1), -397.0, z + 0.8, 3.0, 1.5, kind="lit", mullion=False)
    opening("cafe_door", ("y", -16.0, 1), -402.0, z + 0.05, 1.0, 2.1, kind="door")
    bx("cafe_sign", -406.0, -398.0, -15.9, -15.75, z + 2.85, z + 3.45, M["sign_lit"])
    gravel_pad("cafe_lot", -414.0, -390.0, -13.9, -9.8)
    z = box_building("shops", -356.0, -318.0, -27.0, -15.0, 4.2, M["block"], roof="flat")
    for k, x in enumerate((-350.0, -337.0, -324.0)):
        opening(f"shops_win{k}", ("y", -15.0, 1), x, z + 0.6, 5.0, 2.2, kind="dim" if k == 1 else "shop", mullion=False,
                trim=M["dark_metal"])
        opening(f"shops_door{k}", ("y", -15.0, 1), x + 3.6, z + 0.05, 1.0, 2.2, kind="door", mullion=False, trim=M["dark_metal"])
        bx(f"shops_sign{k}", x - 3.0, x + 3.0, -14.9, -14.75, z + 3.1, z + 3.85, M["sign_face"], bevel=0.01)
    lot("shops_lot", -358.0, -316.0, -14.9, -9.8, M["asphalt_lot"], step=2.0, lift=0.025)
    z = box_building("aframe", -232.0, -222.0, -30.0, -18.0, 0.8, M["batten"], roof="gable_y", rise=6.0, roof_m=M["roof_y"])
    opening("aframe_win", ("y", -18.0, 1), -227.0, z + 2.6, 2.4, 1.8, kind="dark", mullion=False)
    opening("aframe_door", ("y", -18.0, 1), -227.0, z + 0.05, 1.0, 2.1, kind="door")
    z = box_building("shouse", -172.0, -158.0, -32.0, -20.0, 2.9, M["siding_grey"], roof="gable_x", rise=2.0, roof_m=M["roof_dark_x"])
    opening("shouse_win", ("y", -20.0, 1), -168.0, z + 0.9, 1.2, 1.2, kind="dark")
    opening("shouse_win2", ("y", -20.0, 1), -162.0, z + 0.9, 1.2, 1.2, kind="dark")
    z = box_building("garage", -112.0, -92.0, -30.0, -16.0, 4.6, M["siding_dark"], roof="gable_y", rise=1.4, roof_m=M["roof_dark_y"])
    opening("garage_door", ("y", -16.0, 1), -102.0, z + 0.05, 4.0, 3.2, kind="door", mullion=False)
    z = box_building("shouse2", -72.0, -58.0, -34.0, -22.0, 2.8, M["batten"], roof="gable_x", rise=2.0, roof_m=M["roof_dark_x"])
    opening("shouse2_win", ("y", -22.0, 1), -65.0, z + 0.9, 1.2, 1.2, kind="dim")
    # ---- on the beach north of the T: a boat-rental shack with a blank lit sign
    x0 = float(xs(30.0)) - 15.0
    z = box_building("shack", x0, x0 + 7.0, 24.0, 32.0, 2.8, M["batten"], roof="gable_y", rise=1.4, roof_m=M["roof_dark_y"],
                     z=flat_z(x0 + 3.5, 28.0))
    bx("shack_sign", x0 - 0.15, x0, 25.5, 30.5, z + 1.9, z + 2.5, M["sign_lit"])
    light("shack_sign_glow", "AREA", (x0 - 0.7, 28.0, z + 2.2), 20.0, mt.COLD, "sign", rot=(0, math.radians(-90), 0), size=(0.6, 5.0))
    opening("shack_win", ("x", x0, -1), 26.5, z + 0.9, 1.0, 1.0, kind="dark")
    # ---- houses up the bench behind the strip, dark with a lit window here and there (skyline and scale)
    for k, (x, y, w, d, lit) in enumerate(((-470, 70, 10, 9, "dim"), (-430, -70, 9, 11, "dark"), (-520, 40, 11, 9, "dark"),
                                           (-360, 75, 10, 10, "dark"), (-210, 80, 9, 9, "lit"), (-150, -70, 10, 9, "dark"),
                                           (-90, 75, 9, 9, "dim"), (-60, -80, 10, 9, "dark"), (-560, -60, 10, 10, "dim"),
                                           (-250, -85, 10, 10, "dark"))):
        z = box_building(f"bhouse{k}", x, x + w, y, y + d, 2.8, M["siding_grey"] if k % 2 else M["batten"], roof="gable_x" if k % 3 else "gable_y",
                         rise=2.2, roof_m=M["roof_dark_x"] if k % 3 else M["roof_dark_y"])
        face = ("y", y, -1) if y > 0 else ("y", y + d, 1)
        opening(f"bhouse{k}_win", face, x + w * 0.35, z + 0.9, 1.2, 1.2, kind=lit)
        opening(f"bhouse{k}_win2", face, x + w * 0.72, z + 0.9, 1.2, 1.2, kind="dark")


# ---------------------------------------------------------------- vegetation and dressing
def _blob(name, r, m, seed, squash=0.75, segs=14):
    """A lumpy rounded mass (sage, a tree's crown): an ico-sphere pushed in and out by a few low harmonics."""
    rs = np.random.RandomState(seed)
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    ph = rs.uniform(0, 6.28, 6)
    for v in bm.verts:
        p = v.co.normalized()
        k = (1.0 + 0.16 * math.sin(3 * p.x + ph[0]) * math.cos(2 * p.y + ph[1]) + 0.1 * math.sin(5 * p.z + ph[2])
             + 0.07 * math.sin(7 * p.x + 5 * p.y + ph[3]) + 0.05 * math.sin(11 * p.y + 9 * p.z + ph[4]))
        v.co = Vector((p.x * r * k, p.y * r * k, p.z * r * k * squash))
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    me.shade_smooth()
    return bpy.data.objects.new(name, me)


def scatter(name, src_list, pts, scale_rng=(0.7, 1.3), seed=1, sink=0.15):
    rs = np.random.RandomState(seed)
    for k, (x, y) in enumerate(pts):
        src = src_list[k % len(src_list)]
        ob = bpy.data.objects.new(f"{name}{k}", src.data)
        _link(ob)
        s = rs.uniform(*scale_rng)
        ob.scale = (s, s * rs.uniform(0.85, 1.15), s * rs.uniform(0.8, 1.1))
        ob.rotation_euler = (0, 0, rs.uniform(0, 6.28))
        ob.location = (x, y, ground_z(x, y) - sink * s)


def _free(x, y):
    """True where a shrub may stand: off the roads, lots, beach, buildings and the house's yard and lake view."""
    s = x - float(xs(y))
    if s > -38.0:
        return False
    if abs(y) < 50 and -440 < x < -30:
        return False
    if abs(x + 300.0) < 10.0:
        return False
    if -312 < x < -240 and 112 < y < 190:
        return False
    if -250 < x < -40 and 118 < y < 200:
        # the porch camera's view down to the lake: only low scrub, thinner
        return random.random() < 0.25
    return True


def tufts(name, centre, radius, count, seed, height=(0.25, 0.6), blade_w=0.012, per=14):
    """Dry bunchgrass tufts as thin blades (one mesh), with per-blade tone and a dark root."""
    rs = np.random.RandomState(seed)
    V, F, tone, root = [], [], [], []
    cx, cy = centre
    for t in range(count):
        a = rs.uniform(0, 6.28)
        r = radius * math.sqrt(rs.uniform(0, 1))
        tx, ty = cx + r * math.cos(a), cy + r * math.sin(a)
        tz = ground_z(tx, ty) - 0.02
        tv = rs.uniform(0, 1)
        for b in range(per):
            ang = rs.uniform(0, 6.28)
            lean = rs.uniform(0.15, 0.75)
            hgt = rs.uniform(*height)
            dx, dy = math.cos(ang), math.sin(ang)
            px, py = -dy * blade_w, dx * blade_w
            bx0, by0 = tx + rs.normal(0, 0.03), ty + rs.normal(0, 0.03)
            mid = (bx0 + dx * lean * hgt * 0.4, by0 + dy * lean * hgt * 0.4, tz + hgt * 0.6)
            tip = (bx0 + dx * lean * hgt, by0 + dy * lean * hgt, tz + hgt * (1 - lean * 0.35))
            k = len(V)
            V += [(bx0 - px, by0 - py, tz), (bx0 + px, by0 + py, tz), (mid[0] + px * 0.6, mid[1] + py * 0.6, mid[2]),
                  (mid[0] - px * 0.6, mid[1] - py * 0.6, mid[2]), tip]
            F += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
            tv_b = min(1.0, max(0.0, tv + rs.normal(0, 0.15)))
            tone += [tv_b] * 5
            root += [1.0, 1.0, 0.4, 0.4, 0.0]
    ob = mesh_obj(name, V, F, M["grass"])
    for nm, vals in (("tone", tone), ("root", root)):
        at = ob.data.attributes.new(nm, "FLOAT", "POINT")
        at.data.foreach_set("value", np.asarray(vals, np.float32))
    return ob


def spruce(name, x, y, height, seed, m=None):
    """A blue spruce: a narrow dark spire of drooping, ragged tiers (star-shaped skirts of uneven branch tips, some
    tiers fuller than others), a slight lean, never a clean cone."""
    rs = np.random.RandomState(seed)
    m = m or M["spruce"]
    z0 = ground_z(x, y) - 0.1
    lean = rs.uniform(-0.015, 0.015, 2)
    tube(f"{name}_trunk", (x, y, z0), (x + lean[0] * height * 0.3, y + lean[1] * height * 0.3, z0 + height * 0.3),
         0.16 * height / 10, M["bark"], verts=8)
    V, F = [], []
    tiers = int(14 + height * 1.4)
    for t in range(tiers):
        f = t / tiers
        zt = z0 + height * (0.08 + 0.92 * f)
        cx, cy = x + lean[0] * (zt - z0), y + lean[1] * (zt - z0)
        rad = (height * 0.27 * (1 - f) ** 1.1 + 0.12) * rs.uniform(0.82, 1.15)
        n = 26
        base = len(V)
        V.append((cx, cy, zt + height * 0.05))
        ph = rs.uniform(0, 6.28)
        for i in range(n):
            a = i / n * 6.28 + ph + rs.uniform(-0.08, 0.08)
            tipk = 0.55 + 0.5 * (i % 2) * rs.uniform(0.7, 1.3) + 0.25 * math.sin(3 * a + ph)
            rr = rad * max(0.35, tipk) * rs.uniform(0.85, 1.12)
            V.append((cx + rr * math.cos(a), cy + rr * math.sin(a), zt - rad * 0.42 * rs.uniform(0.7, 1.3)))
        for i in range(n):
            F.append((base, base + 1 + i, base + 1 + (i + 1) % n))
    ob = mesh_obj(f"{name}_crown", V, F, m, smooth=True)
    sol = ob.modifiers.new("solid", "SOLIDIFY")
    sol.thickness = 0.08
    return ob


def _leafy(name, m, seed):
    """A clump of leaves: a sphere whose surface is broken at two scales (lobes and ragged leaf-clusters), so its
    outline against the sky is torn, never a clean circle."""
    rs = np.random.RandomState(seed)
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    ph = rs.uniform(0, 6.28, 8)
    for v in bm.verts:
        p = v.co.normalized()
        lobes = (0.2 * math.sin(3 * p.x + ph[0]) * math.cos(3 * p.y + ph[1]) + 0.14 * math.sin(4 * p.z + 2 * p.x + ph[2])
                 + 0.1 * math.sin(7 * p.y + 5 * p.z + ph[3]))
        rag = 0.16 * rs.uniform(-1.0, 1.0) + 0.08 * math.sin(13 * p.x + 11 * p.z + ph[4])
        k = max(0.45, 1.0 + lobes + rag)
        v.co = Vector((p.x * k, p.y * k, p.z * k * 0.85))
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    return bpy.data.objects.new(name, me)


def broadleaf(name, x, y, height, seed, m=None):
    """A cottonwood in leaf: a trunk forking into limbs, a canopy of many small lumps (an uneven, broken edge
    against the sky, gaps where the sky shows through), the lumps sharing a few meshes."""
    rs = np.random.RandomState(seed)
    m = m or M["leaves"]
    z0 = ground_z(x, y) - 0.2
    zt = z0 + height * 0.42
    tube(f"{name}_trunk", (x, y, z0), (x, y, zt), 0.028 * height, M["bark"], verts=10, r2=0.02 * height)
    cw = height * 0.36           # canopy half width
    cz = z0 + height * 0.66      # canopy centre height
    for k in range(4):
        a = rs.uniform(0, 6.28)
        tip = (x + math.cos(a) * cw * 0.6, y + math.sin(a) * cw * 0.6, cz + rs.uniform(-0.1, 0.25) * height)
        tube(f"{name}_limb{k}", (x, y, zt - 0.3), tip, 0.012 * height, M["bark"], verts=8, r2=0.005 * height)
    srcs = [_leafy(f"{name}_lump_src{k}", m, seed * 10 + k) for k in range(3)]
    n = 56
    for k in range(n):
        # points in a squashed, lopsided ellipsoid, denser toward the middle
        while True:
            p = rs.uniform(-1, 1, 3)
            if (p ** 2).sum() < 1.0:
                break
        r = height * rs.uniform(0.055, 0.105) * (1.15 - 0.45 * float(np.sqrt((p ** 2).sum())))
        ob = bpy.data.objects.new(f"{name}_lump{k}", srcs[k % 3].data)
        _link(ob)
        ob.scale = (r, r * rs.uniform(0.8, 1.2), r * rs.uniform(0.75, 1.0))
        ob.rotation_euler = (0, 0, rs.uniform(0, 6.28))
        ob.location = (x + p[0] * cw, y + p[1] * cw, cz + p[2] * height * 0.24)


def build_dressing():
    rnd = random.Random(11)
    random.seed(5)
    # sagebrush across the open bench
    srcs = [_blob(f"sage_src{k}", 0.55, M["sage"], 40 + k, squash=0.62) for k in range(4)]
    pts = []
    while len(pts) < 900:
        x = rnd.uniform(-740.0, -36.0)
        y = rnd.uniform(-640.0, 640.0)
        if _free(x, y):
            pts.append((x, y))
    scatter("sage", srcs, pts, (0.6, 1.5), seed=3)
    # the lake camera's foreground bank: denser sage and dry grass, close
    near = []
    while len(near) < 60:
        x = rnd.uniform(-62.0, -40.0)
        y = rnd.uniform(-95.0, -30.0)
        if x - float(xs(y)) < -40.5:
            near.append((x, y))
    scatter("sage_near", srcs, near, (0.5, 1.1), seed=4)
    tufts("grass_bank", (-50.5, -62.0), 9.0, 120, 21)
    tufts("grass_bank2", (-47.5, -48.0), 6.0, 60, 22)
    tufts("grass_house", (-262.0, 132.0), 14.0, 80, 23, height=(0.3, 0.7))
    # trees in the town: cottonwoods behind the strip, spruces by houses
    for k, (x, y, h) in enumerate(((-455, 52, 15), (-438, 48, 12), (-300, 46, 16), (-262, 44, 13), (-205, 50, 14),
                                   (-140, 45, 12), (-395, -46, 14), (-330, -44, 15), (-200, -45, 13), (-120, -48, 16),
                                   (-58, 46, 11), (-520, 90, 15), (-480, -95, 14))):
        broadleaf(f"tree{k}", x, y, h, 30 + k)
    for k, (x, y, h) in enumerate(((-292.0, 165.0, 11.0), (-262.0, 182.0, 9.0), (-320.0, 120.0, 12.0), (-318.0, 175.0, 10.0),
                                   (-160.0, -55.0, 9.0), (-470.0, 26.0, 10.0), (-230.0, 40.0, 9.5))):
        spruce(f"spruce{k}", x, y, h, 60 + k)
    # the beach: rocks along the bank and a few on the sand, a short wooden dock, posts along the beach pull-out
    rsrc = [_blob(f"rock_src{k}", 0.45, M["rock"], 80 + k, squash=0.55) for k in range(3)]
    rocks = []
    for k in range(70):
        y = rnd.uniform(-160.0, 120.0)
        s = rnd.uniform(-24.0, -19.5) if k < 55 else rnd.uniform(-15.0, -1.0)
        rocks.append((float(xs(y)) + s, y))
    scatter("rock", rsrc, rocks, (0.5, 1.6), seed=8, sink=0.25)
    dock(-30.0)
    for k, y in enumerate(np.arange(-56.0, -6.0, 2.6)):
        x = float(xs(y)) - 21.6
        bx(f"post{k}", x - 0.09, x + 0.09, y - 0.09, y + 0.09, ground_z(x, y) - 0.4, ground_z(x, y) + 0.75, M["dock"], bevel=0.02)
    gz = 2.0
    lot("pullout", float(xs(-30)) - 24.4, float(xs(-30)) - 21.8, -58.0, -4.0, M["gravel"], step=1.0, lift=0.03)


def dock(y):
    """A short wooden dock: a deck on pairs of posts out from the beach into the shallows."""
    x0 = float(xs(y)) - 4.0
    x1 = float(xs(y)) + 34.0
    z = 0.95
    bx("dock_deck", x0, x1, y - 1.1, y + 1.1, z, z + 0.08, M["dock"], bevel=0.015)
    for k, x in enumerate(np.arange(x0 + 1.0, x1, 3.0)):
        for sy in (-1, 1):
            bx(f"dock_post{k}_{sy}", x - 0.1, x + 0.1, y + sy * 1.0 - 0.1, y + sy * 1.0 + 0.1, -2.0, z + 0.05, M["dock"], bevel=0.02)
    for sy in (-1, 1):
        bx(f"dock_stringer{sy}", x0, x1, y + sy * 1.0 - 0.05, y + sy * 1.0 + 0.05, z - 0.25, z, M["dock"], bevel=0.01)
    # deck boards as gaps: a few dark lines across, via thin boxes slightly proud
    OBJ["dock"] = (x0, x1, y)


def build_far_lights():
    """A few cold lights at the east shore's beaches across the lake, a few on the north shore: points only, kept
    out of the water's reflection (at 12 km a dot over a reflected streak reads as a glyph, not a light)."""
    for k, y in enumerate((1450.0, 1600.0, 3300.0, 3720.0, 6800.0, 8600.0, 8750.0, -1800.0)):
        x = float(xe(y)) + 90.0
        z = float(h_far(x, y)) + 3.0
        ob = sk.sphere(f"far_light{k}", 3.5, (x, y, max(z, 3.0)), M["far_light"], segs=8)
        ob.visible_shadow = False
        ob.visible_glossy = False
    for k, x in enumerate((3600.0, 5200.0, 5350.0)):
        y = 14000.0 + 120.0
        ob = sk.sphere(f"north_light{k}", 3.5, (x, y, float(h_far(x, y)) + 3.0), M["far_light"], segs=8)
        ob.visible_shadow = False
        ob.visible_glossy = False


def build():
    LIGHTS.clear()
    OBJ.clear()
    HALOS.clear()
    build_ground()
    build_far()
    build_lake()
    build_roads()
    build_poles()
    build_town()
    build_dressing()
    build_far_lights()
