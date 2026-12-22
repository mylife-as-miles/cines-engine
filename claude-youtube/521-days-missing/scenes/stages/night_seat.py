"""night_seat: a phone left on the passenger seat of an ordinary older car, driving at night (v2-02-12).

A real place, sober: worn dirty cloth, a hard old door, the belt hanging slack, nobody. The only light is a cheap road lamp
that passes outside; between two lamps the last blue of the sky is left. X points to the passenger's door, Y ahead, Z up;
z = 0 is the crest of the cushion's cloth, the road lies 0.95 m under it.

Camera `seat`: one render, thirteen pictures that match to the pixel (state_pictures.py):

    color_seat.png                 no lamp near: the dark blue between two lamps
    color_seat_s00 ... s11.png     one lamp passing once from the front to the back, 2.75 m from picture to picture

The lamps stand 33 m apart, so 12 pictures are one lamp, s11 leads into s00 and the strip can be repeated (at 100 km/h
one lamp is 1.2 s, ten pictures a second). Each lamp is as long as one step, so neighbouring pictures join when they are
cross-faded. The light on the seat runs the other way, from the seat back towards the front, as it does in a car.
"""
import math

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

import setkit as sk
import light_layers as LL
import relay_void_set as rs
import relay_void_props as rp
import state_pictures as SP
from house_exterior_mats import _bump, _math, _maprange, _mix, _new, _n, _noise, _voronoi, _wn, _xyz

EXPOSURE = 0.0
CAM = (-0.385, 0.055, 0.300)
YAW, PITCH = -13.0, -17.0
_d = (math.cos(math.radians(PITCH)) * math.cos(math.radians(YAW)), math.cos(math.radians(PITCH)) * math.sin(math.radians(YAW)),
      math.sin(math.radians(PITCH)))
CAMERAS = {"seat": dict(loc=CAM, aim=tuple(c + d for c, d in zip(CAM, _d)), lens=26, focus="phone_focus", fstop=2.4,
                        clip_end=500.0, exposure=EXPOSURE)}

STEPS, GAP = 12, 33.0
STEP = GAP / STEPS
LAMP_X, LAMP_Z = 6.6, 7.6                   # from the seat: the lamp's lateral distance and its height over the cushion
LAMP = (1.0, 0.69, 0.35)                    # a cheap road lamp's pale gold, never the signal's orange
LAMP_W = 8600.0
LEFT = (-5.6, 0.42)                        # the lamp across the road: its place, its share of the light (it finds the door)
SKY_GAIN, LAMP_GAIN = 1.7, 1.0
SILL, DOOR_X = 0.262, 0.640
M = {}
PHONE_AT = (0.140, -0.015, 40.0)            # x, y, turn


# ---------------------------------------------------------------- numbers
def _vn(x, y, seed):
    """Value noise, 0..1, vectorised."""
    xi, yi = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)

    def h(a, b):
        v = np.sin((a * 127.1 + b * 311.7 + seed * 74.7)) * 43758.5453
        return v - np.floor(v)
    return ((h(xi, yi) * (1 - fx) + h(xi + 1, yi) * fx) * (1 - fy) + (h(xi, yi + 1) * (1 - fx) + h(xi + 1, yi + 1) * fx) * fy)


def _fbm(x, y, seed, octaves=4):
    s, a, t = 0.0, 0.5, 0.0
    for i in range(octaves):
        s, t, a, x, y = s + a * _vn(x, y, seed + 13 * i), t + a, a * 0.5, x * 2.03 + 11.3, y * 2.01 + 5.7
    return s / t


def _ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


INS, HALF = 0.156, 0.262                    # half width of the pleated middle, of the seat
FLUTE = 2 * INS / 6


def padding(x, v, crease=1.0):
    """The seat's relief over its flat shape: six sewn pleats, a piped seam, a bolster each side; v runs along the seat."""
    ax = np.abs(x)
    u = (x + INS) / FLUTE
    f = u - np.floor(u)
    pl = 0.0085 * (1 - np.abs(2 * f - 1) ** 2.6)
    s = np.clip((ax - INS) / (HALF - INS), 0, 1)
    bol = 0.050 * np.sin(math.pi * np.clip(0.70 * s, 0, 1)) ** 0.85
    z = np.where(ax < INS, pl, bol + 0.004)
    z = z - 0.0075 * np.exp(-((ax - INS) / 0.0065) ** 2) + 0.0062 * np.sqrt(np.clip(1 - ((ax - INS) / 0.0036) ** 2, 0, 1))
    # the cloth has gone slack: long soft creases over the pleats, short ones pulled into the seams
    a = _fbm(x * 9 + 3, v * 26, 5) - 0.5
    b = _fbm(x * 44 + v * 19, v * 14 - x * 6, 9, 3) - 0.5
    return z + crease * (0.0075 * a + 0.0042 * b * _ss(0.05, 0.0, np.abs(ax - INS)) + 0.0016 * b)


def cushion(x, y):
    z = padding(x, y)
    z = z - 0.017 * np.exp(-((x / 0.125) ** 2 + ((y + 0.05) / 0.15) ** 2))                # where people have sat
    z = z - 0.085 * _ss(0.20, 0.36, y) ** 1.6                                              # the front edge rolls down
    return z + 0.012 * _ss(-0.18, -0.26, y)


