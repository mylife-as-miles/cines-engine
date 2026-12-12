#!/usr/bin/env python3
"""Crownfall: King of Kings, RUN:TIME cut. The 3D previs: gray-box scenes, one per shot, rendered with
Blender's Workbench engine from Python (no GPU, no Blender UI).

How to rebuild (about 15 minutes for the 16 shots on four cores, then 3 minutes to assemble):

    python3 -m venv /path/venv-bpy && /path/venv-bpy/bin/pip install bpy numpy pillow
    apt-get install -y libegl1 libgl1-mesa-dri libgles2        # software OpenGL for Workbench
    PY=/path/venv-bpy/bin/python
    $PY tools/previs/previs.py --shot B1-1                      # one shot -> out/previs/frames/B1-1/0000.jpg ...
    $PY tools/previs/previs.py --shot B1-1 --sheet              # only its first, middle and last frame
    printf '%s\n' B1-1 B1-2 B1-3 B1-4 B1-5 B1-6 B1-7 B1-8 B2-1 B2-2 B2-3 B2-4 B2-5 B2-6 B2-7 B2-8 \
        | xargs -P 3 -I{} $PY tools/previs/previs.py --shot {}  # every shot, three at a time
    python3 tools/previs/check_sheet.py                         # first / middle / last frame of every shot -> out/previs/check_B?.jpg
    python3 tools/previs/assemble.py                            # previs, storyboard, sheet, final check sheets -> out/previs/
    rm -r out/previs/frames                                     # the frames are only needed until the films are made

Every shot is a function that builds its own small scene at real scale (metres, Z up, the city to the
north along +Y) and returns update(t), which places everything for shot time t. Nothing is keyframed
and nothing is random without a seed, so a frame depends only on (shot, t). Lenses, camera places,
moves and inner timings follow the shot-by-shot breakdowns in prompts/B1_the-war.md and
prompts/B2_the-fleet.md; shots.py holds the table. Workbench draws flat object colours with studio
light; the sky, the moon and horizon haze are painted behind and over each frame here with PIL.
The armies and the ships' hulls cast no shadows: in software OpenGL their shadow volumes cost five to
eight seconds a frame. Light (the ward's shaft) is an object colour far above 1, since Workbench has no emission.

The world: the city's centre at (0, 2400), ten terraces of 55 m, the Crown a ring on the summit;
the great stair on the axis x = 0 down to the arch at y = 1425; the gate towers at y = 1100; the
battle line through (0, 300) on a diagonal; Cael's army in blocks about the lane at y = -1000.
"""
import argparse
import math
import os
import sys

import bpy  # noqa: I001  (bpy first: it provides bmesh and mathutils)
import bmesh
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shots import FPS, H, SHOTS, W  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R = math.radians

NIGHT = dict(ground="#2a373e", stone="#52646c", stone2="#42535b", black="#07090a", robe="#a6a99e",
             green="#2f7a60", red="#a3251a", fire="#ff8a22", fire2="#ffc45a", smoke="#526B7D",
             wsmoke="#c4ccd0", ship="#3a4044", silver="#aeb6ba", skin="#6f5e50", dark="#14181b",
             bandage="#2a2523", glove="#2c3136", sky_top="#04070a", sky_hor="#1b2932", pave="#3f4f57")
DAWN = dict(ground="#b7a991", stone="#B6A58A", stone2="#9d8e76", black="#1c1c18", robe="#cdbd9f",
            green="#2A7A50", red="#a3251a", fire="#ff8a22", fire2="#ffc45a", smoke="#8c9291",
            wsmoke="#e8e8e2", ship="#565b5e", silver="#d6dadc", skin="#a07f60", dark="#2a2824",
            bandage="#221b18", glove="#2b2a27", sky_top="#75888e", sky_hor="#d5cdba", pave="#c4b79f",
            light="#f1f4f2")


def hx(h, a=1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def mix(c1, c2, f, a=None):
    c = tuple(c1[i] + (c2[i] - c1[i]) * f for i in range(3))
    return c + ((c1[3] if a is None else a),)


def smooth(a, b, x):
    x = np.clip((x - a) / (b - a), 0.0, 1.0)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- scene and primitives
SC = None
_M = {}


def new_scene(night=True):
    global SC
    bpy.ops.wm.read_factory_settings(use_empty=True)
    SC = bpy.context.scene
    r = SC.render
    r.engine = "BLENDER_WORKBENCH"
    r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
    r.film_transparent = True
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGBA"
    r.image_settings.compression = 10
    SC.view_settings.view_transform = "Standard"
    SC.display.render_aa = "5"
    sh = SC.display.shading
    sh.light = "STUDIO"
    sh.color_type = "OBJECT"
    sh.show_specular_highlight = False
    sh.studiolight_intensity = 1.45 if night else 1.8
    sh.use_world_space_lighting = True
    sh.show_shadows = True
    sh.shadow_intensity = 0.55
    sh.show_cavity = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    SC.collection.objects.link(cam)
    SC.camera = cam
    cam.data.sensor_width = 36.0
    cam.data.clip_start, cam.data.clip_end = 0.5, 60000.0
    return cam


def _link(ob, col, parent, shadow):
    SC.collection.objects.link(ob)
    ob.color = col
    ob.display.show_shadows = shadow
    if parent is not None:
        ob.parent = parent
    return ob


def _mesh(kind):
    if kind in _M:
        return _M[kind]
    bm = bmesh.new()
    if kind == "cube":
        bmesh.ops.create_cube(bm, size=1.0)
    elif kind == "sphere":
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0)
    elif kind == "cyl":
        bmesh.ops.create_cone(bm, cap_ends=True, segments=28, radius1=1.0, radius2=1.0, depth=1.0)
    elif kind == "cone":
        bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=1.0, radius2=0.0, depth=1.0)
    if kind != "cube":
        for f in bm.faces:
            f.smooth = True
    me = bpy.data.meshes.new(kind)
    bm.to_mesh(me)
    bm.free()
    _M[kind] = me
    return me


def empty(name, loc=(0, 0, 0), parent=None):
    ob = bpy.data.objects.new(name, None)
    SC.collection.objects.link(ob)
    ob.location = loc
    if parent is not None:
        ob.parent = parent
    return ob


def box(name, size, loc, col, rot=(0, 0, 0), parent=None, shadow=True):
    ob = bpy.data.objects.new(name, _mesh("cube"))
    ob.scale, ob.location, ob.rotation_euler = size, loc, rot
    return _link(ob, col, parent, shadow)


def sphere(name, r, loc, col, parent=None, shadow=False):
    ob = bpy.data.objects.new(name, _mesh("sphere"))
    ob.scale = (r, r, r) if np.isscalar(r) else r
    ob.location = loc
    return _link(ob, col, parent, shadow)


def cyl(name, r, h, loc, col, rot=(0, 0, 0), parent=None, shadow=False, kind="cyl"):
    ob = bpy.data.objects.new(name, _mesh(kind))
    ob.scale, ob.location, ob.rotation_euler = (r, r, h), loc, rot
    return _link(ob, col, parent, shadow)


def torus(name, major, minor, loc, col, rot=(0, 0, 0), parent=None, shadow=False):
    key = ("torus", round(minor / major, 4))
    if key not in _M:
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=minor / major, major_segments=48,
                                         minor_segments=10)
        t = bpy.context.object
        for p in t.data.polygons:
            p.use_smooth = True
        _M[key] = t.data
        bpy.data.objects.remove(t)
    ob = bpy.data.objects.new(name, _M[key])
    ob.scale, ob.location, ob.rotation_euler = (major, major, major), loc, rot
    return _link(ob, col, parent, shadow)


CORN = np.array([[-.5, -.5, 0], [.5, -.5, 0], [.5, .5, 0], [-.5, .5, 0],
                 [-.5, -.5, 1], [.5, -.5, 1], [.5, .5, 1], [-.5, .5, 1]], dtype=np.float32)
FACES = np.array([[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [3, 2, 1, 0]])


class Boxes:
    """Many boxes as one mesh (an army, ports, banners). centres are the boxes' feet; sizes (N,3) or (3,)."""

    def __init__(self, name, centres, sizes, col, shadow=False):
        centres = np.asarray(centres, dtype=np.float32).reshape(-1, 3)
        self.n = n = len(centres)
        self.sizes = np.broadcast_to(np.asarray(sizes, dtype=np.float32), (n, 3)).copy()
        idx = (np.arange(n)[:, None, None] * 8 + FACES[None]).reshape(-1)
        me = bpy.data.meshes.new(name)
        me.vertices.add(n * 8)
        me.loops.add(len(idx))
        me.polygons.add(n * 6)
        me.loops.foreach_set("vertex_index", idx)
        me.polygons.foreach_set("loop_start", np.arange(0, len(idx), 4))
        try:
            me.polygons.foreach_set("loop_total", np.full(n * 6, 4))
        except Exception:
            pass
        self.me = me
        self.set(centres)
        me.update(calc_edges=True)
        self.ob = bpy.data.objects.new(name, me)
        _link(self.ob, col, None, shadow)

    def set(self, centres, sizes=None):
        s = self.sizes if sizes is None else np.broadcast_to(np.asarray(sizes, dtype=np.float32), (self.n, 3))
        co = np.asarray(centres, dtype=np.float32)[:, None, :] + CORN[None] * s[:, None, :]
        self.me.vertices.foreach_set("co", co.reshape(-1))
        self.me.update()


def aim(cam, pos, heading, pitch, lens=None, roll=0.0):
    """heading in degrees clockwise from north (+Y); pitch in degrees up from level."""
    cam.location = pos
    h, p = R(heading), R(pitch)
    d = Vector((math.sin(h) * math.cos(p), math.cos(h) * math.cos(p), math.sin(p)))
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if roll:
        cam.rotation_euler.rotate_axis("Z", R(roll))
    if lens:
        cam.data.lens = lens


def sun(heading, az_rel, elev):
    """Shadow light, az_rel degrees from the camera's heading (negative is frame left)."""
    a, e = R(heading + az_rel), R(elev)
    L = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    SC.display.light_direction = (L.x, L.z, -L.y)     # Workbench's own axes: (x, z, -y) of the world vector (measured)
    return L


def project(cam, p):
    from bpy_extras.object_utils import world_to_camera_view
    v = world_to_camera_view(SC, cam, Vector(p))
    return v.x * W, (1 - v.y) * H, v.z


# ---------------------------------------------------------------- sky, painted behind each frame
def cam_pitch_vfov(cam):
    f = cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
    pitch = math.degrees(math.asin(max(-1, min(1, f.z))))
    vfov = math.degrees(2 * math.atan((36.0 / (W / H)) / 2 / cam.data.lens))
    return pitch, vfov


def make_sky(cam, P, night, lift=0.0):
    pitch, vfov = cam_pitch_vfov(cam)
    rows = np.arange(H, dtype=np.float32)
    elev = pitch + (0.5 - (rows + 0.5) / H) * vfov
    k = np.clip(elev / 38.0, 0, 1) ** 0.65
    top, hor = np.array(hx(P["sky_top"])[:3]), np.array(hx(P["sky_hor"])[:3])
    if lift:
        hor = hor + (np.array(hx("#42586a")[:3]) - hor) * lift
    img = hor[None, :] + (top - hor)[None, :] * k[:, None]
    img = np.repeat(img[:, None, :], W, axis=1)
    if not night:   # the low sun at frame left: a warm wash low on the left
        x = np.linspace(0, 1, W, dtype=np.float32)[None, :]
        g = ((1 - x) ** 2.2) * np.exp(-(np.clip(elev, 0, 90)[:, None] / 14.0) ** 2) * 0.55
        warm = np.array(hx("#f0d2a8")[:3])
        img = img + (warm[None, None, :] - img) * g[:, :, None]
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGB").convert("RGBA")
    if night:       # a thin crescent moon, upper left of north, half veiled
        az, el = R(-17.0), R(14.5)
        p = Vector(cam.location) + Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))) * 50000
        x, y, z = project(cam, p)
        if z > 0 and -40 < x < W + 40 and -40 < y < H + 40:
            r = max(7.0, 9.0 * cam.data.lens / 40.0)
            layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(layer)
            d.ellipse([x - r * 3, y - r * 3, x + r * 3, y + r * 3], fill=(120, 140, 150, 26))
            d.ellipse([x - r, y - r, x + r, y + r], fill=(205, 214, 216, 235))
            d.ellipse([x - r + r * 0.55, y - r - r * 0.12, x + r + r * 0.55, y + r - r * 0.12],
                      fill=tuple(int(v * 255) for v in mix(hx(P["sky_hor"]), hx(P["sky_top"]), 0.45)[:3]) + (255,))
            im = Image.alpha_composite(im, layer)
    return im


