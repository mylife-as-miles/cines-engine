"""Things in the other family's home (gamer_room): the kitchen chair, the phone lying face down, mugs, post, the worktop's
clutter; the hall's console, lamp, bench, peg rail and shoes; the desk's monitor, keyboard, mouse, headset and the office chair.
All built here in Python, blank: no words, no legends, no badges, no pictures, no brand's shape."""
import math
import random

import bpy  # noqa: F401  (first)
import bmesh
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

import gamer_room_mats as mt
import gamer_room_set as st
from gamer_room_set import box, cyl, holder, lathe, link_bm, rods, span, tube

M = mt.M


# ---------------------------------------------------------------- shapes
def superquad(name, a, b, c, e1, e2, m, nu=48, nv=28, shape=None, parent=None):
    """A superquadric cushion, half-sizes a, b, c; e1 rounds it in profile, e2 in plan (small = squarer).
    `shape(v)` may move each vertex."""
    def sq(w, e):
        return math.copysign(abs(w) ** e, w)
    bm = bmesh.new()
    rows = []
    for j in range(1, nv):
        ph = -math.pi / 2 + math.pi * j / nv
        rows.append([bm.verts.new((a * sq(math.cos(ph), e1) * sq(math.cos(t), e2), b * sq(math.cos(ph), e1) * sq(math.sin(t), e2),
                                   c * sq(math.sin(ph), e1))) for t in (2 * math.pi * i / nu for i in range(nu))])
    lo, hi = bm.verts.new((0, 0, -c)), bm.verts.new((0, 0, c))
    for r0, r1 in zip(rows, rows[1:]):
        for i in range(nu):
            bm.faces.new((r0[i], r0[(i + 1) % nu], r1[(i + 1) % nu], r1[i]))
    for i in range(nu):
        bm.faces.new((lo, rows[0][(i + 1) % nu], rows[0][i]))
        bm.faces.new((hi, rows[-1][i], rows[-1][(i + 1) % nu]))
    if shape:
        for v in bm.verts:
            v.co = shape(v.co)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = link_bm(name, bm, m)
    for p in ob.data.polygons:
        p.use_smooth = True
    if parent is not None:
        ob.parent = parent
    return ob


def sheet_mesh(name, rows, m, thick=0.0, sub=0, parent=None, crisp=False):
    """A smooth surface through a grid of points; `crisp` keeps the cut edges of paper hard."""
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rows]
    for r0, r1 in zip(vs, vs[1:]):
        for i in range(len(r0) - 1):
            bm.faces.new((r0[i], r0[i + 1], r1[i + 1], r1[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = link_bm(name, bm, m)
    for p in ob.data.polygons:
        p.use_smooth = True
    if thick:
        ob.modifiers.new("solid", "SOLIDIFY").thickness = thick
    if sub:
        so = ob.modifiers.new("sub", "SUBSURF")
        so.levels = so.render_levels = sub
    if crisp:
        ob.modifiers.new("split", "EDGE_SPLIT").split_angle = math.radians(30)
    if parent is not None:
        ob.parent = parent
    return ob


# ---------------------------------------------------------------- kitchen
def kitchen_chair(name, seat, loc, turn):
    """An ordinary wooden kitchen chair built to a seat of a given size: `seat` = (width, depth, underside z, top z).
    Local frame: she would face +Y; origin on the floor under the seat's centre. Turned legs, stretchers, two raked posts,
    five spindles and a curved top rail."""
    w, d, z0, z1 = seat
    h = holder(name, loc, turn)
    m = M["chair_wood"]
    box(f"{name}_seat", (w, d, z1 - z0), (0, 0, (z0 + z1) / 2), m, bevel=0.012, parent=h)
    fx, by, fy = w / 2 - 0.045, -d / 2 + 0.03, d / 2 - 0.045
    leg = [(0.0, 0.0), (0.0115, 0.0), (0.013, 0.01), (0.0165, z0 * 0.45), (0.0185, z0 * 0.62), (0.015, z0 * 0.66), (0.019, z0 * 0.70),
           (0.0165, z0 * 0.9), (0.013, z0), (0.0, z0)]
    for i, (x, y) in enumerate(((-fx, fy), (fx, fy), (-fx, by + 0.02), (fx, by + 0.02))):
        lg = lathe(f"{name}_leg{i}", leg, (x, y, 0), m, segs=24, parent=h)
        lg.rotation_euler = (math.radians(4 if y > 0 else -5), math.radians(4 if x < 0 else -4), 0)
        lg.location = (x * 1.07, y + (0.02 if y > 0 else -0.026), 0)
    zs = z0 * 0.5
    r = rods(f"{name}_stretch", [((-fx, fy, zs), (-fx, by, zs)), ((fx, fy, zs), (fx, by, zs)), ((-fx, 0.0, zs), (fx, 0.0, zs))], 0.0085, m, 14)
    r.parent = h
    rake, ph = math.radians(9), 0.45
    top = Vector((0, by - math.sin(rake) * ph, z1 + math.cos(rake) * ph))
    post = [(0.0, 0.0), (0.0135, 0.0), (0.016, 0.05), (0.0125, 0.09), (0.016, 0.15), (0.0145, ph - 0.05), (0.012, ph + 0.012), (0.0, ph + 0.016)]
    for i, x in enumerate((-w / 2 + 0.032, w / 2 - 0.032)):
        p = lathe(f"{name}_post{i}", post, (x, by, z1 - 0.004), m, segs=24, parent=h)
        p.rotation_euler = (rake, 0, 0)
    bend = 0.022
    rw = w - 0.03

    def rail(nm, hh, zc, th=0.02):
        bm = bmesh.new()
        rows = []
        for i in range(21):
            x = -rw / 2 + rw * i / 20
            q = (x / (rw / 2)) ** 2
            arch = 0.012 * (1 - q)
            rows.append([bm.verts.new((x, -bend * (1 - q) + yy, zz + (arch if zz > 0 else 0))) for yy, zz in
                         ((-th / 2, -hh / 2), (th / 2, -hh / 2), (th / 2, hh / 2), (-th / 2, hh / 2))])
        for i in range(20):
            for k in range(4):
                j = (k + 1) % 4
                bm.faces.new((rows[i][k], rows[i][j], rows[i + 1][j], rows[i + 1][k]))
        bm.faces.new(rows[0])
        bm.faces.new(list(reversed(rows[-1])))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        ob = link_bm(nm, bm, m)
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments, bv.limit_method = 0.006, 3, "ANGLE"
        for p in ob.data.polygons:
            p.use_smooth = True
        ob.modifiers.new("wn", "WEIGHTED_NORMAL")
        ob.parent = h
        ob.location = (0, by - math.sin(rake) * zc, z1 + math.cos(rake) * zc)
        ob.rotation_euler = (rake, 0, 0)
    rail(f"{name}_toprail", 0.075, ph - 0.045)
    segs = []
    for x in (-0.128, -0.064, 0.0, 0.064, 0.128):
        q = (x / (rw / 2)) ** 2
        L = ph - 0.075
        segs.append(((x * 0.96, by, z1 - 0.004), (x, by - math.sin(rake) * L - bend * (1 - q), z1 + math.cos(rake) * L)))
    sp = rods(f"{name}_spindles", segs, 0.0068, m, 14)
    sp.parent = h
    return h, top


def phone_down(loc, turn):
    """A slab phone lying face down on wood: glass back, metal frame, a plain round camera bump, and along the bottom edge the
    line of screen light that gets out. Local: screen side down at z = 0, long side along Y."""
    h = holder("k_phone", loc, turn)
    w, ln, t = 0.0735, 0.150, 0.0076
    lift = 0.0016
    body = box("k_phone_body", (w, ln, t), (0, 0, lift + t / 2), M["phone_frame"], bevel=0.0, parent=h)
    for md in list(body.modifiers):
        body.modifiers.remove(md)
    me = body.data
    bm = bmesh.new()
    bm.from_mesh(me)
    ed = [e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).z) > t * 0.5]
    bmesh.ops.bevel(bm, geom=ed, offset=0.0105, segments=8, profile=0.5, affect="EDGES")
    bm.to_mesh(me)
    bm.free()
    bv = body.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method, bv.angle_limit = 0.0019, 4, "ANGLE", math.radians(50)
    for p in me.polygons:
        p.use_smooth = True
    body.modifiers.new("wn", "WEIGHTED_NORMAL")
    bk = box("k_phone_back", (w - 0.0052, ln - 0.0052, 0.0007), (0, 0, lift + t + 0.0002), M["phone_back"], parent=h)
    bm = bmesh.new()
    bm.from_mesh(bk.data)
    ed = [e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).z) > 0.0003]
    bmesh.ops.bevel(bm, geom=ed, offset=0.0085, segments=8, profile=0.5, affect="EDGES")
    bm.to_mesh(bk.data)
    bm.free()
    cyl("k_phone_bump", 0.0105, 0.0015, (-w / 2 + 0.0185, ln / 2 - 0.0195, lift + t + 0.001), M["phone_back"], verts=48, bevel=0.0005, parent=h)
    cyl("k_phone_lens", 0.0066, 0.0006, (-w / 2 + 0.0185, ln / 2 - 0.0195, lift + t + 0.0019), M["phone_frame"], verts=40, parent=h)
    # the leak: the lit screen seen as a hair of light in the gap, all the way round
    lk = box("k_phone_leak", (w - 0.003, ln - 0.003, 0.0011), (0, 0, 0.00095), M["phone_edge"], parent=h)
    bm = bmesh.new()
    bm.from_mesh(lk.data)
    ed = [e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).z) > 0.0005]
    bmesh.ops.bevel(bm, geom=ed, offset=0.0092, segments=8, profile=0.5, affect="EDGES")
    bm.to_mesh(lk.data)
    bm.free()
    return h


