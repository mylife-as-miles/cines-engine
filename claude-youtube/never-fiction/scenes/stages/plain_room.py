"""Stage: one rented double room on a winter afternoon, before anyone comes. A made bed, a folded towel, a lamp, a wardrobe,
a curtain, a small window with a winter sky. Invented, ordinary, a little sad. Nothing else is ever in this room, and nobody.

Cameras
    wide      from the door's corner: bed, lamp, window, the edge of the wardrobe
    bed       the foot of the bed and the towel, the pillows behind, the curtain's edge
    window    the small window, its sky, the curtain
    door      from inside: the closed door, a line of hall light under it

Light groups: sky (what the window lets in), sun (the last pale sun on the wall, no gold in it), view (the sky one sees), hall
(the line under the door). The curtains have a shape key "air" for a draught.
"""
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(HERE, "..", "..", "..", "noir-kit"), os.path.join(HERE, ".."), HERE):
    sys.path.insert(0, p)
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import setkit as sk  # noqa: E402
import drive_night_geo as g  # noqa: E402
import drive_night_light as lt  # noqa: E402
import drive_night_plants as pl  # noqa: E402
import plain_room_set as ps  # noqa: E402
import shared_hall_mats as mm  # noqa: E402
import shared_hall_set as hs  # noqa: E402
from drive_night_geo import Frame, Parts  # noqa: E402
from drive_night_nodes import Mat, lin  # noqa: E402

EXPOSURE = 0.0
W, D, H = ps.W, ps.D, ps.H
SKY, SUN, BULB = (0.70, 0.84, 1.0), (1.0, 0.955, 0.925), (0.86, 1.0, 0.80)


def aimed(loc, aim, lens, shift=0.0, fstop=4.0, focus=None, **kw):
    return dict(loc=loc, aim=aim, lens=lens, shift_y=shift, fstop=fstop, focus=focus, final_res=(1920, 1080), **kw)


CAMERAS = {
    "wide": aimed((3.03, 0.26, 1.36), (1.12, 2.36, 1.36), 23, -0.095, 5.6, "f_wide"),
    "bed": aimed((2.50, 0.86, 1.06), (0.62, 1.86, 0.74), 35, 0.0, 3.2, "f_towel"),
    "window": aimed((2.02, 1.22, 1.24), (1.30, D, 1.40), 38, 0.0, 3.2, "f_window"),
    "door": aimed((0.98, 2.74, 1.10), (2.66, 0.0, 1.10), 42, -0.02, 4.0, "f_door"),
}
GAINS = dict(sky=1.0, sun=1.0, view=1.0, hall=1.0)
TRIM = {}


def sky_card():
    """The winter sky outside, and only its picture: it gives the room no light of its own."""
    T = Mat("winter sky")
    u, v, _ = T.sep(T.uv())
    q = T.comb(u * 2.6, v * 5.2, 0.0)
    n = T.noise(T.warp(q, 0.35, 1.2), 1.0, 5, 0.58)
    m = T.noise(T.warp(T.comb(u * 6.0, v * 15.0, 4.0), 0.3, 2.0), 1.0, 4, 0.6)
    c = T.stops(v, (0.0, (0.70, 0.71, 0.74)), (0.34, (0.62, 0.68, 0.76)), (0.62, (0.40, 0.49, 0.61)), (1.0, (0.27, 0.36, 0.49)))
    c = T.mix((n * 0.7 + m * 0.3).ramp(0.40, 0.66) * 0.75, c, (0.80, 0.82, 0.86))
    c = T.mix((n * 0.5 + m * 0.5).ramp(0.50, 0.30) * 0.45, c, (0.27, 0.33, 0.42))
    T.surface(T.shader("ShaderNodeEmission", Color=c, Strength=1.0))
    T.m.cycles.emission_sampling = "NONE"
    y = D + 34
    o = g.obj("sky_card", g.mesh("sky_card", [(-34, y, -14), (36, y, -14), (36, y, 26), (-34, y, 26)], [(0, 1, 2, 3)], mats=T.m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]))
    o.visible_diffuse = o.visible_shadow = o.visible_volume_scatter = False
    return o


