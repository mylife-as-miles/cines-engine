"""patrol_dusk: the evening of the same day, deep dusk (v2-08-05). A dusty plain white patrol car stands on the dirt by the
road, seen from behind and a little low; the yellow house lies small and dark behind it, the last red line on the horizon.

Sober: nothing moves, nothing shines. The small lamp in the car's roof is the one warm place in a cold wide evening, and in its
light, through the rear window, one soft shape sits on the back seat under a grey blanket: a person, quiet, from behind,
with no feature. No marks, no letters, nobody else. The set reuses the land, the road, the house and the hills of
house_exterior (same plan: the road runs along X, the house front looks to -Y) and the plain sedan of desert_road_cars.

Camera `patrol_dusk`: one render, three pictures that match to the pixel (state_pictures.py):

    color_patrol_dusk.png          no beacon
    color_patrol_dusk_red.png      the red half of the light bar: over the road and the near dust
    color_patrol_dusk_blue.png     the blue half: over the dry grass on the far side
"""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

import setkit as sk
import desert_road_cars as cars
import desert_road_mats as dm
import house_exterior_far as far
import house_exterior_mats as hm
import house_exterior_set as hs
import house_exterior_sky as sky
import house_exterior_veg as veg
import light_layers as LL
import state_pictures as SP
from house_exterior_mats import _bump, _math, _maprange, _mix, _new, _n, _noise, _voronoi, _xyz

HERE = os.path.dirname(os.path.abspath(__file__))
EXPOSURE = 0.0
CAR = (80.0, 6.75, 176.5)                    # x, y, heading: on the dirt beyond the north shoulder, facing west
EYE = (88.6, 3.35, 1.02)                     # over the ground
LOOK = 15.5                                  # degrees to the right of due west
CAMERAS = {"patrol_dusk": dict(loc=EYE, aim=(EYE[0] - 10 * math.cos(math.radians(LOOK)), EYE[1] + 10 * math.sin(math.radians(LOOK)), EYE[2] + 0.42),
                               lens=34, focus="cabin_focus", fstop=2.4, clip_end=9000.0, exposure=EXPOSURE)}
SUNSET = hm._toward(-0.90, -0.44, 0.6)
PALE_GOLD = (1.0, 0.76, 0.46)
RED, BLUE = (1.0, 0.045, 0.028), (0.050, 0.180, 1.0)
GAIN = dict(sky=1.0, cabin=1.0, red=1.0, blue=1.0)
M = {}

DUSK = dict(
    ramp=[(0, (0.300, 0.060, 0.062)), (0.018, (0.190, 0.060, 0.082)), (0.05, (0.076, 0.052, 0.104)), (0.11, (0.030, 0.045, 0.108)), (0.24, (0.0140, 0.0300, 0.082)),
          (0.50, (0.0066, 0.0140, 0.046)), (0.9, (0.0040, 0.0085, 0.0300))],
    sun=SUNSET,
    low=((0.980, 0.150, 0.075), 0.0125, 0.10, 0.62),
    glow=None,
    streaks=dict(k=0.55, scale=0.9, lo=0.48, hi=0.78, rgb=(0.034, 0.038, 0.090), rgb_sun=(0.112, 0.046, 0.078), seed=(4.4, 7.1, 0), turn=78, stretch=0.22),
    heaps=dict(k=0.90, scale=2.6, flat=8.5, lo=0.52, hi=0.64, lit=(0.260, 0.060, 0.070), shade=(0.0150, 0.0160, 0.0380), z0=(0.012, 0.035), z1=(0.07, 0.16),
               seed=(3.3, 8.2, 1.9)),
    stars=0.35, stars_from=(0.16, 0.45),
    dome=((0.044, 0.080, 0.190), (0.120, 0.095, 0.165), (0.014, 0.012, 0.014)))