def veil(img, cam, P, a0, width=0.07):
    """Horizon haze over the finished frame: a soft band of sky colour about the horizon row."""
    pitch, vfov = cam_pitch_vfov(cam)
    row_h = (0.5 + pitch / vfov) * H
    rows = np.arange(H, dtype=np.float32)
    a = a0 * np.exp(-((rows - row_h) / (width * H)) ** 2)
    arr = np.asarray(img.convert("RGB"), dtype=np.float32)
    hor = np.array(hx(P["sky_hor"])[:3]) * 255
    arr = arr + (hor[None, None, :] - arr) * a[:, None, None]
    return Image.fromarray(arr.astype(np.uint8), "RGB")


# ---------------------------------------------------------------- the world's pieces
CY = 2400.0      # the city's centre
LV, LH, HW0, STEP = 10, 55.0, 800.0, 70.0
ARCH_Y = 1425.0
CAEL_Y = -1000.0


def ground(P):
    return box("ground", (60000, 60000, 1), (0, 0, -0.5), hx(P["ground"]), shadow=False)


def city(P, ruin=False, burning=False, pale=0.0, banners=True):
    """Terraces, the axial stair, the causeway, two gate towers, the Crown. Returns the movable parts."""
    sky = hx(P["sky_hor"])
    out = dict(terr=[], ports=None, crown=None, ban=None)
    top = 6 if ruin else LV
    for i in range(top):
        hw = HW0 - STEP * i
        c = mix(hx(P["stone"] if i % 2 == 0 else P["stone2"]), sky, pale)
        out["terr"].append(box(f"terr{i}", (2 * hw, 2 * hw, LH), (0, CY, LH * i + LH / 2), c))
    zt = top * LH
    ang = math.atan2(LV * LH, (CY - (HW0 - STEP * (LV - 1))) - 1450.0)
    ln = zt / math.sin(ang)
    stair = box("stair", (60, ln, 7), (0, 1450 + math.cos(ang) * ln / 2, math.sin(ang) * ln / 2), mix(hx(P["pave"]), sky, pale),
                rot=(ang, 0, 0))
    out["stair"] = stair
    box("causeway", (60, 228, 4), (0, 1214, 2), mix(hx(P["pave"]), sky, pale))
    for sx in (-1, 1):
        box("gate", (70, 70, 220), (sx * 110, 1100, 110), mix(hx(P["stone2"]), sky, pale))
    box("forecourt", (170, 100, 1.0), (0, ARCH_Y - 45, 0.5), mix(hx(P["pave"]), sky, pale), shadow=False)
    # ports: glowing when the city burns
    cen, siz = [], []
    for i in range(top):
        hw = HW0 - STEP * i
        for x in np.arange(-hw + 40, hw - 39, 46.0):
            if abs(x) < 50:
                continue
            cen.append((x, CY - hw - 1.0, LH * i + 16))
            siz.append((11, 2.5, 13))
    out["ports_c"], out["ports_s"] = np.array(cen, np.float32), np.array(siz, np.float32)
    out["ports"] = Boxes("ports", cen, siz, hx(P["fire"]) if burning else mix(hx(P["dark"]), sky, pale))
    if ruin:
        rng = np.random.default_rng(7)
        for j in range(26):
            s = rng.uniform(30, 110)
            box(f"rub{j}", (s, s * rng.uniform(0.6, 1.2), s * rng.uniform(0.3, 0.8)),
                (rng.uniform(-330, 330), CY + rng.uniform(-330, 200), zt + s * 0.15),
                mix(hx(P["stone2"]), sky, pale), rot=(rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(0, 3)))
    else:
        out["crown"] = torus("crown", 140, 20, (0, CY, LV * LH + 150), mix(hx(P["dark"]), sky, pale * 0.6),
                             rot=(math.pi / 2, 0, 0), shadow=True)
    if banners and not ruin:
        out["ban"] = []
        sl = math.atan2(LH, STEP)
        for x in (-230, -95, 95, 230):
            L = 300.0
            y0, z0 = CY - HW0 + STEP * 2, LH * 3 + 8
            b = box("cban", (16, L, 1.2), (x, y0 + math.cos(sl) * L / 2, z0 + math.sin(sl) * L / 2),
                    mix(hx(P["green"]), sky, pale * 0.7), rot=(sl, 0, 0), shadow=False)
            out["ban"].append((b, x, y0, z0, L, sl))
    return out


def arch(P, pale=0.0):
    col = mix(hx(P["stone"]), hx(P["sky_hor"]), pale)
    blk = box("arch", (18, 6, 15), (0, ARCH_Y, 7.5), col)
    cut = cyl("archcut", 4.5, 9, (0, ARCH_Y, 3.6), col, rot=(math.pi / 2, 0, 0))
    m = blk.modifiers.new("hole", "BOOLEAN")
    m.object, m.operation = cut, "DIFFERENCE"
    cut.hide_render = True
    return blk


def army_blocks(lane=8.0, cols=3, rows=range(-4, 5), y0=CAEL_Y, n=20, sp=1.1, pitch=26.0):
    g = (np.arange(n) - (n - 1) / 2) * sp
    G = np.stack(np.meshgrid(g, g), -1).reshape(-1, 2)
    pts = []
    for j in range(cols):
        for sx in (-1, 1):
            for r in rows:
                pts.append(G + (sx * (lane + n * sp / 2 + pitch * j), y0 + pitch * r))
    xy = np.concatenate(pts).astype(np.float32)
    return np.concatenate([xy, np.zeros((len(xy), 1), np.float32)], 1)


SOLDIER = (0.55, 0.38, 1.8)


def figure(name, pos, h, col, head=None, parent=None, shadow=True):
    root = empty(name, pos, parent)
    body = box(name + "_b", (0.30 * h, 0.2 * h, 0.8 * h), (0, 0, 0.4 * h), col, parent=root, shadow=shadow)
    hd = sphere(name + "_h", 0.072 * h, (0, 0, 0.88 * h), head or col, parent=root)
    return root, body, hd


def cael(P, pos):
    """From behind and above: a black figure, rounded shoulders, the red mantle and its long train (toward -Y)."""
    root = empty("cael", pos)
    blk, red = hx(P["black"]), hx(P["red"])
    box("c_body", (0.64, 0.40, 1.60), (0, 0, 0.80), blk, parent=root)
    for sx in (-1, 1):
        sphere("c_sh", (0.19, 0.19, 0.15), (sx * 0.34, 0, 1.58), blk, parent=root, shadow=True)
    box("c_collar", (0.30, 0.26, 0.16), (0, 0, 1.70), blk, parent=root)
    sphere("c_head", (0.105, 0.12, 0.125), (0, 0, 1.87), hx(P["dark"]), parent=root, shadow=True)
    box("c_mantle", (0.86, 0.07, 1.66), (0, -0.30, 0.80), red, rot=(R(-9), 0, 0), parent=root)
    box("c_yoke", (0.90, 0.34, 0.07), (0, -0.06, 1.63), red, parent=root)
    box("c_train", (1.7, 7.2, 0.06), (0, -0.42 - 3.6, 0.04), red, parent=root, shadow=False)
    return root


def hand(P, wrist, parent=None):
    """A right hand seen from behind: back of the hand toward -Y, fingers up, the thumb toward -X (frame left)."""
    root = empty("hand", wrist, parent)
    skin, glove, band = hx(P["skin"]), hx(P["glove"]), hx(P["bandage"])
    box("h_fore", (0.078, 0.062, 0.34), (0.012, 0.0, -0.17), band, rot=(0, R(4), 0), parent=root)
    box("h_wrap", (0.084, 0.068, 0.05), (0.004, 0.0, -0.045), mix(band, hx("#5a5552"), 0.5), parent=root)
    box("h_palm", (0.096, 0.032, 0.10), (0, 0, 0.05), glove, parent=root)
    fingers = []
    for x, L in zip((-0.0375, -0.0125, 0.0125, 0.0375), (0.074, 0.085, 0.080, 0.061)):
        e = empty("h_fe", (x, 0, 0.10), root)
        box("h_f", (0.0205, 0.021, L), (0, 0, L / 2), skin, parent=e)
        fingers.append(e)
    te = empty("h_te", (-0.043, 0, 0.03), root)
    box("h_t", (0.026, 0.024, 0.072), (0, 0, 0.036), skin, parent=te)
    return dict(root=root, fingers=fingers, thumb=te, wrist=Vector(wrist))


def hand_pose(hd, spread=0.0, curl=0.0, jit=(0, 0, 0), dz=0.0, tilt=0.0, hang=False):
    """hang: the hand hangs at his side, fingers down, its back toward +Y (a camera behind him looking south)."""
    hd["root"].location = hd["wrist"] + Vector((jit[0], jit[1], jit[2] + dz))
    hd["root"].rotation_euler = (R(tilt + (180 if hang else 0)), 0, 0)
    for i, e in enumerate(hd["fingers"]):
        e.rotation_euler = (R(-87 * curl), R((-15, -5, 4, 14)[i] * spread * (1 - curl)), 0)
    hd["thumb"].rotation_euler = (R(-70 * curl), R(-38 + 50 * curl), 0)


class Burst:
    """A fireball that becomes smoke: fire grows fast and fades, smoke grows slowly and lifts."""

    def __init__(self, P, pos, rad, t0, smoke=True, life=1.0):
        self.P, self.pos, self.rad, self.t0, self.life = P, Vector(pos), rad, t0, life
        self.f = sphere("fire", 0.001, pos, hx(P["fire2"]))
        self.s = [sphere("smk", 0.001, pos, hx(P["smoke"], 0.0)) for _ in range(3)] if smoke else None

    def update(self, t):
        dt = t - self.t0
        if dt < 0:
            self.f.scale = (0.001,) * 3
            for o in self.s or []:
                o.scale = (0.001,) * 3
            return
        r = self.rad * (0.25 + 0.75 * float(smooth(0, 0.22, dt)))
        a = 1.0 - float(smooth(0.35 * self.life, 0.95 * self.life, dt))
        self.f.scale = (r, r, r * 0.9) if a > 0.02 else (0.001,) * 3
        self.f.location = self.pos + Vector((0, 0, r * 0.5))
        self.f.color = mix(hx(self.P["fire2"]), hx(self.P["fire"]), float(smooth(0, 0.5, dt)), a)
        for j, o in enumerate(self.s or []):
            rs = self.rad * (0.45 + 0.12 * j + (0.32 + 0.1 * j) * dt)
            o.scale = (rs * (1.2 - 0.15 * j), rs, rs * (0.9 + 0.2 * j))
            o.location = self.pos + Vector(((0.9 + j) * dt + (j - 1) * self.rad * 0.5, 0.5 * dt + (1 - j) * self.rad * 0.3,
                                            rs * 0.7 + (1.5 + 1.6 * j) * dt))
            o.color = hx(self.P["smoke"], 0.34 * float(smooth(0.1, 0.6, dt)) * (1 - 0.5 * float(smooth(2.5, 6, dt))))


