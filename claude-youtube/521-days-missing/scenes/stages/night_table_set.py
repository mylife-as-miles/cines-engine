"""night_table's things: an old night table and what lies on it, and the dark room behind.

Nothing is arranged and nothing is new: the varnish of the wood is worn, scratched and ringed by glasses, dust lies at the back,
the clock's plastic is scuffed, the glass is half drunk and stands on a closed book. No brand, no letter, no title; the only
figures are the clock's. The table's top is z = 0, the lens looks along +y from the bed. Lights are built white and put into
light groups by night_table.py.
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

import girl_room_mats as mt
import girl_room_set as gs
from girl_room_quilt import _s, fractal, image, noise

TOP = dict(x0=-0.42, x1=0.34, y0=-0.275, y1=0.262, t=0.028)      # the table's top
CLOCK = dict(at=(0.076, 0.004), turn=-8.0, w=0.182, d=0.088, h=0.068)     # its front's foot, its turn (degrees)
FIGURE = dict(w=0.0172, h=0.0300, t=0.0035, gap=0.00045, pitch=0.0243, colon=0.0100, x0=-0.0470, slant=6.5)
PHONE = dict(at=(-0.092, -0.046), turn=-21.0, w=0.0726, l=0.1500, d=0.0100, r=0.0120, gap=0.0013)
BOOK = dict(at=(-0.135, 0.128), turn=8.0, w=0.212, d=0.146, t=0.027)
GLASS = (-0.088, 0.128)
LAMP = dict(at=(-0.262, 0.186), rim=0.176, r=0.118, r_top=0.080, h=0.150, bulb=0.262)
SPECTACLES = dict(at=(0.056, -0.112), turn=-17.0, lean=33.0)
WALL_Y = 1.45
WINDOW = dict(x0=0.20, x1=0.92, z0=-0.075, z1=0.95)
WHITE = (1.0, 1.0, 1.0)
TIMES = ("944", "952", "1037")
SEGMENTS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "7": "abc", "9": "abcdfg", " ": ""}
M = {}
LIGHTS = {}


# ---------------------------------------------------------------- meshes
def _link(name, me, m=None):
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if m is not None:
        me.materials.append(m)
    return ob


def poly(name, verts, faces, m, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    for p in me.polygons:
        p.use_smooth = smooth
    return _link(name, me, m)


def soften(ob, width, seg=3, angle=40):
    bv = ob.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method, bv.angle_limit = width, seg, "ANGLE", math.radians(angle)
    ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def block(name, x, y, z, m, bevel=0.0, seg=3, parent=None):
    """A box from ranges, its own coordinates the set's (so a material can be laid out in metres)."""
    v = [(a, b, c) for a in x for b in y for c in z]
    ob = poly(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
    if bevel:
        soften(ob, bevel, seg)
    ob.parent = parent
    return ob


def outline(w, l, r, e=0.0, seg=12):
    """A closed rounded rectangle, grown by e."""
    w, l, r = w + 2 * e, l + 2 * e, r + e
    return [(cx + r * math.cos(math.radians(a + 90 * k / seg)), cy + r * math.sin(math.radians(a + 90 * k / seg)))
            for cx, cy, a in ((w / 2 - r, l / 2 - r, 0), (-w / 2 + r, l / 2 - r, 90), (-w / 2 + r, -l / 2 + r, 180), (w / 2 - r, -l / 2 + r, 270)) for k in range(seg + 1)]


def shell(name, w, l, r, prof, m, parent=None):
    """The outline carried up through (grown by, height) pairs and closed at both ends."""
    rings = [[(x, y, z) for x, y in outline(w, l, r, e)] for e, z in prof]
    n = len(rings[0])
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rings) - 1) for j in range(n)]
    f += [tuple(range(n))[::-1], tuple(range((len(rings) - 1) * n, len(rings) * n))]
    ob = poly(name, [p for q in rings for p in q], f, m)
    for p in ob.data.polygons:
        p.use_smooth = len(p.vertices) == 4
    ob.parent = parent
    return ob


def holder(name, x, y, turn, z=0.0):
    h = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(h)
    h.location, h.rotation_euler = (x, y, z), (0, 0, math.radians(turn))
    return h


# ---------------------------------------------------------------- materials
def _picture(nt, im, box):
    """An image laid over the x, y box (x0, x1, y0, y1) of the object's own coordinates."""
    f = mt._math
    x, y, _ = mt._xyz(nt, mt._obj(nt))
    c = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(f(nt, "DIVIDE", f(nt, "SUBTRACT", x, box[0]), box[1] - box[0]), c.inputs["X"])
    nt.links.new(f(nt, "DIVIDE", f(nt, "SUBTRACT", y, box[2]), box[3] - box[2]), c.inputs["Y"])
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image, t.extension = im, "EXTEND"
    nt.links.new(c.outputs[0], t.inputs["Vector"])
    return t.outputs["Color"]