# ---------------------------------------------------------------- materials
def simple(name, rgb, rough=0.8, scale=60.0, bump=0.4, dist=0.001, spec=0.25, sheen=0.0):
    m, nt, b = _new(name)
    o = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    n = _noise(nt, o, scale * 0.15, 4.0, 0.6)
    nt.links.new(_mix(nt, _maprange(nt, n, 0.33, 0.68, 0.0, 1.0), tuple(c * 0.72 for c in rgb), tuple(c * 1.2 for c in rgb)), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Sheen Weight"].default_value = sheen
    if bump:
        _bump(nt, b, _noise(nt, o, scale * 4, 3.0, 0.65), bump, dist)
    return m


def wool():
    """An ordinary grey blanket: thick fulled wool, a broad faded stripe along two hems."""
    m, nt, b = _new("grey wool")
    at = _n(nt, "ShaderNodeAttribute", attribute_name="cloth_uv").outputs["Vector"]
    u, v, _ = _xyz(nt, at)
    n = _noise(nt, at, 24.0, 5.0, 0.66)
    fuzz = _noise(nt, at, 420.0, 3.0, 0.7)
    col = _mix(nt, _maprange(nt, n, 0.34, 0.68, 0.0, 1.0), (0.235, 0.215, 0.200), (0.350, 0.325, 0.300))
    col = _mix(nt, _maprange(nt, fuzz, 0.35, 0.65, 0.0, 0.45), col, (0.10, 0.092, 0.088))
    au = _math(nt, "ABSOLUTE", u)
    band = _math(nt, "MULTIPLY", _maprange(nt, au, 0.470, 0.476, 0.0, 1.0), _maprange(nt, au, 0.540, 0.546, 1.0, 0.0))
    col = _mix(nt, _math(nt, "MULTIPLY", band, 0.75), col, (0.40, 0.355, 0.30))
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    b.inputs["Specular IOR Level"].default_value = 0.12
    b.inputs["Sheen Weight"].default_value = 0.45
    b.inputs["Sheen Roughness"].default_value = 0.6
    _bump(nt, b, fuzz, 0.5, 0.0018)
    return m


def rear_glass():
    """The car's glass where the lamp shows through: a thin clear pane with road dust on it, wiped nowhere."""
    m = bpy.data.materials.new("dusty car glass")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    o = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    _, _, z = _xyz(nt, o)
    blot = _maprange(nt, _noise(nt, o, 7.0, 5.0, 0.68), 0.32, 0.72, 0.2, 1.0)
    runs = _maprange(nt, _noise(nt, o, 30.0, 3.0, 0.6, mapping=(1.0, 1.0, 0.10)), 0.50, 0.68, 0.0, 1.0)
    low = _maprange(nt, z, 1.02, 1.17, 1.0, 0.0, smooth=True)
    dust = _math(nt, "ADD", _math(nt, "MULTIPLY", blot, 0.050), _math(nt, "ADD", _math(nt, "MULTIPLY", low, 0.10), _math(nt, "MULTIPLY", runs, 0.030)), clamp=True)
    clear = _n(nt, "ShaderNodeBsdfTransparent")
    clear.inputs["Color"].default_value = (0.86, 0.88, 0.86, 1)
    film, thru, both = _n(nt, "ShaderNodeBsdfDiffuse"), _n(nt, "ShaderNodeBsdfTranslucent"), _n(nt, "ShaderNodeMixShader")
    film.inputs["Color"].default_value = thru.inputs["Color"].default_value = (0.40, 0.31, 0.22, 1)
    both.inputs[0].default_value = 0.5
    nt.links.new(film.outputs[0], both.inputs[1])
    nt.links.new(thru.outputs[0], both.inputs[2])
    a = _n(nt, "ShaderNodeMixShader")
    nt.links.new(dust, a.inputs[0])
    nt.links.new(clear.outputs[0], a.inputs[1])
    nt.links.new(both.outputs[0], a.inputs[2])
    gl, fr, e = _n(nt, "ShaderNodeBsdfGlossy"), _n(nt, "ShaderNodeFresnel"), _n(nt, "ShaderNodeMixShader")
    gl.inputs["Roughness"].default_value = 0.08
    fr.inputs["IOR"].default_value = 1.45
    nt.links.new(_math(nt, "MULTIPLY", fr.outputs[0], 0.75), e.inputs[0])
    nt.links.new(a.outputs[0], e.inputs[1])
    nt.links.new(gl.outputs[0], e.inputs[2])
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def dust_the_paint(m):
    """A long day on dirt roads: a brown film over the whole car, thick on its tail and low on its sides, dried splashes; the coat
    has lost its shine."""
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = _n(nt, "ShaderNodeTexCoord")
    o = tc.outputs["Object"]
    nx, _, nz = _xyz(nt, tc.outputs["Normal"])
    _, _, z = _xyz(nt, o)
    blot = _maprange(nt, _noise(nt, o, 3.2, 6.0, 0.68), 0.30, 0.72, 0.0, 1.0)
    fine = _maprange(nt, _noise(nt, o, 46.0, 4.0, 0.7), 0.42, 0.72, 0.0, 1.0)
    runs = _maprange(nt, _noise(nt, o, 16.0, 4.0, 0.62, mapping=(1.0, 1.0, 0.12)), 0.46, 0.70, 0.0, 1.0)
    low = _maprange(nt, z, 0.30, 0.98, 0.62, 0.10, smooth=True)
    tail = _maprange(nt, nx, -0.35, -0.85, 0.0, 0.42)
    up = _maprange(nt, nz, 0.55, 0.95, 0.0, 0.20)
    f = _math(nt, "ADD", _math(nt, "ADD", low, _math(nt, "MAXIMUM", tail, up)), _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", blot, 0.5), 0.42))
    f = _math(nt, "SUBTRACT", _math(nt, "ADD", f, _math(nt, "MULTIPLY", fine, 0.16)), _math(nt, "MULTIPLY", runs, 0.16), clamp=True)
    f = _math(nt, "MINIMUM", f, 0.88)
    src = b.inputs["Base Color"].links[0].from_socket
    spat = _maprange(nt, _noise(nt, o, 24.0, 5.0, 0.74, mapping=(1.0, 1.0, 0.75)), 0.60, 0.635, 0.0, 1.0)
    reach = _maprange(nt, _math(nt, "ADD", z, _math(nt, "MULTIPLY", _noise(nt, o, 2.2, 3.0, 0.6), 0.55)), 0.62, 1.12, 0.92, 0.0, smooth=True)
    film = _mix(nt, f, src, (0.255, 0.170, 0.105))
    nt.links.new(_mix(nt, _math(nt, "MULTIPLY", spat, reach), film, (0.120, 0.080, 0.052)), b.inputs["Base Color"])
    b.inputs["Coat Weight"].default_value = 0.10
    for l in list(b.inputs["Coat Roughness"].links):
        nt.links.remove(l)
    b.inputs["Coat Roughness"].default_value = 0.45
    nt.links.new(_math(nt, "ADD", 0.46, _math(nt, "MULTIPLY", f, 0.45), clamp=True), b.inputs["Roughness"])


# ---------------------------------------------------------------- the car
def child(ob, holder):
    ob.parent = holder
    return ob


def _sheet(name, P, uv, m, holder, thick):
    """A closed ring sheet from an (n around, k along, 3) array."""
    n, k, _ = P.shape
    q = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(P.reshape(-1, 3).tolist(), [], q)
    at = me.attributes.new("cloth_uv", "FLOAT_VECTOR", "POINT")
    at.data.foreach_set("vector", uv.astype(np.float32).ravel())
    me.materials.append(m)
    me.shade_smooth()
    o = child(bpy.data.objects.new(name, me), holder)
    bpy.context.scene.collection.objects.link(o)
    s = o.modifiers.new("thick", "SOLIDIFY")
    s.thickness, s.offset = thick, -1.0
    return o


def figure(holder, at=(-0.585, -0.285)):
    """One soft shape on the back seat, right-hand side: a grey blanket pulled round the shoulders up to the neck, over it a plain
    dark hood, leaning a little toward the window. No face, no hair, no hand: there is nothing under the cloth."""
    N = veg.Noise2(61)
    th = np.linspace(0, 2 * math.pi, 176, endpoint=False)
    # the blanket, from the rolled edge at the neck down: height, half width, half depth
    key = np.array([(0.00, 1.138, 0.070, 0.078), (0.05, 1.160, 0.083, 0.090), (0.10, 1.158, 0.099, 0.102), (0.17, 1.132, 0.112, 0.108), (0.28, 1.104, 0.140, 0.110),
                    (0.42, 1.074, 0.182, 0.116), (0.56, 1.030, 0.214, 0.126), (0.75, 0.940, 0.236, 0.145), (1.0, 0.760, 0.250, 0.170)])
    s = np.linspace(0, 1, 70)
    z, a, b = (np.interp(s, key[:, 0], key[:, i]) for i in (1, 2, 3))
    k = np.ones(7) / 7
    z, a, b = (np.convolve(np.pad(c, 3, mode="edge"), k, mode="valid") for c in (z, a, b))
    T, S = np.meshgrid(th, s, indexing="ij")
    e = 2.0 / 2.35                                                                  # shoulders are squarer than an egg
    cy, cx = np.sign(np.cos(T)) * np.abs(np.cos(T)) ** e, np.sign(np.sin(T)) * np.abs(np.sin(T)) ** e
    # folds: long ones pulled from the neck over the shoulders, finer ones across; they wander with the angle and never repeat
    c, d = np.cos(T), np.sin(T)
    long = N.fbm(c * 3.1 + S * 1.1 + 9, d * 3.1 - S * 0.7, 3) - 0.5
    fine = N.fbm(c * 8.5 + S * 5.0, d * 8.5 + S * 3.4 + 4, 3) - 0.5
    ridge = 0.5 - np.abs(2 * (N.fbm(c * 4.6 - S * 2.2 + 31, d * 4.6 + S * 1.6, 2) - 0.5)) * 2.2
    amp = 0.25 + 0.75 * veg.smooth(0.08, 0.5, S)
    off = amp * (0.050 * long + 0.017 * fine + 0.013 * np.clip(ridge, -0.6, 0.5))
    w = veg.smooth(0.0, 0.6, S)
    X = at[0] + (b[None] + off) * cx - 0.012 * (1 - w)
    Y = at[1] + (a[None] + off) * cy - 0.012 * (1 - w)
    Z = np.broadcast_to(z[None], T.shape) + 0.010 * N.fbm(c * 5 + 3, d * 5 + S * 6, 2) * (1 - 0.6 * w) + 0.018 * cy * w * veg.smooth(1.0, 0.5, S)
    uv = np.stack([(T / (2 * math.pi) - 0.5) * 1.3, S * 0.6, 0 * S], -1)
    _sheet("blanket", np.stack([X, Y, Z], -1), uv, wool(), holder, 0.008)
    # the hood: a rounded cloth shape with a soft seam and creases where it meets the neck
    p = np.linspace(0.0, 0.80 * math.pi, 46)
    T, Q = np.meshgrid(th, p, indexing="ij")
    c, d = np.cos(T), np.sin(T)
    sag = 0.0065 * (N.fbm(c * np.sin(Q) * 3.4 + 7, d * np.sin(Q) * 3.4 + Q * 2.4, 3) - 0.5) * 2 + 0.004 * np.sin(Q * 13 + c * 2.4 + d) * veg.smooth(1.5, 2.3, Q)
    sag = sag - 0.0022 * np.exp(-(c * np.sin(Q) / 0.035) ** 2)
    rr = np.sin(Q)
    x, y, zz = (0.102 + sag) * rr * d, (0.0835 + sag) * rr * c, (0.113 + sag) * np.cos(Q)
    y = y * (1 - 0.10 * veg.smooth(1.9, 2.5, Q))
    lean, nod = math.radians(11.0), math.radians(9.0)
    x, zz = x * math.cos(nod) + zz * math.sin(nod), zz * math.cos(nod) - x * math.sin(nod)
    y, zz = y * math.cos(lean) - zz * math.sin(lean), zz * math.cos(lean) + y * math.sin(lean)
    P = np.stack([at[0] + 0.012 + x, at[1] - 0.022 + y, 1.226 + zz], -1)
    _sheet("hood", P, np.stack([T * 0.09, Q * 0.1, 0 * Q], -1), simple("hood cloth", (0.050, 0.055, 0.068), 0.95, 90.0, sheen=0.35), holder, 0.004)


def patrol():
    x, y, hd = CAR
    h = cars.vehicle("patrol", "patrol")
    dust_the_paint(cars._PAINTS["patrol"])
    gh = bpy.data.objects["patrol_greenhouse"]
    me = gh.data
    me.materials.append(rear_glass())
    for p in me.polygons:
        if p.material_index == 1 and p.center.x < 0.10:
            p.material_index = len(me.materials) - 1
    # the cabin: headliner, parcel shelf, bench, two front seats, the lamp in the roof
    lining = simple("headliner", (0.44, 0.40, 0.34), 0.95, 80.0)
    seatc = simple("grey seat cloth", (0.070, 0.066, 0.064), 0.92, 70.0, sheen=0.1)
    dark = simple("dark trim", (0.030, 0.029, 0.029), 0.75, 40.0)
    B = lambda n, s, l, m, bv=0.0, rot=(0, 0, 0): child(sk.box(f"cab_{n}", s, l, m, bevel=bv, rot=rot), h)
    B("roof", (1.08, 1.16, 0.012), (-0.42, 0, 1.438), lining, 0.004)
    B("shelf", (0.80, 1.30, 0.016), (-1.22, 0, 1.036), dark, 0.004)
    B("bench", (0.20, 1.30, 0.26), (-0.90, 0, 0.930), seatc, 0.05, rot=(0, math.radians(-14), 0))
    for sy in (-1, 1):
        B(f"seat{sy}", (0.13, 0.50, 0.62), (0.02, sy * 0.36, 0.86), seatc, 0.05, rot=(0, math.radians(-12), 0))
        B(f"rest{sy}", (0.10, 0.25, 0.165), (-0.075, sy * 0.36, 1.265), seatc, 0.04, rot=(0, math.radians(-8), 0))
        for k in (-1, 1):
            child(sk.cyl(f"cab_stalk{sy}{k}", 0.006, 0.10, (-0.055, sy * 0.36 + k * 0.07, 1.165), M["steel"], verts=10), h)
        B(f"belt{sy}", (0.004, 0.046, 0.62), (-0.18, sy * 0.60, 1.10), dark)
    B("dash", (0.30, 1.30, 0.10), (0.86, 0, 0.985), dark, 0.04)
    lens = simple("dome lens", (0.8, 0.75, 0.65), 0.5, 10.0, 0.0)
    pb = lens.node_tree.nodes["Principled BSDF"]
    pb.inputs["Emission Color"].default_value, pb.inputs["Emission Strength"].default_value = (*PALE_GOLD, 1), 15.0
    lamp = B("dome", (0.105, 0.055, 0.014), (-0.76, 0.03, 1.424), lens, 0.004)
    li = bpy.data.lights.new("dome_light", "AREA")
    li.shape, li.size, li.size_y, li.energy, li.color = "RECTANGLE", 0.10, 0.05, 9.0, PALE_GOLD
    lo = child(bpy.data.objects.new("dome_light", li), h)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = (-0.76, 0.03, 1.413)
    lo.visible_camera = lo.visible_glossy = False
    LL.group("cabin", lamp, lo)
    figure(h)
    # the light bar: its own cells, and for each half two wide soft beams (it turns: low and slow)
    cars.set_lamps(h, bar=dict(red=9.0, blue=9.0))
    for o in cars._children(h):
        if o.name.startswith("patrol_mod_") and o.active_material:
            n = o.active_material.name
            if n.startswith("led red"):
                LL.group("red", o)
            elif n.startswith("led blue"):
                LL.group("blue", o)
    z = 1.49 + 0.125
    beams = (("red", RED, (-0.44, 0.40, z), (-1.0, 0.62, -0.13), 150.0, 430.0), ("red", RED, (-0.22, 0.72, z), (-0.15, 1.0, -0.12), 140.0, 330.0),
             ("blue", BLUE, (-0.44, -0.40, z), (-1.0, -0.55, -0.13), 150.0, 2300.0), ("blue", BLUE, (-0.22, -0.72, z), (0.25, -1.0, -0.12), 140.0, 1700.0))
    for k, (g, rgb, loc, d_, cone, w) in enumerate(beams):
        li = bpy.data.lights.new(f"beam_{g}{k}", "SPOT")
        li.energy, li.color, li.spot_size, li.spot_blend, li.shadow_soft_size = w, rgb, math.radians(cone), 1.0, 0.05
        lo = child(bpy.data.objects.new(li.name, li), h)
        bpy.context.scene.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = Vector(d_).to_track_quat("-Z", "Y")
        lo.visible_camera = lo.visible_glossy = False
        LL.group(g, lo)
    for g, rgb, sy, w in (("red", RED, 1, 46.0), ("blue", BLUE, -1, 190.0)):                # what the lens scatters all round: roof, boot, near grass, dust
        li = bpy.data.lights.new(f"scatter_{g}", "POINT")
        li.energy, li.color, li.shadow_soft_size = w, rgb, 0.09
        lo = child(bpy.data.objects.new(li.name, li), h)
        bpy.context.scene.collection.objects.link(lo)
        lo.location = (-0.34, sy * 0.42, z + 0.075)
        lo.visible_camera = lo.visible_glossy = False
        LL.group(g, lo)
    cars.place(h, x, y, hd, hs.gzf)
    f = child(bpy.data.objects.new("cabin_focus", None), h)
    bpy.context.scene.collection.objects.link(f)
    f.location = (-1.15, -0.05, 1.20)
    return h


def dust():
    """Dust that has not settled yet: a few thin upright veils round the car, denser near the ground, with no edge to be seen. They
    are what the red, the blue and the last light of the sky lie on."""
    m = bpy.data.materials.new("dust in the air")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    tc = _n(nt, "ShaderNodeTexCoord")
    u, v, _ = _xyz(nt, tc.outputs["UV"])
    o = _n(nt, "ShaderNodeNewGeometry").outputs["Position"]
    side = _math(nt, "MULTIPLY", _maprange(nt, u, 0.0, 0.30, 0.0, 1.0, smooth=True), _maprange(nt, u, 1.0, 0.70, 0.0, 1.0, smooth=True))
    fall = _math(nt, "MULTIPLY", _maprange(nt, v, 0.0, 0.06, 0.0, 1.0, smooth=True), _math(nt, "POWER", _maprange(nt, v, 1.0, 0.02, 0.0, 1.0), 2.2))
    drift = _maprange(nt, _noise(nt, o, 0.62, 5.0, 0.60, mapping=(1.0, 1.0, 1.8)), 0.36, 0.72, 0.10, 1.0, smooth=True)
    f = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", side, fall), _math(nt, "MULTIPLY", drift, 0.20))
    a, b, c, d = _n(nt, "ShaderNodeBsdfDiffuse"), _n(nt, "ShaderNodeBsdfTranslucent"), _n(nt, "ShaderNodeMixShader"), _n(nt, "ShaderNodeMixShader")
    a.inputs["Color"].default_value = b.inputs["Color"].default_value = (0.62, 0.50, 0.40, 1)
    a.inputs["Normal"].default_value = (0, 0, 1)
    c.inputs[0].default_value = 0.5
    nt.links.new(a.outputs[0], c.inputs[1])
    nt.links.new(b.outputs[0], c.inputs[2])
    nt.links.new(f, d.inputs[0])
    nt.links.new(_n(nt, "ShaderNodeBsdfTransparent").outputs[0], d.inputs[1])
    nt.links.new(c.outputs[0], d.inputs[2])
    nt.links.new(d.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    away = math.radians(LOOK)
    ax, ay = -math.cos(away), math.sin(away)                                    # the view's own direction over the ground; its left is (-ay, ax)
    lx, ly = -ay, ax
    for k, (dist, left, w, h) in enumerate(((5.2, 1.0, 11.0, 1.5), (7.4, 2.2, 14.0, 1.9), (11.8, 0.5, 20.0, 2.3), (15.0, -1.0, 26.0, 2.6), (21.0, 1.0, 34.0, 3.0))):
        x, y = EYE[0] + ax * dist + lx * left, EYE[1] + ay * dist + ly * left
        z = float(hs.terrain(x, y)) - 0.05
        V = [(x + lx * w / 2, y + ly * w / 2, z), (x - lx * w / 2, y - ly * w / 2, z), (x - lx * w / 2, y - ly * w / 2, z + h), (x + lx * w / 2, y + ly * w / 2, z + h)]
        me = bpy.data.meshes.new(f"dust{k}")
        me.from_pydata(V, [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(name="UVMap")
        uv.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
        me.materials.append(m)
        ob = bpy.data.objects.new(f"dust{k}", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False


# ---------------------------------------------------------------- the land
def land():
    hs.OBJ.clear()
    hs.ground()
    hs.road()
    hs.house()
    for x in (-26.0, 21.0, 57.0):
        hs.OBJ[x] = hs.pole(f"pole_{int(x)}", x, hs.POLE_Y)
    hs.OBJ[-70.0] = hs.pole("pole_-70", -70.0, hs.POLE_Y)
    hs.OBJ[104.0] = hs.pole("pole_104", 104.0, hs.POLE_Y)
    xs = sorted(k for k in hs.OBJ if isinstance(k, float))
    for k in range(4):
        for a, b in zip(xs[:-1], xs[1:]):
            hs.wire(f"line_{k}_{int(a)}", hs.sag(hs.OBJ[a][k], hs.OBJ[b][k], 0.55 + 0.1 * k, n=28), 0.011, hm.M["line"])
    hs.fence("fence_verge", 14.0, 101.0, 11.2, spacing=3.4, seed=8)
    far.hills_layers()
    plants()


def plants():
    rng = np.random.RandomState(23)
    N = veg.Noise2(29)
    ex, ey = EYE[0], EYE[1]
    cx, cy = CAR[0], CAR[1]

    def off_car(x, y):
        a = np.maximum(np.abs(x - cx) - 2.75, np.abs(y - cy) - 1.12)
        track = np.maximum(np.maximum(cx + 2.0 - x, x - (cx + 15)), np.abs(y - cy + 0.10 * np.maximum(x - cx, 0)) - 0.95)       # where it drove in
        return veg.smooth(0.0, 0.35, a) * veg.smooth(-0.1, 0.5, track)

    def verge(x, y):
        return (veg.smooth(4.7, 5.6, y) + veg.smooth(-4.7, -5.6, y)) * off_car(x, y) * veg.smooth(1.0, 1.7, np.hypot(x - ex, y - ey))

    def far_thin(x, y, d):
        return veg.smooth(d * 1.6, d * 0.4, np.hypot(x - ex, y - ey))

    def clump(x, y):
        return 0.12 + 0.88 * veg.smooth(0.38, 0.64, N.fbm(x / 4.5, y / 4.5, 3))

    def pts(x, y):
        return np.column_stack([x, y, hs._z(x, y)])
    x, y = veg.scatter(rng, (48.0, 92.0, 4.7, 30.0), 2.6, lambda a, b: verge(a, b) * clump(a, b) * far_thin(a, b, 22.0))
    veg.bunchgrass("grass_near", pts(x, y), hm.M["grass"], blades=(40, 85), height=(0.20, 0.55), seed=3, lean=1.25)
    x, y = veg.scatter(rng, (6.0, 60.0, 4.9, 46.0), 0.55, lambda a, b: verge(a, b) * clump(a, b))
    veg.bunchgrass("grass_mid", pts(x, y), hm.M["grass"], blades=(16, 30), height=(0.25, 0.60), seed=4, spread=1.8)
    x, y = veg.scatter(rng, (30.0, 88.0, -26.0, -4.8), 0.75, lambda a, b: verge(a, b) * clump(a, b))
    veg.bunchgrass("grass_south", pts(x, y), hm.M["grass"], blades=(16, 30), height=(0.25, 0.60), seed=5, spread=1.8)
    x, y = veg.scatter(rng, (70.0, 91.0, 4.5, 16.0), 11.0, lambda a, b: verge(a, b) * far_thin(a, b, 9.0) * (0.2 + 0.8 * clump(a * 2, b * 2)))
    veg.bunchgrass("cheat", pts(x, y), hm.M["cheat"], blades=(10, 22), height=(0.07, 0.20), heads=0.5, spread=3.0, lean=1.5, seed=6)
    # tall dead stalks close to the lens on the right: dark and soft
    fx, fy = ex - rng.uniform(1.15, 2.1, 9), ey + rng.uniform(1.75, 2.25, 9)
    veg.bunchgrass("grass_lens", pts(fx, fy), hm.M["grass"], blades=(50, 90), height=(0.55, 1.05), heads=0.3, seed=9, size=rng.uniform(0.85, 1.2, 9))
    x, y = veg.scatter(rng, (-40.0, 90.0, -60.0, 70.0), 0.050, lambda a, b: verge(a, b) * clump(a + 31, b - 17) * veg.smooth(4.0, 7.0, np.hypot(a - cx, b - cy))
                       * veg.smooth(3.5, 5.5, np.hypot(a - ex, b - ey)) * (hs._rect_dist(a, b, -7, 7, 9, 21) > 0.5))
    w = rng.uniform(0.45, 1.25, len(x))
    veg.shrubs("sage", np.column_stack([x, y, hs._z(x, y), w, w * rng.uniform(0.6, 0.9, len(x))]), hm.M["sage"], seed=7, sub=1, lumps=(6, 10), jitter=0.45)
    n = 900
    x, y = ex - rng.uniform(1.0, 16.0, n), rng.uniform(3.7, 9.0, n)
    keep = off_car(x, y) > 0.5
    veg.stones("stones", np.column_stack([x, y, hs._z(x, y) + 0.003, 0.010 + 0.05 * rng.uniform(0, 1, n) ** 4])[keep], hm.M["stone"], seed=8)


def world(w):
    sky.build_world(w, DUSK, 1.6 * 36.0 / 34.0 / 1920.0)


def evening():
    """The sky's own light on the land, and the air: a violet haze that thickens toward the hills."""
    li = bpy.data.lights.new("afterglow", "SUN")
    li.energy, li.color, li.angle = 0.30, (1.0, 0.34, 0.30), math.radians(38.0)
    o = bpy.data.objects.new("afterglow", li)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(hm._toward(-0.90, -0.44, 6.0)))
    o.visible_camera = False
    g = hm.haze_group()
    g.nodes["air_d0"].outputs[0].default_value = 25.0
    g.nodes["air_rgb"].inputs["Color"].default_value = (0.046, 0.030, 0.062, 1)
    g.nodes["air_k"].outputs[0].default_value = 0.9
    for i, c in enumerate(((0.020, 0.015, 0.036), (0.040, 0.024, 0.056), (0.085, 0.036, 0.070))):
        m = hm.M.get(f"hills{i}")
        if m is not None:
            m.node_tree.nodes["haze_rgb"].inputs["Color"].default_value = (*c, 1)
    hm.haze_all()


BLOOM = ((5, 0.05), (22, 0.05), (90, 0.045), (260, 0.02))


def render(out, samples=24, res=(1600, 900), exposure=0.0, world_=0.0, noise_threshold=0.03, **_):
    base = {"sky": GAIN["sky"], "cabin": GAIN["cabin"]}
    SP.shoot(out, samples * 4, res, exposure, world, {"red": dict(base, red=GAIN["red"]), "blue": dict(base, blue=GAIN["blue"])}, base, keep="patrol",
             clip=(0.05, 9000.0), cold_bloom=BLOOM)


def build(cast=True):
    """`cast` is ignored: the only shape is a blanket."""
    hm.materials()
    dm.materials()
    M["steel"] = simple("dull steel", (0.4, 0.4, 0.4), 0.4, 40.0, 0.0)
    land()
    patrol()
    dust()
    evening()
    LL.group("sky")
    for o in list(bpy.data.objects):
        if o.type in ("MESH", "CURVE", "LIGHT") and not o.lightgroup:
            if o.type == "LIGHT" and o.name != "afterglow":
                o.data.energy = 0.0
            o.lightgroup = "sky"
    sk.render = render


def frame_metadata(cam, scene, res):
    return None