# ---------------------------------------------------------------- materials
def cloth(name, base, stain=True):
    """Worn woven car cloth: two thread directions at 2 mm, each thread its own tone, rubbed pale on the crests, grey with
    dirt in the seams, an old stain."""
    m, nt, b = _new(name)
    at = _n(nt, "ShaderNodeAttribute", attribute_name="cloth_uv").outputs["Vector"]
    rub = _n(nt, "ShaderNodeAttribute", attribute_name="rub").outputs["Fac"]
    u, v, _ = _xyz(nt, at)
    p = 0.0021
    a, c = _math(nt, "DIVIDE", u, p), _math(nt, "DIVIDE", v, p)
    ia, ic = _math(nt, "FLOOR", a), _math(nt, "FLOOR", c)
    ra = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _math(nt, "FRACT", a), 0.5))
    rc = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _math(nt, "FRACT", c), 0.5))
    odd = _math(nt, "PINGPONG", _math(nt, "ADD", ia, ic), 1.0)
    over = _math(nt, "ADD", _math(nt, "MULTIPLY", odd, _math(nt, "SUBTRACT", 0.5, ra)),
                 _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", 1.0, odd), _math(nt, "SUBTRACT", 0.5, rc)))        # 0 in the gap .. 0.5
    ta, tc = _wn(nt, ia, 3.0), _wn(nt, ic, 7.0)
    tone = _math(nt, "ADD", _math(nt, "MULTIPLY", odd, ta), _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", 1.0, odd), tc))
    dark, lite = tuple(k * 0.55 for k in base), tuple(k * 1.35 for k in base)
    col = _mix(nt, tone, dark, lite)
    col = _mix(nt, _maprange(nt, over, 0.05, 0.3, 0.55, 0.0), col, tuple(k * 0.22 for k in base))
    slow = _noise(nt, at, 11.0, 4.0, 0.62)
    col = _mix(nt, _maprange(nt, slow, 0.34, 0.64, 0.0, 0.74), col, (0.066, 0.055, 0.041))                    # years of dirt
    grub = _noise(nt, at, 34.0, 6.0, 0.70)
    col = _mix(nt, _maprange(nt, grub, 0.50, 0.70, 0.0, 0.58), col, (0.040, 0.032, 0.024))
    pale = _math(nt, "MULTIPLY", rub, _maprange(nt, _noise(nt, at, 60.0, 3.0, 0.6), 0.35, 0.7, 0.25, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", pale, 0.50), col, (0.245, 0.235, 0.215))
    if stain:
        mp = _n(nt, "ShaderNodeMapping")
        mp.inputs["Location"].default_value = (-0.045, -0.105, 0.0)
        nt.links.new(at, mp.inputs["Vector"])
        wob = _maprange(nt, _noise(nt, at, 26.0, 3.0, 0.6), 0.3, 0.7, -0.016, 0.016)
        ln = _n(nt, "ShaderNodeVectorMath", operation="LENGTH")
        nt.links.new(mp.outputs[0], ln.inputs[0])
        r = _math(nt, "ADD", ln.outputs["Value"], wob)
        ring = _math(nt, "MULTIPLY", _maprange(nt, r, 0.046, 0.058, 0.0, 1.0), _maprange(nt, r, 0.058, 0.068, 1.0, 0.0))
        inside = _maprange(nt, r, 0.030, 0.062, 0.30, 0.0)
        col = _mix(nt, _math(nt, "ADD", _math(nt, "MULTIPLY", ring, 0.38), inside, clamp=True), col, (0.026, 0.020, 0.015))
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.92
    b.inputs["Specular IOR Level"].default_value = 0.18
    b.inputs["Sheen Weight"].default_value = 0.10
    b.inputs["Sheen Roughness"].default_value = 0.5
    _bump(nt, b, over, 0.55, 0.0011)
    return m


def hard(name, rgb, rough=0.5, grain=0.35, scale=900.0, dust=0.25, scuff=0.35, spec=0.4):
    """Old moulded vinyl or plastic: a leather grain, dust on what faces up, long pale scuffs, hand grease."""
    m, nt, b = _new(name)
    o = _n(nt, "ShaderNodeNewGeometry")
    pos = o.outputs["Position"]
    up = _xyz(nt, o.outputs["Normal"])[2]
    slow = _noise(nt, pos, 9.0, 4.0, 0.6)
    col = _mix(nt, _maprange(nt, slow, 0.35, 0.68, 0.0, 1.0), tuple(c * 0.78 for c in rgb), tuple(c * 1.18 for c in rgb))
    sc = _maprange(nt, _noise(nt, pos, 34.0, 5.0, 0.72, mapping=(1.0, 0.16, 1.4)), 0.63, 0.70, 0.0, 1.0)
    col = _mix(nt, _math(nt, "MULTIPLY", sc, scuff), col, tuple(min(1.0, c * 2.0 + 0.03) for c in rgb))
    film = _math(nt, "MULTIPLY", _maprange(nt, up, 0.25, 0.95, 0.12, 1.0), _maprange(nt, _noise(nt, pos, 48.0, 4.0, 0.65), 0.3, 0.7, 0.35, 1.0))
    film = _math(nt, "MULTIPLY", film, dust)
    col = _mix(nt, film, col, (0.21, 0.185, 0.15))
    nt.links.new(col, b.inputs["Base Color"])
    r = _math(nt, "ADD", _maprange(nt, slow, 0.3, 0.7, rough - 0.10, rough + 0.10), _math(nt, "MULTIPLY", film, 0.6), clamp=True)
    nt.links.new(r, b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = spec
    if grain:
        _bump(nt, b, _voronoi(nt, pos, scale), grain, 0.00025)
    return m


def webbing(name):
    m, nt, b = _new(name)
    at = _n(nt, "ShaderNodeAttribute", attribute_name="cloth_uv").outputs["Vector"]
    u, v, _ = _xyz(nt, at)                    # u across (-.0235 .. .0235), v along
    chev = _math(nt, "ADD", v, _math(nt, "PINGPONG", u, 0.0047))
    rib = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _math(nt, "FRACT", _math(nt, "DIVIDE", chev, 0.0024)), 0.5))
    edge = _maprange(nt, _math(nt, "ABSOLUTE", u), 0.0195, 0.0232, 0.0, 1.0)
    fuzz = _maprange(nt, _noise(nt, at, 130.0, 4.0, 0.7), 0.35, 0.7, 0.2, 1.0)
    col = _mix(nt, _maprange(nt, rib, 0.05, 0.4, 0.0, 1.0), (0.085, 0.086, 0.088), (0.190, 0.187, 0.180))
    col = _mix(nt, _maprange(nt, _noise(nt, at, 17.0, 4.0, 0.65), 0.38, 0.68, 0.0, 0.5), col, (0.150, 0.125, 0.092))
    col = _mix(nt, _math(nt, "MULTIPLY", edge, _math(nt, "MULTIPLY", fuzz, 0.75)), col, (0.27, 0.26, 0.24))
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.62
    b.inputs["Specular IOR Level"].default_value = 0.30
    b.inputs["Sheen Weight"].default_value = 0.12
    _bump(nt, b, rib, 0.5, 0.0006)
    return m


def used_glass(name):
    """The phone's face: black glass that has been in pockets. Thumb smears and a wiped arc in its shine, dust, a few hairline
    scratches and a small chipped crack in one corner."""
    m, nt, b = _new(name)
    o = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    b.inputs["Specular IOR Level"].default_value = 0.5
    smear = _maprange(nt, _noise(nt, o, 30.0, 5.0, 0.66, mapping=(1.0, 0.22, 1.0)), 0.38, 0.72, 0.0, 1.0)
    prints = _maprange(nt, _voronoi(nt, o, 46.0), 0.18, 0.34, 1.0, 0.0)
    ridges = _maprange(nt, _noise(nt, o, 900.0, 1.0, 0.5), 0.42, 0.58, 0.4, 1.0)
    grease = _math(nt, "ADD", _math(nt, "MULTIPLY", smear, 0.40), _math(nt, "MULTIPLY", prints, _math(nt, "MULTIPLY", ridges, 0.18)), clamp=True)
    specks = _maprange(nt, _voronoi(nt, o, 620.0), 0.10, 0.20, 1.0, 0.0)
    specks = _math(nt, "MULTIPLY", specks, _maprange(nt, _wn(nt, _math(nt, "FLOOR", _math(nt, "MULTIPLY", _xyz(nt, o)[0], 700.0)),
                                                              _math(nt, "FLOOR", _math(nt, "MULTIPLY", _xyz(nt, o)[1], 700.0))), 0.80, 0.86, 0.0, 1.0))
    film = _math(nt, "ADD", _math(nt, "MULTIPLY", grease, 0.035), _math(nt, "MULTIPLY", specks, 0.55), clamp=True)
    nt.links.new(_mix(nt, film, (0.0030, 0.0032, 0.0040), (0.30, 0.28, 0.25)), b.inputs["Base Color"])
    nt.links.new(_math(nt, "ADD", _maprange(nt, grease, 0.0, 1.0, 0.11, 0.34), _math(nt, "MULTIPLY", specks, 0.5), clamp=True), b.inputs["Roughness"])
    return m


def used_case(name, rgb):
    """The coral case after a year: greasy grey in its hollows, rubbed and dull on the corners, a few dark nicks."""
    m, nt, b = _new(name)
    o = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    slow = _noise(nt, o, 22.0, 3.0, 0.6)
    col = _mix(nt, _maprange(nt, slow, 0.35, 0.68, 0.0, 1.0), tuple(c * 0.48 for c in rgb), tuple(c * 0.80 for c in rgb))
    grime = _maprange(nt, _noise(nt, o, 75.0, 4.0, 0.68), 0.38, 0.62, 0.0, 0.80)
    col = _mix(nt, grime, col, (0.085, 0.045, 0.040))
    nick = _maprange(nt, _noise(nt, o, 210.0, 2.0, 0.6), 0.70, 0.74, 0.0, 0.8)
    col = _mix(nt, nick, col, (0.035, 0.022, 0.022))
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(_maprange(nt, slow, 0.3, 0.7, 0.50, 0.78), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.30
    _bump(nt, b, _noise(nt, o, 260.0, 3.0, 0.6), 0.25, 0.0003)
    return m


def metal(name, rgb, rough=0.34):
    m, nt, b = _new(name)
    pos = _n(nt, "ShaderNodeNewGeometry").outputs["Position"]
    n = _noise(nt, pos, 90.0, 5.0, 0.7)
    b.inputs["Metallic"].default_value = 1.0
    nt.links.new(_mix(nt, _maprange(nt, n, 0.4, 0.68, 0.0, 0.8), rgb, tuple(c * 0.42 for c in rgb)), b.inputs["Base Color"])
    nt.links.new(_maprange(nt, n, 0.3, 0.7, rough - 0.08, rough + 0.22), b.inputs["Roughness"])
    return m


def dusty_glass(name):
    """The side window: seen through, with a film of road dust, thicker where the rain has left it along the sill, and faint
    dried runs. No refraction: light passes it straight."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    pos = _n(nt, "ShaderNodeNewGeometry").outputs["Position"]
    _, y, z = _xyz(nt, pos)
    blot = _maprange(nt, _noise(nt, pos, 16.0, 5.0, 0.68), 0.34, 0.72, 0.15, 1.0)
    runs = _maprange(nt, _noise(nt, pos, 60.0, 3.0, 0.6, mapping=(1.0, 1.0, 0.07)), 0.52, 0.66, 0.0, 1.0)
    low = _maprange(nt, z, SILL + 0.012, SILL + 0.085, 1.0, 0.0, smooth=True)
    spots = _maprange(nt, _voronoi(nt, pos, 210.0), 0.10, 0.22, 1.0, 0.0)
    dust = _math(nt, "ADD", _math(nt, "MULTIPLY", blot, 0.006), _math(nt, "MULTIPLY", low, _math(nt, "ADD", 0.01, _math(nt, "MULTIPLY", blot, 0.045))))
    dust = _math(nt, "ADD", dust, _math(nt, "ADD", _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", runs, blot), 0.018), _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", spots, blot), 0.05)), clamp=True)
    clear = _n(nt, "ShaderNodeBsdfTransparent")
    clear.inputs["Color"].default_value = (0.80, 0.86, 0.86, 1)
    film = _n(nt, "ShaderNodeBsdfDiffuse")
    film.inputs["Color"].default_value = (0.36, 0.32, 0.26, 1)
    thru = _n(nt, "ShaderNodeBsdfTranslucent")
    thru.inputs["Color"].default_value = (0.36, 0.32, 0.26, 1)
    both = _n(nt, "ShaderNodeMixShader")
    both.inputs[0].default_value = 0.35
    nt.links.new(film.outputs[0], both.inputs[1])
    nt.links.new(thru.outputs[0], both.inputs[2])
    a = _n(nt, "ShaderNodeMixShader")
    nt.links.new(dust, a.inputs[0])
    nt.links.new(clear.outputs[0], a.inputs[1])
    nt.links.new(both.outputs[0], a.inputs[2])
    gl = _n(nt, "ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.03
    fr = _n(nt, "ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.45
    e = _n(nt, "ShaderNodeMixShader")
    nt.links.new(_math(nt, "MULTIPLY", fr.outputs[0], 0.7), e.inputs[0])
    nt.links.new(a.outputs[0], e.inputs[1])
    nt.links.new(gl.outputs[0], e.inputs[2])
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def materials():
    M.clear()
    M["cloth"] = cloth("seat cloth", (0.098, 0.112, 0.132))
    M["insert"] = cloth("door cloth", (0.090, 0.106, 0.118), stain=False)
    M["vinyl"] = hard("door vinyl", (0.052, 0.058, 0.066), rough=0.50)
    M["trim"] = hard("pillar plastic", (0.118, 0.118, 0.114), rough=0.55, scale=1300.0, scuff=0.5)
    M["black"] = hard("black plastic", (0.020, 0.021, 0.023), rough=0.46, scale=1500.0, grain=0.2, dust=0.18)
    M["rubber"] = hard("window rubber", (0.013, 0.013, 0.014), rough=0.72, grain=0.0, dust=0.45, scuff=0.15, spec=0.25)
    M["roof"] = hard("roof lining", (0.11, 0.108, 0.10), rough=0.95, grain=0.0, spec=0.1)
    M["floor"] = hard("floor mat", (0.022, 0.022, 0.024), rough=0.9, grain=0.0, spec=0.1)
    M["belt"] = webbing("belt webbing")
    M["steel"] = metal("old steel", (0.50, 0.49, 0.47))
    M["glass"] = dusty_glass("dusty window")
    M["crumb"] = hard("crumb", (0.175, 0.150, 0.120), rough=0.9, grain=0.0, dust=0.0)
    M["lint"] = hard("lint", (0.42, 0.40, 0.37), rough=0.95, grain=0.0, dust=0.0, spec=0.1)
    rs.plastic("phone frame", (0.030, 0.032, 0.050), rough=0.40, spec=0.5, scuff=0.2)
    rs.plastic("handset grille", (0.010, 0.008, 0.018), rough=0.6, spec=0.3, scuff=0.0)
    rs.phone_rim()
    rs.M["phone glass"] = M["screen"] = used_glass("used phone glass")
    M["case"] = used_case("used coral case", rs.CORAL)


# ---------------------------------------------------------------- geometry
def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def grid(name, P, m, uv=None, rub=None, flip=False, smooth=True):
    """A sheet from an (n, k, 3) array of points."""
    n, k, _ = P.shape
    i, j = np.meshgrid(np.arange(n - 1), np.arange(k - 1), indexing="ij")
    a = (i * k + j).ravel()
    q = np.stack([a, a + 1, a + k + 1, a + k] if flip else [a, a + k, a + k + 1, a + 1], 1)
    me = bpy.data.meshes.new(name)
    me.vertices.add(n * k)
    me.vertices.foreach_set("co", P.reshape(-1).astype(np.float32))
    me.loops.add(q.size)
    me.loops.foreach_set("vertex_index", q.ravel().astype(np.int32))
    me.polygons.add(len(q))
    me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4, dtype=np.int32))
    me.update(calc_edges=True)
    if uv is not None:
        t = me.attributes.new("cloth_uv", "FLOAT_VECTOR", "POINT")
        w = np.zeros((n * k, 3), np.float32)
        w[:, :2] = uv.reshape(-1, 2)
        t.data.foreach_set("vector", w.ravel())
    if rub is not None:
        me.attributes.new("rub", "FLOAT", "POINT").data.foreach_set("value", rub.ravel().astype(np.float32))
    me.materials.append(m)
    if smooth:
        me.shade_smooth()
    return link(bpy.data.objects.new(name, me))


def box(name, x0, x1, y0, y1, z0, z1, m, bevel=0.0):
    return sk.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, bevel=bevel)


def bar(name, a, b, w, h, m, bevel=0.0):
    a, b = Vector(a), Vector(b)
    o = sk.box(name, (w, h, (b - a).length), (0, 0, 0), m, bevel=bevel)
    o.rotation_mode = "QUATERNION"
    o.location, o.rotation_quaternion = (a + b) / 2, (b - a).to_track_quat("Z", "Y")
    return o


REST = {}


def rest_phone():
    """Let the phone settle: the lowest plane that lies on the cushion under its outline."""
    x0, y0, turn = PHONE_AT
    P, c = rp.PHONE, rp.CASE["out"]
    hw, hl = P["w"] / 2 + c - 0.003, P["l"] / 2 + c - 0.003
    s, t = np.meshgrid(np.linspace(-hw, hw, 31), np.linspace(-hl, hl, 57))
    th = math.radians(turn)
    dx, dy = s * math.cos(th) - t * math.sin(th), s * math.sin(th) + t * math.cos(th)
    h = cushion(x0 + dx, y0 + dy)
    best = None
    for bx in np.linspace(-0.1, 0.6, 71):
        for by in np.linspace(-0.25, 0.25, 51):
            a = float((h - bx * dx - by * dy).max())
            if best is None or a < best[0]:
                best = (a, bx, by)
    a, bx, by = best
    REST.update(a=a - 0.0032, bx=bx, by=by, x0=x0, y0=y0, th=th, hw=hw + 0.003, hl=hl + 0.003)        # its weight sinks 3 mm into the pad
    print(f"SEAT phone rests at z {a:.4f}, slope across {math.degrees(math.atan(bx)):.1f} deg, along {math.degrees(math.atan(by)):.1f} deg", flush=True)


def pressed(x, y, z):
    r = REST
    dx, dy = x - r["x0"], y - r["y0"]
    s, t = dx * math.cos(r["th"]) + dy * math.sin(r["th"]), -dx * math.sin(r["th"]) + dy * math.cos(r["th"])
    out = np.maximum(np.abs(s) - r["hw"], np.abs(t) - r["hl"])
    plane = r["a"] + r["bx"] * dx + r["by"] * dy - 0.0004
    k = _ss(0.016, 0.0, out)
    return np.where(z > plane, z * (1 - k) + np.minimum(z, plane) * k, z), _ss(0.004, 0.0, out)


def seat():
    # the cushion: a height field where the lens looks, then its outer side rolls down
    xs = np.concatenate([np.arange(-HALF, -0.06, 0.004), np.arange(-0.06, HALF + 1e-6, 0.0015)])
    ys = np.arange(-0.265, 0.47, 0.0017)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    Z, _ = pressed(X, Y, cushion(X, Y))
    P = [np.stack([X, Y, Z], 2)]
    U = [np.stack([X, Y], 2)]
    ex, ez = X[-1], Z[-1]
    for th in np.linspace(0, math.pi / 2, 9)[1:]:
        P.append(np.stack([ex + 0.026 * math.sin(th), ys, ez - 0.026 * (1 - math.cos(th))], 1)[None])
        U.append(np.stack([ex + 0.026 * th, ys], 1)[None])
    for d in (0.03, 0.08, 0.2):
        P.append(np.stack([ex + 0.026 + 0.004 * np.sin(ys * 21), ys, ez - 0.026 - d], 1)[None])
        U.append(np.stack([ex + 0.04 + d, ys], 1)[None])
    P, U = np.concatenate(P), np.concatenate(U)
    ax = np.abs(P[..., 0])
    f = (P[..., 0] + INS) / FLUTE
    f = f - np.floor(f)
    rub = np.where(ax < INS, 0.45 * _ss(0.30, 0.0, np.abs(f - 0.5)), _ss(0.20, 0.238, ax) * _ss(0.30, 0.255, ax))
    grid("cushion", P, M["cloth"], U, np.clip(rub, 0, 1))
    # the back: the same padding on a plane leaning 21 degrees
    lean = math.radians(21.0)
    ts = np.arange(-0.03, 0.62, 0.0025)
    X, T = np.meshgrid(np.arange(-HALF, HALF + 1e-6, 0.002), ts, indexing="ij")
    H = padding(X, T + 0.7) - 0.02 * np.exp(-((X / 0.13) ** 2 + ((T - 0.18) / 0.16) ** 2))
    n = (math.cos(lean), math.sin(lean))
    Q = [np.stack([X, -0.236 - T * math.sin(lean) + H * n[0], 0.0 + T * math.cos(lean) + H * n[1]], 2)]
    U = [np.stack([X, T + 0.7], 2)]
    hx = H[-1]
    for th in np.linspace(0, math.pi / 2, 9)[1:]:
        d = hx - 0.03 * (1 - math.cos(th))
        Q.append(np.stack([np.full_like(ts, HALF + 0.03 * math.sin(th)), -0.236 - ts * math.sin(lean) + d * n[0], ts * math.cos(lean) + d * n[1]], 1)[None])
        U.append(np.stack([np.full_like(ts, HALF + 0.03 * th), ts + 0.7], 1)[None])
    for e in (0.04, 0.10, 0.13):
        d = hx - 0.03 - e
        Q.append(np.stack([np.full_like(ts, HALF + 0.03 - (0.02 if e > 0.12 else 0.0)), -0.236 - ts * math.sin(lean) + d * n[0], ts * math.cos(lean) + d * n[1]], 1)[None])
        U.append(np.stack([np.full_like(ts, HALF + 0.05 + e), ts + 0.7], 1)[None])
    Q, U = np.concatenate(Q), np.concatenate(U)
    ax = np.abs(Q[..., 0])
    rub = np.where(ax < INS, 0.25, _ss(0.20, 0.24, ax) * _ss(0.30, 0.262, ax))
    grid("seat_back", Q, M["cloth"], U, rub, flip=True)
    o = sk.box("seat_back_core", (2 * HALF, 0.10, 0.70), (0, -0.236 - 0.31 * math.sin(lean) - 0.085, 0.29), M["black"])
    o.rotation_euler = (lean, 0, 0)
    # dirt that has gathered: crumbs in the seams, lint on the cloth
    rng = np.random.default_rng(5)
    bm = bmesh.new()
    for i in range(90):
        if i % 3:
            k = rng.integers(3, 7)
            x = -INS + FLUTE * k + rng.normal(0, 0.0022)
        else:
            x = rng.uniform(-0.04, 0.25)
        y, r = rng.uniform(-0.24, 0.32), rng.uniform(0.0004, 0.0013) * (1.4 if i % 11 == 0 else 1.0)
        z, under = pressed(np.array([x]), np.array([y]), cushion(np.array([x]), np.array([y])))
        if under[0] > 0:
            continue
        v0 = len(bm.verts)
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=Matrix.Translation((x, y, float(z[0]) + r * 0.5)))
        bm.verts.ensure_lookup_table()
        for v in bm.verts[v0:]:
            v.co += Vector(rng.normal(0, r * 0.28, 3))
    me = bpy.data.meshes.new("crumbs")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(M["crumb"])
    link(bpy.data.objects.new("crumbs", me))
    cu = bpy.data.curves.new("lint", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.00011, 1
    for i in range(46):
        x, y, a = rng.uniform(-0.05, 0.26), rng.uniform(-0.24, 0.34), rng.uniform(0, 6.3)
        pts = []
        for s in np.linspace(0, rng.uniform(0.006, 0.020), 7):
            a += rng.normal(0, 0.35)
            x, y = x + 0.0024 * math.cos(a), y + 0.0024 * math.sin(a)
            z, under = pressed(np.array([x]), np.array([y]), cushion(np.array([x]), np.array([y])))
            pts.append((x, y, float(z[0]) + 0.0006 + 0.0008 * abs(math.sin(s * 300)), 1.0, under[0]))
        if max(p[4] for p in pts) > 0:
            continue
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for p, q in zip(sp.points, pts):
            p.co = q[:4]
    cu.materials.append(M["lint"])
    link(bpy.data.objects.new("lint", cu))


def phone():
    parts, disp = rp.slab("phone", M["screen"])
    h = rp._holder("phone", (0, 0, 0), 0.0, parts + [rp.case("phone", M["case"])])
    r = REST
    n = Vector((-r["bx"], -r["by"], 1.0)).normalized()
    y = Vector((-math.sin(r["th"]), math.cos(r["th"]), 0.0))
    y = (y - n * y.dot(n)).normalized()
    x = y.cross(n)
    mat = Matrix((x, y, n)).transposed().to_4x4()
    mat.translation = Vector((r["x0"], r["y0"], r["a"])) + n * rp.CASE["under"]
    h.matrix_world = mat
    f = link(bpy.data.objects.new("phone_focus", None))
    f.location = mat @ Vector((0.0, 0.0, rp.PHONE["d"]))
    print("SEAT phone point", tuple(round(c, 4) for c in f.location), "distance", round((f.location - Vector(CAM)).length, 3), flush=True)


def glass_x(z):
    return 0.662 - (z - SILL) * 0.27


def door():
    """The old door: a rolled vinyl top, a cloth insert behind a thin worn trim strip, an armrest, a window crank, a lock peg."""
    ys, zs = np.arange(-0.318, 0.80, 0.006), np.arange(-0.46, SILL + 0.0001, 0.004)
    Y, Z = np.meshgrid(ys, zs, indexing="ij")
    x = np.full_like(Y, DOOR_X)
    x -= 0.024 * np.sqrt(np.clip(1 - ((Z - 0.222) / 0.044) ** 2, 0, 1))                       # the rolled top
    x += 0.007 * _ss(0.160, 0.152, Z) * _ss(0.030, 0.038, Z)                                    # the insert lies back
    x -= 0.016 * _ss(0.028, 0.010, Z)
    x += 0.0035 * (_fbm(Y * 7, Z * 11, 21) - 0.5) + 0.0010 * np.sin(Y * 95) * _ss(0.150, 0.13, Z) * _ss(0.03, 0.05, Z)
    o = grid("door_panel", np.stack([x, Y, Z], 2), M["vinyl"], np.stack([Y, Z], 2), np.zeros_like(Y))
    o.data.materials.append(M["insert"])
    zc = np.repeat(((zs[:-1] + zs[1:]) / 2)[None], len(ys) - 1, 0).ravel()
    o.data.polygons.foreach_set("material_index", ((zc > 0.036) & (zc < 0.154)).astype(np.int32))
    box("door_skin", 0.655, 0.735, -0.33, 1.0, -0.50, SILL - 0.004, M["black"])
    for z in (0.157, 0.033):
        bar(f"door_strip{int(z * 1000)}", (DOOR_X - 0.001, -0.312, z), (DOOR_X - 0.001, 0.80, z), 0.006, 0.005, M["steel"], bevel=0.0015)
    box("armrest", DOOR_X - 0.076, DOOR_X, -0.235, 0.30, -0.035, 0.020, M["vinyl"], bevel=0.016)
    # the crank on its boss
    cy, cz = 0.235, 0.092
    sk.cyl("crank_boss", 0.021, 0.018, (DOOR_X - 0.004, cy, cz), M["black"], rot=(0, math.pi / 2, 0), verts=40)
    a = Vector((DOOR_X - 0.020, cy, cz))
    b = a + Vector((-0.012, -0.079, -0.034))
    bar("crank_arm", a, b, 0.015, 0.007, M["steel"], bevel=0.003)
    sk.cyl("crank_hub", 0.013, 0.016, tuple(a), M["steel"], rot=(0, math.pi / 2, 0), verts=32)
    k = sk.cyl("crank_knob", 0.0115, 0.034, tuple(b + Vector((-0.018, 0, 0))), M["black"], rot=(0, math.pi / 2, 0), verts=32)
    k.modifiers.new("b", "BEVEL").width = 0.003
    # sill: the felt strips either side of the glass; the lock peg
    box("sill_in", 0.636, 0.654, -0.32, 0.99, SILL - 0.012, SILL + 0.007, M["rubber"], bevel=0.004)
    box("sill_out", 0.670, 0.700, -0.32, 0.99, SILL - 0.012, SILL + 0.004, M["rubber"], bevel=0.004)
    sk.cyl("lock_peg", 0.0036, 0.040, (0.630, -0.205, SILL + 0.018), M["black"], verts=16)
    sk.cyl("lock_top", 0.0058, 0.011, (0.630, -0.205, SILL + 0.040), M["black"], verts=20, r2=0.0046)
    # the glass and the rubber channel it runs in, at the pillar
    P = np.array([[(glass_x(z), y, z) for z in (SILL - 0.02, 0.76)] for y in (-0.322, 1.0)])
    grid("window", P, M["glass"], smooth=False)
    bar("run_channel", (glass_x(SILL - 0.02), -0.312, SILL - 0.02), (glass_x(0.76), -0.312, 0.76), 0.022, 0.030, M["rubber"], bevel=0.004)
    # the pillar's plastic, with one screw, and the car round it (it cuts the lamp's light)
    zs = np.linspace(-0.40, 0.78, 60)
    Y, Z = np.meshgrid(np.linspace(-0.470, -0.326, 30), zs, indexing="ij")
    u = (Y + 0.398) / 0.072
    x = np.where(Z > SILL, 0.632 - (Z - SILL) * 0.27, 0.632) - 0.026 * np.sqrt(np.clip(1 - np.abs(u) ** 3.2, 0, 1))
    grid("pillar_trim", np.stack([x, Y, Z], 2), M["trim"])
    bar("pillar", (0.668, -0.398, SILL), (0.668 - 0.52 * 0.27, -0.398, SILL + 0.52), 0.050, 0.145, M["black"])
    box("pillar_low", 0.645, 0.73, -0.47, -0.325, -0.5, SILL, M["black"])
    sk.cyl("screw", 0.0055, 0.003, (0.6045, -0.398, 0.168), M["steel"], rot=(0, math.pi / 2, 0), verts=20)
    # rear door, roof, screen frame, dash, the driver's side
    box("rear_door", 0.632, 0.73, -1.18, -0.47, -0.5, SILL, M["vinyl"])
    box("rear_sill", 0.636, 0.70, -1.18, -0.47, SILL - 0.012, SILL + 0.006, M["rubber"], bevel=0.004)
    bar("rear_pillar", (0.668, -1.27, SILL - 0.05), (0.53, -1.33, 0.80), 0.06, 0.24, M["trim"])
    box("roof", -1.40, 0.545, -1.45, 0.36, 0.755, 0.80, M["roof"])
    bar("rail_r", (0.548, -1.45, 0.752), (0.548, 0.36, 0.752), 0.05, 0.05, M["roof"], bevel=0.012)
    bar("a_pillar", (0.660, 1.02, 0.330), (0.548, 0.34, 0.765), 0.062, 0.048, M["trim"], bevel=0.012)
    bar("a_pillar_l", (-1.52, 1.02, 0.330), (-1.41, 0.34, 0.765), 0.062, 0.048, M["trim"], bevel=0.012)
    box("dash", -1.5, 0.636, 0.60, 1.05, -0.35, 0.300, M["black"], bevel=0.05)
    box("cowl", -1.5, 0.70, 1.0, 1.35, 0.0, 0.335, M["black"])
    box("floor", -1.6, 0.72, -1.6, 1.2, -0.46, -0.42, M["floor"])
    box("door_l", -1.58, -1.50, -1.4, 1.0, -0.5, SILL, M["vinyl"])
    bar("pillar_l", (-1.53, -0.40, SILL), (-1.41, -0.40, 0.78), 0.05, 0.15, M["trim"])
    box("back_seat", -1.4, 0.60, -1.35, -1.12, -0.4, 0.36, M["cloth"], bevel=0.05)
    box("shelf", -1.4, 0.60, -1.75, -1.35, 0.20, 0.28, M["black"])


def belt():
    """The belt nobody has put on: out of its ring over the pillar, hanging slack in front of it, half turned, its tongue where the
    last hand left it."""
    pts = [Vector(p) for p in ((0.545, -0.385, 0.700), (0.532, -0.352, 0.560), (0.512, -0.318, 0.430), (0.488, -0.288, 0.310), (0.462, -0.264, 0.205),
                               (0.436, -0.250, 0.105), (0.408, -0.252, 0.010), (0.380, -0.275, -0.080), (0.350, -0.310, -0.200))]
    turn = (0.0, 0.10, 0.24, 0.36, 0.42, 0.34, 0.16, 0.05, 0.0)
    n = len(pts)

    def at(t):
        i = min(int(t), n - 2)
        f = t - i
        p = [pts[max(0, min(n - 1, i + k))] for k in (-1, 0, 1, 2)]
        q = [turn[max(0, min(n - 1, i + k))] for k in (-1, 0, 1, 2)]
        w = (-0.5 * f + f * f - 0.5 * f ** 3, 1 - 2.5 * f * f + 1.5 * f ** 3, 0.5 * f + 2 * f * f - 1.5 * f ** 3, -0.5 * f * f + 0.5 * f ** 3)
        return sum((a * b for a, b in zip(p, w)), Vector()), sum(a * b for a, b in zip(q, w))

    ts = np.linspace(0, n - 1.0001, 240)
    C = [at(t) for t in ts]
    rows, uv, length = [], [], 0.0
    s = np.linspace(-1, 1, 15)
    for i, (c, a) in enumerate(C):
        d = (C[min(i + 1, len(C) - 1)][0] - C[max(i - 1, 0)][0]).normalized()
        side = Vector((math.sin(a), math.cos(a), 0.0))
        side = (side - d * side.dot(d)).normalized()
        nrm = d.cross(side)
        if i:
            length += (c - C[i - 1][0]).length
        cup = 0.0022 * math.sin(length * 13.0 + 0.6)                                 # old webbing never hangs flat
        rows.append([c + side * (0.0235 * k) + nrm * (cup * (1 - k * k) + 0.0011 * math.sin(k * 3.0 + length * 24)) for k in s])
        uv.append([(0.0235 * k, length) for k in s])
    o = grid("belt", np.array(rows), M["belt"], np.array(uv))
    so = o.modifiers.new("t", "SOLIDIFY")
    so.thickness, so.offset = 0.0013, 0.0
    # the retractor's run, flat on the pillar behind it
    P = np.array([[(0.602 - max(0.0, z - SILL) * 0.27, -0.418 + 0.0235 * k, z) for k in s] for z in np.linspace(0.70, -0.24, 60)])
    grid("belt_back", P, M["belt"], np.array([[(0.0235 * k, z) for k in s] for z in np.linspace(0.70, -0.24, 60)]))
    # the tongue: a black sleeve on the webbing and a worn steel plate with its slot
    c, a = at(4.35)
    d = (at(4.45)[0] - at(4.25)[0]).normalized()
    side = Vector((math.sin(a), math.cos(a), 0.0))
    side = (side - d * side.dot(d)).normalized()
    nrm = side.cross(d)
    if nrm.x > 0:
        nrm = -nrm
    F = Matrix((side, nrm, d)).transposed().to_4x4()
    F.translation = c
    T = F @ Matrix.Translation((0.001, 0.004, 0.0)) @ Matrix.Rotation(math.radians(7.0), 4, "Y") @ Matrix.Rotation(math.radians(-9.0), 4, "X")

    def part(name, size, loc, m, bevel):
        p = sk.box(name, size, (0, 0, 0), m, bevel=bevel)
        p.matrix_world = T @ Matrix.Translation(loc)
    part("tongue_sleeve", (0.058, 0.013, 0.024), (0, 0.001, 0), M["black"], 0.004)
    for nm, size, loc in (("l", (0.0065, 0.0022, 0.040), (-0.0100, 0.003, 0.031)), ("r", (0.0065, 0.0022, 0.040), (0.0100, 0.003, 0.031)),
                          ("a", (0.0265, 0.0022, 0.014), (0, 0.003, 0.018)), ("b", (0.0265, 0.0022, 0.010), (0, 0.003, 0.047))):
        part(f"tongue_{nm}", size, loc, M["steel"], 0.0009)
    sk.cyl("belt_stop", 0.006, 0.006, tuple(at(5.0)[0] - nrm * -0.002), M["black"], rot=(0, math.pi / 2, 0), verts=20)


def lamps():
    """Twelve places of the passing lamp, each its own light group; its neighbours along the road are in the same group."""
    for k in range(STEPS):
        y = GAP / 2 - (k + 0.5) * STEP
        obs = []
        for x, j, share in ((LAMP_X, -1, 1.0), (LAMP_X, 0, 1.0), (LAMP_X, 1, 1.0), (LEFT[0], 0, LEFT[1])):
            li = bpy.data.lights.new(f"lamp_{k:02d}_{j}", "AREA")
            li.shape, li.size, li.size_y = "RECTANGLE", 0.30, STEP
            li.energy, li.color, li.spread = LAMP_W * share, LAMP, math.radians(136.0)
            o = link(bpy.data.objects.new(li.name, li))
            o.location = (x, y + j * GAP, LAMP_Z)
            o.visible_camera = False
            obs.append(o)
        LL.group(f"s{k:02d}", *obs)


# ---------------------------------------------------------------- outside
def world(w):
    """Black country under the last blue line of the sky. What lights the car inside is a broad dim blue."""
    nt = w.node_tree
    for n in [n for n in nt.nodes if n.type != "OUTPUT_WORLD"]:
        nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    d = _n(nt, "ShaderNodeTexCoord").outputs["Generated"]
    x, y, z = _xyz(nt, d)
    az = _math(nt, "ARCTAN2", y, x)
    az3 = _n(nt, "ShaderNodeCombineXYZ")
    nt.links.new(az, az3.inputs[0])
    ridge = _maprange(nt, _noise(nt, az3.outputs[0], 5.0, 6.0, 0.52), 0.30, 0.72, 0.004, 0.046)
    ramp = _n(nt, "ShaderNodeValToRGB")
    nt.links.new(_math(nt, "MULTIPLY", z, 2.0, clamp=True), ramp.inputs[0])
    el = ramp.color_ramp.elements
    stops = [(0.0, (0.060, 0.215, 0.420)), (0.05, (0.050, 0.180, 0.390)), (0.12, (0.026, 0.092, 0.235)), (0.26, (0.012, 0.040, 0.118)), (0.60, (0.005, 0.016, 0.052)),
             (1.0, (0.003, 0.009, 0.030))]
    while len(el) < len(stops):
        el.new(0.5)
    for e, (p, c) in zip(el, stops):
        e.position, e.color = p, (*c, 1)
    land = _maprange(nt, _math(nt, "SUBTRACT", z, ridge), -0.0012, 0.0012, 0.0, 1.0)
    seen = _mix(nt, land, (0.0016, 0.0026, 0.0052), ramp.outputs[0])
    fill = _mix(nt, _maprange(nt, z, -0.05, 0.10, 0.0, 1.0), (0.012, 0.022, 0.042), (0.150, 0.335, 0.800))
    lp = _n(nt, "ShaderNodeLightPath")
    eye = _math(nt, "MAXIMUM", lp.outputs["Is Camera Ray"], lp.outputs["Is Glossy Ray"])
    bg = _n(nt, "ShaderNodeBackground")
    nt.links.new(_mix(nt, eye, fill, seen), bg.inputs["Color"])
    nt.links.new(bg.outputs[0], out.inputs["Surface"])


def gains():
    states = {f"s{k:02d}": {"sky": SKY_GAIN, f"s{k:02d}": LAMP_GAIN} for k in range(STEPS)}
    return states, {"sky": SKY_GAIN}


BLOOM = ((10, 0.05), (45, 0.05), (160, 0.035))


def render(out, samples=24, res=(1600, 900), exposure=0.0, world_=0.0, noise_threshold=0.03, **_):
    states, main = gains()
    SP.shoot(out, int(samples * 3.5), res, exposure, world, states, main, keep="seat", clip=(0.02, 500.0), cold_bloom=BLOOM)


def build(cast=True):
    """`cast` is ignored: nobody is here."""
    materials()
    rest_phone()
    seat()
    phone()
    door()
    belt()
    lamps()
    sk.render = render


def frame_metadata(cam, scene, res):
    return None