def melee(rng, n, u_half, depth, side):
    """Soldiers of one side about a broken front. Returns (u, v): u along the line, v across (side * positive is home)."""
    u = rng.uniform(-u_half, u_half, n)
    v = side * (rng.uniform(0, 1, n) ** 1.6 * depth - 3.0)
    kn_u = np.round(u / 17.0) * 17.0 + rng.normal(0, 1.5, n)
    pull = np.clip(1 - np.abs(v) / 45.0, 0, 1) * 0.65
    u = u + (kn_u - u) * pull
    v = v + (side * 2.0 - v) * pull * 0.5 + rng.normal(0, 1.2, n)
    return u, v


F0 = np.array([0.0, 300.0])                       # a point on the battle line
DL = np.array([-1.0, 1.0]) / math.sqrt(2)         # the line runs north-west
NL = np.array([1.0, 1.0]) / math.sqrt(2)          # Solforiz stands north-east of it


def uv_world(u, v, z=0.0):
    xy = F0[None] + np.outer(u, DL) + np.outer(v, NL)
    return np.concatenate([xy, np.full((len(u), 1), z)], 1).astype(np.float32)


def battle_static(P, seed=3, n=5200, u_half=420, pale=0.0, fires=14):
    """The broken line as it stands after the charge (shots 3, 6, 8 of beat 1 and the dawn field)."""
    rng = np.random.default_rng(seed)
    ua, va = melee(rng, n, u_half, 150, -1)
    us, vs = melee(rng, n, u_half, 170, 1)
    A = Boxes("aeth", uv_world(ua, va), SOLDIER, mix(hx(P["black"]), hx(P["sky_hor"]), pale * 0.5))
    S = Boxes("solf", uv_world(us, vs), SOLDIER, mix(hx(P["robe"]), hx(P["sky_hor"]), pale))
    G = Boxes("stole", uv_world(us, vs) + np.array([0.0, 0.0, 0.0], np.float32), (0.3, 0.5, 1.95),
              mix(hx(P["green"]), hx(P["sky_hor"]), pale))
    fu = rng.uniform(-u_half, u_half, fires)
    fv = rng.uniform(-40, 40, fires)
    F = Boxes("fires", uv_world(fu, fv), np.stack([rng.uniform(2, 6, fires)] * 2 + [rng.uniform(3, 9, fires)], 1), hx(P["fire"]))
    return dict(A=A, S=S, G=G, F=F, ua=ua, va=va, us=us, vs=vs, fu=fu, fv=fv, rng=rng)


def guns(P, y, xs, raise_deg=28.0):
    out = []
    for x in xs:
        box("gun_c", (4.2, 7.5, 2.6), (x, y, 1.3), hx(P["dark"]))
        L = 17.0
        a = R(raise_deg)
        b = box("gun_b", (1.5, L, 1.5), (x, y + 2 + math.cos(a) * L / 2, 2.4 + math.sin(a) * L / 2), hx(P["black"]), rot=(a, 0, 0))
        out.append(Vector((x, y + 2 + math.cos(a) * L, 2.4 + math.sin(a) * L)))
    return out


# ---------------------------------------------------------------- the fleet
def ship_a(P, s=1.0):
    """The stepped hull: a temple turned upside down, three hoops, a lens in the keel. Origin at the keel."""
    root = empty("shipA")
    cen = [(0, 0, 80.0 * k * s) for k in range(6)]
    siz = [(2 * (150 + 90 * k) * s, 2 * (150 + 90 * k) * s, 80.0 * s) for k in range(6)]
    hull = Boxes("hullA", cen, siz, hx(P["ship"]), shadow=False).ob
    hull.parent = root
    parts = [(hull, "ship")]
    for k in (1, 3, 5):
        t = torus("hoop", (150 + 90 * k) * 1.5 * s, 11 * s, (0, 0, (80 * k + 40) * s), hx(P["silver"]), parent=root)
        parts.append((t, "silver"))
    ln = sphere("lens", (70 * s, 70 * s, 16 * s), (0, 0, -4 * s), hx(P["silver"]), parent=root)
    parts.append((ln, "silver"))
    return dict(root=root, parts=parts, lens=ln)


def ship_b(P, s=1.0):
    """The long silver hull ringed with hoops, bow toward -Y."""
    root = empty("shipB")
    hull = box("hullB", (170 * s, 1000 * s, 140 * s), (0, 0, 70 * s), hx(P["silver"]), parent=root)
    parts = [(hull, "silver")]
    for y in (-320, 0, 320):
        t = torus("hoopB", 165 * s, 10 * s, (0, y * s, 70 * s), hx(P["ship"]), rot=(math.pi / 2, 0, 0), parent=root)
        parts.append((t, "ship"))
    return dict(root=root, parts=parts)


FIRST = Vector((0.0, 1900.0, 450.0))      # the first ship's keel: over the lower terraces and the arch


def fleet(P):
    """The first ship and five mirrored ranks behind and above it. Returns ships with their rank and place."""
    ships = [dict(ship_a(P, 1.0), rank=0, pos=FIRST.copy())]
    xs = {1: (1500,), 2: (1000, 3000), 3: (900, 2700, 4500), 4: (1100, 3300, 5500, 7700), 5: (1300, 3900, 6500, 9100, 11700)}
    for k, lst in xs.items():
        for j, x in enumerate(lst):
            for sx in (-1, 1):
                sh = ship_b(P, 0.9) if (k % 2 == 0 and j % 2 == 1) else ship_a(P, 0.7)
                sh.update(rank=k, pos=Vector((sx * x, FIRST.y + 1500.0 * k, 450.0 + 800.0 * k)))
                ships.append(sh)
    return ships


def place_ship(P, sh, pos, vis=1.0):
    sh["root"].location = pos
    pale = min(0.78, 0.16 * sh["rank"])
    sky = mix(hx(P["sky_hor"]), hx(P["sky_top"]), 0.35)
    for ob, key in sh["parts"]:
        ob.color = mix(hx(P[key]), sky, pale, max(0.0, min(1.0, vis)))
    sh["root"].scale = (1, 1, 1) if vis > 0.01 else (0.0001,) * 3


def light_col(P, a):
    """Pale light for Workbench, which has no emission: an object colour far above 1 renders near white whatever the shading."""
    c = hx(P["light"])
    return (c[0] * 3.0, c[1] * 3.0, c[2] * 3.0, a)


def pillar(P, a=0.22):
    """The ward: a shaft of pale light from the first ship's lens down to the arch."""
    top, bot = FIRST + Vector((0, 0, -4)), Vector((0, ARCH_Y, 0))
    d = top - bot
    ob = cyl("pillar", 13, d.length, (top + bot) / 2, light_col(P, a))
    ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    halo = cyl("pillar_halo", 2.6, 1.0, (0, 0, 0), light_col(P, a * 0.32), parent=ob)      # a wider, fainter shaft about the core
    return ob


def far_fleet(P, y_cam, d0, w=380.0, half_deg=14.0, rise=1.0, gap=2.3, seed=7):
    """The fleet far off across the open plain, south of y_cam (the side away from the city): six ranks of small
    stepped hulls along the whole horizon, each rank farther, higher and paler. Returns advance(f): all ranks f nearer."""
    rng = np.random.default_rng(seed)
    sky = mix(hx(P["sky_hor"]), hx(P["sky_top"]), 0.3)
    ranks = []
    for k, el in enumerate((0.7, 1.9, 3.0, 3.95, 4.75, 5.45)):
        D = d0 * (1 + 0.18 * k)
        n = int(2 * D * math.tan(R(half_deg)) / (gap * w)) + 1
        x = (np.arange(n) - (n - 1) / 2 + (0.5 if k % 2 else 0.0)) * gap * w + rng.normal(0, 0.12 * w, n)
        d = D + rng.normal(0, 0.03 * D, n)
        z = d * math.tan(R(el * rise)) + rng.normal(0, 0.1 * w, n)
        s = w * rng.uniform(0.85, 1.15, n)
        B = Boxes(f"far{k}", np.zeros((n * 3, 3)), (1, 1, 1), mix(hx(P["ship"]), sky, min(0.82, 0.28 + 0.105 * k)))
        ranks.append((B, x, d, z, s))

    def advance(f=0.0):
        for B, x, d, z, s in ranks:
            n = len(x)
            cen, siz = np.zeros((n, 3, 3), np.float32), np.zeros((n, 3, 3), np.float32)
            for j in range(3):                       # three steps, the narrowest at the keel
                cen[:, j] = np.stack([x, y_cam - d * (1 - f), z + j * 0.15 * s], 1)
                siz[:, j] = np.stack([s * (0.4 + 0.3 * j), s * (0.4 + 0.3 * j), 0.15 * s], 1)
            B.set(cen.reshape(-1, 3), siz.reshape(-1, 3))
    advance(0.0)
    return advance


def ward_shade(img, t):
    """The first ship's shadow, a 2D pass: it climbs the frame from the forecourt up the arch (0 to 1.5 s), stays
    while the ship hangs overhead, and lifts as the pale light falls (3.5 to 4.2 s). Near-white pixels keep their light."""
    k = 1 - float(smooth(3.5, 4.2, t))
    if k <= 0:
        return img
    front = H + 60 - (H + 140) * float(smooth(0.0, 1.5, t))
    rows = np.arange(H, dtype=np.float32)[:, None]
    cols = np.arange(W, dtype=np.float32)[None, :]
    arr = np.asarray(img.convert("RGB"), dtype=np.float32)
    m = np.clip((rows - front - 0.06 * (cols - W / 2)) / 46.0, 0, 1) * k * (1 - smooth(215.0, 245.0, arr.mean(2)))
    arr = arr + (arr * np.array([0.60, 0.64, 0.70], np.float32) - arr) * m[:, :, None]
    return Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")


# ---------------------------------------------------------------- BEAT 1, at night
def b1_1(cam, P):
    ground(P)
    A = army_blocks()
    Boxes("army", A, SOLDIER, hx(P["black"]), shadow=False)      # no shadows from the men: seconds a frame in software GL
    tor = [(sx * 7.3, CAEL_Y + 26 * r + dy, 0) for sx in (-1, 1) for r in range(-4, 5) for dy in (-11.5, 11.5)]
    T = Boxes("torch", tor, (0.4, 0.4, 2.6), hx(P["fire"]))
    T2 = Boxes("torchpole", tor, (0.14, 0.14, 2.0), hx(P["dark"]))
    c = cael(P, (0, CAEL_Y - 4, 0))
    sun(0, -55, 38)
    tor = np.array(tor, np.float32)
    ph = np.random.default_rng(1).uniform(0, 6.28, len(tor))

    def update(t):
        c.location = (0, CAEL_Y - 4.0 + 0.9 * t, 0)
        cam.location = (0, CAEL_Y - 3.2 + 0.82 * t, 139.0)
        cam.rotation_euler = (0, 0, 0)
        cam.data.lens = 50
        fl = 0.75 + 0.25 * np.sin(t * 9 + ph)
        T.set(tor + np.stack([0.25 * np.sin(t * 5 + ph), 0.1 * np.cos(t * 4 + ph), np.full(len(tor), 2.0)], 1),
              np.stack([0.42 * fl, 0.42 * fl, 0.55 * fl], 1))
    return dict(update=update)


