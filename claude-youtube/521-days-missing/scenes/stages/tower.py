"""Stage: a cell tower on a low hill at night (v2-02-06, "data was used on that line."): seen from below and a little away, over an old
pasture wire. Galvanised steel gone rusty at its joints, antenna panels and drums with their cables, an equipment hut with one dim
lamp over its door, grass bent by the wind, a wide cold sky with cloud, the scattered lights of a valley far behind. Nobody, no
lettering, no mark, no real place.

On the tower's top there is one lamp, and it is the film's signal. Two states from one render (light_layers.py), the same to the pixel:
  night       the lamp dark
  night_on    the lamp in the signal's deep orange, a halo in the haze round it, a trace of it on the steel and on the grass

    python3 tools/room_queue.py add --env LAYERS_DIR=<layers> 2 tower night,night_on out/stages/tower/color.png --res 1600x900 --spp 24
        --noise-threshold 0.03 --deliver 1920x1080

Every light is built white and coloured in MIX; a change there costs no render. The sky is a painting in numpy laid out over the
lens's own rays, so the clouds lie on a flat ceiling and run together toward the horizon.
"""
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402

import setkit as sk  # noqa: E402
import light_layers as ll  # noqa: E402
import girl_room_mats as mt  # noqa: E402
import girl_room_set as gs  # noqa: E402
from girl_room_quilt import _s, fractal, image, noise  # noqa: E402

EXPOSURE = -1.5
EYE, PITCH, YAW, LENS = Vector((0.0, 0.0, 1.10)), 18.9, 7.0, 21.0       # degrees up, degrees to the left
FOOT, HIGH = Vector((0.0, 30.0, 1.45)), 25.4                            # the tower's foot and height (m)
LAMP = FOOT + Vector((0.0, 0.0, HIGH + 0.30))                           # the lamp's middle


def _aim():
    p, y = math.radians(PITCH), math.radians(YAW)
    return EYE + 30.0 * Vector((-math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p)))


_view = dict(loc=tuple(EYE), aim=tuple(_aim()), lens=LENS, focus="fx_head", fstop=1.4)
CAMERAS = {"night": dict(_view, signal=False), "night_on": dict(_view, signal=True)}


def g(colour, gain):
    return tuple(c * gain for c in colour)


MIX = dict(sky=1.0, moon=g((0.42, 0.78, 1.30), 1.0), air=g((0.16, 0.44, 1.10), 1.0), hut=g((1.25, 0.88, 0.50), 1.0),
           valley=g((1.25, 0.92, 0.55), 1.0), valley_cool=g((0.70, 1.0, 1.15), 1.0))
SIGNAL = dict(signal=1.0, trace=1.0, bulb=1.0)
HALO = ((3, 0.35), (10, 0.22), (34, 0.13), (95, 0.085), (230, 0.055))     # the lamp in the haze (px at 1080)
SOURCES = [os.path.join(HERE, f) for f in ("tower.py", "girl_room_quilt.py", "girl_room_mats.py", "girl_room_set.py")]
GROUPS = {}