def mug(name, loc, turn, m, r=0.04, hh=0.092):
    h = holder(name, loc, turn)
    lathe(f"{name}_body", [(0, 0.004), (r * 0.72, 0.004), (r * 0.78, 0.0), (r * 0.9, 0.004), (r, 0.02), (r, hh - 0.004), (r - 0.0015, hh), (r - 0.004, hh - 0.003),
                           (r - 0.0045, 0.02), (r * 0.7, 0.01), (0, 0.009)], (0, 0, 0), m, segs=56, parent=h)
    tube(f"{name}_ear", [(r - 0.002, 0, hh * 0.8), (r + 0.018, 0, hh * 0.82), (r + 0.027, 0, hh * 0.55), (r + 0.014, 0, hh * 0.26), (r - 0.002, 0, hh * 0.2)], 0.0052, m, parent=h)
    lathe(f"{name}_tea", [(0, hh * 0.72), (r - 0.0044, hh * 0.72)], (0, 0, 0), M["tea"], segs=40, parent=h)
    return h


def envelope(name, w, d, loc, turn, m, parent):
    """An envelope lying on its face, so its back shows: the pointed flap over two side seams, a slightly fat middle where the
    letter is. Blank."""
    h = holder(name, loc, turn)
    h.parent = parent

    def z(x, y):
        a, b = 1 - (2 * x / w) ** 2, 1 - (2 * y / d) ** 2
        return 0.0005 + 0.0016 * max(0.0, a) * max(0.0, b)
    n = 20
    rows = [[(-w / 2 + w * i / n, -d / 2 + d * k / n, z(-w / 2 + w * i / n, -d / 2 + d * k / n)) for i in range(n + 1)] for k in range(n + 1)]
    ob = sheet_mesh(f"{name}_paper", rows, m, 0.0006, 0, parent=h, crisp=True)
    ob.modifiers["solid"].offset = 1.0
    # the flap: from the far long edge to a blunt point past the middle, a paper's thickness proud
    rows = []
    for k in range(13):
        t = k / 12
        y = d / 2 - 0.001 - t * d * 0.62
        half = (w / 2 - 0.003) * (1 - t) + 0.010 * t
        rows.append([(-half + 2 * half * i / 16, y, z(-half + 2 * half * i / 16, y) + 0.0011 + 0.0006 * t) for i in range(17)])
    fl = sheet_mesh(f"{name}_flap", rows, m, 0.0004, 0, parent=h, crisp=True)
    fl.modifiers["solid"].offset = 1.0
    for s in (-1, 1):                                          # the side seams under the flap
        rows = [[(s * (w / 2 - 0.002 - q * (w * 0.36) * (1 - abs(2 * k / 12 - 1)) ** 0.9), -d / 2 + 0.002 + (d - 0.004) * k / 12,
                  z(s * (w / 2 - 0.002 - q * (w * 0.36) * (1 - abs(2 * k / 12 - 1)) ** 0.9), -d / 2 + 0.002 + (d - 0.004) * k / 12) + 0.0008) for q in (0.0, 0.5, 1.0)] for k in range(13)]
        sm = sheet_mesh(f"{name}_seam{s}", rows, m, 0.0003, 0, parent=h, crisp=True)
        sm.modifiers["solid"].offset = 1.0
    return h


def post(loc, turn):
    """The day's post: two blank envelopes, one across the other, their backs up."""
    h = holder("k_post", loc, turn)
    envelope("k_post_a", 0.225, 0.115, (0, 0, 0), 0, M["envelope_b"], h)
    envelope("k_post_b", 0.185, 0.125, (0.018, 0.012, 0.0046), 11, M["envelope"], h)
    return h