def wood():
    """The top: dark stained boards under an old varnish. Grain, pores, a joint between two boards, scratches and dents, rings
    left by glasses, the varnish gone where a hand comes every night, dust toward the back."""
    px = 0.00036
    b = (TOP["x0"], TOP["x1"], TOP["y0"], TOP["y1"])
    nx, ny = int((b[1] - b[0]) / px), int((b[3] - b[2]) / px)
    x = (b[0] + (np.arange(nx, dtype=np.float32) + 0.5) * px)[None, :].repeat(ny, 0)
    y = (b[2] + (np.arange(ny, dtype=np.float32) + 0.5) * px)[:, None].repeat(nx, 1)
    v = (y + 0.052) / 0.148
    board, joint = np.floor(v), np.abs(v - np.round(v)) * 0.148
    gy = y + 0.011 * fractal(x / 0.31, y / 0.075 + board * 7, 201, 2)
    t = gy / 0.0125 + 2.6 * fractal(x / 0.42 + board * 3.3, y / 0.052, 202, 3)
    rings = 0.5 + 0.5 * np.cos(2 * np.pi * t)
    streak = fractal(x / 0.055 + board, gy / 0.0010, 203, 3, 0.6)
    pores = _s((fractal(x / 0.013, gy / 0.00042, 204, 2) - 0.34) / 0.22)
    tone = np.clip(0.46 + 0.34 * (rings ** 2.2 - 0.35) + 0.42 * streak + 0.16 * noise(x / 0.12, y / 0.10, 205), 0, 1)
    dark, lite = np.array((0.026, 0.0118, 0.0074), np.float32), np.array((0.110, 0.0535, 0.0300), np.float32)
    c = (dark + (lite - dark) * tone[..., None]) * (1.0 - 0.55 * pores)[..., None] * (1.0 - 0.75 * _s((0.0009 - joint) / 0.0006))[..., None]
    rough = 0.30 + 0.09 * fractal(x / 0.045, y / 0.045, 206, 3) + 0.05 * streak
    high = -0.10 * pores - 0.35 * _s((0.0010 - joint) / 0.0008)
    rng = np.random.default_rng(17)
    # varnish worn through at the front and in a patch where the hand lands, the wood there grey and dry
    worn = _s((fractal(x / 0.05, y / 0.028, 207, 3) + 0.30 - 5.2 * (y - b[2] - 0.045)) / 0.5)
    worn = worn + 0.8 * _s((0.75 - np.hypot((x + 0.02) / 0.085, (y + 0.125) / 0.040) + 0.5 * fractal(x / 0.018, y / 0.012, 208, 3)) / 0.35)
    worn = np.clip(worn, 0, 1)
    c = c + (np.array((0.105, 0.072, 0.050), np.float32) * (0.75 + 0.5 * tone)[..., None] - c) * (0.62 * worn)[..., None]
    rough = rough + 0.24 * worn
    # rings and half rings of glasses, bleached into the varnish, one over another
    for cx, cy, r, k, a0, a1 in ((0.018, -0.158, 0.0345, 0.55, 20, 330), (-0.012, -0.146, 0.0345, 0.34, 190, 420), (-0.205, -0.050, 0.0370, 0.42, -60, 215), (0.205, -0.070, 0.0345, 0.30, 90, 380)):
        ang = np.arctan2(y - cy, x - cx)
        d, ang = np.abs(np.hypot(x - cx, y - cy) - r - 0.0006 * noise(ang * 3, r, 210)), np.degrees(ang)
        span = np.maximum(_s((ang - a0) / 30) * _s((a1 - ang) / 30), _s((ang + 360 - a0) / 30) * _s((a1 - ang - 360) / 30))
        q = k * span * np.exp(-(d / 0.0013) ** 2) * np.clip(0.7 + 0.6 * noise(x / 0.004, y / 0.004, 211), 0, 1.2)
        c = c + (np.array((0.235, 0.185, 0.140), np.float32) - c) * (0.72 * q)[..., None]
        rough = rough + 0.30 * q
    grain = (rng.random((ny, nx)) > 0.9966).astype(np.float32) * rng.random((ny, nx)).astype(np.float32)
    grain = np.maximum(grain, 0.8 * np.roll(grain, 1, 1))

    def mark(ln, wd, bow, a, cx, cy):
        """A thin curved line's strength in the small window round it."""
        n = int(ln / px) + 3
        i, j = int((cx - b[0]) / px), int((cy - b[2]) / px)
        w = np.s_[max(j - n, 0):j + n, max(i - n, 0):i + n]
        p, q = (x[w] - cx) * math.cos(a) + (y[w] - cy) * math.sin(a), -(x[w] - cx) * math.sin(a) + (y[w] - cy) * math.cos(a)
        return w, np.exp(-((q + bow * p * p) / wd) ** 2) * _s((ln - np.abs(p)) / (0.4 * ln))
    for i in range(210):                                        # scratches: many short, a few that catch the light
        ln, wd, k = (rng.uniform(0.03, 0.09), 0.00042, 0.8) if i < 16 else (rng.uniform(0.004, 0.022), 0.00026, rng.uniform(0.25, 0.7))
        w, g = mark(ln, wd, rng.normal(0, 2.0), rng.normal(0.25, 0.75), rng.uniform(b[0], b[1]), rng.uniform(b[2], b[3]))
        g = k * g
        c[w] = c[w] + (np.array((0.200, 0.140, 0.100), np.float32) - c[w]) * (0.55 * g)[..., None]
        rough[w], high[w] = rough[w] + 0.25 * g, high[w] - 0.55 * g
    for _ in range(90):                                         # lint
        w, g = mark(rng.uniform(0.0015, 0.006), 0.00024, rng.normal(0, 90), rng.uniform(0, math.pi), rng.uniform(b[0], b[1]), rng.uniform(b[2], b[3]))
        grain[w] = np.maximum(grain[w], 0.7 * g)
    # dust: a film that thickens to the back, grains and lint in it; wiped thin where things are picked up every day
    film = np.clip(0.16 + 1.15 * (y + 0.02) + 0.22 * fractal(x / 0.07, y / 0.07, 213, 3), 0.03, 0.55)
    dust = np.clip(0.42 * film + grain * (0.35 + 1.3 * film), 0, 0.85)
    c = c + (np.array((0.200, 0.190, 0.180), np.float32) - c) * (0.62 * dust)[..., None]
    rough = np.clip(rough + 0.45 * dust, 0.20, 0.95)
    m, nt, bs = mt._new("night wood")
    nt.links.new(_picture(nt, image("night_wood", np.clip(c, 0, 1).astype(np.float32)), b), bs.inputs["Base Color"])
    r, h, _ = mt._xyz(nt, _picture(nt, image("night_wood_marks", np.stack([rough, high * 0.5 + 0.5, rough * 0], -1).astype(np.float32)), b))
    nt.links.new(r, bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.42
    mt._bump(nt, bs, h, 0.6, 0.00035)
    return m


def old_plastic(name, rgb, rough=0.42, edge=(0.20, 0.19, 0.18), dust=0.0, spec=0.4):
    """Plastic that has been picked up for years: a slow unevenness, pale scuffs, dust on what looks up."""
    m, nt, b = mt._new(name)
    f = mt._math
    o = mt._obj(nt)
    slow, fine = mt._noise(nt, o, 38.0, 3.0, 0.6), mt._noise(nt, o, 260.0, 3.0, 0.65)
    scuff = f(nt, "MULTIPLY", mt._maprange(nt, fine, 0.56, 0.70, 0.0, 1.0), mt._maprange(nt, slow, 0.48, 0.66, 0.0, 0.55))
    col = mt._mix(nt, scuff, rgb, edge)
    rr = mt._maprange(nt, slow, 0.3, 0.7, rough - 0.07, rough + 0.10)
    if dust:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        _, _, up = mt._xyz(nt, geo.outputs["Normal"])
        d = f(nt, "MULTIPLY", mt._maprange(nt, up, 0.55, 0.95, 0.0, dust), mt._maprange(nt, mt._noise(nt, o, 420.0, 2.0, 0.7), 0.32, 0.66, 0.25, 1.0))
        col, rr = mt._mix(nt, d, col, (0.190, 0.182, 0.172)), f(nt, "ADD", rr, f(nt, "MULTIPLY", d, 0.4))
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(rr, b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = spec
    mt._bump(nt, b, fine, 0.12, 0.00010)
    return m


def clear(name, ior, rough, smear=0.0):
    """Glass or water: what is behind it is seen bent; light goes through it to the table (no shadow of a solid)."""
    m, nt, b = mt._new(name)
    b.inputs["Base Color"].default_value = (1, 1, 1, 1)
    b.inputs["IOR"].default_value = ior
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = rough
    if smear:                                                   # fingers and lips on a used glass
        k = mt._maprange(nt, mt._noise(nt, mt._obj(nt), 95.0, 4.0, 0.62), 0.50, 0.68, 0.0, smear)
        nt.links.new(mt._math(nt, "ADD", rough, k), b.inputs["Roughness"])
    lp, tr, mix = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader")
    tr.inputs[0].default_value = (0.80, 0.82, 0.82, 1)
    nt.links.new(lp.outputs["Is Shadow Ray"], mix.inputs[0])
    nt.links.new(b.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def lens_glass(name):
    """The thin lens of the glasses: seen through, with a gloss and a greasy bloom."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    tr, gl, mix, fr = (nt.nodes.new(k) for k in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeMixShader", "ShaderNodeFresnel"))
    tr.inputs[0].default_value = (0.90, 0.92, 0.92, 1)
    fr.inputs["IOR"].default_value = 1.55
    nt.links.new(mt._maprange(nt, mt._noise(nt, mt._obj(nt), 120.0, 3.0, 0.6), 0.42, 0.68, 0.05, 0.30), gl.inputs["Roughness"])
    nt.links.new(mt._math(nt, "ADD", mt._math(nt, "MULTIPLY", fr.outputs[0], 1.4), 0.03), mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def light_surface(name, strength, base=(0.012, 0.014, 0.014), rough=0.22):
    """A surface that gives white light and still takes the gloss of what stands over it."""
    m, nt, b = mt._new(name)
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    b.inputs["Emission Strength"].default_value = strength
    return m


def pages():
    """The edge of a read book: yellowed leaves, not quite even."""
    m, nt, b = mt._new("book pages")
    f = mt._math
    x, y, z = mt._xyz(nt, mt._obj(nt))
    c = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(f(nt, "MULTIPLY", f(nt, "ADD", x, y), 9.0), c.inputs["X"])
    nt.links.new(f(nt, "MULTIPLY", z, 2600.0), c.inputs["Z"])
    leaf = mt._noise(nt, c.outputs[0], 1.0, 2.0, 0.6)
    nt.links.new(mt._mix(nt, mt._maprange(nt, leaf, 0.35, 0.65, 0.0, 1.0), (0.170, 0.135, 0.088), (0.330, 0.275, 0.190)), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    mt._bump(nt, b, leaf, 0.5, 0.0003)
    return m


def glaze():
    """The lamp's foot: an old blue-green glaze, worn brown where it stands."""
    m, nt, b = mt._new("lamp glaze")
    o = mt._obj(nt)
    _, _, z = mt._xyz(nt, o)
    flow = mt._noise(nt, o, 26.0, 4.0, 0.6, mapping=(1.0, 1.0, 0.35))
    col = mt._mix(nt, mt._maprange(nt, flow, 0.32, 0.68, 0.0, 1.0), (0.010, 0.040, 0.046), (0.030, 0.095, 0.098))
    thin = mt._math(nt, "MULTIPLY", mt._maprange(nt, z, 0.004, 0.020, 1.0, 0.0), mt._maprange(nt, flow, 0.40, 0.60, 0.2, 1.0))
    nt.links.new(mt._mix(nt, thin, col, (0.075, 0.042, 0.024)), b.inputs["Base Color"])
    nt.links.new(mt._maprange(nt, flow, 0.3, 0.7, 0.16, 0.34), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.5
    mt._bump(nt, b, flow, 0.25, 0.0012)
    return m


def wall():
    """The far wall: an old paper in a deep dull red, a stripe in it that the lens cannot quite hold, damp and age."""
    m, nt, b = mt._new("bedroom wall")
    o = mt._obj(nt)
    x, _, _ = mt._xyz(nt, o)
    stripe = mt._band(nt, mt._math(nt, "FRACT", mt._math(nt, "DIVIDE", x, 0.094)), 0.12, 0.56, 0.04)
    col = mt._mix(nt, stripe, (0.120, 0.030, 0.030), (0.172, 0.050, 0.044))
    col = mt._mix(nt, mt._maprange(nt, mt._noise(nt, o, 3.2, 5.0, 0.62), 0.35, 0.72, 0.0, 0.55), col, (0.062, 0.022, 0.026))
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    b.inputs["Specular IOR Level"].default_value = 0.15
    return m


def night():
    """Outside: the last blue over a dark line of roofs and trees, two far lights somebody left on."""
    n = 256
    x, z = np.meshgrid((np.arange(n) + 0.5) / n, (np.arange(n) + 0.5) / n)
    sky = (0.42 + 0.58 * np.exp(-((z - 0.12) / 0.32) ** 2)) * (1.0 + 0.16 * fractal(x / 0.30, z / 0.10, 231, 3))
    line = 0.105 + 0.030 * fractal(x / 0.11, 0.5, 232, 3) + 0.024 * (np.abs(x - 0.30) < 0.10) + 0.050 * np.exp(-((x - 0.76) / 0.085) ** 2)
    v = sky * (1 - 0.90 * _s((line - z) / 0.012))
    for cx, cz, k in ((0.43, 0.066, 2.6), (0.645, 0.078, 1.7)):
        v = v + k * np.exp(-(np.hypot(x - cx, (z - cz) * 1.4) / 0.0075) ** 2)
    m = bpy.data.materials.new("night outside")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    e, t = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeTexImage")
    t.image, t.extension = image("night_view", v.astype(np.float32)), "EXTEND"
    nt.links.new(mt._uv(nt), t.inputs["Vector"])
    nt.links.new(t.outputs["Color"], e.inputs["Color"])
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def materials():
    M.clear()
    mt.M.clear()
    M.update({
        "wood": wood(),
        "body": old_plastic("clock body", (0.030, 0.0265, 0.0245), 0.46, (0.120, 0.110, 0.100), dust=0.62),
        "key": old_plastic("clock keys", (0.060, 0.056, 0.052), 0.40, (0.170, 0.160, 0.150), dust=0.50),
        "pit": mt.plastic("dark gap", (0.004, 0.004, 0.004), rough=0.7, spec=0.1),
        "pane": old_plastic("clock pane", (0.0045, 0.0055, 0.0060), 0.17, (0.030, 0.032, 0.034), spec=0.5),
        "ghost": mt.plastic("segment off", (0.0110, 0.0165, 0.0170), rough=0.30, spec=0.3),
        "segment": light_surface("segment", 1.0),
        "case": old_plastic("phone case", (0.034, 0.060, 0.078), 0.50, (0.170, 0.185, 0.190), dust=0.10),
        "eye": mt.plastic("phone eye", (0.004, 0.005, 0.008), rough=0.08, spec=0.7),
        "eye rim": mt.metal("phone eye rim", (0.18, 0.18, 0.19), rough=0.35, brushed=False),
        "leak": light_surface("signal leak", 1.0),
        "cloth": mt.fabric("book cloth", (0.070, 0.026, 0.026), rough=0.85, pitch=0.0008, sheen=0.15, bump=0.25, cvar=0.30, slub=0.4),
        "pages": pages(),
        "ribbon": mt.fabric("book ribbon", (0.045, 0.055, 0.075), rough=0.7, pitch=0.0005, sheen=0.3),
        "glass": clear("used glass", 1.50, 0.015, smear=0.22),
        "water": clear("stale water", 1.33, 0.0),
        "glaze": glaze(),
        "brass": mt.metal("old brass", (0.250, 0.165, 0.070), rough=0.42, brushed=False),
        "shade": light_surface("lamp shade", 1.0, base=(0.30, 0.27, 0.22), rough=0.9),
        "frame": mt.plastic("spectacle frame", (0.030, 0.012, 0.010), rough=0.24, spec=0.5),
        "hinge": mt.metal("hinge", (0.35, 0.33, 0.30), rough=0.35, brushed=False),
        "lens": lens_glass("spectacle lens"),
        "cord": mt.plastic("cord", (0.016, 0.015, 0.015), rough=0.5),
        "lead": mt.plastic("phone lead", (0.165, 0.160, 0.150), rough=0.55),
        "wall": wall(),
        "trim": mt.plastic("window paint", (0.085, 0.088, 0.100), rough=0.6, spec=0.2),
        "curtain": mt.fabric("curtain", (0.022, 0.042, 0.062), rough=0.9, pitch=0.0012, sheen=0.2),
        "night": night()})


# ---------------------------------------------------------------- the table, the wall, the window
def room():
    t, w, y = TOP, WINDOW, WALL_Y
    block("table_top", (t["x0"], t["x1"]), (t["y0"], t["y1"]), (-t["t"], 0.0), M["wood"], bevel=0.0065, seg=4)
    block("table_body", (t["x0"] + 0.03, t["x1"] - 0.03), (t["y0"] + 0.03, t["y1"] - 0.02), (-0.50, -t["t"]), M["wood"])
    for n, x, z in (("l", (-2.4, w["x0"]), (-0.7, 2.0)), ("r", (w["x1"], 2.6), (-0.7, 2.0)), ("u", (w["x0"], w["x1"]), (w["z1"], 2.0)), ("d", (w["x0"], w["x1"]), (-0.7, w["z0"]))):
        block(f"wall_{n}", x, (y, y + 0.12), z, M["wall"])
    mid = (w["x0"] + w["x1"]) / 2
    for n, x, z, out in (("l", (w["x0"] - 0.055, w["x0"] + 0.012), (w["z0"], w["z1"]), 0.018), ("r", (w["x1"] - 0.012, w["x1"] + 0.055), (w["z0"], w["z1"]), 0.018),
                         ("m", (mid - 0.017, mid + 0.017), (w["z0"], w["z1"]), 0.004), ("s", (w["x0"] - 0.085, w["x1"] + 0.085), (w["z0"] - 0.030, w["z0"] + 0.004), 0.050),
                         ("b", (w["x0"], w["x1"]), (w["z0"] + 0.004, w["z0"] + 0.050), 0.004)):
        block(f"window_{n}", x, (y - out, y + 0.05), z, M["trim"], bevel=0.004)
    v = [(w["x0"], y + 0.06, w["z0"]), (w["x1"], y + 0.06, w["z0"]), (w["x1"], y + 0.06, w["z1"]), (w["x0"], y + 0.06, w["z1"])]
    ob = poly("window_night", v, [(0, 1, 2, 3)], M["night"])
    lay = ob.data.uv_layers.new(name="UVMap")
    for lo, q in zip(ob.data.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lay.data[lo.index].uv = q
    ob.visible_diffuse = ob.visible_shadow = False              # its light comes from the lamp before it
    # one curtain, drawn most of the way back
    n, k = 90, 8
    pts = [(w["x0"] - 0.17 + 0.265 * i / (n - 1) + 0.004 * math.sin(j * 1.7), y - 0.085 + 0.022 * math.sin(i / (n - 1) * 34.6 + 0.5 * math.sin(i / 10)) * (0.8 + 0.05 * j), -0.62 + 1.9 * j / (k - 1))
           for j in range(k) for i in range(n)]
    fc = [(j * n + i, j * n + i + 1, j * n + i + n + 1, j * n + i + n) for j in range(k - 1) for i in range(n - 1)]
    poly("curtain", pts, fc, M["curtain"], smooth=True).modifiers.new("t", "SOLIDIFY").thickness = 0.002


# ---------------------------------------------------------------- the clock
def digit_groups():
    """Which bars of which places are lit at which times: {the bars' group: [(place, bar), ...]}. The three times share most of
    their bars, so each lies in one group only, named after the times it is lit at."""
    out = {}
    for place in range(4):
        for s in "abcdefg":
            lit = [t for t in TIMES if s in SEGMENTS[f"{t:>4}"[place]]]
            if lit:
                out.setdefault("seg_" + ("all" if len(lit) == 3 else "_".join(lit)), []).append((place, s))
    return out


def groups_of(time):
    return [n for n in digit_groups() if n == "seg_all" or time in n.split("_")]


def _bar(s):
    """One bar of a figure, pointed at both ends, round (0, 0)."""
    F = FIGURE
    cw, ch, k = F["w"] - F["t"], (F["h"] - F["t"]) / 2, F["t"] / 2
    x, y, up = {"a": (0, ch, 0), "g": (0, 0, 0), "d": (0, -ch, 0), "f": (-cw / 2, ch / 2, 1), "b": (cw / 2, ch / 2, 1), "e": (-cw / 2, -ch / 2, 1), "c": (cw / 2, -ch / 2, 1)}[s]
    ln = (ch if up else cw) / 2 - F["gap"]
    return [(x + (b if up else a), y + (a if up else b)) for a, b in ((-ln, 0), (-ln + k, k), (ln - k, k), (ln, 0), (ln - k, -k), (-ln + k, -k))]


def clock():
    """An ordinary clock radio of some years: a scuffed dark box, its front leaning back, a smoked pane across it, a long key on
    top with dust round it, a grille, a wheel at the side. Returns its figures by light group."""
    c, F = CLOCK, FIGURE
    h = holder("clock", *c["at"], c["turn"])
    w, d, hh = c["w"], c["d"], c["h"]
    side = [(0.003, 0.003), (0.0165, hh - 0.005), (0.026, hh), (d - 0.010, hh + 0.002), (d, hh - 0.012), (d, 0.003)]
    n = len(side)
    body = poly("clock_body", [(x, y, z) for x in (-w / 2, w / 2) for y, z in side],
                [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], M["body"])
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(body.data)
    bm.free()
    soften(body, 0.0052, 5, 20)
    body.parent = h
    a, b = Vector((0, *side[0])), Vector((0, *side[1]))
    up = (b - a).normalized()
    out, mid = Vector((0, -up.z, up.y)), (a + b) / 2 + up * 0.0008

    def on(u, v, off):
        """A point of the leaning front: across, up, out of it."""
        return Vector((u, 0, 0)) + mid + up * v + out * off
    pw, ph, k = w - 0.020, hh - 0.0185, len(outline(1, 1, 0.1))
    edge = [on(x, y, off) for e, off in ((0.0026, 0.0002), (0.0016, 0.0014), (0.0006, 0.0014), (0.0, 0.0004)) for x, y in outline(pw, ph, 0.0045, e)]
    poly("clock_edge", edge, [(r * k + i, r * k + (i + 1) % k, (r + 1) * k + (i + 1) % k, (r + 1) * k + i) for r in range(3) for i in range(k)], M["key"], smooth=True).parent = h
    poly("clock_pane", [on(x, y, 0.0005) for x, y in outline(pw, ph, 0.0045)], [tuple(range(k))], M["pane"]).parent = h
    slant = math.tan(math.radians(F["slant"]))
    centre = [F["x0"] + F["pitch"] * i + (F["colon"] if i > 1 else 0.0) for i in range(4)]

    def bars(items, off):
        vs, fs = [], []
        for place, s in items:
            q = _bar(s)
            fs.append(tuple(range(len(vs), len(vs) + len(q))))
            vs += [on(centre[place] + x + y * slant, y, off) for x, y in q]
        return vs, fs
    figures = {}
    for name, items in digit_groups().items():
        vs, fs = bars(items, 0.00075)
        if name == "seg_all":                                   # and the two dots between
            for y0 in (-0.0060, 0.0060):
                fs.append(tuple(range(len(vs), len(vs) + 16)))
                vs += [on((centre[1] + centre[2]) / 2 + 0.0019 * math.cos(i * math.pi / 8) + y0 * slant, y0 + 0.0019 * math.sin(i * math.pi / 8), 0.00075) for i in range(16)]
        ob = poly(name, vs, fs, M["segment"])
        ob.parent = h
        ob.visible_diffuse = ob.visible_shadow = False          # their light on the table comes from the lamp before the pane
        figures[name] = ob
    poly("clock_ghost", *bars([(p, s) for p in range(4) for s in "abcdefg"], 0.00062), M["ghost"]).parent = h
    # on top: the long key, four small ones, a grille of slots; at its right side a wheel
    zt = hh + 0.0008
    block("clock_snooze", (-0.040, 0.040), (0.030, 0.046), (zt - 0.002, zt + 0.0030), M["key"], bevel=0.0016, parent=h)
    for i in range(4):
        block(f"clock_key{i}", (-0.040 + i * 0.0215, -0.0245 + i * 0.0215), (0.053, 0.060), (zt - 0.002, zt + 0.0022), M["key"], bevel=0.0010, parent=h)
    for i in range(9):
        block(f"clock_slot{i}", (0.052, 0.080), (0.0290 + i * 0.0046, 0.0308 + i * 0.0046), (zt - 0.002, zt + 0.0009), M["pit"], parent=h)
    gs.cyl("clock_wheel", 0.0125, 0.0070, (w / 2 + 0.0006, 0.050, 0.043), M["key"], rot=(0, math.radians(90), 0), verts=40, bevel=0.0008).parent = h
    # its light on the table, the glass and the spectacles: a small lamp just in front of the figures
    bpy.context.view_layer.update()
    mw = h.matrix_world
    area("digit_light", mw @ on(0.006, 0.0, 0.006), mw @ on(0.006, -0.012, 0.10), (0.088, 0.030), 1.0, along=mw.to_3x3() @ Vector((1, 0, 0)))
    gs.tube("clock_cord", [(0.128, 0.086, 0.010), (0.150, 0.130, 0.0024), (0.120, 0.190, 0.0024), (0.166, 0.236, 0.0024), (0.176, 0.268, -0.012), (0.176, 0.274, -0.12)], 0.0021, M["cord"], res=4)
    return figures


# ---------------------------------------------------------------- the phone, face down
def phone():
    """Her mother's phone, put down on its face: an old slim case with rubbed corners, two eyes in a corner of its back, its lead
    still in. Under its rim a line of light can leak out: the signal's own layer. Returns (the line, its lamps)."""
    p = PHONE
    h = holder("phone", *p["at"], p["turn"])
    w, l, r, g, d = p["w"], p["l"], p["r"], p["gap"], p["d"]
    shell("phone_case", w, l, r, [(-0.0022, g), (-0.0006, g + 0.0003), (0.0, g + 0.0012), (0.0, g + d - 0.0034), (-0.0004, g + d - 0.0018), (-0.0014, g + d - 0.0006), (-0.0030, g + d - 0.0001), (-0.0050, g + d)], M["case"], parent=h)
    cx, cy = -w / 2 + 0.0145, l / 2 - 0.0225
    shell("phone_island", 0.0165, 0.0310, 0.0070, [(0.0010, g + d - 0.0004), (0.0, g + d + 0.0009), (-0.0006, g + d + 0.0012)], M["case"], parent=h).location = (cx, cy, 0)
    for i, y in enumerate((0.0072, -0.0062)):
        gs.cyl(f"phone_rim{i}", 0.0054, 0.0010, (cx, cy + y, g + d + 0.0013), M["eye rim"], verts=36).parent = h
        gs.cyl(f"phone_eye{i}", 0.0044, 0.0010, (cx, cy + y, g + d + 0.0015), M["eye"], verts=36).parent = h
    # the leak: a bright line under the rim that the lens can see, and thin lamps along each side that lay it on the wood
    ring = outline(w, l, r, -0.0013)
    n = len(ring)
    line = poly("signal_line", [(x, y, z) for z in (0.00015, g + 0.0002) for x, y in ring], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], M["leak"])
    line.parent = h
    line.visible_diffuse = line.visible_shadow = False
    bpy.context.view_layer.update()
    mw, lamps = h.matrix_world, []
    for i, (x, y, nx, ny, ln) in enumerate(((0, -l / 2, 0, -1, w - 2 * r), (w / 2, 0, 1, 0, l - 2 * r), (-w / 2, 0, -1, 0, l - 2 * r), (0, l / 2, 0, 1, w - 2 * r))):
        for k, (off, z, drop, watts) in enumerate(((-0.0004, 0.0010, -0.01, 0.35), (0.0016, 0.0052, -0.55, 0.65))):
            a, b = Vector((x + nx * off, y + ny * off, z)), Vector((x + nx * (off + 0.05), y + ny * (off + 0.05), z + 0.05 * drop))
            lamps.append(area(f"signal_{i}{k}", mw @ a, mw @ b, (ln, 0.0010 + 0.0006 * k), watts * ln / 0.12, along=mw.to_3x3() @ Vector((-ny, nx, 0))))
    # the lead, from its lower end over the table's edge
    zc = g + d * 0.45
    e, f = mw @ Vector((0.0, -l / 2, zc)), mw @ Vector((0.0, -l / 2 - 0.014, zc))
    block("lead_plug", (-0.0046, 0.0046), (-l / 2 - 0.0145, -l / 2 + 0.001), (zc - 0.0026, zc + 0.0026), M["lead"], bevel=0.0012, parent=h)
    gs.tube("phone_lead", [tuple(e), tuple(f), (f.x - 0.006, f.y - 0.016, 0.0030), (f.x - 0.040, f.y - 0.040, 0.0018), (f.x - 0.100, f.y - 0.052, 0.0018), (f.x - 0.150, f.y - 0.110, 0.0018), (f.x - 0.17, f.y - 0.17, -0.05)], 0.0016, M["lead"], res=4)
    return line, lamps


# ---------------------------------------------------------------- the book, the glass, the lamp, the spectacles
def book():
    b = BOOK
    h = holder("book", *b["at"], b["turn"])
    w, d, t, c = b["w"], b["d"], b["t"], 0.0024
    block("book_foot", (-w / 2, w / 2), (-d / 2, d / 2), (0.0004, c), M["cloth"], bevel=0.0010, parent=h)
    block("book_lid", (-w / 2, w / 2), (-d / 2, d / 2), (t - c, t), M["cloth"], bevel=0.0010, parent=h).rotation_euler = (math.radians(0.7), 0, 0)      # opened too often to close flat
    block("book_leaves", (-w / 2 + 0.004, w / 2 - 0.004), (-d / 2 + 0.0045, d / 2 - 0.003), (c, t - c), M["pages"], bevel=0.0006, parent=h)
    n = 14
    v = [(x, d / 2 - 0.001 + 0.0075 * math.sin(math.pi * k / n), 0.0004 + (t - 0.0004) * k / n) for x in (-w / 2, w / 2) for k in range(n + 1)]
    poly("book_back", v, [(k, k + 1, k + n + 2, k + n + 1) for k in range(n)], M["cloth"], smooth=True).parent = h
    ribbon = ((0.052, -d / 2 + 0.004, 0.0150), (0.053, -d / 2 - 0.004, 0.0140), (0.0545, -d / 2 - 0.0085, 0.0075), (0.0575, -d / 2 - 0.0135, 0.0012), (0.0625, -d / 2 - 0.0235, 0.0009))
    poly("book_ribbon", [q for x, y, z in ribbon for q in ((x - 0.0022, y, z), (x + 0.0022, y + 0.0004, z))], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(ribbon) - 1)], M["ribbon"], smooth=True).parent = h


def tumbler():
    """A plain glass, two thirds drunk, drops still on its wall."""
    x, y = GLASS
    z, top = BOOK["t"] + 0.0012, 0.0350

    def inner(zz):
        return 0.0283 + 0.0035 * (zz - 0.009) / 0.0875
    prof = [(0.0, 0.0), (0.0275, 0.0), (0.0300, 0.0030), (0.0335, 0.0960), (0.0329, 0.0975), (0.0318, 0.0965), (0.0283, 0.0090), (0.0262, 0.0072), (0.0, 0.0066)]
    gs.lathe("tumbler", prof, (x, y, z), M["glass"], segs=72, smooth_angle=60)
    # the water reaches a hair into the glass, so no film of air shines between them
    gs.lathe("tumbler_water", [(0.0, 0.0064), (0.0263, 0.0070), (0.0285, 0.0090), (inner(top) + 0.0002, top + 0.0006), (inner(top) - 0.0012, top), (0.0, top)], (x, y, z), M["water"], segs=72, smooth_angle=60)
    rng = np.random.default_rng(4)
    for i in range(16):
        a, zz, q = rng.uniform(-2.9, 0.1), rng.uniform(0.042, 0.082), 0.0007 + 0.0012 * rng.random() ** 2
        gs.sk.sphere(f"drop{i}", q, (x + (inner(zz) - 0.0003) * math.cos(a), y + (inner(zz) - 0.0003) * math.sin(a), z + zz), M["water"], segs=10)


def lamp():
    """The lamp's foot and the lower part of its body; the shade starts at the top of the frame."""
    p = LAMP
    x, y = p["at"]
    gs.lathe("lamp_foot", [(0.0, 0.0), (0.050, 0.0), (0.0535, 0.0040), (0.0515, 0.0100), (0.0380, 0.0150), (0.0215, 0.0230), (0.0170, 0.0330), (0.0205, 0.0480), (0.0320, 0.0720), (0.0365, 0.0940), (0.0325, 0.1160),
                           (0.0190, 0.1360), (0.0125, 0.1480), (0.0125, 0.1560), (0.0, 0.1560)], (x, y, 0.0), M["glaze"], segs=80, smooth_angle=50, subsurf=1)
    gs.cyl("lamp_neck", 0.0080, 0.075, (x, y, 0.190), M["brass"], verts=32)
    n = 96
    v = [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), z) for r, z in ((p["r"], p["rim"]), (p["r_top"], p["rim"] + p["h"])) for i in range(n)]
    shade = poly("lamp_shade", v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], M["shade"], smooth=True)
    shade.modifiers.new("t", "SOLIDIFY").thickness = 0.0014
    gs.tube("lamp_cord", [(x + 0.02, y + 0.048, 0.004), (x + 0.045, y + 0.070, 0.0026), (x + 0.060, y + 0.082, -0.01), (x + 0.060, y + 0.086, -0.15)], 0.0021, M["cord"], res=4)
    return shade