def b1_2(cam, P):
    ground(P)
    rng = np.random.default_rng(2)
    # Aethelgard: blocks of 16 x 16, ranks parallel to the lane; Solforiz: a looser tide
    g = (np.arange(16) - 7.5) * 1.1
    G = np.stack(np.meshgrid(g, g), -1).reshape(-1, 2)
    au, av = [], []
    for iu in range(-11, 12):
        for iv in range(0, 6):
            au.append(G[:, 0] + iu * 22.0)
            av.append(G[:, 1] - 22.0 - 9.0 - iv * 22.0)
    au, av = np.concatenate(au), np.concatenate(av)
    ns = 11000
    su = rng.uniform(-250, 250, ns)
    sv = 22.0 + rng.uniform(0, 1, ns) ** 1.25 * 125.0
    spd = rng.uniform(0.75, 1.25, ns)
    A = Boxes("aeth", uv_world(au, av), (0.8, 0.6, 1.8), hx(P["black"]))
    S = Boxes("solf", uv_world(su, sv), (0.8, 0.6, 1.8), hx(P["robe"]))
    St = Boxes("stole", uv_world(su, sv), (0.45, 0.6, 1.95), hx(P["green"]))
    nb = 70
    bi = rng.choice(ns, nb, replace=False)
    B = Boxes("banner", uv_world(su[bi], sv[bi], 4.5), (1.3, 8.0, 0.3), hx(P["green"]))
    # knots, flashes, smoke, bursts, guns, arcs
    kA = (np.round(au / 19.0) * 19.0 + 4 * np.sin(au), np.round((av + 6) / 21.0) * 21.0 - 4.0)
    kS = (np.round(su / 17.0) * 17.0 + 3 * np.cos(su), np.round((sv - 5) / 19.0) * 19.0 + 4.0)
    ja, js = rng.normal(0, 1, (len(au), 2)), rng.normal(0, 1, (ns, 2))
    fu = np.arange(-240, 241, 4.0)
    Fl = Boxes("flash", uv_world(fu, np.full(len(fu), -22.0), 1.2), (0.9, 0.9, 0.9), hx(P["fire2"]))
    puffs = [sphere("puff", 0.001, (0, 0, 0), hx(P["wsmoke"], 0.3)) for _ in range(40)]
    pu = np.linspace(-240, 240, 40) + rng.uniform(-7, 7, 40)
    pr = rng.uniform(0.5, 1.5, 40)
    bursts_def = [(-150, -38, 9, 4.05), (60, -70, 6, 4.35), (-20, -45, 24, 4.75), (170, -30, 8, 5.05),
                  (-95, -95, 11, 5.3), (110, -60, 7, 5.55), (10, -110, 14, 5.75)]
    bursts = [Burst(P, uv_world(np.array([u]), np.array([v]))[0], r, t0, life=1.6) for u, v, r, t0 in bursts_def]
    arcs = [sphere("arc", 1.6, (0, 0, -50), hx(P["fire2"])) for _ in bursts_def]
    gun_uv = [(-250 + 16 * i, -150 - 6 * i) for i in range(5)]
    gpos = uv_world(np.array([g_[0] for g_ in gun_uv]), np.array([g_[1] for g_ in gun_uv]))
    for p in gpos:
        box("gun", (2.4, 14, 2.4), (p[0], p[1], 1.6), hx(P["dark"]), rot=(0, 0, R(-45)))
    gfire = [Burst(P, p + np.array([5.5, 5.5, 2], np.float32), 5.0, t0, life=0.5) for p in gpos for t0 in (1.15, 3.35)]
    sun(0, -60, 40)

    def update(t):
        a = float(smooth(0.0, 2.5, t))
        meet = float(smooth(2.3, 2.9, t))
        knot = float(smooth(3.6, 6.0, t))
        # Aethelgard advances in order; the front rows then buckle and break into knots
        v = av + 20.0 * a
        near = np.clip(1 - np.abs(v + 2) / 60.0, 0, 1)
        wave_u = -260 + 330.0 * (t - 2.5)
        wave = 3.2 * np.exp(-((au - wave_u) / 28.0) ** 2) * near * (t > 2.3)
        u2 = au + (kA[0] - au) * knot * near * 0.75 + ja[:, 0] * (0.2 + 2.2 * knot * near)
        v2 = v - wave + (kA[1] + 20.0 - v) * knot * near * 0.6 + ja[:, 1] * (0.2 + 2.2 * knot * near) + 3.0 * meet * near
        # Solforiz: the tide runs in, the fastest first
        vs_ = sv - (20.0 + 3.0 * (spd - 1) * 6) * a * np.clip(1.4 - sv / 150.0, 0.35, 1) - 2.0 * meet
        vs_ = np.maximum(vs_, -1.5 + js[:, 1] * 1.5)
        nearS = np.clip(1 - np.abs(vs_) / 55.0, 0, 1)
        us2 = su + (kS[0] - su) * knot * nearS * 0.7 + js[:, 0] * (0.6 + 1.5 * knot)
        vs2 = vs_ + wave_s(su, wave_u, t) * nearS + (kS[1] - 20.0 - vs_) * knot * nearS * 0.5
        pa, ps = uv_world(u2, v2), uv_world(us2, vs2)
        for (bu, bv, br, bt0) in bursts_def:        # men thrown outward and down by a burst
            for arr, uu, vv in ((pa, u2, v2), (ps, us2, vs2)):
                d = np.hypot(uu - bu, vv - bv)
                k = (d < br * 1.5) & (t > bt0)
                if k.any():
                    push = (br * 1.5 - d[k]) * 0.8 * float(smooth(bt0, bt0 + 0.5, t))
                    dirv = np.stack([uu[k] - bu, vv[k] - bv], 1) / np.maximum(d[k], 0.5)[:, None]
                    arr[k, :2] += np.outer(push * dirv[:, 0], DL) + np.outer(push * dirv[:, 1], NL)
        A.set(pa)
        S.set(ps)
        St.set(ps)
        B.set(ps[bi] + np.array([0, 0, 4.5], np.float32))
        # the volley: a ripple of flashes along the black front, then white smoke
        tf = 0.55 + (fu + 240) / 480.0 * 1.25
        on = (np.abs(t - tf) < 0.06) | (np.abs(t - tf - 0.9) < 0.05)
        Fl.set(uv_world(fu, np.full(len(fu), -22.0 + 20.0 * a + 0.8), 1.3), np.where(on[:, None], 1.7, 0.001))
        for i, p in enumerate(puffs):
            t0 = 0.6 + (pu[i] + 240) / 480.0 * 1.25
            dt = t - t0
            r = 0.001 if dt < 0 else (1.2 + 1.3 * min(dt, 3.0)) * pr[i]
            p.scale = (r * 1.7, r, r * 0.5)
            w = uv_world(np.array([pu[i] + 1.5 * max(dt, 0)]), np.array([-20.0 + 20.0 * a - 1.0 * max(dt, 0)]))[0]
            p.location = (w[0], w[1], 2.5 + 0.8 * max(dt, 0))
            p.color = hx(P["wsmoke"], 0.3 * (1 - 0.8 * float(smooth(1.5, 4.0, dt))))
        for b in bursts + gfire:
            b.update(t)
        for i, (bu, bv, br, bt0) in enumerate(bursts_def):       # the arcs: slow glowing curves in from the north-east
            k = (t - (bt0 - 1.7)) / 1.7
            if 0 <= k < 1:
                st = uv_world(np.array([bu + 30.0]), np.array([150.0]))[0]
                en = uv_world(np.array([bu]), np.array([bv]))[0]
                p = st + (en - st) * k
                arcs[i].location = (p[0], p[1], 6 + 70 * 4 * k * (1 - k))
                arcs[i].scale = (1.5 + br * 0.06,) * 3
            else:
                arcs[i].scale = (0.001,) * 3
        cam.location = (F0[0] - DL[0] * (-14 + 28 * t / 6.0), F0[1] - DL[1] * (-14 + 28 * t / 6.0), 333.0)
        cam.rotation_euler = (0, 0, 0)
        cam.data.lens = 40

    def wave_s(u, wave_u, t):
        return 3.2 * np.exp(-((u - wave_u) / 28.0) ** 2) * (t > 2.3)
    return dict(update=update)


def b1_3(cam, P):
    ground(P)
    city(P, burning=True, pale=0.5)
    bt = battle_static(P, seed=3, n=5200, u_half=420, pale=0.12, fires=18)
    rng = np.random.default_rng(31)
    ja, js = rng.uniform(0, 6.28, bt["A"].n), rng.uniform(0, 6.28, bt["S"].n)
    fallA = rng.uniform(0.5, 9.0, bt["A"].n) * (np.abs(bt["va"]) < 14)
    # green banners on poles, some going down
    nb = 22
    bu, bv = rng.uniform(-300, 200, nb), rng.uniform(4, 60, nb)
    bpos = uv_world(bu, bv)
    ban = []
    for i in range(nb):
        e = empty("bn", bpos[i])
        box("pole", (0.25, 0.25, 9.0), (0, 0, 4.5), hx(P["dark"]), parent=e, shadow=False)
        box("flag", (0.2, 6.5, 2.6), (0, 3.4, 7.6), hx(P["green"]), parent=e, shadow=False)
        ban.append((e, 0.4 + 3.6 * i / nb if i % 2 == 0 else 99.0, rng.uniform(0, 6.28)))
    cols = []
    for (u, v, base_r, rise) in [(-95, -30, 5, 4.0), (60, 22, 6, 3.0), (-270, 5, 8, 3.0), (-440, -10, 12, 2.0), (-640, 30, 15, 2.0)]:
        p = uv_world(np.array([u]), np.array([v]))[0]
        for k in range(7):
            cols.append((sphere("col", 1, (0, 0, 0), hx(P["smoke"], 0.24)), p, base_r, k, rise))
    fb = Burst(P, uv_world(np.array([-70.0]), np.array([-8.0]))[0], 15, 1.9, life=1.3)
    fb2 = Burst(P, uv_world(np.array([-210.0]), np.array([20.0]))[0], 9, 0.6, life=1.0)
    c0 = np.array([125.0, 60.0, 95.0])
    sun(-20, -60, 35)

    def update(t):
        k = float(smooth(0, 4.0, t)) * 0.5 + t / 8.0
        aim(cam, (c0[0] - 14 * k, c0[1] + 38 * k, c0[2] - 40 * k), -20, -6.5 + 2.5 * k, 28)
        za = np.where((fallA > 0) & (t > fallA * 0.5), 0.45, 1.8)
        pa = uv_world(bt["ua"] + 0.5 * np.sin(t * 2.4 + ja), bt["va"] + 0.5 * np.cos(t * 2.0 + ja))
        bt["A"].set(pa, np.stack([np.full(len(za), 0.55), np.where(za < 1, 1.7, 0.38), za], 1))
        ps = uv_world(bt["us"] + 0.6 * np.sin(t * 2.2 + js), bt["vs"] + 0.6 * np.cos(t * 2.6 + js))
        bt["S"].set(ps)
        bt["G"].set(ps)
        for e, tf, ph in ban:
            e.rotation_euler = (R(8 * math.sin(t * 2 + ph)), R(84 * float(smooth(tf, tf + 0.9, t))), ph)
        for ob, p, br, kk, rise in cols:
            z = (kk * br * 1.25 + rise * t * (1 + kk * 0.3))
            r = br * (0.7 + 0.16 * kk)
            ob.location = (p[0] + kk * kk * 0.9 + 1.5 * t, p[1] + kk * 1.5, z + br * 0.5)
            ob.scale = (r, r, r * 1.3)
        fb.update(t)
        fb2.update(t)
    return dict(update=update, veil=0.5)