def outside():
    """Across the gardens: a few roofs in the haze and one bare tree. Soft, far, nowhere."""
    def far(name, hexa, haze):
        T = Mat(name)
        P = T.pos()
        c = T.times(lin(hexa), T.noise(P, 1.5, 4, 0.62).ramp(0.2, 0.8, 0.7, 1.25))
        course = ((T.xyz()[2] * math.pi * 2 / 0.20).sin()).ramp(-0.6, 0.6, 0.82, 1.08)
        T.surface(T.shader("ShaderNodeEmission", Color=T.mix(haze, T.times(c, course), (0.52, 0.57, 0.64)), Strength=1.0))
        T.m.cycles.emission_sampling = "NONE"
        return T.m
    obs = []
    brick, roof, stack = far("far brick", "#7E5B4C", 0.36), far("far roof", "#4A4440", 0.34), far("far stack", "#6B4B40", 0.34)
    x = -19.0
    rs = np.random.RandomState(4)
    for i in range(6):
        w, y = rs.uniform(8.0, 9.6), D + 21 + rs.uniform(-0.6, 0.6)
        e, r = 1.15 + rs.uniform(-0.25, 0.25), 3.35 + rs.uniform(-0.25, 0.3)
        V = [(x, y, -6), (x + w, y, -6), (x + w, y, e), (x, y, e), (x, y - 0.35, e - 0.12), (x + w, y - 0.35, e - 0.12), (x + w, y + 4, r), (x, y + 4, r), (x + w, y + 8, e), (x, y + 8, e)]
        obs.append(g.obj(f"far_house{i}", g.mesh("far", V, polys=[(0, 1, 2, 3), (4, 5, 6, 7), (2, 1, 8), (3, 9, 7), (2, 8, 6), (7, 6, 8, 9)], mats=[brick, roof], mi=np.array([0, 1, 0, 0, 0, 1]))))
        B = Parts(i)
        cx = x + (1.2 if i % 2 else w - 1.2)
        B.box((cx - 0.35, y + 3.6, r - 0.9), (cx + 0.35, y + 4.4, r + 1.0), 0, 0.01)
        for k in (-0.17, 0.17):
            B.rod((cx + k, y + 4.0, r + 1.0), (cx + k, y + 4.0, r + 1.36), 0.10, 0.085, 0, 12)
        obs.append(B.obj(f"far_stack{i}", stack))
        x += w + rs.uniform(1.6, 3.2)
    r = pl.tree("garden_tree", 0.15, D + 8.6, 7.4, 0.10, 12, pl.CHERRY, (0.05, 0.02), -3.4)
    T = Mat("tree in haze")
    T.surface(T.shader("ShaderNodeEmission", Color=(0.085, 0.082, 0.085), Strength=1.0))
    T.m.cycles.emission_sampling = "NONE"
    for o in (r if isinstance(r, (tuple, list)) else [r]):
        o.data.materials.clear()
        o.data.materials.append(T.m)
        obs.append(o)
    for o in obs:
        o.visible_diffuse = o.visible_shadow = False
    return obs