def spectacles():
    """Folded reading glasses, set down on their lower rims and their own arms."""
    p = SPECTACLES
    h = holder("spectacles", *p["at"], p["turn"])
    lean = Matrix.Rotation(math.radians(-p["lean"]), 4, "X")    # the lenses lean back, away from the camera
    zc = 0.0178 * math.cos(math.radians(p["lean"])) + 0.0016

    def pt(x, z, y=0.0):
        return tuple((lean @ Vector((x, y, z))) + Vector((0, 0, zc)))
    for s in (-1, 1):
        rim = []
        for i in range(44):
            c, q = math.cos(2 * math.pi * i / 44), math.sin(2 * math.pi * i / 44)
            rim.append((s * 0.0335 + 0.0252 * math.copysign(abs(c) ** 0.78, c), 0.0175 * math.copysign(abs(q) ** 0.80, q) * (1.0 + 0.05 * s * c)))
        gs.tube(f"spec_rim{s}", [pt(x, z) for x, z in rim], 0.00155, M["frame"], res=4, closed=True, parent=h)
        poly(f"spec_lens{s}", [pt(x, z, -0.0002) for x, z in rim], [tuple(range(44))], M["lens"]).parent = h
        # the end piece, the hinge, and the arm folded across behind the lenses, its tip bent down to the table
        y0 = 0.0065 + (0.0052 if s > 0 else 0.0)
        gs.tube(f"spec_end{s}", [pt(s * 0.0585, 0.0085), pt(s * 0.0645, 0.0095), pt(s * 0.0660, 0.0090, 0.0060)], 0.0019, M["frame"], res=4, parent=h)
        arm = ((0.0655, 0.0088, 0.0), (0.0300, 0.0072, 0.0012), (-0.0150, 0.0040, 0.0020), (-0.0430, -0.0010, 0.0026), (-0.0600, -0.0110, 0.0030), (-0.0655, -0.0185, 0.0030))
        gs.tube(f"spec_arm{s}", [pt(s * x, z, y0 + y) for x, z, y in arm], 0.0017, M["frame"], res=4, parent=h)
        gs.cyl(f"spec_hinge{s}", 0.0014, 0.0055, pt(s * 0.0655, 0.0090, 0.0062), M["hinge"], verts=16).parent = h
    gs.tube("spec_bridge", [pt(-0.0092, 0.0050), pt(-0.0040, 0.0088, -0.0008), pt(0.0040, 0.0088, -0.0008), pt(0.0092, 0.0050)], 0.0017, M["frame"], res=4, parent=h)


