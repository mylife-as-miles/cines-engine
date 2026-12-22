"""house_lock: the front door of the yellow house from close by, at night (v2-03-08, v2-06-03): it carries "she couldn't leave".

The latch side of the old red door, shut: the deadbolt, the knob, the narrow black gap, the worn cream casing, and at the right a
strip of the yellow boards. One weak lamp far to the left rakes over the paint and leaves the rest almost black. Nothing
is staged: an ordinary locked door, no letter, no maker's name.

Built by itself (not from house_exterior_set.py): at this distance every chip of the paint counts. Local plan: X along the
wall to the right, Y into the house, Z up, the origin on the deadbolt. Camera `door_lock`; its picture belongs to house_exterior:

    python3 tools/room_queue.py add 2 house_lock door_lock out/stages/house_exterior/color.png ...
"""
import math

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

import setkit as sk
import light_layers as LL
import state_pictures as SP
from house_exterior_mats import _bump, _math, _maprange, _mix, _new, _n, _noise, _voronoi, _xyz

EXPOSURE = 0.0
AIM = (0.034, -0.012, -0.062)
CAMERAS = {"door_lock": dict(loc=(-0.355, -0.735, -0.030), aim=AIM, lens=60, focus="lock_focus", fstop=2.8, clip_end=100.0, exposure=EXPOSURE)}
KNOB_Z = -0.142
EDGE = 0.070                                  # the door's edge; the gap; the jamb
LAMP = (1.0, 0.70, 0.37)
LAMP_AT, LAMP_W = (-1.72, -0.66, 0.42), 26.0
GAIN = dict(sky=1.0, lamp=1.0)
M = {}


def _len(nt, x, z):
    return _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", x, x), _math(nt, "MULTIPLY", z, z)))