def fruit_bowl(at):
    """A stoneware bowl of four lemons and three red apples."""
    h = holder("k_bowl", at)
    lathe("k_bowl_body", [(0, 0), (0.045, 0), (0.048, 0.004), (0.05, 0.010), (0.092, 0.034), (0.122, 0.068), (0.126, 0.078), (0.122, 0.079), (0.117, 0.070), (0.088, 0.042), (0.045, 0.017), (0, 0.014)],
          (0, 0, 0), M["bowl"], segs=64, parent=h)
    lem = [(0, -0.050), (0.0045, -0.048), (0.008, -0.042), (0.021, -0.032), (0.031, -0.014), (0.0325, 0.0), (0.030, 0.016), (0.020, 0.033), (0.010, 0.041), (0.006, 0.047), (0, 0.049)]
    app = [(0, -0.027), (0.006, -0.031), (0.016, -0.034), (0.028, -0.027), (0.0375, -0.006), (0.038, 0.008), (0.032, 0.026), (0.020, 0.034), (0.009, 0.030), (0.003, 0.022), (0, 0.020)]
    for i, (x, y, zz, rx, rz) in enumerate(((-0.055, 0.050, 0.066, 84, 25), (0.052, 0.048, 0.068, 80, 118), (-0.004, 0.020, 0.112, 76, 62), (0.050, -0.052, 0.068, 95, 160))):
        o = lathe(f"k_lemon{i}", lem, (x, y, zz), M["lemon"], segs=36, subsurf=1, parent=h)
        o.rotation_euler = (math.radians(rx), 0, math.radians(rz))
    for i, (x, y, zz, rx, rz) in enumerate(((-0.004, 0.076, 0.070, 22, 40), (-0.060, -0.020, 0.080, 14, 210), (0.062, 0.004, 0.104, 26, -60))):
        a = holder(f"k_apple{i}", (x, y, zz))
        a.parent = h
        a.rotation_euler = (math.radians(rx), 0, math.radians(rz))
        lathe(f"k_apple{i}_skin", app, (0, 0, 0), M["apple"], segs=40, subsurf=1, parent=a)
        tube(f"k_apple{i}_stem", [(0, 0, 0.020), (0.001, 0, 0.032), (0.005, 0.001, 0.042)], 0.0012, M["stem"], res=3, parent=a)
    return h


def herb(at):
    """A pot of kitchen basil on the window sill: bent leaves on short stems."""
    h = holder("k_herb", at)
    lathe("k_herb_pot", [(0, 0), (0.030, 0), (0.032, 0.003), (0.040, 0.058), (0.044, 0.060), (0.044, 0.072), (0.039, 0.072), (0.037, 0.060), (0, 0.058)], (0, 0, 0), M["glaze_blue"], segs=40, parent=h)
    rnd = random.Random(8)
    bm = bmesh.new()
    segs = []
    for k in range(64):
        a, tilt, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.1, 1.15), rnd.uniform(0.012, 0.066)
        base = Vector((math.cos(a) * r, math.sin(a) * r, 0.080 + rnd.uniform(0.0, 0.085) * (1.15 - r / 0.066 * 0.6)))
        if k % 3 == 0:
            segs.append(((base.x * 0.25, base.y * 0.25, 0.055), tuple(base)))
        ln, wd = rnd.uniform(0.024, 0.040), rnd.uniform(0.011, 0.017)
        fw = Vector((math.cos(a) * math.cos(tilt * 0.6), math.sin(a) * math.cos(tilt * 0.6), math.sin(0.9 - tilt)))
        fw.normalize()
        sd = fw.cross(Vector((0, 0, 1))).normalized()
        up = sd.cross(fw)
        rows = []
        for i in range(6):
            t = i / 5
            w = wd * math.sin(math.pi * min(0.98, 0.06 + 0.94 * t) ** 0.8)
            c = base + fw * (ln * t) - Vector((0, 0, 0.012 * t * t))
            rows.append([bm.verts.new(c + sd * w * q + up * (0.0045 * abs(q))) for q in (-1, -0.45, 0, 0.45, 1)])
        for ra, rb in zip(rows, rows[1:]):
            for i in range(4):
                bm.faces.new((ra[i], ra[i + 1], rb[i + 1], rb[i]))
    ob = link_bm("k_herb_leaves", bm, M["leaf"])
    for f in ob.data.polygons:
        f.use_smooth = True
    ob.parent = h
    st_ = rods("k_herb_stems", segs, 0.0011, M["leaf"], 6)
    st_.parent = h
    return h