# ---------------------------------------------------------------- meshes
def mesh(name, verts, faces, m, tone=None, smooth=False):
    """A mesh from arrays (all faces with the same number of corners); `tone`: one number per vertex for its material."""
    v, f = np.asarray(verts, np.float32).reshape(-1, 3), np.asarray(faces, np.int32)
    me = bpy.data.meshes.new(name)
    n, k = f.shape
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", v.ravel())
    me.loops.add(n * k)
    me.loops.foreach_set("vertex_index", f.ravel())
    me.polygons.add(n)
    me.polygons.foreach_set("loop_start", np.arange(0, n * k, k, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.full(n, smooth))
    if tone is not None:
        a = me.attributes.new("tone", "FLOAT", "POINT")
        a.data.foreach_set("value", np.asarray(tone, np.float32))
    me.update(calc_edges=True)
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def rods(name, items, m, k=6):
    """Many straight rods as one mesh: (from, to, radius at from, radius at to)."""
    p, q = (np.array([i[j] for i in items], np.float64) for j in (0, 1))
    r0, r1 = (np.array([i[j] for i in items], np.float64)[:, None, None] for j in (2, 3))
    d = q - p
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    side = np.cross(d, np.where(np.abs(d[:, 2:3]) < 0.9, np.array([[0.0, 0.0, 1.0]]), np.array([[1.0, 0.0, 0.0]])))
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    up = np.cross(d, side)
    a = 2 * np.pi * (np.arange(k) + 0.5) / k
    ring = np.cos(a)[None, :, None] * side[:, None, :] + np.sin(a)[None, :, None] * up[:, None, :]
    v = np.concatenate([p[:, None, :] + ring * r0, q[:, None, :] + ring * r1], axis=1).reshape(-1, 3)
    j, base = np.arange(k), (np.arange(len(items)) * 2 * k)[:, None, None]
    f = (np.stack([j, (j + 1) % k, (j + 1) % k + k, j + k], axis=1)[None] + base).reshape(-1, 4)
    return mesh(name, v, f, m, smooth=k > 6)


def boxes(name, items, m):
    """Many boxes as one mesh: (middle, size, turn about z in degrees, lean in degrees)."""
    c = np.array([(x, y, z) for x in (-0.5, 0.5) for y in (-0.5, 0.5) for z in (-0.5, 0.5)])
    q = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    vs, fs = [], []
    for i, (mid, size, turn, lean) in enumerate(items):
        a, b = math.radians(turn), math.radians(lean)
        p = c * np.array(size)
        p = np.stack([p[:, 0], p[:, 1] * math.cos(b) - p[:, 2] * math.sin(b), p[:, 1] * math.sin(b) + p[:, 2] * math.cos(b)], axis=1)
        p = np.stack([p[:, 0] * math.cos(a) - p[:, 1] * math.sin(a), p[:, 0] * math.sin(a) + p[:, 1] * math.cos(a), p[:, 2]], axis=1)
        vs.append(p + np.array(mid))
        fs.append(q + 8 * i)
    return mesh(name, np.concatenate(vs), np.concatenate(fs), m)


# ---------------------------------------------------------------- materials
def steel(name, base, rust, share, rough=0.5, metal=0.55):
    """Galvanised steel left out for years: a cold mottled zinc, rust that runs down from the joints."""
    m, nt, b = mt._new(name)
    o = mt._obj(nt)
    big = mt._noise(nt, o, 0.9, 4.0, 0.62)
    run = mt._noise(nt, o, 1.0, 4.0, 0.62, mapping=(7.0, 7.0, 0.8))
    k = mt._math(nt, "MULTIPLY", mt._maprange(nt, big, 0.42, 0.66, 0.0, 1.0), mt._maprange(nt, run, 0.40, 0.62, 0.0, share))
    nt.links.new(mt._mix(nt, k, base, rust), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


def grass_blades():
    """Dry grass at the end of a season: straw and dull olive from blade to blade, light coming through it from behind."""
    m = bpy.data.materials.new("hill grass")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_name = "tone"
    col = mt._mix(nt, a.outputs["Fac"], (0.060, 0.066, 0.030), (0.230, 0.180, 0.100))
    df, tl, mix = nt.nodes.new("ShaderNodeBsdfDiffuse"), nt.nodes.new("ShaderNodeBsdfTranslucent"), nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(col, df.inputs["Color"])
    nt.links.new(col, tl.inputs["Color"])
    mix.inputs[0].default_value = 0.45
    nt.links.new(df.outputs[0], mix.inputs[1])
    nt.links.new(tl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def emitter(name, strength, picture=None):
    """White light, or a picture's; it lights nothing by itself (the lamps do that)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    e = nt.nodes.new("ShaderNodeEmission")
    if picture is not None:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image, t.extension = picture, "EXTEND"
        nt.links.new(mt._uv(nt), t.inputs["Vector"])
        nt.links.new(t.outputs["Color"], e.inputs["Color"])
    else:
        a = nt.nodes.new("ShaderNodeAttribute")
        a.attribute_name = "tone"
        nt.links.new(a.outputs["Fac"], e.inputs["Color"])
    e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    return m


# ---------------------------------------------------------------- the sky and the valley
def rays(u, v):
    """The directions through the frame's points u, v (0..1 across, 0..1 up): x east, y away, z up, of length one."""
    p, y = math.radians(PITCH), math.radians(YAW)
    a, b = (u - 0.5) * 36.0 / LENS, (v - 0.5) * 20.25 / LENS
    fwd, up = np.cos(p) - b * np.sin(p), np.sin(p) + b * np.cos(p)
    x, z = a * math.cos(y) - fwd * math.sin(y), up
    q = a * math.sin(y) + fwd * math.cos(y)
    n = np.sqrt(x * x + q * q + z * z)
    return x / n, q / n, z / n


def sky():
    """The painting behind everything, a little larger than the frame: cloud on a ceiling 1 high, the moon somewhere behind it, two far
    ranges, the valley's floor with its mist and the faint breath of light over the town."""
    w, h, over = 1920, 1080, 1.10
    u, v = np.meshgrid(0.5 + ((np.arange(w) + 0.5) / w - 0.5) * over, 0.5 + ((np.arange(h) + 0.5) / h - 0.5) * over)
    x, y, z = rays(u, v)
    el, az = np.degrees(np.arcsin(z)), np.degrees(np.arctan2(x, y))
    far = 1.0 / (np.maximum(z, 0.0) + 0.085)
    cx, cy = x * far + 3.1, y * far + 0.7
    wx, wy = 0.55 * fractal(cx * 0.55, cy * 0.42, 401, 3), 0.55 * fractal(cx * 0.50, cy * 0.45, 402, 3)
    n = fractal(cx * 0.92 + wx, cy * 0.60 + wy, 403, 6, 0.55)
    fine = fractal(cx * 3.4 + wx * 2, cy * 2.3 + wy * 2, 404, 4, 0.6)
    d = np.clip((n + 0.16 * fine + 0.10) / 0.52, 0.0, 1.0)
    d = d * d * (3 - 2 * d)
    ma, me = 5.0, 30.0                                          # where the moon stands behind the cloud
    off = np.hypot((az - ma) * np.cos(np.radians(el)), el - me)
    glow, wide = np.exp(-(off / 9.0) ** 2), np.exp(-(off / 26.0) ** 2)
    thin = np.clip(1.0 - np.abs(d - 0.42) / 0.42, 0.0, 1.0)
    lit = 0.050 + 0.16 * wide + 0.62 * wide * thin * (0.7 + 0.6 * fine) + 0.75 * glow * (0.35 + 0.65 * thin)
    lit = lit * (1.0 - 0.45 * d * (1 - glow))
    a, b, c = (np.array(t, np.float32) for t in ((0.014, 0.046, 0.125), (0.040, 0.085, 0.150), (0.230, 0.400, 0.530)))
    img = a * (1.0 - 0.45 * _s((el - 14) / 34))[..., None] * (1 + 0.9 * wide[..., None])
    cloud = b * 0.55 + c * lit[..., None]
    img = img + (cloud - img) * d[..., None]
    # low over the valley the air is thicker and carries a little of the town
    low = np.exp(-(np.maximum(el, 0) / 5.5) ** 1.3)[..., None]
    img = img * (1 - 0.55 * low) + np.array((0.054, 0.070, 0.088), np.float32) * low * 0.9
    img = img + np.array((0.070, 0.052, 0.034), np.float32) * np.exp(-(np.maximum(el, 0) / 2.4) ** 1.2 - ((az + 24) / 17) ** 2)[..., None]
    for base, amp, seed, col in ((1.55, 1.10, 411, (0.018, 0.040, 0.075)), (0.55, 0.75, 412, (0.009, 0.021, 0.042))):
        crest = base + amp * fractal(az / 9.0, seed * 0.1, seed, 4)
        foot = np.array(col, np.float32) * (1.0 + 0.8 * np.clip((crest - el) / 1.4, 0, 1))[..., None]
        img = img + (foot - img) * _s((crest - el) / 0.10 + 0.5)[..., None]
    floor = np.array((0.0080, 0.0170, 0.0290), np.float32) * (1.0 + 1.6 * np.exp(-((el + 0.6) / 0.9) ** 2) + 0.5 * fractal(az / 3.0, el / 0.35, 413, 3))[..., None]
    img = img + (floor - img) * _s((-0.10 - el) / 0.10 + 0.5)[..., None]
    m = emitter("night sky", 1.0, image("tower_sky", np.maximum(img, 0).astype(np.float32)))
    dist, k = 420.0, over * 0.5
    corners = []
    p, yw = math.radians(PITCH), math.radians(YAW)
    fwd = np.array((-math.sin(yw) * math.cos(p), math.cos(yw) * math.cos(p), math.sin(p)))
    right, up = np.array((math.cos(yw), math.sin(yw), 0.0)), np.array((math.sin(yw) * math.sin(p), -math.cos(yw) * math.sin(p), math.cos(p)))
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        corners.append(np.array(EYE) + dist * (fwd + right * sx * k * 36.0 / LENS + up * sy * k * 20.25 / LENS))
    me_ = bpy.data.meshes.new("tower_sky")
    me_.from_pydata([tuple(c_) for c_ in corners], [], [(0, 1, 2, 3)])
    lay = me_.uv_layers.new(name="UVMap")
    for lo, q in zip(me_.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lay.data[lo.index].uv = q
    me_.materials.append(m)
    ob = bpy.data.objects.new("tower_sky", me_)
    bpy.context.scene.collection.objects.link(ob)
    ob.visible_diffuse = ob.visible_shadow = ob.visible_glossy = False
    return ob


def valley():
    """The lamps of a valley kilometres off: strewn along its roads, thicker toward the town; small discs that face the lens."""
    rng = np.random.default_rng(23)
    out = {}
    for name, count, seed in (("valley", 620, 1), ("valley_cool", 150, 2)):
        rng = np.random.default_rng(23 + seed)
        az = rng.uniform(-50, 36, count * 5)
        el = -0.12 - 5.2 * rng.random(count * 5) ** 2.1
        road = np.abs(fractal(az / 5.0, el / 0.55 + 3, 421, 2))
        town = np.exp(-((az + 25) / 11) ** 2 - ((el + 0.9) / 1.1) ** 2) + 0.55 * np.exp(-((az - 25) / 8) ** 2 - ((el + 1.4) / 0.9) ** 2)
        ok = rng.random(count * 5) < (0.10 + 0.95 * town) * np.exp(-(road / 0.10) ** 2) + 0.030
        az, el = np.radians(az[ok][:count]), np.radians(el[ok][:count])
        n = len(az)
        d = np.stack([np.sin(az) * np.cos(el), np.cos(az) * np.cos(el), np.sin(el)], axis=1)
        right = np.stack([np.cos(az), -np.sin(az), np.zeros(n)], axis=1)
        up = np.cross(right, d)
        far = 300.0
        r = far * np.radians(rng.uniform(0.018, 0.034, n))[:, None, None]
        a = 2 * np.pi * np.arange(6) / 6
        v = np.array(EYE) + d[:, None, :] * far + r * (np.cos(a)[None, :, None] * right[:, None, :] + np.sin(a)[None, :, None] * up[:, None, :])
        f = np.arange(n * 6).reshape(n, 6)
        bright = np.repeat(0.12 + 0.88 * rng.random(n) ** 3.2, 6)
        ob = mesh(name, v, f, emitter(name, 14.0), tone=bright)
        ob.visible_diffuse = ob.visible_shadow = ob.visible_glossy = False
        out[name] = ob
    return out


# ---------------------------------------------------------------- the ground
def ground_z(x, y):
    """A low hill with the tower on its flat top; it falls away to both sides and behind, so the valley shows past it."""
    x, y = np.asarray(x, np.float64), np.asarray(y, np.float64)
    hill = 1.45 * np.exp(-(np.maximum(np.abs(x + 1.5) - 5.0, 0) / 9.5) ** 2 - (np.maximum(np.abs(y - 29.5) - 4.0, 0) / 11.0) ** 2)
    side = -0.0052 * np.maximum(np.abs(x + 1.5) - 9.0, 0) ** 2 * _s((y - 6) / 14)
    behind = -0.012 * np.maximum(y - 36.0, 0) ** 2
    return hill + side + behind + 0.10 * fractal(x / 5.0, y / 5.0, 431, 3)


def ground():
    m, nt, b = mt._new("hill soil")
    o = mt._obj(nt)
    nt.links.new(mt._mix(nt, mt._maprange(nt, mt._noise(nt, o, 1.3, 5.0, 0.65), 0.35, 0.7, 0.0, 1.0), (0.020, 0.018, 0.012), (0.055, 0.046, 0.028)), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    b.inputs["Specular IOR Level"].default_value = 0.1
    nx, ny = 150, 110
    xs, ys = np.linspace(-46, 40, nx), np.linspace(-2, 62, ny)
    x, y = np.meshgrid(xs, ys)
    v = np.stack([x, y, ground_z(x, y)], axis=2)
    i = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None, :]).ravel()
    return mesh("hill", v, np.stack([i, i + 1, i + nx + 1, i + nx], axis=1), m, smooth=True)


def grass(m):
    """Blades by the ten thousand, thicker in tufts, all bent one way by the wind, which lies on them in gusts."""
    rng = np.random.default_rng(31)
    parts = []
    for name, count, (y0, y1), wide, (h0, h1), half in (("near", 15000, (1.5, 9.0), 1.05, (0.34, 0.80), 0.0030), ("mid", 30000, (9.0, 22.0), 1.0, (0.36, 0.78), 0.0052),
                                                       ("crest", 46000, (22.0, 41.0), 0.98, (0.38, 0.86), 0.0085)):
        y = y0 + (y1 - y0) * rng.random(count * 3) ** 0.9
        x = -math.tan(math.radians(YAW)) * y + (rng.random(count * 3) * 2 - 1) * (y * 0.90 + 1.0) * wide
        tuft = 0.5 + 0.5 * fractal(x / 0.9, y / 0.9, 432, 3)
        bare = np.minimum(np.hypot((x - FOOT.x) / 3.0, (y - FOOT.y) / 3.0), np.hypot((x + 5.0) / 2.6, (y - 27.0) / 2.6))       # trodden round the steel and the hut
        ok = (rng.random(count * 3) < 0.10 + 1.25 * np.clip(tuft - 0.22, 0, 1)) & (rng.random(count * 3) < 0.12 + _s((bare - 0.8) / 0.6))
        x, y = x[ok][:count], y[ok][:count]
        n = len(x)
        h = rng.uniform(h0, h1, n) * (0.70 + 0.55 * (0.5 + 0.5 * fractal(x / 2.2, y / 2.2, 433, 2)))
        gust = 0.75 + 0.45 * noise(x / 3.6, y / 3.6, 434) + rng.normal(0, 0.16, n)
        a = math.radians(-12) + 0.45 * noise(x / 2.8, y / 2.8, 435) + rng.normal(0, 0.35, n)          # the wind goes to the right and a little away
        lean = np.stack([np.cos(a), np.sin(-a), np.zeros(n)], axis=1)
        turn = rng.uniform(0, np.pi, n)
        flat = np.stack([np.cos(turn), np.sin(turn), np.zeros(n)], axis=1)
        root = np.stack([x, y, ground_z(x, y) - 0.02], axis=1)
        t = np.linspace(0, 1, 5)
        rows = []
        for k, s in enumerate(t):
            bend = np.clip(gust, 0.1, 1.6) * 1.05 * s ** 1.5                      # its angle from the upright
            c = root + (h * (s - 0.10 * s ** 3))[:, None] * (np.cos(np.minimum(bend * 0.72, 1.45))[:, None] * np.array((0, 0, 1.0)) + np.sin(np.minimum(bend * 0.72, 1.45))[:, None] * lean)
            r = half * (1.0 - s ** 2.2) + 0.0003
            rows += [c - flat * r, c + flat * r]
        v = np.stack(rows, axis=1).reshape(-1, 3)
        q = np.array([(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(t) - 1)])
        f = (q[None] + (np.arange(n) * 2 * len(t))[:, None, None]).reshape(-1, 4)
        tone = np.clip(0.42 + 0.30 * fractal(x / 1.6, y / 1.6, 436, 2) + rng.normal(0, 0.20, n), 0, 1)
        tone = (np.repeat(tone, 2 * len(t)).reshape(n, -1) * np.repeat(0.55 + 0.45 * t, 2)[None, :]).ravel()
        parts.append(mesh(f"grass_{name}", v, f, m, tone=tone))
    return parts


# ---------------------------------------------------------------- the tower
def half_width(z):
    """Half the tower's width at a height: straight walls that close in, then a narrow upright head."""
    return 1.72 + (0.52 - 1.72) * min(z / 17.5, 1.0)


def tower(m_steel, m_rust, m_panel, m_black):
    f = np.array(FOOT)

    def leg(i, z):
        w = half_width(z)
        a = math.radians(14.0)                                  # it does not stand square to the lens
        x, y = ((-w, -w), (w, -w), (w, w), (-w, w))[i % 4]
        return f + np.array((x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z))
    zs, z = [0.0], 0.0
    while z < HIGH - 1.3:
        z += max(0.95, 1.28 * half_width(z) + 0.35)
        zs.append(min(z, HIGH - 0.6))
    main, thin = [], []
    for a, b in zip(zs[:-1], zs[1:]):
        r = 0.085 - 0.040 * a / HIGH
        for i in range(4):
            main.append((leg(i, a), leg(i, b), r, r - 0.002))
            main.append((leg(i, a) - (0, 0, 0.05), leg(i, a) + (0, 0, 0.05), r * 1.55, r * 1.55))         # the flange of its joint
            thin.append((leg(i, b), leg(i + 1, b), 0.034, 0.034))
            thin.append((leg(i, a), leg(i + 1, b), 0.029, 0.029))
            thin.append((leg(i + 1, a), leg(i, b), 0.029, 0.029))
            if b - a > 1.7:                                     # low down the long braces are held in their middle
                mid = (leg(i, a) + leg(i + 1, a) + leg(i, b) + leg(i + 1, b)) / 4
                thin += [(mid, (leg(i, a) + leg(i, b)) / 2, 0.020, 0.020), (mid, (leg(i + 1, a) + leg(i + 1, b)) / 2, 0.020, 0.020)]
    main.append((f + (0, 0, HIGH - 0.6), f + (0, 0, HIGH + 0.02), 0.045, 0.035))
    rod_ = f + np.array((0.32, 0.12, 0))
    thin += [(rod_ + (0, 0, HIGH - 0.6), rod_ + (0, 0, HIGH + 2.1), 0.020, 0.006), (f + (0, 0, HIGH - 0.45), rod_ + (0, 0, HIGH - 0.45), 0.018, 0.018)]
    # a ladder inside one wall, and the ladder of cables beside it
    for s in (-0.19, 0.19):
        for a, b in zip(zs[:-1], zs[1:]):
            p, q = (leg(0, a) + leg(1, a)) / 2, (leg(0, b) + leg(1, b)) / 2
            thin.append((p + (s + 0.42 * half_width(a) / 1.72, 0.10, 0), q + (s + 0.42 * half_width(b) / 1.72, 0.10, 0), 0.016, 0.016))
    for k in range(int(HIGH / 0.36)):
        z = 0.3 + k * 0.36
        p = (leg(0, z) + leg(1, z)) / 2 + np.array((0.42 * half_width(z) / 1.72, 0.10, 0))
        thin.append((p - (0.19, 0, 0), p + (0.19, 0, 0), 0.010, 0.010))
    rods("tower_legs", main, m_steel, k=10)
    rods("tower_braces", thin, m_rust, k=5)
    cables = []
    rng = np.random.default_rng(12)
    for c in range(11):
        off = -0.34 + 0.045 * c
        z = np.linspace(0.7, HIGH - 2.6 - 0.45 * (c % 5), 26)
        pts = [(leg(0, h) + leg(1, h)) / 2 + np.array((off * (0.45 + 0.55 * half_width(h) / 1.72) - 0.10, 0.12 + 0.012 * math.sin(h * 2.1 + c), h - leg(0, h)[2] + f[2])) for h in z]
        cables += [(a, b, 0.017, 0.017) for a, b in zip(pts[:-1], pts[1:])]
    # the head: two triangular frames, three poles a side with panels, the boxes behind them, loops of cable
    frame, panels, radios = [], [], []
    for lvl, (z, wide, tall, n, twist) in enumerate(((HIGH - 1.75, 1.95, 2.15, 3, 0.0), (HIGH - 5.30, 1.70, 1.75, 3, 17.0))):
        for s in range(3):
            a = math.radians(-78 + 120 * s + twist)
            out, along = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
            c = f + np.array((0, 0, z))
            arm = 0.62 + 0.52
            for dz in (-0.55, 0.55):
                frame.append((c + out * arm - along * wide * 0.92 + (0, 0, dz), c + out * arm + along * wide * 0.92 + (0, 0, dz), 0.034, 0.034))
                frame += [(c + (0, 0, dz) + along * k, c + out * arm + along * k * 1.8 + (0, 0, dz), 0.030, 0.030) for k in (-0.42, 0.42)]
            for k in range(n):
                t = (k - (n - 1) / 2) * wide * 0.80
                p = c + out * (arm + 0.05) + along * t
                h = tall * (1.0 if (k + s + lvl) % 3 else 0.70)
                frame.append((p + (0, 0, -1.05), p + (0, 0, 1.10), 0.030, 0.030))
                panels.append((p + out * 0.20 + (0, 0, 0.05 * k), (0.33 if (k + s) % 2 else 0.27, 0.13, h), math.degrees(a) - 90, -3.0))
                if (k + 2 * s + lvl) % 4:
                    radios.append((p - out * 0.17 + (0, 0, -0.35 + 0.12 * k), (0.30, 0.15, 0.44), math.degrees(a) - 90, 0.0))
                q0, q1, q2 = p + out * 0.17 + (0, 0, -h / 2), p + out * 0.02 + along * 0.05 + (0, 0, -h / 2 - 0.26), p - out * 0.18 + (0, 0, -0.62 + 0.12 * k)
                q3 = c + along * t * 0.12 + (0, 0, -0.95 - 0.10 * k)
                for j in range(8):
                    def bez(u):
                        return (1 - u) ** 3 * q0 + 3 * (1 - u) ** 2 * u * q1 + 3 * (1 - u) * u * u * (q2 - (0, 0, 0.30)) + u ** 3 * q3
                    cables.append((bez(j / 8), bez((j + 1) / 8), 0.011, 0.011))
    rods("tower_frames", frame, m_steel, k=8)
    boxes("tower_panels", panels, m_panel)
    boxes("tower_radios", radios, m_panel)
    rods("tower_cables", cables, m_black, k=5)
    # two drums on the legs, lower down
    for i, (z, r, a, lg) in enumerate(((15.4, 0.62, -118.0, 0), (12.6, 0.42, -40.0, 1), (17.6, 0.34, -95.0, 0))):
        d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0.03)).normalized()
        c = Vector(leg(lg, z)) + d * (0.42 + r * 0.35)
        rot = d.to_track_quat("Z", "Y").to_euler()
        gs.cyl(f"tower_drum{i}", r, r * 0.55, tuple(c), m_panel, rot=rot, verts=48, bevel=0.02)
        gs.cyl(f"tower_drumback{i}", r * 0.45, r * 0.5, tuple(c - d * r * 0.45), m_steel, rot=rot, verts=24)
        rods(f"tower_drumarm{i}", [(np.array(c - d * r * 0.6), leg(lg, z + dz), 0.030, 0.030) for dz in (-0.25, 0.25)], m_steel)
    # the lamp on the top: a caged glass on its box
    boxes("tower_lampbox", [((*LAMP.xy, LAMP.z - 0.235), (0.20, 0.20, 0.16), 14.0, 0.0)], m_steel)
    glass = mt.plastic("signal glass", (0.055, 0.020, 0.010), rough=0.15, spec=0.6)
    gs.lathe("signal_glass", [(0.0, -0.15), (0.105, -0.15), (0.115, -0.10), (0.115, 0.06), (0.080, 0.135), (0.0, 0.16)], tuple(LAMP), glass, segs=32, smooth_angle=50)
    bars = [(np.array(LAMP) + (0.128 * math.cos(a), 0.128 * math.sin(a), -0.16), np.array(LAMP) + (0.128 * math.cos(a), 0.128 * math.sin(a), 0.17), 0.006, 0.006) for a in np.arange(6) * math.pi / 3]
    rods("signal_cage", bars, m_steel)


def hut(m_steel, m_black):
    """A small equipment hut: ribbed sheet, a flat roof with a lip, a steel door under one dim lamp, an air unit on its side."""
    m, nt, b = mt._new("hut sheet")
    f = mt._math
    o = mt._obj(nt)
    x, y, z = mt._xyz(nt, o)
    stain = f(nt, "MULTIPLY", mt._maprange(nt, z, 0.0, 0.9, 1.0, 0.0), mt._maprange(nt, mt._noise(nt, o, 1.0, 4.0, 0.6, mapping=(3.0, 3.0, 0.7)), 0.35, 0.65, 0.2, 1.0))
    nt.links.new(mt._mix(nt, stain, (0.150, 0.165, 0.145), (0.070, 0.048, 0.030)), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.6
    rib = f(nt, "SINE", f(nt, "MULTIPLY", f(nt, "ADD", x, y), 34.0))
    mt._bump(nt, b, rib, 0.7, 0.012)
    door = mt.plastic("hut door", (0.075, 0.090, 0.085), rough=0.5)
    c = Vector((-5.0, 27.0, 0.0))
    c.z = float(ground_z(c.x, c.y)) - 0.05
    h = gs.holder("hut", tuple(c), 9.0)
    w, d, t = 2.7, 2.2, 2.45
    parts = [boxes("hut_body", [((0, 0, t / 2 + 0.16), (w, d, t), 0, 0)], m), boxes("hut_base", [((0, 0, 0.0), (w + 0.25, d + 0.25, 0.42), 0, 0)], mt.plastic("hut base", (0.120, 0.110, 0.095), rough=0.9)),
             boxes("hut_roof", [((0, 0, t + 0.20), (w + 0.22, d + 0.22, 0.09), 0, 0)], m_steel),
             boxes("hut_door", [((0.42, -d / 2 - 0.015, 1.18), (0.92, 0.05, 2.0), 0, 0), ((0.08, -d / 2 - 0.06, 1.12), (0.03, 0.05, 0.16), 0, 0)], door),
             boxes("hut_air", [((-w / 2 - 0.20, 0.2, 1.35), (0.40, 0.95, 0.95), 0, 0)] + [((-w / 2 - 0.41, 0.2, 0.98 + 0.11 * k), (0.03, 0.85, 0.05), 0, 0) for k in range(8)], m_steel),
             boxes("hut_lampbox", [((0.42, -d / 2 - 0.09, 2.36), (0.24, 0.14, 0.10), 0, 0)], m_black)]
    bulb = boxes("hut_bulb", [((0.42, -d / 2 - 0.10, 2.295), (0.18, 0.10, 0.03), 0, 0)], emitter("hut bulb", 10.0))
    a = bulb.data.attributes.new("tone", "FLOAT", "POINT")
    a.data.foreach_set("value", np.ones(8, np.float32))
    for p in parts + [bulb]:
        p.parent = h
    bpy.context.view_layer.update()
    lamp = light("hut_lamp", "SPOT", h.matrix_world @ Vector((0.42, -d / 2 - 0.12, 2.27)), h.matrix_world @ Vector((0.42, -d / 2 - 0.42, 0.0)), 60.0, spot=(150.0, 0.8), soft=0.06)
    # the cable bridge from the hut to the steel
    y0, z0 = c.y + 0.5, c.z + 2.5
    tray = [((c.x + 1.2, y0 + s, z0), (FOOT.x - 0.6, FOOT.y - 0.9 + s, z0 + 0.05), 0.028, 0.028) for s in (-0.20, 0.20)]
    tray += [((c.x + 1.2 + (FOOT.x - 1.8 - c.x) * k / 9, y0 - 0.2 + (FOOT.y - 0.9 - y0) * k / 9, z0), (c.x + 1.2 + (FOOT.x - 1.8 - c.x) * k / 9, y0 + 0.2 + (FOOT.y - 0.9 - y0) * k / 9, z0), 0.014, 0.014) for k in range(10)]
    tray.append(((c.x + 3.0, (y0 + FOOT.y - 0.9) / 2, float(ground_z(c.x + 3.0, y0 + 1))), (c.x + 3.0, (y0 + FOOT.y - 0.9) / 2, z0), 0.036, 0.036))
    rods("hut_tray", tray, m_steel, k=6)
    rods("hut_cables", [((c.x + 1.2, y0 - 0.15 + 0.045 * k, z0 + 0.04), (FOOT.x - 0.5, FOOT.y - 1.05 + 0.045 * k, z0 + 0.09), 0.018, 0.018) for k in range(8)], m_black, k=5)
    return [bulb, lamp]


def fence(m_wire):
    """An old pasture fence right before the lens, so near that it is only soft lines and one post."""
    wood, nt, b = mt._new("fence post")
    o = mt._obj(nt)
    grain = mt._noise(nt, o, 1.0, 5.0, 0.6, mapping=(26.0, 26.0, 1.6))
    nt.links.new(mt._mix(nt, mt._maprange(nt, grain, 0.35, 0.65, 0.0, 1.0), (0.030, 0.024, 0.018), (0.100, 0.082, 0.062)), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    a, e = np.array((-2.30, 0.62)), np.array((4.3, 3.65))
    posts = (0.175, 0.62, 1.05)
    wires, items = [], []
    for k, t in enumerate(posts):
        p = a + (e - a) * t
        z = float(ground_z(*p))
        items.append(((p[0], p[1], z - 0.1), (p[0] + 0.02 * (1 - k), p[1] + 0.015, z + 1.30 - 0.04 * k), 0.052, 0.046))
    rods("fence_posts", items, wood, k=14)
    ends = (-0.06,) + posts + (1.4,)
    for j, high in enumerate((0.30, 0.56, 0.82, 1.06, 1.21)):
        for t0, t1 in zip(ends[:-1], ends[1:]):
            p, q = a + (e - a) * t0, a + (e - a) * t1
            sag = 0.030 + 0.018 * ((j * 7 + int(t0 * 10)) % 4)
            pts = []
            for i in range(15):
                s = i / 14
                xy = p + (q - p) * s
                pts.append((xy[0], xy[1] - 0.05, float(ground_z(*p)) * (1 - s) + float(ground_z(*q)) * s + high - sag * 4 * s * (1 - s)))
            wires += [(m_, n_, 0.0021, 0.0021) for m_, n_ in zip(pts[:-1], pts[1:])]
            for i in range(int(np.hypot(*(q - p)) / 0.14)):     # the barbs
                s = (i + 0.5) * 0.14 / np.hypot(*(q - p))
                xy = p + (q - p) * s
                c = np.array((xy[0], xy[1] - 0.05, float(ground_z(*p)) * (1 - s) + float(ground_z(*q)) * s + high - sag * 4 * s * (1 - s)))
                v = np.array((math.sin(i * 2.3), 0.5, math.cos(i * 2.3))) * 0.016
                wires.append((c - v, c + v, 0.0012, 0.0012))
    rods("fence_wires", wires, m_wire, k=5)


# ---------------------------------------------------------------- the light
def light(name, kind, loc, aim, energy, size=None, spot=None, soft=None):
    li = bpy.data.lights.new(name, kind)
    li.energy, li.color = energy, (1.0, 1.0, 1.0)
    if kind == "AREA":
        li.shape, li.size, li.size_y = "RECTANGLE", *size
    if kind == "SPOT":
        li.spot_size, li.spot_blend = math.radians(spot[0]), spot[1]
    if kind == "SUN":
        li.angle = math.radians(soft)
    elif soft is not None:
        li.shadow_soft_size = soft
    ob = bpy.data.objects.new(name, li)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    ob.visible_camera = False
    return ob


def build(cast=True):
    t0 = time.time()
    GROUPS.clear()
    st_, rust, panel, black = (steel("tower steel", (0.200, 0.235, 0.255), (0.120, 0.050, 0.026), 0.8), steel("tower braces", (0.160, 0.190, 0.205), (0.135, 0.056, 0.028), 1.0),
                               steel("tower panels", (0.300, 0.310, 0.290), (0.120, 0.092, 0.066), 0.6, rough=0.6, metal=0.0), mt.plastic("tower cable", (0.010, 0.010, 0.012), rough=0.6))
    back, lamps = sky(), valley()
    ground()
    blades = grass(grass_blades())
    tower(st_, rust, panel, black)
    by_hut = hut(st_, black)
    fence(steel("fence wire", (0.090, 0.095, 0.100), (0.080, 0.040, 0.022), 1.0, metal=0.3))
    t = Vector(FOOT)
    moon = light("moon", "SUN", t + Vector((16, 26, 26)), t + Vector((0, 0, 6)), 1.0, soft=2.5)              # behind and to the right: an edge on the steel, light through the grass
    air = light("air", "AREA", (-14, 2, 34), (0, 26, 6), 5200.0, size=(34, 34))                              # what the whole sky gives
    signal = light("signal_lamp", "POINT", LAMP, t, 320.0, soft=0.12)
    trace = light("signal_trace", "SPOT", LAMP + Vector((0, -0.4, 0.2)), (0, 26, 0), 26000.0, spot=(118.0, 1.0), soft=0.5)
    bulb = gs.sk.sphere("signal_bulb", 0.118, tuple(LAMP), emitter("signal bulb", 12.0), segs=24)
    n = len(bulb.data.vertices)
    bulb.data.attributes.new("tone", "FLOAT", "POINT").data.foreach_set("value", np.ones(n, np.float32))
    bulb.visible_diffuse = bulb.visible_shadow = False
    # the steel takes the lamp itself; the grass, the hut and the fence take the wide faint one under it
    low = bpy.data.collections.new("trace_receivers")
    for ob in bpy.data.objects:
        if ob.name in ("hill", "hut_body", "hut_roof", "hut_door", "hut_base", "fence_posts", "fence_wires") or ob in blades:
            low.objects.link(ob)
    trace.light_linking.receiver_collection = low
    for nm in ("signal_glass", "signal_cage", "tower_lampbox"):         # its own housing does not stand in its light
        bpy.data.objects[nm].visible_shadow = False
    GROUPS.update(sky=[back], moon=[moon], air=[air], hut=by_hut, valley=[lamps["valley"]], valley_cool=[lamps["valley_cool"]], signal=[signal], trace=[trace], bulb=[bulb])
    vl = bpy.context.view_layer
    for k in list(vl.lightgroups):
        vl.lightgroups.remove(k)
    for k, obs in GROUPS.items():
        ll.group(k, *obs)
    e = bpy.data.objects.new("fx_head", None)
    bpy.context.scene.collection.objects.link(e)
    e.location = FOOT + Vector((0, 0, HIGH * 0.72))
    vl.update()
    install_hook()
    print(f"TOWER build {time.time() - t0:.1f} s, layers {ll.groups()}, nobody in it ({cast})", flush=True)


# ---------------------------------------------------------------- the picture
def _render(out, samples=64, res=(1920, 1080), exposure=EXPOSURE, world=0.0, noise_threshold=0.03):
    sc = bpy.context.scene
    if sc.world is None:
        sc.world = bpy.data.worlds.new("world")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = world
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    cy.device, cy.samples, cy.seed = "CPU", samples, 11
    cy.use_adaptive_sampling, cy.adaptive_threshold, cy.use_denoising = True, noise_threshold, False
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces = 4, 2, 2
    cy.transmission_bounces, cy.transparent_max_bounces, cy.volume_bounces = 2, 4, 0
    cy.sample_clamp_indirect, cy.blur_glossy = 3.0, 0.6
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform, sc.view_settings.exposure = "AgX", exposure
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = out
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDER {res[0]}x{res[1]} {samples} samples: {time.time() - t0:.1f} s", flush=True)


def develop(layers, on, path, exposure=EXPOSURE):
    """Write the raw PNG of one state: the cold picture through AgX, the lamp's light laid over it with its halo."""
    lin = sum(layers[n] * np.asarray(k, np.float32) for n, k in MIX.items())
    soft = ((4, 0.07), (16, 0.06), (70, 0.06))
    lin = lin + ll.bloom(lin, soft) - lin * sum(w for _, w in soft)
    d = ll.view(lin, exposure)
    if on:
        s = sum(layers[n].mean(axis=2) * k for n, k in SIGNAL.items()) * 2.0 ** exposure
        d = ll.lay_signal(d, s + ll.bloom(np.minimum(s, 3.0), HALO))
    ll.write_png(path, d)
    lum = (np.clip(d, 0, 1) * 255.0) @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    print(f"TOWER developed {os.path.basename(path)}: raw luma mean {lum.mean():.1f}, p90 {np.percentile(lum, 90):.0f}, p99 {np.percentile(lum, 99):.0f}", flush=True)
    return d


def install_hook():
    orig = getattr(sk.render, "_orig", sk.render)

    def render(out, samples=64, res=(1920, 1080), exposure=EXPOSURE, noise_threshold=None, **kw):
        noise_ = (0.015 if res[0] >= 1280 else 0.03) if noise_threshold is None else noise_threshold
        cam = bpy.context.scene.camera
        cam.data.clip_start, cam.data.clip_end = 0.05, 1200.0
        layers = ll.plate(f"tower_{res[0]}", SOURCES, lambda: ll.render_layers(_render, samples, res, exposure=exposure, noise_threshold=noise_), samples, tuple(res), noise_)
        develop(layers, CAMERAS[cam.get("stage_camera") or "night"]["signal"], out, exposure)
    render._orig = orig
    sk.render = render


def frame_metadata(name, scene, resolution):
    p = world_to_camera_view(scene, scene.camera, LAMP)
    return {**sk.plate_optics(name, scene, resolution), "hold_px": [round(p.x * resolution[0], 1), round((1 - p.y) * resolution[1], 1)], "hold_m": round(p.z, 3),
            "use": "hold on the lamp (hold_px); night and night_on are one render"}