def old_paint(name, top, faded, under, edges, hands=None, rough=0.52, wood=((0.115, 0.078, 0.052), (0.26, 0.185, 0.125))):
    """Many coats on old wood: brush marks, alligator cracks, flakes that go down to an older coat and then to grey wood. `edges`:
    lines (axis, position, reach) along which it has been knocked off; `hands`: (x, z, r) dark and polished by hands."""
    m, nt, b = _new(name)
    o = _n(nt, "ShaderNodeNewGeometry").outputs["Position"]
    x, y, z = _xyz(nt, o)
    slow = _noise(nt, o, 7.0, 5.0, 0.62)
    brush = _noise(nt, o, 420.0, 3.0, 0.6, mapping=(1.0, 1.0, 0.035))
    col = _mix(nt, _maprange(nt, slow, 0.34, 0.68, 0.0, 1.0), top, faded)
    col = _mix(nt, _maprange(nt, brush, 0.35, 0.7, 0.0, 0.30), col, tuple(c * 0.62 for c in top))
    drip = _maprange(nt, _noise(nt, o, 30.0, 5.0, 0.66, mapping=(1.0, 1.0, 0.09)), 0.52, 0.74, 0.0, 0.55)
    col = _mix(nt, drip, col, (0.050, 0.036, 0.028))                                       # rain and dust
    # what is knocked off
    bias = None
    for axis, at, reach in edges:
        c = {"x": x, "z": z}[axis]
        e = _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", c, at)), 0.0, reach, 0.19, 0.0)
        bias = e if bias is None else _math(nt, "MAXIMUM", bias, e)
    n = _noise(nt, o, 26.0, 9.0, 0.70, mapping=(1.0, 1.0, 0.62))
    n2 = _noise(nt, o, 95.0, 6.0, 0.72, mapping=(1.0, 1.0, 0.5))
    f = _math(nt, "ADD", _math(nt, "MULTIPLY", n, 0.72), _math(nt, "MULTIPLY", n2, 0.28))
    if bias is not None:
        f = _math(nt, "ADD", f, bias)
    chip = _maprange(nt, f, 0.612, 0.620, 0.0, 1.0)
    deep = _maprange(nt, f, 0.648, 0.658, 0.0, 1.0)
    cells = _voronoi(nt, _warp(nt, o), 62.0, feature="DISTANCE_TO_EDGE")
    crack = _math(nt, "MULTIPLY", _maprange(nt, cells, 0.012, 0.040, 1.0, 0.0), _maprange(nt, _noise(nt, o, 9.0, 3.0, 0.6), 0.46, 0.60, 0.0, 1.0))
    grain = _noise(nt, o, 210.0, 5.0, 0.68, mapping=(1.0, 1.0, 0.030))
    bare = _mix(nt, _maprange(nt, grain, 0.35, 0.68, 0.0, 1.0), *wood)
    col = _mix(nt, _math(nt, "MULTIPLY", crack, 0.80), col, tuple(c * 0.16 for c in top))
    col = _mix(nt, chip, col, _mix(nt, _maprange(nt, n2, 0.4, 0.65, 0.0, 0.5), under, tuple(c * 0.55 for c in under)))
    col = _mix(nt, deep, col, bare)
    r = _maprange(nt, slow, 0.3, 0.7, rough - 0.10, rough + 0.14)
    if hands:
        hx, hz, hr = hands
        d = _len(nt, _math(nt, "SUBTRACT", x, hx), _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", z, hz), 0.72))
        g = _math(nt, "MULTIPLY", _maprange(nt, d, hr, hr * 0.30, 0.0, 1.0, smooth=True), _maprange(nt, _noise(nt, o, 38.0, 4.0, 0.66), 0.30, 0.62, 0.35, 1.0))
        col = _mix(nt, _math(nt, "MULTIPLY", g, 0.62), col, (0.040, 0.020, 0.014))
        r = _math(nt, "SUBTRACT", r, _math(nt, "MULTIPLY", g, 0.12))
        # thin bright scratches round the keyhole: years of keys that missed it in the dark
        for ang, ofs in ((0.35, 0.0), (-0.55, 5.0), (1.2, 9.0)):
            ca, sa = math.cos(ang), math.sin(ang)
            u = _math(nt, "ADD", _math(nt, "MULTIPLY", x, ca), _math(nt, "MULTIPLY", z, sa))
            v = _math(nt, "SUBTRACT", _math(nt, "MULTIPLY", z, ca), _math(nt, "MULTIPLY", x, sa))
            cc = _n(nt, "ShaderNodeCombineXYZ")
            nt.links.new(_math(nt, "MULTIPLY", u, 0.045), cc.inputs[0])
            nt.links.new(_math(nt, "ADD", v, ofs), cc.inputs[1])
            ln = _maprange(nt, _noise(nt, cc.outputs[0], 430.0, 1.0, 0.5), 0.715, 0.74, 0.0, 1.0)
            near = _maprange(nt, _len(nt, x, z), 0.026, 0.062, 1.0, 0.0, smooth=True)
            col = _mix(nt, _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", ln, near), 0.7), col, (0.30, 0.19, 0.14))
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(_mix_f(nt, chip, r, 0.88), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.42
    h = _math(nt, "SUBTRACT", _math(nt, "MULTIPLY", brush, 0.10), _math(nt, "MULTIPLY", crack, 0.35))
    h = _math(nt, "SUBTRACT", h, _math(nt, "ADD", _math(nt, "MULTIPLY", chip, 0.55), _math(nt, "MULTIPLY", deep, 0.45)))
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", grain, deep), 0.35))
    _bump(nt, b, h, 0.9, 0.00055)
    return m


def _mix_f(nt, f, a, b):
    return _math(nt, "ADD", _math(nt, "MULTIPLY", a, _math(nt, "SUBTRACT", 1.0, f)), _math(nt, "MULTIPLY", f, b))


def _warp(nt, o):
    mp = _n(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.35, 1.0, 0.75)
    n = _n(nt, "ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 40.0
    nt.links.new(o, n.inputs["Vector"])
    v = _n(nt, "ShaderNodeVectorMath", operation="SCALE")
    nt.links.new(n.outputs["Color"], v.inputs[0])
    v.inputs["Scale"].default_value = 0.012
    a = _n(nt, "ShaderNodeVectorMath", operation="ADD")
    nt.links.new(o, a.inputs[0])
    nt.links.new(v.outputs[0], a.inputs[1])
    nt.links.new(a.outputs[0], mp.inputs["Vector"])
    return mp.outputs[0]


def old_brass(name, touched=0.0):
    """Lacquer long gone: brown tarnish, green-black in the corners, the metal bare and dull only where hands and keys go."""
    m, nt, b = _new(name)
    o = _n(nt, "ShaderNodeNewGeometry").outputs["Position"]
    n = _noise(nt, o, 70.0, 6.0, 0.70)
    fine = _noise(nt, o, 700.0, 4.0, 0.7)
    t = _maprange(nt, n, 0.36, 0.64, 0.0, 1.0)
    col = _mix(nt, t, (0.36, 0.245, 0.115), (0.085, 0.056, 0.034))
    col = _mix(nt, _maprange(nt, fine, 0.56, 0.72, 0.0, 0.75), col, (0.030, 0.026, 0.020))
    b.inputs["Metallic"].default_value = 0.92
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(_math(nt, "ADD", _math(nt, "MULTIPLY", t, 0.26), _maprange(nt, fine, 0.3, 0.7, 0.28 - touched, 0.46 - touched)), b.inputs["Roughness"])
    _bump(nt, b, _math(nt, "ADD", fine, _math(nt, "MULTIPLY", n, 0.6)), 0.35, 0.00018)
    return m


def plain(name, rgb, rough=0.8):
    m, nt, b = _new(name)
    o = _n(nt, "ShaderNodeNewGeometry").outputs["Position"]
    nt.links.new(_mix(nt, _noise(nt, o, 60.0, 4.0, 0.6), tuple(c * 0.6 for c in rgb), tuple(c * 1.4 for c in rgb)), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.2
    return m


# ---------------------------------------------------------------- geometry
def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def field(name, xs, zs, yf, m):
    """A surface facing the camera: y = yf(X, Z)."""
    X, Z = np.meshgrid(xs, zs, indexing="ij")
    Y = yf(X, Z)
    n, k = X.shape
    i, j = np.meshgrid(np.arange(n - 1), np.arange(k - 1), indexing="ij")
    a = (i * k + j).ravel()
    q = np.stack([a, a + k, a + k + 1, a + 1], 1).astype(np.int32)
    me = bpy.data.meshes.new(name)
    me.vertices.add(n * k)
    me.vertices.foreach_set("co", np.stack([X, Y, Z], -1).astype(np.float32).ravel())
    me.loops.add(q.size)
    me.loops.foreach_set("vertex_index", q.ravel())
    me.polygons.add(len(q))
    me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4, dtype=np.int32))
    me.update(calc_edges=True)
    me.materials.append(m)
    me.shade_smooth()
    return link(bpy.data.objects.new(name, me))


def lathe(name, prof, at, m, segs=96, wob=0.0, tilt=0.0):
    """A turned part on the axis -Y: prof = [(distance out of the door, radius)...]."""
    bm = bmesh.new()
    rings = []
    for d, r in prof:
        rings.append([bm.verts.new((r * math.cos(a) * (1 + wob * math.sin(2 * a + d * 90)), -d, r * math.sin(a))) for a in np.linspace(0, 2 * math.pi, segs, endpoint=False)])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(segs):
            bm.faces.new((r0[i], r0[(i + 1) % segs], r1[(i + 1) % segs], r1[i]))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    me.shade_smooth()
    try:
        me.set_sharp_from_angle(angle=math.radians(38))
    except AttributeError:
        pass
    o = link(bpy.data.objects.new(name, me))
    o.location = at
    o.rotation_euler = (0, tilt, 0)
    return o


def _step(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def door():
    xs = np.concatenate([np.arange(-0.80, -0.26, 0.006), np.arange(-0.26, EDGE - 0.0025, 0.0016)])
    zs = np.arange(-0.62, 0.62, 0.0022)

    def y(X, Z):
        def panel(d):                                                    # d: depth into the panel's opening
            return 0.0115 * _step(0.0, 0.004, d) - 0.0045 * _step(0.004, 0.011, d) * _step(0.017, 0.012, d) - 0.0060 * _step(0.018, 0.050, d)
        up = np.minimum(-0.050 - X, Z - 0.052)
        lo = np.minimum(-0.050 - X, -0.262 - Z)
        v = panel(np.clip(up, 0, 1)) + panel(np.clip(lo, 0, 1))
        v += 0.0011 * np.sin(X * 23 + Z * 7) * np.cos(Z * 11)                # it has warped a little
        return v + 0.0022 * _step(EDGE - 0.006, EDGE - 0.0025, X) ** 2
    field("door", xs, zs, y, M["red"])
    P = sk.box("door_edge", (0.004, 0.042, 1.24), (EDGE - 0.0024, 0.0235, 0), M["red"], bevel=0.0012)
    sk.box("gap_back", (0.03, 0.01, 1.3), (EDGE + 0.006, 0.060, 0), M["black"])
    # the jamb and its stop, the casing with a worn outer bead
    sk.box("jamb", (0.018, 0.090, 1.3), (EDGE + 0.0045 + 0.009, 0.033, 0), M["cream"], bevel=0.0012)
    ks = np.arange(EDGE + 0.014, EDGE + 0.0145 + 0.096, 0.0012)

    def cas(X, Z):
        u = X - ks[0]
        v = -0.0300 + 0.0040 * _step(0.004, 0.0, u) + 0.0010 * np.sin(Z * 9 + 1)
        v -= 0.0065 * _step(0.074, 0.078, u) * _step(0.0965, 0.092, u)
        return v + 0.0035 * np.exp(-((u - 0.072) / 0.0022) ** 2)
    field("casing", ks, np.arange(-0.62, 0.62, 0.003), cas, M["cream"])
    sk.box("casing_in", (0.002, 0.034, 1.3), (ks[0], -0.0135, 0), M["cream"])
    sk.box("casing_out", (0.002, 0.040, 1.3), (ks[-1], -0.0130, 0), M["cream"])
    # the boards: laps every 0.2 m, each lifting a little on its own
    bs = np.arange(ks[-1], 1.0, 0.006)

    def lap(X, Z):
        u = (Z + 0.108) / 0.2
        f = u - np.floor(u)
        return -0.0135 * (1 - f) ** 1.0 - 0.0016 * np.sin(X * 17 + np.floor(u) * 2.1) * (1 - f) + 0.006 * _step(0.030, 0.0, f) * 0
    field("boards", bs, np.arange(-0.62, 0.62, 0.0016), lap, M["yellow"])
    for z in (-0.108 + 0.013, -0.108 + 0.213):
        for x in (0.232, 0.50, 0.77):
            sk.cyl("nail", 0.0030, 0.003, (x, -0.0135, z + 0.004), M["rust"], rot=(math.pi / 2, 0, 0), verts=14)
    sk.box("wall_behind", (3.0, 0.02, 3.0), (0.0, 0.095, 0.0), M["black"])
    sk.box("floor_dark", (4.0, 3.0, 0.02), (0.0, -1.2, -1.75), M["black"])


def hardware():
    # the deadbolt: a tapered collar, the cylinder's face, the plug and its keyway
    lathe("bolt_collar", [(0.0, 0.0310), (0.0035, 0.0312), (0.0120, 0.0292), (0.0200, 0.0268), (0.0216, 0.0252), (0.0205, 0.0222), (0.0190, 0.0218)], (0, 0, 0), M["brass"], wob=0.004)
    lathe("bolt_face", [(0.0185, 0.0218), (0.0196, 0.0210), (0.0199, 0.0110)], (0, 0, 0), M["brass_worn"])
    lathe("bolt_plug", [(0.0190, 0.0078), (0.0211, 0.0077), (0.0215, 0.0070)], (0, 0, 0), M["brass_worn"], tilt=math.radians(4))
    for (w, h, dx, dz) in ((0.0011, 0.0088, 0.0, 0.0), (0.0021, 0.0016, 0.0006, 0.0022), (0.0021, 0.0013, -0.0006, -0.0016)):
        o = sk.box("keyway", (w, 0.0012, h), (dx, -0.02145, dz), M["black"])
        o.rotation_euler = (0, math.radians(4), 0)
    # the knob: a rose with two slotted screws, a neck, a turned knob dented by use
    z = KNOB_Z
    lathe("rose", [(0.0, 0.0335), (0.0030, 0.0336), (0.0062, 0.0322), (0.0078, 0.0290), (0.0085, 0.0180), (0.0110, 0.0150)], (0, 0, z), M["brass"], wob=0.003)
    lathe("neck", [(0.008, 0.0120), (0.030, 0.0112), (0.034, 0.0128)], (0, 0, z), M["brass"])
    prof = [(0.0325, 0.0125), (0.0345, 0.0185), (0.0385, 0.0248), (0.0440, 0.0282), (0.0500, 0.0287), (0.0555, 0.0270), (0.0595, 0.0232), (0.0618, 0.0180), (0.0630, 0.0110),
            (0.0634, 0.0040)]
    # a denser, rounder profile
    d = np.array(prof)
    t = np.linspace(0, len(prof) - 1, 46)
    k = np.stack([np.interp(t, np.arange(len(prof)), d[:, i]) for i in (0, 1)], 1)
    for _ in range(3):
        k[1:-1] = 0.25 * k[:-2] + 0.5 * k[1:-1] + 0.25 * k[2:]
    lathe("knob", [tuple(p) for p in k], (0, 0, z), M["brass_worn"], wob=0.006)
    for a in (0.6, 0.6 + math.pi):
        x, zz = 0.0238 * math.cos(a), z + 0.0238 * math.sin(a)
        sk.cyl("rose_screw", 0.0030, 0.0022, (x, -0.0086, zz), M["brass"], rot=(math.pi / 2, 0, 0), verts=20)
        s = sk.box("rose_slot", (0.0056, 0.0006, 0.0008), (x, -0.0098, zz), M["black"])
        s.rotation_euler = (0, a * 1.7, 0)
    f = link(bpy.data.objects.new("lock_focus", None))
    f.location = (0.0, -0.020, -0.02)


def lights():
    li = bpy.data.lights.new("weak_lamp", "SPOT")
    li.energy, li.color, li.shadow_soft_size = LAMP_W, LAMP, 0.045
    li.spot_size, li.spot_blend = math.radians(19.0), 1.0
    o = link(bpy.data.objects.new("weak_lamp", li))
    o.location = LAMP_AT
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = (Vector((0.055, 0.0, -0.085)) - Vector(LAMP_AT)).to_track_quat("-Z", "Y")
    LL.group("lamp", o)
    li = bpy.data.lights.new("night_sky", "AREA")
    li.shape, li.size, li.size_y, li.energy, li.color = "RECTANGLE", 3.0, 1.6, 2.4, (0.16, 0.38, 1.0)
    o = link(bpy.data.objects.new("night_sky", li))
    o.location = (1.6, -2.6, 1.7)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = (Vector((0.1, 0, 0)) - o.location).to_track_quat("-Z", "Y")
    LL.group("sky", o)


def world(w):
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value, bg.inputs[1].default_value = (0.0016, 0.0042, 0.0120, 1), 1.0


def render(out, samples=24, res=(1600, 900), exposure=0.0, world_=0.0, noise_threshold=0.03, **_):
    SP.shoot(out, samples * 4, res, exposure, world, {}, {"sky": GAIN["sky"], "lamp": GAIN["lamp"]}, keep="lock", clip=(0.02, 100.0),
             cold_bloom=((8, 0.05), (40, 0.05), (150, 0.03)))


def build(cast=True):
    M["red"] = old_paint("door red", (0.245, 0.030, 0.018), (0.300, 0.062, 0.040), (0.235, 0.245, 0.190), (("x", EDGE, 0.016),), hands=(0.010, KNOB_Z + 0.015, 0.115))
    M["cream"] = old_paint("casing cream", (0.560, 0.480, 0.335), (0.640, 0.570, 0.430), (0.300, 0.330, 0.270), (("x", EDGE + 0.014, 0.012), ("x", EDGE + 0.1105, 0.010)), rough=0.60)
    M["yellow"] = old_paint("board yellow", (0.560, 0.370, 0.110), (0.640, 0.480, 0.210), (0.420, 0.390, 0.310), (("z", -0.108, 0.020), ("z", 0.092, 0.020)), rough=0.66)
    M["brass"], M["brass_worn"] = old_brass("old brass"), old_brass("worn brass", 0.08)
    M["black"], M["rust"] = plain("dark gap", (0.006, 0.006, 0.007), 0.9), plain("rust", (0.14, 0.055, 0.025), 0.9)
    door()
    hardware()
    lights()
    sk.render = render


def frame_metadata(cam, scene, res):
    return None