def build(cast=True):
    t0 = time.time()
    for n in ("sky", "sun", "view", "hall"):
        lt.group(n)
    wall, ceil = mm.emulsion("#C3C8BF", 0.45), mm.emulsion("#CFD0CA", 0.1)
    X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    d0, d1, dh = ps.DOOR
    u0, u1, z0, z1 = ps.WIN
    hs.panel("room_door_wall", (0, 0, 0), X, Z, (W, H), [(d0, d1, 0, dh)], wall)
    hs.panel("room_window_wall", (0, D, 0), X, Z, (W, H), [(u0, u1, z0, z1)], wall)
    hs.panel("room_head_wall", (0, 0, 0), Y, Z, (D, H), [], wall)
    hs.panel("room_far_wall", (W, 0, 0), Y, Z, (D, H), [], wall)
    hs.panel("room_ceiling", (0, 0, H), X, Y, (W, D), [], ceil)
    hs.worn_floor("room_floor", 0, W, -0.02, D, 0.0, ps.pile(), [(2.78, -0.2), (2.62, 0.7), (2.30, 1.3), (2.16, 2.5)], 0.24, (110, 100))
    fd, fw = Frame((0, 0, 0), X, Y), Frame((0, D, 0), X, (0, -1, 0))
    fl, fr = Frame((0, 0, 0), Y, X), Frame((W, 0, 0), Y, (-1, 0, 0))
    B = Parts(90)
    hs.skirting(B, fd, 0, W, gaps=[(d0 - 0.072, d1 + 0.072)])
    for f, L in ((fw, W), (fl, D), (fr, D)):
        hs.skirting(B, f, 0, L)
    hs.casing(B, fd, d0, d1, 0, dh)
    B.obj("room_woodwork", mm.gloss("#D2CFC0", 0.5), shade=True, sharp=32)
    hs.leaf("room_door", fd, d0, d1, 0.004, dh - 0.004, 0, 0.0, mm.gloss("#CFCCBC", 0.4), lock=False)
    ps.snib(fd, d0, d1)
    ps.switch(fd, d0 - 0.19)
    duvet, G = ps.bed()
    ps.towel(G)
    ps.lamp(ps.cabinet())
    ps.wardrobe()
    panes = ps.window()
    ps.curtains()
    lt.group("view", sky_card(), *outside())
    # ---- light: an overcast sky through the window, guided by a portal; a low pale sun; the hall's bulb under the door
    w = bpy.data.worlds.new("winter day")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc, sp, cr = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sp.inputs[0])
    nt.links.new(sp.outputs["Z"], cr.inputs[0])
    e = cr.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.16, 0.17, 0.16, 1)
    e[1].position, e[1].color = 1.0, (0.86 * SKY[0], 0.92 * SKY[1], SKY[2], 1)
    for p, c in ((0.02, (0.55, 0.60, 0.66, 1)), (0.25, (0.62, 0.74, 0.90, 1))):
        k = e.new(p)
        k.color = c
    nt.links.new(cr.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = 6.0
    w.lightgroup = "sky"
    w.cycles_visibility.camera = False
    li = bpy.data.lights.new("window_portal", "AREA")
    li.shape, li.size, li.size_y = "RECTANGLE", u1 - u0 + 0.06, z1 - z0 + 0.06
    li.cycles.is_portal = True
    po = g.link(bpy.data.objects.new("window_portal", li))
    po.matrix_world = g.look_matrix(((u0 + u1) / 2, D + 0.26, (z0 + z1) / 2), ((u0 + u1) / 2, D - 1, (z0 + z1) / 2))
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy, sun.color, sun.angle = 5.0, SUN, math.radians(1.6)
    so = g.link(bpy.data.objects.new("sun", sun))
    az, el = math.radians(40), math.radians(9.5)
    dr = np.array((-math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), -math.sin(el)))
    so.matrix_world = g.look_matrix((0, 0, 5), tuple(np.array((0, 0, 5)) + dr))
    lt.group("sun", so)
    hall = Mat("hall light under the door")
    hall.surface(hall.shader("ShaderNodeEmission", Color=BULB, Strength=1.0))
    hl = g.obj("hall_light", g.mesh("hall_light", [(d0, -0.30, 0.001), (d1, -0.30, 0.001), (d1, -0.06, 0.001), (d0, -0.06, 0.001), (d0, -0.30, 0.12), (d1, -0.30, 0.12)], [(0, 1, 2, 3), (1, 0, 4, 5)], mats=hall.m))
    back = Mat("behind the door")
    back.set(color=(0.01, 0.01, 0.01), rough=1.0)
    g.obj("hall_dark", g.mesh("hall_dark", [(d0 - 0.2, -0.13, 0.02), (d1 + 0.2, -0.13, 0.02), (d1 + 0.2, -0.13, dh + 0.1), (d0 - 0.2, -0.13, dh + 0.1)], [(0, 1, 2, 3)], mats=back.m))
    lt.group("hall", hl)
    for n, p in (("f_wide", (1.25, 2.2, 0.9)), ("f_towel", (ps.BED[0] + 1.42, ps.BED[1] - 0.2, 0.60)), ("f_window", (1.45, D - 0.1, 1.45)), ("f_door", ((d0 + d1) / 2, 0.02, 1.0))):
        g.empty(n, p)
    sk.render = render
    print(f"  room {time.time() - t0:.0f} s, {sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')} faces", flush=True)


def render(path, spp=64, res=(1920, 1080), exposure=0.0, noise_threshold=0.02, **_):
    sc = bpy.context.scene
    n = sc.camera.get("stage_camera", "wide")
    sc.camera.data.shift_y = CAMERAS[n].get("shift_y", 0.0)
    sc.camera.data.clip_start = 0.02
    lt.settings(spp, res, noise_threshold, 9, clamp=3.0)
    sc.cycles.diffuse_bounces = 6
    L = lt.layers(res, keep=f"plain_room_{n}")
    lt.develop(L, dict(GAINS, **TRIM.get(n, {})), path, exposure, halo=((3, 0.03), (14, 0.035), (60, 0.03)))