def b1_4(cam, P):
    ground(P)
    cty = city(P, burning=True, pale=0.55)
    rng = np.random.default_rng(4)
    hd = R(12)
    fwd = np.array([math.sin(hd), math.cos(hd)])
    rgt = np.array([math.cos(hd), -math.sin(hd)])
    c0 = np.array([-40.0, 150.0])

    def w(f, r):
        return c0[None] + np.outer(f, fwd) + np.outer(r, rgt)
    nr = 90                                              # runners with us
    rf, rr = rng.uniform(2.5, 55, nr), rng.uniform(-24, 24, nr)
    rr = np.where(np.abs(rr) < 1.6, rr + 3.2 * np.sign(rr + 0.01), rr)
    rs = rng.uniform(3.3, 4.3, nr)
    rph = rng.uniform(0, 6.28, nr)
    Rn = Boxes("runners", np.zeros((nr, 3)), SOLDIER, hx(P["black"]), shadow=True)
    Rf = Boxes("rifles", np.zeros((nr, 3)), (0.07, 1.5, 0.07), hx(P["dark"]))
    na = 420                                             # the melee in the smoke
    mf, mr = rng.uniform(70, 230, na), rng.uniform(-110, 110, na)
    mk = np.round(mr / 15.0) * 15.0
    mr = mr + (mk - mr) * 0.6
    mph = rng.uniform(0, 6.28, na)
    side = rng.uniform(0, 1, na) < 0.5
    MA = Boxes("mel_a", np.zeros((int(side.sum()), 3)), SOLDIER, mix(hx(P["black"]), hx(P["smoke"]), 0.25))
    MS = Boxes("mel_s", np.zeros((int((~side).sum()), 3)), SOLDIER, mix(hx(P["robe"]), hx(P["smoke"]), 0.3))
    MG = Boxes("mel_g", np.zeros((int((~side).sum()), 3)), (0.3, 0.5, 1.95), mix(hx(P["green"]), hx(P["smoke"]), 0.25))
    closers = [figure(f"close{i}", (0, 0, 0), 1.85, hx(P["black"])) for i in range(3)]
    smk = []
    for i in range(16):
        r = rng.uniform(9, 26)
        smk.append((sphere("smoke", (r, r, r * 0.7), (0, 0, 0), hx(P["smoke"], 0.33)), rng.uniform(45, 260), rng.uniform(-150, 150), r,
                    rng.uniform(0.6, 1.6)))
    e1 = Burst(P, tuple(w(np.array([62.0]), np.array([-30.0]))[0]) + (0,), 10.5, 2.0, life=1.3)
    e2 = Burst(P, tuple(w(np.array([185.0]), np.array([70.0]))[0]) + (0,), 6.0, 3.15, life=1.1)
    enemy = figure("enemy", (0, 0, 0), 1.8, hx(P["robe"]))
    box("en_stole", (0.16, 0.26, 1.5), (0, -0.2, 0.75), hx(P["green"]), parent=enemy[0])
    en_blade = box("en_blade", (0.05, 0.05, 1.0), (0.32, 0.25, 1.35), hx(P["wsmoke"]), rot=(R(-50), 0, 0), parent=enemy[0])
    close_smoke = sphere("closesmoke", 0.001, (0, 0, 0), hx(P["smoke"], 0.0))
    sun(12, -50, 32)
    e1f, e1r = 62.0, -30.0

    def update(t):
        adv = 3.6 * t
        cp = c0 + fwd * adv
        bobx = 0.03 * math.sin(t * 5.1) + 0.015 * math.sin(t * 11.3)
        bobz = 0.035 * math.sin(t * 6.4 + 1) + 0.015 * math.sin(t * 13.1)
        aim(cam, (cp[0] + rgt[0] * bobx, cp[1] + rgt[1] * bobx, 1.52 + bobz), 12 + 0.5 * math.sin(t * 2.3), 7.0 + 0.35 * math.sin(t * 3.1), 24,
            roll=0.3 * math.sin(t * 2.9))
        cam.data.clip_start = 0.15
        f = rf + rs * t
        f = np.where(f - adv > 70, f - 68, f)
        xy = w(f, rr + 0.25 * np.sin(t * 3 + rph))
        z = 0.06 * np.abs(np.sin(t * 8 + rph))
        d1 = np.hypot(f - e1f, rr - e1r)
        thrown = (d1 < 17) & (t > 2.0)
        k1 = float(smooth(2.0, 2.6, t))
        if thrown.any():
            dirv = np.stack([f[thrown] - e1f, rr[thrown] - e1r], 1) / np.maximum(d1[thrown], 0.5)[:, None]
            xy[thrown] += (np.outer(dirv[:, 0], fwd) + np.outer(dirv[:, 1], rgt)) * (17 - d1[thrown])[:, None] * 0.7 * k1
            z = np.where(thrown, 2.2 * math.sin(math.pi * min(1.0, (t - 2.0) / 0.7)) if t < 2.7 else 0.0, z)
        lying = thrown & (t > 2.6)
        Rn.set(np.concatenate([xy, z[:, None]], 1), np.where(lying[:, None], np.array([[0.55, 1.75, 0.4]]), np.array([SOLDIER])))
        Rf.set(np.concatenate([xy + rgt[None] * 0.33 + fwd[None] * 0.1, (z + 1.32)[:, None]], 1),
               np.where(lying[:, None], 0.001, np.array([[0.07, 1.5, 0.07]])))
        Rf.ob.rotation_euler = (0, 0, 0)
        mxy = w(mf + 1.0 * np.sin(t * 2.1 + mph), mr + 1.0 * np.cos(t * 2.5 + mph))
        m3 = np.concatenate([mxy, np.zeros((na, 1))], 1)
        MA.set(m3[side])
        MS.set(m3[~side])
        MG.set(m3[~side])
        for i, (root, body, head) in enumerate(closers):   # silhouettes crossing close to the lens
            ts = (0.2, 2.6, 4.3)[i]
            k = (t - ts) / 1.5
            ff = adv - 1.0 + 6.5 * k
            rrr = (-2.6, 2.4, -2.0)[i] + (1.5, -1.3, 1.6)[i] * k
            p = c0 + fwd * ff + rgt * rrr
            root.location = (p[0], p[1], 0.05 * abs(math.sin(t * 9 + i)))
            root.rotation_euler = (0, 0, -hd)
            root.scale = (1, 1, 1) if -0.3 < k < 2.5 else (0.001,) * 3
        for ob, sf, sr, r, drift in smk:
            p = c0 + fwd * sf + rgt * (sr + drift * 2.2 * t)
            ob.location = (p[0], p[1], r * 0.5)
            glow = max(0.0, 1 - abs(t - 2.25) / 0.5) * max(0.0, 1 - math.hypot(sf - e1f, sr + drift * 2.2 * t - e1r) / 70.0)
            glow2 = max(0.0, 1 - abs(t - 3.35) / 0.4) * max(0.0, 1 - math.hypot(sf - 185, sr + drift * 2.2 * t - 70) / 60.0)
            ob.color = mix(hx(P["smoke"]), hx(P["fire"]), min(1.0, glow + glow2), 0.33 + 0.25 * min(1.0, glow + glow2))
        e1.update(t)
        e2.update(t)
        ke = float(smooth(3.9, 5.2, t))                     # a masked soldier of Solforiz out of the smoke, met
        ep = c0 + fwd * (adv + 30 - 21 * ke) + rgt * (9.0 - 5.5 * ke)
        enemy[0].location = (ep[0], ep[1], 0)
        enemy[0].rotation_euler = (0, 0, -hd + math.pi)
        enemy[0].scale = (1, 1, 1) if t > 3.7 else (0.001,) * 3
        en_blade.rotation_euler = (R(-50 + 70 * float(smooth(5.0, 5.4, t))), 0, 0)
        kc = float(smooth(5.0, 6.0, t))                     # smoke closing over the runners
        cs = c0 + fwd * (adv + 14 - 9 * kc) + rgt * (-2 + 2 * kc)
        r = 0.001 + 9 * kc
        close_smoke.location = (cs[0], cs[1], 2.0)
        close_smoke.scale = (r * 1.6, r, r)
        close_smoke.color = hx("#6f8796", 0.62 * kc)
        flick(cty, P, t)
    return dict(update=update)


def flick(cty, P, t, k=1.0):
    """Ports glow and flicker while the city burns."""
    n = len(cty["ports_c"])
    ph = np.arange(n) * 2.399
    s = 0.7 + 0.3 * np.sin(t * 7 + ph) * np.sin(t * 3.1 + ph * 1.7)
    cty["ports"].set(cty["ports_c"], cty["ports_s"] * (np.stack([np.ones(n), np.ones(n), s], 1) * k))


def flames(P, rng, n=70, pale=0.0):
    """Flames climbing the terrace walls: cones on the front faces."""
    out = []
    for j in range(n):
        i = int(rng.integers(0, LV))
        hw = HW0 - STEP * i
        x = rng.uniform(-hw + 20, hw - 20)
        hgt = rng.uniform(25, 70)
        ob = cyl("flame", rng.uniform(9, 20), hgt, (x, CY - hw - 6, LH * i + hgt / 2 + 6), mix(hx(P["fire"]), hx(P["sky_hor"]), pale),
                 kind="cone")
        out.append((ob, hgt, rng.uniform(0, 6.28), LH * i + 6))
    return out


def flames_update(fl, t, k=1.0):
    for ob, hgt, ph, z0 in fl:
        s = (0.75 + 0.25 * math.sin(t * 6 + ph)) * k
        ob.scale.z = max(0.001, hgt * s)
        ob.location.z = z0 + hgt * s / 2


def b1_5(cam, P):
    ground(P)
    cty = city(P, burning=True, pale=0.38)
    rng = np.random.default_rng(5)
    fl = flames(P, rng, 60, pale=0.2)
    cy = -880.0
    tips = guns(P, cy + 62, (-13, -6.5, 0, 6.5, 13))
    hd = hand(P, (0.18, cy + 0.2, 1.955))
    cpos = (0.0, cy - 1.7, 1.80)
    flashes = [sphere("mf", 0.001, tp, hx(P["fire2"])) for tp in tips]
    smokes = [sphere("gs", 0.001, tp, hx(P["wsmoke"], 0.5)) for tp in tips for _ in range(2)]
    bloom = sphere("bloom", 0.001, (0, CY - 6, LV * LH + 150), hx(P["fire2"]))
    bloom2 = sphere("bloom2", 0.001, (0, CY - 30, LV * LH + 150), hx(P["fire"], 0.85))
    sun(0, -50, 30)

    def update(t):
        aim(cam, cpos, 0, 9.5, 85)
        cam.data.clip_start = 0.3
        kd = float(smooth(2.0, 2.4, t))              # the raised hand is the order: it drops, then the guns fire
        hand_pose(hd, spread=0.0, curl=0.0, dz=-0.55 * kd, tilt=-25 * kd)
        dt = t - 2.5
        for i, f in enumerate(flashes):
            on = 0 <= dt < 0.16
            f.scale = ((2.6, 2.6, 2.6) if on else (0.001,) * 3)
        for j, s in enumerate(smokes):
            i = j // 2
            if dt < 0:
                s.scale = (0.001,) * 3
            else:
                r = 1.6 + (2.6 + 0.9 * (j % 2)) * min(dt, 1.6) + 0.25 * dt
                s.scale = (r * 1.5, r, r * 0.62)
                s.location = (tips[i].x + (j % 2) * 2 + 2.6 * dt, tips[i].y + 3.0 * dt + (j % 2) * 3, tips[i].z - 1.6 - 0.25 * dt)
                s.color = hx(P["wsmoke"], 0.46 * (1 - 0.8 * float(smooth(0.8, 2.6, dt))))
        kb = float(smooth(4.0, 5.5, t))
        bloom.scale = (max(0.001, 128 * kb), 12, max(0.001, 128 * kb))
        k2 = float(smooth(4.4, 6.0, t))
        bloom2.scale = (max(0.001, 190 * k2), 26, max(0.001, 190 * k2))
        flick(cty, P, t)
        flames_update(fl, t)
    return dict(update=update)