def counter_things():
    """What stands on the worktop and the splash: a kettle, two jars, a chopping board, a crock of spoons, paper towels, a
    bottle by the sink, a dish rack with plates, a bowl of fruit, a pot of basil at the window."""
    z, yb = st.CTR["top"], st.KIT["y0"]
    kx, ky = 0.66, yb + 0.30
    lathe("k_kettle", [(0, 0), (0.078, 0), (0.084, 0.006), (0.082, 0.03), (0.086, 0.05), (0.08, 0.13), (0.066, 0.19), (0.058, 0.205), (0.03, 0.214), (0.0, 0.216)],
          (kx, ky, z), M["kettle_red"], segs=56)
    lathe("k_kettleBase", [(0, 0), (0.09, 0), (0.092, 0.008), (0.086, 0.016), (0, 0.016)], (kx, ky, z - 0.0), M["plastic_black"], segs=48)
    tube("k_kettleHandle", [(kx + 0.055, ky, z + 0.2), (kx + 0.115, ky + 0.01, z + 0.205), (kx + 0.13, ky + 0.012, z + 0.12), (kx + 0.09, ky + 0.004, z + 0.045)], 0.011, M["plastic_black"])
    tube("k_kettleSpout", [(kx - 0.066, ky, z + 0.15), (kx - 0.092, ky, z + 0.178), (kx - 0.104, ky, z + 0.186)], 0.014, M["kettle_red"])
    lathe("k_kettleRim", [(0.0665, 0.186), (0.068, 0.189), (0.0665, 0.193), (0.064, 0.192)], (kx, ky, z), M["steel"], segs=56)
    lathe("k_kettleTop", [(0, 0.214), (0.011, 0.214), (0.009, 0.224), (0.014, 0.232), (0.010, 0.240), (0, 0.242)], (kx, ky, z), M["plastic_black"], segs=28)
    for i, (x, r, hh, mm) in enumerate(((0.34, 0.055, 0.17, "jar"), (0.215, 0.047, 0.135, "jar"))):
        lathe(f"k_jar{i}", [(0, 0), (r - 0.004, 0), (r, 0.005), (r, hh - 0.012), (r - 0.006, hh), (0, hh)], (x, yb + 0.14, z), M[mm], segs=48)
        lathe(f"k_jarlid{i}", [(0, 0), (r - 0.002, 0), (r - 0.001, 0.014), (r - 0.01, 0.02), (0.013, 0.021), (0.012, 0.03), (0.016, 0.04), (0, 0.044)],
              (x, yb + 0.14, z + hh), M["console"], segs=40)
    b = box("k_board", (0.27, 0.018, 0.40), (0.84, yb + 0.055, z + 0.2), M["chair_wood"], bevel=0.008, rot=(math.radians(9), 0, 0))
    b.location.z = z + 0.199
    cx = 0.475
    lathe("k_crock", [(0, 0), (0.05, 0), (0.056, 0.008), (0.058, 0.14), (0.061, 0.15), (0.055, 0.151), (0.052, 0.02), (0, 0.018)], (cx, yb + 0.17, z), M["glaze_blue"], segs=44)
    rods("k_spoons", [((cx, yb + 0.17, z + 0.03), (cx + 0.025, yb + 0.15, z + 0.25)), ((cx - 0.01, yb + 0.175, z + 0.03), (cx - 0.045, yb + 0.16, z + 0.27)),
                      ((cx + 0.005, yb + 0.18, z + 0.03), (cx - 0.005, yb + 0.12, z + 0.23))], 0.006, M["chair_wood"], 10)
    for i, (x, y, zz) in enumerate(((cx + 0.027, yb + 0.148, 0.27), (cx - 0.048, yb + 0.158, 0.295))):
        superquad(f"k_spoonhead{i}", 0.024, 0.006, 0.034, 1.0, 1.0, M["chair_wood"], 20, 12).location = (x, y, z + zz)
    # paper towels on an upright holder
    px, py = -1.27, yb + 0.16
    cyl("k_ptBase", 0.075, 0.012, (px, py, z + 0.006), M["steel"], verts=40, bevel=0.003)
    lathe("k_ptRoll", [(0.02, 0), (0.06, 0), (0.062, 0.004), (0.062, 0.236), (0.06, 0.24), (0.02, 0.24)], (px, py, z + 0.014), M["towel_paper"], segs=48)
    cyl("k_ptRod", 0.006, 0.31, (px, py, z + 0.155), M["steel"], verts=14, bevel=0.002)
    # washing-up liquid: a plain bottle, no label
    lathe("k_soap", [(0, 0), (0.028, 0), (0.031, 0.006), (0.031, 0.13), (0.02, 0.16), (0.011, 0.168), (0.011, 0.19), (0, 0.19)], (-1.165, yb + 0.085, z), M["soap"], segs=36)
    # the dish rack and four plates
    hx, hy, L, W = -1.62, yb + 0.33, 0.40, 0.29
    box("k_rackTray", (L + 0.03, W + 0.03, 0.014), (hx, hy, z + 0.007), M["plastic_grey"], bevel=0.005)
    segs = []
    for zz in (0.03, 0.115):
        c = [(hx + sx * L / 2, hy + sy * W / 2, z + zz) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        segs += [(c[i], c[(i + 1) % 4]) for i in range(4)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            segs.append(((hx + sx * L / 2, hy + sy * W / 2, z + 0.012), (hx + sx * L / 2, hy + sy * W / 2, z + 0.115)))
    for i in range(13):
        xx = hx - L / 2 + 0.03 + i * (L - 0.06) / 12
        segs += [((xx, hy - W / 2, z + 0.03), (xx, hy + W / 2, z + 0.03)), ((xx, hy - 0.06, z + 0.03), (xx, hy - 0.06, z + 0.11))]
    rods("k_rackWire", segs, 0.0021, M["chrome"])
    prof = [(0, 0), (0.06, 0), (0.066, 0.004), (0.09, 0.008), (0.121, 0.018), (0.125, 0.021), (0.121, 0.022), (0.088, 0.012), (0.06, 0.005), (0, 0.004)]
    for i, x in enumerate((-0.11, -0.05, 0.015, 0.075)):
        p = lathe(f"k_plate{i}", prof, (hx + x, hy, z + 0.158), M["plate_b" if i % 2 else "plate"], segs=56)
        p.rotation_euler = (0, math.radians(80), math.radians(2 * i - 3))
    fruit_bowl((-0.315, yb + 0.40, z))
    herb((-0.60, yb + 0.045, st.KWIN["z0"]))
    # a tea towel hung over a drawer front's edge by the sink
    rows = []
    x0, x1, yf = -0.95, -0.74, st.CTR["front"] + 0.004
    for k in range(9):
        t = k / 8
        zz = z + 0.004 - 0.36 * t if k else z + 0.004
        rows.append([(x0 + (x1 - x0) * i / 12, yf + (0.006 + 0.007 * math.sin(i * 1.45 + 0.6 * k) * t + 0.006 * t), zz - 0.004 * math.sin(i * 0.9) * t) for i in range(13)])
    rows.insert(0, [(x0 + (x1 - x0) * i / 12, yf - 0.11, z + 0.004) for i in range(13)])
    sheet_mesh("k_teatowel", rows, M["tea_towel"], 0.003, 2)


# ---------------------------------------------------------------- hallway
def tote(name, at, m, w=0.33, hh=0.34, dp=0.09):
    """A canvas shopping bag hung by its two handles from a peg on the wall at x = `at[0]` (the wall's normal is +X): flat, square-
    bottomed, sagging a little. It hangs at hip height: nothing in this hall may read as a second person."""
    h = holder(name, at)
    n = 28
    rows = []
    for k in range(15):
        t = k / 14                                              # 0 the mouth, 1 the bottom
        row = []
        for i in range(2 * n + 1):
            q = i / (2 * n) * 2 * math.pi
            c, s_ = math.cos(q), math.sin(q)
            y = w / 2 * math.copysign(abs(c) ** 0.35, c) * (0.96 + 0.05 * t)
            x = dp / 2 * math.copysign(abs(s_) ** 0.6, s_) * (0.45 + 0.75 * math.sin(math.pi * min(1.0, 0.25 + 0.62 * t)))
            x += 0.006 * math.sin(9 * y * (6 - 3 * t) + 2 * t) * (1 - 0.5 * t)
            z = -0.20 - hh * t - 0.018 * (1 - (2 * y / w) ** 2) * (1 - t)
            row.append((x + dp / 2 + 0.004, y, z))
        rows.append(row)
    rows.append([(dp / 2 + 0.004 + (p[0] - dp / 2 - 0.004) * 0.5, p[1] * 0.94, p[2] - 0.006) for p in rows[-1]])
    rows.append([(dp / 2 + 0.004, p[1] * 0.9, p[2]) for p in rows[-1]])
    ob = sheet_mesh(f"{name}_bag", rows, m, 0.0022, 1, parent=h)
    for k, dx in enumerate((0.012, dp - 0.02)):
        tube(f"{name}_strap{k}", [(dx, -w * 0.24, -0.225), (dx * 0.8 + 0.012, -w * 0.15, -0.08), (0.03 + 0.008 * k, 0.0, 0.012), (dx * 0.8 + 0.012, w * 0.15, -0.08), (dx, w * 0.24, -0.225)],
             0.0055, m, parent=h)
    return ob


def loop_mesh(name, rings, m, thick=0.0025, sub=1, parent=None):
    """A skin through closed rings of points (each ring repeats its first point at its end)."""
    return sheet_mesh(name, [r + [r[0]] for r in rings], m, thick, sub, parent=parent)


def jacket(at):
    """A short cotton jacket hanging by its neck loop from one peg against the wall (wall normal +X, the wall at local x = 0): the cloth
    falls from a single point into deep folds, the sleeves drop straight down. It has no shoulders and is as flat as cloth is."""
    h = holder("h_jacket", at)
    m = M["jacket"]
    n = 72
    rings = []
    for k in range(19):
        t = k / 18
        hw = 0.026 + 0.165 * (1 - math.exp(-t / 0.16)) + 0.020 * t                        # half width along the wall
        dp = 0.018 + 0.030 * (1 - math.exp(-t / 0.10)) + 0.012 * t
        ring = []
        for i in range(n):
            q = 2 * math.pi * i / n
            c, s_ = math.cos(q), math.sin(q)
            y = hw * math.copysign(abs(c) ** 0.8, c)
            fold = 0.013 * min(1.0, t / 0.2) * (math.sin(6.5 * q + 1.1 * t) + 0.6 * math.sin(11 * q + 2.0 - 2.2 * t))
            xx = dp * (1 + s_) + (fold if s_ > -0.2 else 0.0)
            ring.append((max(0.002, xx + 0.004), y + 0.006 * math.sin(5 * t + q), -0.012 - 0.66 * t - 0.012 * math.sin(3 * q + 0.8) * t))
        rings.append(ring)
    loop_mesh("h_jacket_body", rings, m, parent=h)
    for s, (y0, lag) in ((-1, (-0.115, 0.0)), (1, (0.120, 0.6))):
        rings = []
        for k in range(15):
            t = k / 14
            r = 0.020 + 0.030 * math.sin(math.pi * min(1.0, 0.16 + 0.5 * t)) + 0.004 * math.sin(16 * t + lag)
            cx = 0.066 + 0.022 * math.sin(math.pi * t * 0.8)
            cy = y0 + s * (0.050 * (1 - math.exp(-t / 0.2))) + 0.008 * math.sin(6 * t + lag)
            rings.append([(cx + 0.72 * r * math.sin(2 * math.pi * i / 28) + 0.003 * math.sin(4 * 2 * math.pi * i / 28 + 9 * t), cy + r * math.cos(2 * math.pi * i / 28), -0.085 - 0.50 * t) for i in range(28)])
        inner = [[(0.5 * (p[0] + sum(q[0] for q in rings[-1]) / 28), 0.5 * (p[1] + sum(q[1] for q in rings[-1]) / 28), p[2] + 0.012) for p in rings[-1]]]
        loop_mesh(f"h_jacket_sleeve{s}", rings + inner, m, parent=h)
    # the collar, fallen open below the loop, in mustard corduroy; the placket's edge and its buttons
    rows = [[(0.050 + 0.026 * math.sin(math.pi * i / 16) + 0.010 * k, -0.078 + 0.156 * i / 16, -0.030 - 0.030 * k - 0.028 * abs(i / 8 - 1) * (1 + 0.5 * k)) for i in range(17)] for k in range(3)]
    sheet_mesh("h_jacket_collar", rows, M["mustard"], 0.004, 1, parent=h)
    tube("h_jacket_loop", [(0.040, -0.010, -0.030), (0.052, 0.0, 0.008), (0.040, 0.010, -0.030)], 0.0022, m, parent=h)
    return h


def scarf(at):
    """A knitted scarf folded over a peg: two tails of unequal length, gathered at the peg and opening downwards, fringed."""
    h = holder("h_scarf", at)
    for j, (ln, dx, dy, ph) in enumerate(((0.60, 0.016, -0.012, 0.0), (0.47, -0.012, 0.020, 1.7))):
        rows = []
        for k in range(21):
            t = k / 20
            hw = 0.022 + 0.060 * (1 - math.exp(-t / 0.22))
            rows.append([(dx * min(1.0, 4 * t) + (0.012 + 0.004 * t) * math.sin(3.0 * math.pi * i / 20 + ph + 0.9 * t) * (0.4 + 0.6 * min(1.0, 3 * t)), dy * min(1.0, 3 * t) + hw * (i / 10 - 1), 0.010 - ln * t) for i in range(21)])
        sheet_mesh(f"h_scarf_tail{j}", rows, M["mustard"], 0.006, 1, parent=h)
        e = rows[-1]
        rods(f"h_scarf_fringe{j}", [(e[i], (e[i][0] + 0.004 * math.sin(i * 2.1), e[i][1] + 0.003 * math.sin(i * 1.3), e[i][2] - 0.055 - 0.006 * math.sin(i * 3.3))) for i in range(0, 21)], 0.0021, M["mustard"], 6).parent = h
    return h


def hall_things():
    x = st.HAL["x0"]
    # a low bench to sit on and take shoes off: slatted, a folded blanket on it, two pairs under it
    bx0, bx1, by0, by1, bt = x + 0.012, x + 0.30, 0.02, 0.98, 0.43
    wm = M["console"]
    for i in range(4):
        a = bx0 + i * (bx1 - bx0 + 0.008) / 4
        span(f"h_bench_slat{i}", (a, a + 0.066), (by0, by1), (bt - 0.022, bt), wm, bevel=0.004)
    for i, y in enumerate((by0 + 0.05, by1 - 0.085)):
        span(f"h_bench_end{i}", (bx0 + 0.01, bx1 - 0.01), (y, y + 0.028), (0.0, bt - 0.022), wm, bevel=0.004)
    superquad("h_blanket", 0.115, 0.17, 0.034, 0.5, 0.35, M["blanket"], 60, 30,
              lambda v: v + Vector((0, 0, 0.004 * math.sin(v.x * 45 + 1.0)))).location = (x + 0.155, 0.27, bt + 0.033)
    # a peg rail, low: a scarf, a jacket hung limp from its loop, a bag. No pair of shoulders, nothing near head height
    zp = 1.20
    span("h_rail", (x, x + 0.016), (-0.17, 1.13), (zp - 0.035, zp + 0.035), wm, bevel=0.004)
    ys = (-0.02, 0.44, 0.93)
    for i, y in enumerate(ys):
        cyl(f"h_peg_rose{i}", 0.017, 0.008, (x + 0.020, y, zp), M["brass"], rot=(0, math.pi / 2, 0), verts=32, bevel=0.002)
        tube(f"h_peg{i}", [(x + 0.020, y, zp), (x + 0.055, y, zp - 0.003), (x + 0.070, y, zp + 0.012), (x + 0.073, y, zp + 0.028)], 0.006, M["brass"])
    scarf((x + 0.062, ys[1], zp + 0.004))
    jacket((x + 0.018, ys[0], zp + 0.010))
    tote("h_bag", (x + 0.014, ys[2], zp), M["canvas"])
    # the console: a shallow table with a shelf, a lamp, a bowl for keys, letters, a folded scarf below
    cx0, cx1, cy0, cy1, top = x + 0.004, x + 0.244, -1.62, -0.66, 0.80
    wm = M["console"]
    span("h_con_top", (cx0, cx1), (cy0, cy1), (top - 0.024, top), wm, bevel=0.004)
    span("h_con_apron", (cx0 + 0.012, cx1 - 0.015), (cy0 + 0.03, cy1 - 0.03), (top - 0.115, top - 0.024), wm, bevel=0.003)
    span("h_con_shelf", (cx0 + 0.01, cx1 - 0.012), (cy0 + 0.02, cy1 - 0.02), (0.17, 0.19), wm, bevel=0.003)
    for i, (a, b) in enumerate(((cx0 + 0.008, cy0 + 0.012), (cx1 - 0.043, cy0 + 0.012), (cx0 + 0.008, cy1 - 0.047), (cx1 - 0.043, cy1 - 0.047))):
        span(f"h_con_leg{i}", (a, a + 0.035), (b, b + 0.035), (0.0, top - 0.024), wm, bevel=0.003)
    lx, ly = x + 0.135, -1.34
    lathe("h_lamp_base", [(0, 0), (0.052, 0), (0.056, 0.008), (0.05, 0.02), (0.064, 0.06), (0.07, 0.10), (0.058, 0.15), (0.026, 0.19), (0.016, 0.205), (0.016, 0.225), (0, 0.226)],
          (lx, ly, top), M["glaze_blue"], segs=56)
    cyl("h_lamp_stem", 0.005, 0.09, (lx, ly, top + 0.265), M["brass"], verts=14)
    lathe("h_lamp_shade", [(0.108, 0.0), (0.082, 0.17)], (lx, ly, top + 0.255), M["lamp_shade"], segs=72)
    for nm, r, zz in (("lo", 0.108, 0.0), ("hi", 0.082, 0.17)):
        lathe(f"h_lamp_trim_{nm}", [(r - 0.001, -0.002), (r + 0.0015, -0.002), (r + 0.0015, 0.006), (r - 0.001, 0.006), (r - 0.001, -0.002)], (lx, ly, top + 0.255 + zz), M["trim"], segs=72)
    lathe("h_bowl", [(0, 0), (0.035, 0), (0.038, 0.004), (0.07, 0.022), (0.085, 0.045), (0.082, 0.046), (0.066, 0.027), (0.034, 0.01), (0, 0.009)], (x + 0.125, -0.84, top), M["jar"], segs=48)
    rods("h_keys", [((x + 0.10, -0.85, top + 0.02), (x + 0.15, -0.83, top + 0.032)), ((x + 0.11, -0.83, top + 0.021), (x + 0.14, -0.86, top + 0.035))], 0.0035, M["brass"])
    z = top
    for i, (w, d, t, a, mm) in enumerate(((0.115, 0.23, 0.005, 6, "envelope"), (0.11, 0.21, 0.004, -5, "envelope_b"))):
        box(f"h_mail{i}", (w, d, t), (x + 0.13, -1.06, z + t / 2), M[mm], bevel=0.001, rot=(0, 0, math.radians(a)))
        z += t + 0.0004
    superquad("h_shawl", 0.09, 0.17, 0.045, 0.6, 0.45, M["blanket"], shape=lambda v: v + Vector((0, 0, 0.006 * math.sin(v.y * 60) * (v.z > 0)))).location = (x + 0.125, -1.3, 0.236)
    superquad("h_basket", 0.085, 0.15, 0.085, 0.3, 0.3, M["wicker"]).location = (x + 0.125, -0.92, 0.275)
    # shoes under the bench, not lined up
    for i, (y, a, mm) in enumerate(((0.24, 82, "plastic_black"), (0.35, 91, "plastic_black"), (0.60, 97, "shoe_red"), (0.72, 84, "shoe_red"))):
        shoe(f"h_shoe{i}", (x + 0.17, y, 0.0), a - 90, M[mm])


def shoe(name, loc, turn, m):
    """A plain low shoe seen from above or behind: a sole and an upper (length along local X, toe at +X)."""
    h = holder(name, loc, turn)
    superquad(f"{name}_sole", 0.142, 0.047, 0.013, 0.3, 0.75, M["plastic_grey"], shape=lambda v: Vector((v.x, v.y * (1 - 0.18 * max(0, -v.x / 0.142)), v.z + 0.013)), parent=h)

    def up(v):
        t = (v.x + 0.135) / 0.27
        k = 1.0 if t < 0.35 else max(0.42, 1 - 1.15 * (t - 0.35))
        return Vector((v.x, v.y * (1 - 0.16 * (1 - t)), 0.022 + (v.z + 0.045) * k))
    superquad(f"{name}_upper", 0.135, 0.043, 0.045, 0.55, 0.8, m, shape=up, parent=h)
    superquad(f"{name}_mouth", 0.055, 0.027, 0.012, 0.6, 0.9, M["plastic_black"], parent=h).location = (-0.062, 0, 0.110)
    return h


# ---------------------------------------------------------------- den
SCREEN = (0.70, 0.39375)                    # a 32 inch 16:9 panel's lit face, metres


def monitor(at, turn, tilt=-4.0):
    """A plain monitor on a foot, facing local -Y. The lit face is its own object, `screen_monitor`: one rectangle in local XY
    facing +Z, four vertices, so the compositor can pin the graphic to its corners."""
    w, hh = SCREEN
    h = holder("d_mon", at, turn)
    hd = holder("d_mon_head", (0, 0, 0.085 + hh / 2 + 0.018))
    hd.parent = h
    hd.rotation_euler = (math.radians(tilt), 0, 0)
    bz, chin = 0.0085, 0.017
    pb = M["plastic_black"]
    x, z = w / 2, hh / 2
    span("d_mon_shell", (-x - bz, x + bz), (0.002, 0.024), (-z - chin, z + bz), pb, bevel=0.004, parent=hd)
    superquad("d_mon_hump", 0.24, 0.032, 0.13, 0.35, 0.4, pb, parent=hd).location = (0, 0.045, -0.01)
    for nm, a, b in (("T", (-x - bz, x + bz), (z, z + bz)), ("B", (-x - bz, x + bz), (-z - chin, -z)), ("L", (-x - bz, -x), (-z, z)), ("R", (x, x + bz), (-z, z))):
        span(f"d_mon_bez{nm}", a, (-0.0035, 0.004), b, pb, bevel=0.0012, parent=hd)
    me = bpy.data.meshes.new("screen_monitor")
    me.from_pydata([(-x, -z, 0), (x, -z, 0), (x, z, 0), (-x, z, 0)], [], [(0, 1, 2, 3)])
    sc = bpy.data.objects.new("screen_monitor", me)
    bpy.context.scene.collection.objects.link(sc)
    me.materials.append(M["monitor_picture"])
    sc.parent = hd
    sc.location = (0, -0.0005, 0)
    sc.rotation_euler = (math.pi / 2, 0, 0)          # local +Z -> -Y (toward the chair), local +Y -> up
    # neck and foot
    span("d_mon_neck", (-0.028, 0.028), (0.070, 0.088), (0.008, 0.26), M["powder_dark"], bevel=0.006, parent=h)
    superquad("d_mon_foot", 0.135, 0.095, 0.0055, 0.3, 0.45, M["powder_dark"], parent=h).location = (0, 0.045, 0.0056)
    return sc


def keyboard(at, turn):
    h = holder("d_kb", at, turn)
    W, D = 0.36, 0.128
    box("d_kb_body", (W, D, 0.018), (0, 0, 0.011), M["plastic_black"], bevel=0.004, rot=(math.radians(3.5), 0, 0), parent=h)
    rnd = random.Random(4)
    rows = [[1] * 15, [1.5] + [1] * 12 + [1.5], [1.75] + [1] * 11 + [2.25], [2.25] + [1] * 10 + [2.75], [1.25, 1.25, 1.25, 6.25, 1.25, 1.25, 1.25, 1.25]]
    u = (W - 0.02) / 15
    bm = bmesh.new()
    for r, row in enumerate(rows):
        x = -W / 2 + 0.01
        y = D / 2 - 0.022 - r * (D - 0.03) / 4.6
        for k in row:
            c = Vector((x + k * u / 2, y, 0.0235 + y * math.sin(math.radians(3.5)) + rnd.uniform(-0.0002, 0.0002)))
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Rotation(math.radians(3.5), 4, "X") @ Matrix.Diagonal((k * u - 0.0032, 0.0165, 0.0085, 1)))
            x += k * u
    ob = link_bm("d_kb_keys", bm, M["plastic_grey"])
    bv = ob.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments = 0.0014, 2
    ob.parent = h
    return h


def headset(at, turn):
    """Over-ear headphones with a short microphone arm, hung on a plain wire stand: nobody is wearing them."""
    h = holder("d_hs", at, turn)
    lathe("d_hs_foot", [(0, 0), (0.052, 0), (0.054, 0.004), (0.050, 0.008), (0, 0.009)], (0, 0, 0), M["powder_dark"], segs=48, parent=h)
    tube("d_hs_post", [(0, 0, 0.006), (0, 0, 0.12), (0, 0, 0.224)], 0.005, M["steel"], parent=h)
    tube("d_hs_hook", [(-0.022, 0, 0.221), (0, 0, 0.228), (0.022, 0, 0.221)], 0.008, M["powder_dark"], parent=h)
    rig = holder("d_hs_rig", (0, 0, 0.108))
    rig.parent = h
    rig.rotation_euler = (math.radians(-3), 0, 0)
    R = 0.082
    pts = [(R * 1.02 * math.cos(a), 0, 0.05 + 1.08 * R * math.sin(a)) for a in (math.pi * k / 10 for k in range(11))]
    tube("d_hs_band", pts, 0.0065, M["plastic_black"], parent=rig)
    tube("d_hs_bandpad", [(p[0] * 0.93, 0, 0.05 + (p[2] - 0.05) * 0.93) for p in pts[2:9]], 0.0085, M["headset_pad"], parent=rig)
    for s in (-1, 1):
        superquad(f"d_hs_cup{s}", 0.014, 0.038, 0.046, 0.6, 0.9, M["plastic_black"], parent=rig).location = (s * 0.088, 0, 0.03)
        superquad(f"d_hs_pad{s}", 0.013, 0.039, 0.047, 0.8, 0.9, M["headset_pad"], parent=rig).location = (s * 0.069, 0, 0.03)
        cyl(f"d_hs_yoke{s}", 0.004, 0.045, (s * 0.087, 0, 0.066), M["nickel"], verts=14, parent=rig)
    tube("d_hs_mic", [(-0.098, -0.012, 0.005), (-0.10, -0.05, -0.022), (-0.088, -0.088, -0.032)], 0.0028, M["plastic_black"], parent=rig)
    superquad("d_hs_mictip", 0.008, 0.012, 0.007, 0.8, 0.9, M["headset_pad"], parent=rig).location = (-0.084, -0.096, -0.033)
    return h


def office_chair(at, turn, z_seat=0.46):
    """An ordinary task chair, a bit worn, facing local +Y: a padded seat with a soft hollow where someone sits, a curved padded back on a steel bar,
    two armrests, a gas column and a five-star foot on castors."""
    h = holder("d_chair", at, turn)
    cl, pk, gr = M["chair_cloth"], M["plastic_black"], M["plastic_grey"]

    def seat(v):
        r2 = (v.x / 0.17) ** 2 + ((v.y + 0.02) / 0.17) ** 2
        dz = -0.014 * math.exp(-r2) if v.z > 0 else 0.0
        edge = -0.030 * max(0.0, (v.y - 0.12) / 0.12) ** 2           # the front edge rolls down
        return Vector((v.x, v.y, v.z + dz + edge))
    superquad("d_chair_seat", 0.245, 0.24, 0.042, 0.42, 0.42, cl, 64, 30, seat, h).location = (0, 0, z_seat - 0.03)
    superquad("d_chair_pan", 0.225, 0.215, 0.016, 0.3, 0.4, pk, parent=h).location = (0, -0.005, z_seat - 0.082)
    bh = holder("d_chair_backrig", (0, -0.235, z_seat + 0.10))
    bh.parent = h
    bh.rotation_euler = (math.radians(9), 0, 0)

    def back(v):
        t = (v.z + 0.26) / 0.52
        y = v.y + 0.42 * v.x * v.x + 0.030 * math.exp(-((t - 0.22) / 0.2) ** 2)     # wraps the sides forward, a lumbar swell
        for zs in (-0.085, 0.10):                                                    # two stitched seams, the panels puffed between them
            y -= 0.0045 * math.exp(-((v.z - zs) / 0.006) ** 2) * (v.y > 0)
        return Vector((v.x * (1 - 0.10 * t), y, v.z))
    pad = superquad("d_chair_back", 0.215, 0.034, 0.235, 0.36, 0.34, cl, 72, 150, back, bh)
    pad.location = (0, 0, 0.255)
    superquad("d_chair_shell", 0.205, 0.014, 0.225, 0.3, 0.32, pk, 56, 32, lambda v: Vector((v.x * (1 - 0.10 * (v.z + 0.25) / 0.5), v.y + 0.42 * v.x * v.x, v.z)), bh).location = (0, -0.030, 0.255)
    pts = []
    tree = BVHTree.FromPolygons([v.co for v in pad.data.vertices], [p.vertices[:] for p in pad.data.polygons])
    for k in range(56):                                      # piping round the front panel's edge, laid on the cushion
        q = 2 * math.pi * k / 56
        c, s_ = math.cos(q), math.sin(q)
        x, z = 0.196 * math.copysign(abs(c) ** 0.42, c), 0.213 * math.copysign(abs(s_) ** 0.42, s_)
        x *= 1 - 0.10 * (z + 0.26) / 0.52
        hit = tree.ray_cast(Vector((x, 1.0, z)), Vector((0, -1, 0)))[0]
        pts.append((x, hit.y + 0.0008, z + 0.255))
    tube("d_chair_piping", pts, 0.0032, pk, res=4, closed=True, parent=bh)
    tube("d_chair_bar", [(0, -0.05, z_seat - 0.09), (0, -0.24, z_seat - 0.085), (0, -0.305, z_seat + 0.0), (0, -0.315, z_seat + 0.20)], 0.017, M["powder_dark"], parent=h)
    for s in (-1, 1):
        tube(f"d_chair_arm{s}", [(s * 0.21, -0.02, z_seat - 0.085), (s * 0.285, -0.02, z_seat - 0.07), (s * 0.295, -0.02, z_seat + 0.02), (s * 0.29, -0.015, z_seat + 0.185)], 0.013, M["powder_dark"], parent=h)
        superquad(f"d_chair_rest{s}", 0.040, 0.125, 0.015, 0.45, 0.5, gr, parent=h).location = (s * 0.288, 0.01, z_seat + 0.20)
    cyl("d_chair_gas", 0.025, 0.20, (0, 0, z_seat - 0.19), M["powder_dark"], verts=28, parent=h)
    cyl("d_chair_col", 0.015, 0.12, (0, 0, z_seat - 0.13), M["steel"], verts=24, parent=h)
    for k in range(5):
        a = math.radians(72 * k + 18)
        d = Vector((math.cos(a), math.sin(a), 0))
        tube(f"d_chair_star{k}", [tuple(d * 0.02 + Vector((0, 0, 0.115))), tuple(d * 0.17 + Vector((0, 0, 0.098))), tuple(d * 0.29 + Vector((0, 0, 0.075)))], 0.015, pk, parent=h)
        w = cyl(f"d_chair_wheel{k}", 0.026, 0.042, tuple(d * 0.29 + Vector((0, 0, 0.027))), pk, rot=(math.pi / 2, 0, a + 0.7), verts=28, bevel=0.005, parent=h)
        del w
    return h


def book(name, h_, w, d, t, x, y, z, m, lean=0.0):
    """A blank-spined book standing on a shelf, spine toward -Y."""
    b = holder(name, (x, y, z), 0)
    b.rotation_euler = (0, math.radians(lean), 0)
    box(f"{name}_c", (t, d, h_), (t / 2, d / 2, h_ / 2), m, bevel=0.002, parent=b)
    box(f"{name}_p", (t - 0.005, d - 0.004, h_ - 0.006), (t / 2, d / 2 + 0.003, h_ / 2 + 0.0015), M["pages"], parent=b)
    return b


def den_things():
    d = st.DESK
    top = d["top"]
    # the desk: a mouse on a plain mat, a mug, a closed notebook and a pen
    box("d_mat", (0.70, 0.30, 0.003), (-0.17, d["y0"] + 0.19, top + 0.0015), M["headset_pad"], bevel=0.0012)
    superquad("d_mouse", 0.031, 0.055, 0.019, 0.7, 0.8, M["plastic_black"], shape=lambda v: Vector((v.x, v.y, max(v.z, -0.004) + 0.006 * (1 - (v.y / 0.055) ** 2)))).location = (0.12, d["y0"] + 0.17, top + 0.007)
    tube("d_mouse_cable", [(0.12, d["y0"] + 0.225, top + 0.006), (0.135, d["y0"] + 0.33, top + 0.0045), (0.09, d["y0"] + 0.45, top + 0.005), (0.10, d["y1"] - 0.02, top + 0.005)], 0.0017, M["plastic_black"])
    tube("d_mon_cable", [(-0.27, d["y1"] - 0.16, top + 0.20), (-0.22, d["y1"] - 0.08, top + 0.07), (-0.13, d["y1"] - 0.03, top + 0.01), (-0.05, d["y1"] + 0.004, top - 0.04)], 0.0032, M["plastic_black"])
    mug("d_mug", (0.47, d["y0"] + 0.34, top), 215, M["mug_cyan"])
    box("d_pad", (0.15, 0.21, 0.012), (0.40, d["y0"] + 0.12, top + 0.006), M["book6"], bevel=0.002, rot=(0, 0, math.radians(-12)))
    cyl("d_pen", 0.004, 0.14, (0.38, d["y0"] + 0.11, top + 0.0165), M["plastic_grey"], rot=(math.pi / 2, 0, math.radians(38)), verts=14)
    # a short floating shelf right of the monitor: blank books
    sx0, sx1, sy0, sy1, sz = 0.28, 0.74, 0.92, 1.12, 1.03
    span("d_shelf", (sx0, sx1), (sy0, sy1), (sz - 0.026, sz), M["desk_top"], bevel=0.003)
    x = 0.345
    rnd = random.Random(11)
    for i in range(8):
        t = rnd.uniform(0.018, 0.042)
        hh = rnd.uniform(0.155, 0.215)
        book(f"d_book{i}", hh, 0, rnd.uniform(0.13, 0.16), t, x, sy0 + 0.03 + rnd.uniform(0, 0.012), sz, M[f"book{i}"], 0.0)
        x += t + 0.001
    book("d_bookL", 0.19, 0, 0.14, 0.024, x + 0.043, sy0 + 0.035, sz, M["book3"], -11.0)
    # a small drawer unit under the desk's left end
    wx0, wx1, wy = d["x0"] + 0.13, d["x0"] + 0.53, d["y0"] + 0.05
    span("d_unit", (wx0, wx1), (wy + 0.018, d["y1"] - 0.05), (0.05, 0.62), M["unit"], bevel=0.003)
    for i, (a, b) in enumerate(((0.056, 0.236), (0.242, 0.422), (0.428, 0.614))):
        span(f"d_unit_f{i}", (wx0 + 0.003, wx1 - 0.003), (wy, wy + 0.018), (a, b), M["unit"], bevel=0.003)
        span(f"d_unit_h{i}", (wx0 + 0.13, wx1 - 0.13), (wy - 0.018, wy - 0.008), (b - 0.045, b - 0.035), M["nickel"], bevel=0.002)
    # the curtain drawn right across the window at the left: only cloth, nothing of outside
    cx0, cx1, cz0, cz1 = -1.72, -0.98, 0.16, 2.12
    rows = []
    for j in range(25):
        t = j / 24
        rows.append([(cx0 + (cx1 - cx0) * i / 90, 1.045 + (0.021 + 0.010 * t) * math.sin(i * 0.72 + 0.35 * math.sin(3 * t + i * 0.13)) + 0.006 * math.sin(i * 0.31 + 5 * t), cz1 - (cz1 - cz0) * t) for i in range(91)])
    sheet_mesh("d_curtain", rows, M["curtain"], 0.003, 0)
    cyl("d_rod", 0.011, 0.92, (-1.33, 1.045, cz1 + 0.018), M["powder_dark"], rot=(0, math.pi / 2, 0), verts=20)