# ---------------------------------------------------------------- the light
def area(name, loc, aim, size, energy, along=None, seen=False):
    """A white area lamp at loc, facing aim; `along`: the direction its longer side runs."""
    li = bpy.data.lights.new(name, "AREA")
    li.shape, li.size, li.size_y, li.energy, li.color = "RECTANGLE", size[0], size[1], energy, WHITE
    ob = bpy.data.objects.new(name, li)
    bpy.context.scene.collection.objects.link(ob)
    loc, aim = Vector(loc), Vector(aim)
    z = (loc - aim).normalized()
    if along is None:
        q = (-z).to_track_quat("-Z", "Y")
    else:
        x = (Vector(along) - Vector(along).dot(z) * z).normalized()
        q = Matrix((x, z.cross(x), z)).transposed().to_quaternion()
    ob.matrix_world = Matrix.Translation(loc) @ q.to_matrix().to_4x4()
    ob.visible_camera, ob.visible_glossy = False, seen
    LIGHTS[name] = ob
    return ob


def lights():
    p = LAMP
    li = bpy.data.lights.new("lamp_bulb", "POINT")
    li.energy, li.color, li.shadow_soft_size = 1.6, WHITE, 0.022
    ob = bpy.data.objects.new("lamp_bulb", li)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (*p["at"], p["bulb"])
    ob.visible_camera = ob.visible_glossy = False
    LIGHTS["lamp_bulb"] = ob
    # what the lamp gives the far wall; the window: a broad light over the back of the things; what the bed's side gives back
    area("lamp_wall", (-0.55, 0.75, 0.45), (-0.42, WALL_Y, 0.15), (0.35, 0.35), 0.9)
    area("window_light", (0.56, WALL_Y - 0.12, 0.62), (0.02, 0.0, 0.02), (0.66, 0.80), 6.0, seen=True)
    area("room_light", (0.55, -0.95, 0.85), (0.0, 0.05, 0.02), (0.9, 0.7), 4.0)


def build():
    """The whole set. Returns light layer -> its lights and emitters."""
    LIGHTS.clear()
    materials()
    room()
    figures = clock()
    line, leak = phone()
    book()
    tumbler()
    shade = lamp()
    spectacles()
    lights()
    return dict(lamp=[LIGHTS["lamp_bulb"]], wall=[LIGHTS["lamp_wall"]], shade=[shade], window=[LIGHTS["window_light"]], sky=[bpy.data.objects["window_night"]],
                room=[LIGHTS["room_light"]], digits=[LIGHTS["digit_light"]], signal=leak, leak=[line], **{n: [ob] for n, ob in figures.items()})