def b1_6(cam, P):
    ground(P)
    cty = city(P, burning=True, pale=0.3)
    rng = np.random.default_rng(6)
    fl = flames(P, rng, 110, pale=0.12)
    cy = 250.0                                 # far nearer the city than the city still: the Crown stands 18 degrees up
    guns(P, cy + 62, (-34, -26, -18, 18, 26, 34), raise_deg=14)
    cael(P, (0, cy, 0))
    sphere("bloom", (128, 12, 128), (0, CY - 6, LV * LH + 150), hx(P["fire2"]))
    sphere("bloom2", (175, 26, 175), (0, CY - 30, LV * LH + 150), hx(P["fire"], 0.8))
    emb = Boxes("embers", np.zeros((22, 3)), (0.016, 0.016, 0.016), hx(P["fire"]))
    ex, ez, ey, es = rng.uniform(-1.6, 1.6, 22), rng.uniform(1.4, 2.6, 22), rng.uniform(-2.5, 2.0, 22), rng.uniform(0.2, 0.6, 22)
    sun(0, -50, 30)

    def update(t):
        aim(cam, (0, cy - 2.6, 1.55), 0, 12.0, 40)          # shoulder height, close behind him, looking up
        cam.data.clip_start = 0.2
        flick(cty, P, t)
        flames_update(fl, t)
        for i, (b, x, y0, z0, L, sl) in enumerate(cty["ban"]):     # the long green banners burn from the bottom and fall
            tb = 0.3 + 0.9 * i
            k = float(smooth(tb, tb + 2.6, t))
            drop = float(smooth(tb + 2.2, tb + 3.6, t))
            Lk = L * (1 - 0.8 * k)
            b.scale = (16, max(1.0, Lk), 1.2)
            yb = y0 + math.cos(sl) * (L - Lk)
            zb = z0 + math.sin(sl) * (L - Lk)
            b.location = (x, yb + math.cos(sl) * Lk / 2 - 40 * drop, zb + math.sin(sl) * Lk / 2 - 170 * drop * drop)
        p = np.stack([(ex + es * t * 1.2 + 1.6) % 3.2 - 1.6, cy + ey, ez + 0.2 * np.sin(t * 3 + ex * 5)], 1)
        emb.set(p)
    return dict(update=update)


def b1_7(cam, P):
    ground(P)
    cty = city(P, burning=True, pale=0.0, banners=False)
    arch(P)
    sphere("lamp", 0.4, (0, ARCH_Y - 1.0, 6.3), hx(P["fire2"]))
    box("lampchain", (0.06, 0.06, 1.6), (0, ARCH_Y - 1.0, 7.3), hx(P["dark"]), shadow=False)
    box("flagpole", (0.2, 0.2, 9), (11.5, ARCH_Y - 4, 5.5), hx(P["dark"]))
    box("boundflag", (0.55, 0.55, 4.2), (11.5, ARCH_Y - 4, 7.6), hx(P["green"]))
    sphere("topfire", (40, 20, 60), (0, CY - 180, LV * LH + 20), hx(P["fire"], 0.9))
    rng = np.random.default_rng(7)
    fl = flames(P, rng, 40)
    ang = math.atan2(LV * LH, (CY - (HW0 - STEP * (LV - 1))) - 1450.0)
    nciv = 20
    lag = np.sort(rng.uniform(0.0, 8.0, nciv))                  # metres behind the leader along the path
    side = rng.uniform(-3.4, 3.4, nciv)
    hcol = [hx(P["robe"]) if i % 3 else mix(hx(P["robe"]), hx("#5b4634"), 0.7) for i in range(nciv)]
    civ = [figure(f"civ{i}", (0, 0, 0), rng.uniform(1.55, 1.8), hcol[i]) for i in range(nciv)]
    lio = figure("liora", (0, 0, 0), 1.72, hx(P["robe"]), head=hx(P["skin"]))
    stole = box("stole", (0.34, 2.3, 0.05), (0, 1.35, 1.25), hx(P["green"]), parent=lio[0], shadow=False)
    boy = figure("boy", (0, 0, 0), 1.08, mix(hx(P["robe"]), hx("#5b4634"), 0.8), head=hx(P["skin"]))
    ash = Boxes("ash", np.zeros((90, 3)), (0.05, 0.05, 0.05), hx(P["wsmoke"]))
    ax, ay, az = rng.uniform(-12, 12, 90), rng.uniform(ARCH_Y - 30, ARCH_Y - 4, 90), rng.uniform(0, 24, 90)
    sun(0, -55, 34)

    def path(s):
        """s metres along the way down: the stair (s<0 is higher), under the arch, out to the forecourt."""
        y = 1450.0 - s
        z = (y - 1450.0) * math.tan(ang) + 4.5 if y > 1450 else 1.0
        return y, z

    def update(t):
        aim(cam, (0, ARCH_Y - 40, 2.7), 0, 8.6, 35)
        lead = -16.0 + 8.6 * t                                   # the leader's place along the way
        for i, (root, body, head) in enumerate(civ):
            s = min(lead - lag[i], 24.0 - (i % 5) * 1.3 - (i // 5) * 0.2)
            y, z = path(s)
            spreadx = side[i] * (0.75 + 2.45 * float(smooth(ARCH_Y + 6, ARCH_Y + 21, y)))
            root.location = (spreadx, y, z + 0.05 * abs(math.sin(t * 9 + i)))
            crouch = float(smooth(20, 24, s))
            root.scale = (1, 1, 1 - 0.3 * crouch)
        sl = min(lead - 9.0, 21.0)                               # Liora last, looking back, the boy at her robe
        y, z = path(sl)
        lx = 2.4 + 5.0 * float(smooth(ARCH_Y + 6, ARCH_Y + 21, y))
        lio[0].location = (lx, y, z)
        stole.rotation_euler = (R(8 * math.sin(t * 7)), 0, R(10 * math.sin(t * 5)))
        st = max(0.0, 1 - abs(t - 2.6) / 0.35)                    # he stumbles; she lifts him
        boy[0].location = (lx + 0.7, y - 0.25, z - 0.0)
        boy[0].rotation_euler = (R(-55 * st), 0, 0)
        p = np.stack([ax + 0.4 * np.sin(t + az), ay, (az - 1.3 * t) % 24.0], 1)
        ash.set(p)
        flick(cty, P, t)
        flames_update(fl, t)
    return dict(update=update)


def b1_8(cam, P):
    ground(P)
    cty = city(P, burning=True, pale=0.34)
    rng = np.random.default_rng(8)
    fl = flames(P, rng, 110, pale=0.2)
    Boxes("army", army_blocks(), SOLDIER, hx(P["black"]))
    bt = battle_static(P, seed=3, n=3200, u_half=520, pale=0.25, fires=30)
    bt["F"].set(uv_world(bt["fu"], bt["fv"]), (11, 11, 13))
    bloom = sphere("bloom", (128, 12, 128), (0, CY - 6, LV * LH + 150), hx(P["fire2"]))
    dust = [(sphere("dust", 0.001, (0, 0, 0), hx("#7d8a90", 0.5)), rng.uniform(-420, 420), rng.uniform(0, 1), rng.uniform(70, 190),
             rng.uniform(0, 0.8)) for _ in range(34)]
    crown = cty["crown"]
    c0 = Vector(crown.location)
    tl = [(ob, Vector(ob.location)) for ob in cty["terr"][6:]]
    sun(0, -50, 30)

    def update(t):
        aim(cam, (0, -5600, 4.0), 0, 6.5, 40)
        k1 = float(smooth(0.0, 2.5, t))            # the Crown tilts, breaks from the summit and slides
        k2 = float(smooth(2.3, 5.0, t))            # the upper terraces go with it
        crown.rotation_euler = (math.pi / 2 - R(78) * k1, R(9) * k1, 0)
        crown.location = c0 + Vector((30 * k1, -330 * k1 - 420 * k2, -170 * k1 - 420 * k2))
        bloom.location = Vector(crown.location) + Vector((0, 6, 0))
        bloom.scale = (128 * (1 - k1 * 0.9), 12, max(0.001, 128 * (1 - k1)))
        for j, (ob, p0) in enumerate(tl):
            kk = float(smooth(2.3 + 0.25 * (3 - j), 5.0, t))
            ob.location = p0 + Vector((12 * kk * (j - 1.5), -230 * kk - 60 * j * kk, -(170 + 40 * j) * kk))
            ob.rotation_euler = (R(-24) * kk, R(5 * (j - 1.5)) * kk, 0)
        kf = 1 - 0.75 * k2
        flames_update(fl, t, kf)
        flick(cty, P, t, 1 - 0.5 * k2)
        for ob, x, u, r, ph in dust:
            kd = float(smooth(1.6 + ph, 5.6 + ph, t))
            y = CY - 250 - (760 + 520 * u) * kd
            z = max(40.0, (CY - 250 - y) * -0.55 + 520.0) * (1 - 0.55 * kd) + r * 0.3
            rr = max(0.001, r * (0.25 + 0.75 * kd) * (1 if kd > 0 else 0))
            ob.location = (x * (0.5 + 0.9 * kd), y, z * 0.8)
            ob.scale = (rr * 1.5, rr, rr * 0.6)
            ob.color = hx("#7d8a90", 0.3 * float(smooth(0, 0.3, kd)))
    return dict(update=update, veil=0.35, lift=lambda t: float(smooth(4.6, 6.0, t)) * 0.8)


# ---------------------------------------------------------------- BEAT 2, at dawn
def dawn_world(P, pale=0.25, with_pillar=True, ships=True):
    ground(P)
    cty = city(P, ruin=True, pale=pale)
    for j in range(4):            # smoke and dust where the Crown stood
        r = 60 + 14 * j
        sphere("ruinsmoke", (r * 1.6, r, r * 0.8), (-150 + 95 * j, CY - 60 + 30 * j, 6 * LH + 30 + 14 * j), hx(P["smoke"], 0.22))
    fl = fleet(P) if ships else []
    for sh in fl:
        place_ship(P, sh, sh["pos"], 1.0)
    pl = pillar(P) if with_pillar else None
    return cty, fl, pl


def b2_1(cam, P):
    cty, _, _ = dawn_world(P, pale=0.3, with_pillar=False, ships=False)
    rng = np.random.default_rng(21)
    c0 = np.array([30.0, 120.0])
    n = 900
    fx, fy = rng.uniform(-240, 240, n), rng.uniform(150, 520, n)
    kx, ky = np.round(fx / 26.0) * 26.0 + rng.normal(0, 2, n), np.round(fy / 34.0) * 34.0 + rng.normal(0, 2, n)
    fx, fy = fx + (kx - fx) * 0.8, fy + (ky - fy) * 0.8
    side = rng.uniform(0, 1, n) < 0.5
    ph = rng.uniform(0, 6.28, n)
    A = Boxes("aeth", np.zeros((int(side.sum()), 3)), SOLDIER, hx(P["black"]), shadow=True)
    S = Boxes("solf", np.zeros((int((~side).sum()), 3)), SOLDIER, hx(P["robe"]), shadow=True)
    G = Boxes("stole", np.zeros((int((~side).sum()), 3)), (0.3, 0.5, 1.95), hx(P["green"]))
    nf = 160                                              # the fallen, near us
    dx, dy = rng.uniform(-60, 60, nf), rng.uniform(126, 220, nf)
    rot = rng.uniform(0, 1, nf) < 0.5
    Boxes("dead_a", np.stack([dx[:80], dy[:80], np.zeros(80)], 1), np.where(rot[:80, None], np.array([[1.75, 0.55, 0.38]]),
          np.array([[0.55, 1.75, 0.38]])), hx(P["black"]), shadow=True)
    Boxes("dead_s", np.stack([dx[80:], dy[80:], np.zeros(80)], 1), np.where(rot[80:, None], np.array([[1.75, 0.55, 0.38]]),
          np.array([[0.55, 1.75, 0.38]])), hx(P["robe"]), shadow=True)
    for j in range(9):                                    # fallen green banners
        box("fallen", (rng.uniform(4, 7), rng.uniform(1.6, 2.6), 0.12), (rng.uniform(-22, 26) + 30, rng.uniform(127, 170), 0.1), hx(P["green"]),
            rot=(0, 0, rng.uniform(0, 3)), shadow=False)
    for j in range(8):
        box("rubble", (rng.uniform(1, 4), rng.uniform(1, 3), rng.uniform(0.5, 2)), (rng.uniform(-40, 60), rng.uniform(132, 230), 0.4),
            hx(P["stone2"]), rot=(rng.uniform(-.3, .3), rng.uniform(-.3, .3), rng.uniform(0, 3)))
    fires = [Burst(P, (rng.uniform(-150, 200), rng.uniform(200, 480), 0), rng.uniform(1.0, 2.4), -3.0, smoke=False, life=99) for _ in range(6)]
    cap = figure("captain", (32.7, 129.5, 0), 1.84, hx(P["black"]), head=hx(P["skin"]))
    sphere("cap_hair", (0.125, 0.135, 0.1), (0, -0.02, 1.84 * 0.88 + 0.055), hx("#8a8a86"), parent=cap[0])
    blade = box("blade", (0.05, 0.06, 1.05), (0.36, 0.2, 1.25), hx(P["wsmoke"]), rot=(R(-35), 0, 0), parent=cap[0])
    sun(0, -72, 30)
    # they turn: each man stops and turns from the ruin toward us (2 to 4.5 s); a pale face shows on the side he faces
    t_turn = 2.0 + 1.8 * rng.uniform(0, 1, n)
    a0 = rng.uniform(-1.0, 1.0, n)                        # facing before the turn, radians from "toward the ruin"
    F = Boxes("faces", np.zeros((n, 3)), (0.2, 0.06, 0.22), hx(P["skin"]))

    def update(t):
        aim(cam, (c0[0], c0[1], 1.7), 0, 4.0, 40)
        kt = smooth(t_turn, t_turn + 0.7, t)
        ang = a0 * (1 - 0.85 * kt) + math.pi * kt
        still = smooth(t_turn - 0.5, t_turn, t)             # the fighting stops man by man
        amp = 1.1 * (1 - 0.93 * still) * (1 - 0.3 * float(smooth(0, 2, t)))
        xy = np.stack([fx + amp * np.sin(t * 1.5 + ph), fy + amp * np.cos(t * 1.3 + ph), np.zeros(n)], 1)
        ca, sa = np.abs(np.cos(ang)), np.abs(np.sin(ang))
        body = np.stack([0.55 * ca + 0.38 * sa, 0.38 * ca + 0.55 * sa, np.full(n, 1.8)], 1)
        A.set(xy[side], body[side])
        S.set(xy[~side], body[~side])
        G.set(xy[~side])
        F.set(xy + np.stack([0.28 * np.sin(ang), 0.28 * np.cos(ang), np.full(n, 1.5)], 1),
              np.stack([0.2 * ca + 0.06 * sa, 0.06 * ca + 0.2 * sa, np.full(n, 0.22)], 1))
        kc = float(smooth(4.5, 5.3, t))                     # the captain lowers his blade, and turns last
        blade.rotation_euler = (R(-35 + 125 * kc), 0, 0)
        blade.location = (0.36, 0.2 + 0.1 * kc, 1.25 - 0.45 * kc)
        cap[2].location = (0, -0.05 * kc, 1.84 * 0.88 + 0.02 * kc)
        cap[1].rotation_euler = (R(-7 * kc), 0, 0)
        cap[0].rotation_euler = (0, 0, math.pi * float(smooth(5.0, 5.85, t)))
        for f in fires:
            f.update(0.3 + 0.1 * math.sin(t * 5))
    return dict(update=update, veil=0.4)


def b2_2(cam, P):
    """The reverse angle: behind the army's ranks, looking away from the city across the open plain. No city in frame.
    The fleet is a line along the whole far horizon, rank above rank; one ship far ahead of the rest, coming on."""
    ground(P)
    Boxes("army", army_blocks(), SOLDIER, hx(P["black"]), shadow=False)      # 21,600 men: no shadows here, for speed
    cy = CAEL_Y + 330.0
    adv = far_fleet(P, cy, 22000.0)
    lead = dict(ship_a(P, 0.35), rank=1)
    sun(180, -62, 24)

    def update(t):
        k = float(smooth(0.0, 10.0, t))
        aim(cam, (0, cy, 5.0), 180, -0.4 + 3.0 * (0.35 * (t / 10.0) + 0.65 * k), 85)
        adv(0.10 * t / 10.0)                               # the whole line a little nearer by the end
        place_ship(P, lead, Vector((0, cy - 12500.0 + 3000.0 * t / 10.0, 340.0)), 1.0)
    return dict(update=update, veil=0.3)


def b2_3(cam, P):
    """Low in the forecourt, 28 mm, locked off. From the foot of a 35-degree stair the sky starts about 30 degrees up,
    so a 28 mm frame cannot hold the people at the arch's foot and the keel together. This frame keeps the arch whole,
    Liora small at its foot, the stones and the shaft of light; the keel is above the top of the frame."""
    cty, fl, pl = dawn_world(P, pale=0.0)
    blk = arch(P)
    rng = np.random.default_rng(23)
    crack = box("crack", (0.3, 0.3, 7.2), (1.2, ARCH_Y - 3.1, 11.4), hx(P["dark"]), rot=(0, R(9), 0), shadow=False)
    crack2 = box("crack2", (0.25, 0.3, 4.0), (-0.6, ARCH_Y - 3.1, 12.6), hx(P["dark"]), rot=(0, R(-40), 0), shadow=False)
    blocks = []
    for j in range(8):
        s = rng.uniform(1.1, 2.1)
        x = rng.uniform(-6.5, 7.0)
        z0 = rng.uniform(10.5, 14.2)
        t0 = 1.2 + 2.3 * j / 7.0 + rng.uniform(-0.15, 0.15)
        ob = box("blk", (s, s * 0.9, s * 0.8), (x, ARCH_Y - 3.6, z0), hx(P["stone2"]), rot=(0, 0, 0))
        blocks.append((ob, x, z0, t0, rng.uniform(4.4, 7.2), rng.uniform(1.3, 2.3), rng.uniform(-1, 1), rng.uniform(1.5, 5.5)))
    cpos = (1.5, ARCH_Y - 38.0, 1.35)
    lp = (4.2, ARCH_Y - 6.5, 1.0)
    lio = figure("liora", lp, 1.72, hx(P["robe"]), head=hx(P["skin"]))
    stole = box("stole", (0.34, 0.06, 1.7), (0.0, 0.22, 0.95), hx(P["green"]), parent=lio[0], shadow=False)
    stole2 = box("stole2", (0.3, 0.05, 1.25), (0.02, -0.2, 1.02), hx(P["green"]), parent=lio[0], shadow=False)
    arm = box("arm", (0.09, 0.09, 0.75), (-0.2, 0.0, 1.75), hx(P["robe"]), parent=lio[0])
    mirror = cyl("mirror", 0.17, 0.02, (-0.2, 0.02, 2.2), hx(P["silver"]), rot=(R(62), 0, 0), parent=lio[0])
    figure("boy", (lp[0] - 0.5, lp[1] + 0.15, 1.0), 1.2, mix(hx(P["robe"]), hx("#5b4634"), 0.8), head=hx(P["skin"]))
    for j in range(6):                                        # crouched at the arch's foot
        cx, cyy = (-6.5, -4.6, -2.4, -0.3, 1.9, 6.4)[j] + rng.uniform(-0.4, 0.4), ARCH_Y - 5 - rng.uniform(0, 4)
        box("civ", (0.6, 0.6, 0.95), (cx, cyy, 1.47), mix(hx(P["robe"]), hx("#5b4634"), 0.3 * (j % 3)))
        sphere("civh", 0.13, (cx, cyy - 0.1, 2.05), hx(P["skin"]))
    lens = fl[0]["lens"]
    lens.location = (0, 0, -46)                               # clear of the lowest step of the hull
    lens.scale = (70, 70, 10)
    sun(0, -70, 30)
    glints = (0.55, 0.95, 1.35, 1.75)

    def update(t):
        aim(cam, cpos, 0.0, 12.0, 28)
        cam.data.clip_start = 0.2
        kc = float(smooth(0.1, 0.9, t))
        crack.scale = (0.3, 0.3, max(0.01, 7.2 * kc))
        crack.location = (1.2 - 0.55 * (1 - kc), ARCH_Y - 3.1, 15.0 - 3.6 * kc)
        crack2.scale = (0.25, 0.3, max(0.01, 4.0 * float(smooth(0.6, 1.3, t))))
        kl = float(smooth(3.5, 4.2, t))                        # the lens brightens, the pillar falls
        lens.color = mix(hx(P["silver"]), hx("#ffffff"), kl)
        pl.color = light_col(P, 0.24 * kl)
        for ch in pl.children:
            ch.color = light_col(P, 0.08 * kl)
        pl.scale = (7, 7, pl.scale.z) if kl > 0.01 else (0.001, 0.001, pl.scale.z)
        for ob, x, z0, t0, zs, D, sp, out in blocks:          # they break loose, fall, then slow and stop in the light
            tau = 4.5 - t0
            acc = (z0 - zs) / (0.5 * tau * tau + tau * D / 2)
            if t <= t0:
                drop = 0.0
            elif t <= 4.5:
                drop = 0.5 * acc * (t - t0) ** 2
            else:
                u = min(1.0, (t - 4.5) / D)
                drop = 0.5 * acc * tau * tau + acc * tau * D * (u - 0.5 * u * u)
            f = drop / (z0 - zs)
            ob.location = (x + 0.8 * sp * f, ARCH_Y - 3.6 - out * f, z0 - drop)
            ob.rotation_euler = (0.9 * sp * f, 0.6 * f, 0.3 * sp * f)
        for st in (stole, stole2):
            st.rotation_euler = (R(-12 * math.sin(t * 2.2) * kl - 4), 0, R(10 * math.sin(t * 1.7) * kl))
        arm.rotation_euler = (R(12), R(-6), 0)

    def post(img, t):
        d = ImageDraw.Draw(img, "RGBA")
        for g in glints:
            a = max(0.0, 1 - abs(t - g) / 0.085)
            if a > 0:
                mw = lio[0].matrix_world @ Vector((-0.2, 0.02, 2.2))
                x, y, _ = project(cam, mw)
                L = 46 * a + 6
                for dx, dy, wd in ((L, 0, 3), (0, L, 3), (L * 0.45, L * 0.45, 1), (L * 0.45, -L * 0.45, 1)):
                    d.line([x - dx, y - dy, x + dx, y + dy], fill=(255, 255, 250, int(255 * a)), width=wd)
                d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(255, 255, 255, int(255 * a)))
        return img
    return dict(update=update, post=post)


def head(P, pos, yaw):
    """Cael's head and shoulders, facing +Y before the yaw; the pupils are returned to be moved."""
    root = empty("head", pos)
    root.rotation_euler = (0, 0, R(yaw))
    skin, drk, blk = hx(P["skin"]), hx(P["dark"]), hx(P["black"])
    sphere("skull", (0.094, 0.108, 0.125), (0, 0, 0), skin, parent=root, shadow=True)
    sphere("jaw", (0.086, 0.096, 0.09), (0, 0.012, -0.068), mix(skin, drk, 0.75), parent=root, shadow=True)
    sphere("hair", (0.099, 0.112, 0.1), (0, -0.022, 0.045), mix(drk, hx("#77777a"), 0.25), parent=root)
    box("brow", (0.132, 0.026, 0.02), (0, 0.094, 0.034), mix(skin, drk, 0.55), parent=root)
    box("nose", (0.03, 0.05, 0.075), (0, 0.108, -0.012), skin, rot=(R(-14), 0, 0), parent=root)
    box("mouth", (0.052, 0.012, 0.007), (0, 0.1, -0.062), drk, parent=root, shadow=False)
    pup = []
    for sx in (-1, 1):
        sphere("eye", (0.0165, 0.012, 0.0085), (sx * 0.037, 0.09, 0.012), hx("#cfc8bc"), parent=root)
        pup.append(sphere("pupil", (0.0066, 0.004, 0.0066), (sx * 0.037, 0.1, 0.012), hx("#1a1c1e"), parent=root))
        sphere("ear", (0.012, 0.022, 0.032), (sx * 0.094, 0.0, -0.005), skin, parent=root)
    cyl("neck", 0.058, 0.14, (0, -0.005, -0.17), mix(skin, drk, 0.3), parent=root, shadow=True)
    box("collar", (0.21, 0.2, 0.11), (0, -0.01, -0.235), blk, parent=root)
    box("chest", (0.58, 0.34, 0.5), (0, -0.01, -0.56), blk, parent=root)
    for sx in (-1, 1):
        sphere("shell", (0.15, 0.16, 0.12), (sx * 0.27, -0.01, -0.3), blk, parent=root, shadow=True)
    box("mantle", (0.8, 0.26, 0.06), (0, -0.16, -0.3), hx(P["red"]), parent=root)
    return root, pup


def b2_4(cam, P):
    ground(P)
    hp = Vector((0, CAEL_Y, 1.86))
    root, pup = head(P, hp, -16)
    Boxes("army", army_blocks(), SOLDIER, hx(P["black"]))
    sun(180, -62, 22)

    def update(t):
        aim(cam, (0.03, CAEL_Y + 1.55, 1.865), 180, -0.5, 85)
        cam.data.clip_start = 0.2
        up = float(smooth(0.3, 0.9, t)) - float(smooth(2.6, 3.3, t)) * 1.45
        along = -1 + 2 * float(smooth(0.9, 2.5, t)) - float(smooth(2.6, 3.3, t))
        for i, p in enumerate(pup):
            sx = (-1, 1)[i]
            p.location = (sx * 0.037 + 0.0072 * along, 0.1005, 0.012 + 0.0032 * up)
        root.location = hp + Vector((0, 0, 0.004 * math.sin(t * 1.5)))
    return dict(update=update)


def hand_shot(cam, P, closing):
    """Hip height behind him, looking away from the city: his right hand hangs at his side, the arm entering from the
    top edge; beyond it the open plain and the far fleet. Seen from behind, his right hand is to the right of his body,
    so the strip of robe and red mantle is on the hand's left, at the frame's left edge. No city, no ship overhead."""
    ground(P)
    c = cael(P, (0, CAEL_Y, 0))
    c.rotation_euler = (0, 0, math.pi)                     # he faces the fleet
    far_fleet(P, CAEL_Y, 19000.0, half_deg=13.0)
    hd = hand(P, (-0.52, CAEL_Y - 0.02, 0.955))
    sun(180, -62, 24)

    def update(t):
        aim(cam, (-0.74, CAEL_Y + 2.3, 0.905), 180, 0.0, 100)
        cam.data.clip_start = 0.3
        if closing:
            c = float(smooth(0.1, 1.15, t))
            amp = 1 - float(smooth(0.5, 1.2, t))
        else:
            c, amp = 0.0, 1.0
        j = (0.0022 * amp * math.sin(t * 61.0) + 0.001 * amp * math.sin(t * 37.0), 0.0,
             0.0018 * amp * math.sin(t * 53.0 + 1) + 0.0008 * amp * math.sin(t * 29.0))
        hand_pose(hd, spread=1.0, curl=c, jit=j)
        for i, e in enumerate(hd["fingers"]):
            e.rotation_euler.y += R(1.6 * amp * math.sin(t * 47 + i * 1.7))
    return dict(update=update)


def b2_5(cam, P):
    return hand_shot(cam, P, False)


def b2_7(cam, P):
    return hand_shot(cam, P, True)


def b2_6(cam, P):
    ground(P)
    Boxes("army", army_blocks(), SOLDIER, hx(P["black"]), shadow=False)
    root, pup = head(P, Vector((0.5, CAEL_Y + 0.15, 1.87)), 0)
    cp = Vector((-0.16, CAEL_Y - 0.45, 0))
    blk, skin = hx(P["black"]), hx(P["skin"])
    cr = empty("capt", cp)
    box("k_body", (0.56, 0.34, 1.5), (0, 0, 0.75), blk, parent=cr)
    for sx in (-1, 1):
        sphere("k_sh", (0.12, 0.14, 0.09), (sx * 0.25, 0, 1.47), blk, parent=cr, shadow=True)
    cyl("k_neck", 0.055, 0.12, (0, 0, 1.56), mix(skin, hx(P["dark"]), 0.3), parent=cr)
    hdr = empty("k_headroot", (0, 0, 1.72), cr)
    sphere("k_skull", (0.09, 0.103, 0.118), (0, 0, 0), skin, parent=hdr, shadow=True)
    sphere("k_hair", (0.093, 0.105, 0.085), (0, -0.018, 0.045), hx("#8c8c88"), parent=hdr)
    box("k_brow", (0.125, 0.024, 0.018), (0, 0.09, 0.03), mix(skin, hx(P["dark"]), 0.5), parent=hdr)
    box("k_nose", (0.028, 0.046, 0.07), (0, 0.102, -0.012), skin, rot=(R(-14), 0, 0), parent=hdr)
    box("k_mouth", (0.05, 0.012, 0.007), (0, 0.094, -0.06), hx(P["dark"]), parent=hdr, shadow=False)
    for sx in (-1, 1):
        sphere("k_eye", 0.013, (sx * 0.035, 0.085, 0.01), hx("#1a1c1e"), parent=hdr)
    box("k_blade", (0.05, 0.05, 0.9), (-0.33, 0.05, 0.75), hx(P["wsmoke"]), parent=cr)
    sun(180, -62, 24)

    def update(t):
        aim(cam, (0.0, CAEL_Y + 1.75, 1.61), 180, 0.0, 50)
        cam.data.clip_start = 0.2
        k = float(smooth(0.9, 1.5, t))            # he looks along the ranks (frame right), then at his king (frame left)
        hdr.rotation_euler = (0, 0, R(40 * (1 - k) - 46 * k))
    return dict(update=update)


def b2_8(cam, P):
    cty, fl, pl = dawn_world(P, pale=0.3)
    A = army_blocks()
    Boxes("army", A, SOLDIER, hx(P["black"]), shadow=False)
    cael(P, (0, CAEL_Y, 0))
    cam_y = CAEL_Y - 46.0
    ys = np.arange(cam_y + 15.5, cam_y + 15.5 + 9.0 * 17, 9.0)
    nb = len(ys) * 2
    bx = np.concatenate([np.full(len(ys), 6.4), np.full(len(ys), -6.4)])
    by = np.concatenate([ys, ys])
    Boxes("bearers", np.stack([bx, by, np.zeros(nb)], 1), (0.5, 0.36, 1.75), hx(P["black"]), shadow=True)
    Boxes("poles", np.stack([bx + np.sign(bx) * 0.45, by, np.zeros(nb)], 1), (0.16, 0.16, 11.5), hx(P["dark"]), shadow=True)
    bound = Boxes("bound", np.stack([bx + np.sign(bx) * 0.45, by, np.full(nb, 6.0)], 1), (0.5, 0.5, 5.4), hx(P["black"]))
    # opening times: the nearest at the right first, then a wave down both rows away from us
    order = np.concatenate([np.arange(len(ys)), np.arange(len(ys))])
    t_open = np.where(order == 0, 1.0, 2.1 + (order - 1) * (2.9 / (len(ys) - 1)))
    t_open[len(ys)] = 2.1                                  # the left row's nearest opens as the wave starts
    seg = 14
    Lb, Db = 17.0, 6.2
    # banner mesh: nb strips of seg quads
    me = bpy.data.meshes.new("banners")
    nv = nb * (seg + 1) * 2
    me.vertices.add(nv)
    idx = []
    for b in range(nb):
        o = b * (seg + 1) * 2
        for s in range(seg):
            idx += [o + s * 2, o + s * 2 + 2, o + s * 2 + 3, o + s * 2 + 1]
    me.loops.add(len(idx))
    me.polygons.add(nb * seg)
    me.loops.foreach_set("vertex_index", idx)
    me.polygons.foreach_set("loop_start", np.arange(0, len(idx), 4))
    try:
        me.polygons.foreach_set("loop_total", np.full(nb * seg, 4))
    except Exception:
        pass
    ban = bpy.data.objects.new("banners", me)
    _link(ban, hx(P["red"]), None, False)
    s01 = np.linspace(0, 1, seg + 1)
    ph = np.random.default_rng(28).uniform(0, 6.28, nb)
    sun(0, -72, 28)

    def update(t):
        aim(cam, (0, cam_y, 2.6), 0, 6.0, 35)
        co = np.zeros((nb, seg + 1, 2, 3), np.float32)
        k = np.clip((t - t_open) / 0.75, 0, 1)
        k = k * k * (3 - 2 * k)
        out = np.sign(bx)
        for b in range(nb):
            L = Lb * k[b]
            w = 0.9 * np.sin(s01 * 5.0 - t * 4.2 + ph[b]) * s01
            x = bx[b] + out[b] * (0.45 + s01 * L * 0.62)
            y = by[b] + s01 * L * 0.78 + w * 0.8
            ztop = 11.4 - s01 * 1.2 * k[b] + 0.5 * w
            co[b, :, 0] = np.stack([x, y, ztop], 1)
            co[b, :, 1] = np.stack([x, y + 0.3 * w, ztop - Db * (0.25 + 0.75 * k[b]) * (0.35 + 0.65 * np.minimum(1, s01 * 6 + 0.2))], 1)
        if (k <= 0).all():
            co[:] = 0
        co[k <= 0] = 0
        me.vertices.foreach_set("co", co.reshape(-1))
        me.update()
        cen = np.stack([bx + np.sign(bx) * 0.45, by, np.full(nb, 6.0)], 1)
        bound.set(cen, np.where((k > 0.05)[:, None], 0.001, np.array([[0.5, 0.5, 5.4]])))
    return dict(update=update, veil=0.3)


BUILD = {"B1-1": b1_1, "B1-2": b1_2, "B1-3": b1_3, "B1-4": b1_4, "B1-5": b1_5, "B1-6": b1_6, "B1-7": b1_7, "B1-8": b1_8,
         "B2-1": b2_1, "B2-2": b2_2, "B2-3": b2_3, "B2-4": b2_4, "B2-5": b2_5, "B2-6": b2_6, "B2-7": b2_7, "B2-8": b2_8}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--shot", required=True)
    ap.add_argument("--out", default=os.path.join(ROOT, "out", "previs", "frames"))
    ap.add_argument("--sheet", action="store_true", help="first, middle and last frame only")
    ap.add_argument("--step", type=int, default=1, help="render every Nth frame (the assemble step holds frames)")
    a = ap.parse_args(argv)
    s = next(x for x in SHOTS if x["code"] == a.shot)
    night = a.shot.startswith("B1")
    P = NIGHT if night else DAWN
    cam = new_scene(night)
    ctx = BUILD[a.shot](cam, P)
    n = int(round(s["dur"] * FPS))
    frames = [0, n // 2, n - 1] if a.sheet else list(range(0, n, a.step))
    out = os.path.join(a.out, a.shot + ("_sheet" if a.sheet else ""))
    os.makedirs(out, exist_ok=True)
    tmp = os.path.join(out, "_tmp.png")
    for i in frames:
        t = i / FPS
        ctx["update"](t)
        bpy.context.view_layer.update()
        SC.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        img = Image.open(tmp).convert("RGBA")
        lift = ctx["lift"](t) if "lift" in ctx else 0.0
        fr = Image.alpha_composite(make_sky(cam, P, night, lift), img)
        if ctx.get("shade"):                 # a shadow over everything beyond its leading edge (not the sky)
            edge, k = ctx["shade"](t)
            if k > 0:
                _, row, _ = project(cam, (cam.location.x, max(edge, cam.location.y + 2.0), 0.0))
                rows = np.arange(H, dtype=np.float32)[:, None]
                m = (1 - np.clip((rows - (row - 9)) / 18.0, 0, 1)) * (np.asarray(img)[:, :, 3] > 0) * k
                arr = np.asarray(fr.convert("RGB"), dtype=np.float32)
                dark = arr * np.array([0.5, 0.54, 0.6], np.float32)
                arr = arr + (dark - arr) * m[:, :, None]
                fr = Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")
        if ctx.get("veil"):
            fr = veil(fr, cam, P, ctx["veil"])
        if ctx.get("post"):
            fr = ctx["post"](fr.convert("RGBA"), t)
        fr.convert("RGB").save(os.path.join(out, f"{i:04d}.jpg"), quality=93)
    if os.path.exists(tmp):
        os.remove(tmp)
    print(f"{a.shot}: {len(frames)} frames -> {out}")


if __name__ == "__main__":
    main()
