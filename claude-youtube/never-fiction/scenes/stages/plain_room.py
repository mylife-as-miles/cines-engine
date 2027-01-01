"""Stage: one rented double room on a winter afternoon, before anyone comes. A made bed, a folded towel, a lamp, a wardrobe,
a curtain, a small window with a winter sky. Invented, ordinary, a little sad. Nothing else is ever in this room, and nobody.
It is an imagined room ("Picture the room...") and the film sees it once.

Cameras
    back_out  the one the film uses: from beside the bed the camera backs out of the door on to the landing of `shared_hall`, and
              the door closes. pose("back_out", t) sets camera, door and curtain at t seconds (5.0 s long); AT=<t> does it for a
              still. In the last second only the shut door is seen, with daylight under it.
    wide      from the door's corner: bed, lamp, window, the edge of the wardrobe
    bed       the foot of the bed and the towel, the pillows behind, the curtain's edge
    window    the small window, its sky, the curtain

Light groups: sky (what the window lets in), sun (the last pale sun on the wall, no gold in it), view (the sky one sees), hall
(the dim day on the landing). The curtains have a shape key "air" for a draught.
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
import drive_night_depth as dp  # noqa: E402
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
    return dict(loc=loc, aim=aim, lens=lens, shift_y=shift, fstop=fstop, focus=focus, final_res=(1280, 720), **kw)


CAMERAS = {
    "back_out": aimed((2.72, 1.02, 1.42), (1.30, 2.90, 1.20), 23, -0.02, 5.6, "f_wide"),
    "wide": aimed((3.03, 0.26, 1.36), (1.12, 2.36, 1.36), 23, -0.095, 5.6, "f_wide"),
    "bed": aimed((2.50, 0.86, 1.06), (0.62, 1.86, 0.74), 35, 0.0, 3.2, "f_towel"),
    "window": aimed((2.02, 1.22, 1.24), (1.30, D, 1.40), 38, 0.0, 3.2, "f_window"),
}
CAMERAS["back_out_afternoon"] = dict(CAMERAS["back_out"], base="back_out")                 # its name in design/SHOTPLAN.md
GAINS = dict(sky=6.0, sun=1.5, view=2.0, hall=0.85)
TRIM = {}
OFF = (1.42, -5.52, -2.60)                                 # shared_hall's own coordinates + OFF = this room's: its landing lies outside this door
SET = {}


def sky_card():
    """The winter sky outside, and only its picture: it gives the room no light of its own."""
    T = Mat("winter sky")
    u, v, _ = T.sep(T.uv())
    q = T.comb(u * 2.6, v * 5.2, 0.0)
    n = T.noise(T.warp(q, 0.35, 1.2), 1.0, 5, 0.58)
    m = T.noise(T.warp(T.comb(u * 6.0, v * 15.0, 4.0), 0.3, 2.0), 1.0, 4, 0.6)
    low = v.ramp(0.375, 0.47)                                                               # under the skyline: gardens and hedges in the haze, never a white ground
    c = T.stops(v, (0.0, (0.15, 0.175, 0.165)), (0.335, (0.20, 0.23, 0.225)), (0.372, (0.33, 0.37, 0.38)), (0.40, (0.62, 0.67, 0.74)), (0.62, (0.40, 0.49, 0.61)), (1.0, (0.27, 0.36, 0.49)))
    c = T.mix((n * 0.7 + m * 0.3).ramp(0.40, 0.66) * low * 0.75, c, (0.80, 0.82, 0.86))
    c = T.mix((n * 0.5 + m * 0.5).ramp(0.50, 0.30) * low * 0.45, c, (0.27, 0.33, 0.42))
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


def landing():
    """The landing of shared_hall outside this door: the same paper, paint, carpet, and the door itself on its hinge."""
    have = set(bpy.data.objects)
    X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    upper, ceil = mm.woodchip("#C3BFAE", 0.4), mm.emulsion("#D8D4C8", 0.1)
    LONG, UP, HW, HU, y0 = 5.40, 2.60, 1.87, 2.36, 3.30
    U2, U3 = (0.98, 1.742), (4.36, 5.122)
    ub, ur, ul = Frame((0, LONG, UP), X, (0, -1, 0)), Frame((HW, 0, UP), Y, (-1, 0, 0)), Frame((0, 0, UP), Y, X)
    hs.panel("land_back", (0, LONG, UP), X, Z, (HW, HU), [(*U2, 0, 1.98)], upper)
    hs.panel("land_left", (0, y0, UP), Y, Z, (LONG - y0, HU), [], upper)
    hs.panel("land_right", (HW, y0, UP), Y, Z, (LONG - y0, HU), [(U3[0] - y0, U3[1] - y0, 0, 1.98)], upper)
    hs.panel("land_behind", (0, y0, UP), X, Z, (HW, HU), [], upper)
    hs.panel("land_ceiling", (0, y0, UP + HU), X, Y, (HW, LONG - y0), [], ceil)
    hs.worn_floor("land_floor", 0, HW, y0, LONG + 0.085, UP, mm.carpet(kind="hall"), [(0.48, 3.3), (0.62, 4.6), (1.36, 4.9), (1.36, 5.5)], 0.26, (60, 70))
    B = Parts(83)
    hs.skirting(B, ub, 0, HW, gaps=[(U2[0] - 0.07, U2[1] + 0.07)])
    hs.skirting(B, ur, y0, LONG, gaps=[(U3[0] - 0.07, U3[1] + 0.07)])
    hs.skirting(B, ul, y0, LONG)
    hs.architrave(B, ub, *U2, 0, 1.98)
    hs.casing(B, ur, *U3, 0, 1.98)
    B.obj("land_woodwork", mm.gloss("#D3CDBA", 0.5), shade=True, sharp=32)
    hs.leaf("land_side_door", ur, *U3, 0, 1.98, 0)
    R = Parts(84)                                                                            # the strip where the two carpets meet
    R.box((U2[0] + 0.002, LONG + 0.066, UP - 0.002), (U2[1] - 0.002, LONG + 0.104, UP + 0.0045), 0, 0.0018)
    for k in range(4):
        x = U2[0] + 0.08 + 0.20 * k
        R.rod((x, LONG + 0.085, UP + 0.004), (x, LONG + 0.085, UP + 0.0056), 0.0045, 0.0035, 0, 12)
    R.obj("door_strip", mm.metal("#A39C88", 0.34), shade=True, sharp=32)
    door = hs.leaf("room_door", ub, *U2, 0, 1.98, 1, foot=0.0115)
    day = g.area("landing_day", (0.55, 3.62, UP + 1.75), (0.9, 1.1), 7.0, (0.80, 0.90, 1.0), (1.30, LONG, UP + 0.9), glossy=False)
    lt.group("hall", day)
    for o in set(bpy.data.objects) - have:
        o.location = [a + b for a, b in zip(o.location, OFF)]
    bpy.context.view_layer.update()
    SET["hinge"] = hs.pivot("room_hinge", (U2[1] + OFF[0] - 0.002, 0.002, 0.0))
    hs.hang(door, SET["hinge"])
    B = Parts(85)                                                                            # the room's side of it: lever and turn
    fd = Frame((0, -0.0059, 0), X, Y)
    k, lz = ps.DOOR[0] + 0.058, 1.00
    B.box((k - 0.021, 0.0, lz - 0.085), (k + 0.021, 0.006, lz + 0.085), 0, 0.002, fd)
    B.rod(fd(k, 0.006, lz + 0.020), fd(k, 0.050, lz + 0.020), 0.0095, None, 0, 14)
    B.beam(fd(k - 0.004, 0.048, lz + 0.020), fd(k + 0.112, 0.052, lz + 0.016), 0.017, 0.015, 0, c=0.005)
    hs.hang(B.obj("room_lever", mm.metal("#B3AFA4", 0.30), shade=True, sharp=32), SET["hinge"])


def build(cast=True):
    t0 = time.time()
    lt.leash(float(os.environ.get("LEASH", 3.0)))
    wall, ceil = mm.emulsion("#C3C8BF", 0.45), mm.emulsion("#CFD0CA", 0.1)
    X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    d0, d1, dh = ps.DOOR
    u0, u1, z0, z1 = ps.WIN
    hs.panel("room_door_wall", (0, 0, 0), X, Z, (W, H), [(d0, d1, 0, dh)], wall)
    hs.panel("room_window_wall", (0, D, 0), X, Z, (W, H), [(u0, u1, z0, z1)], wall)
    hs.panel("room_head_wall", (0, 0, 0), Y, Z, (D, H), [], wall)
    hs.panel("room_far_wall", (W, 0, 0), Y, Z, (D, H), [], wall)
    hs.panel("room_ceiling", (0, 0, H), X, Y, (W, D), [], ceil)
    hs.worn_floor("room_floor", 0, W, -0.024, D, 0.0, ps.pile(), [(2.78, -0.2), (2.62, 0.7), (2.30, 1.3), (2.16, 2.5)], 0.24, (110, 100))
    fd, fw = Frame((0, 0, 0), X, Y), Frame((0, D, 0), X, (0, -1, 0))
    fl, fr = Frame((0, 0, 0), Y, X), Frame((W, 0, 0), Y, (-1, 0, 0))
    B = Parts(90)
    hs.skirting(B, fd, 0, W, gaps=[(d0 - 0.072, d1 + 0.072)])
    for f, L in ((fw, W), (fl, D), (fr, D)):
        hs.skirting(B, f, 0, L)
    hs.casing(B, fd, d0, d1, 0, dh, stop=(-0.075, -0.045))
    B.obj("room_woodwork", mm.gloss("#D2CFC0", 0.5), shade=True, sharp=32)
    landing()
    ps.switch(fd, d0 - 0.19)
    duvet, G = ps.bed()
    ps.towel(G)
    ps.lamp(ps.cabinet())
    ps.wardrobe()
    ps.socket()
    ps.heating()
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
    lt.group("sky", w)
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
    for n, p in (("f_wide", (1.25, 2.2, 0.9)), ("f_towel", (ps.BED[0] + 1.42, ps.BED[1] - 0.2, 0.60)), ("f_window", (1.45, D - 0.1, 1.45))):
        g.empty(n, p)
    sk.render = render
    print(f"  room {time.time() - t0:.0f} s, {sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')} faces", flush=True)


# ---------------------------------------------------------------- what moves
def ease(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * t * (t * (6 * t - 15) + 10)


def pose(n, t=0.0):
    """Camera, door and curtain t seconds into the shot."""
    for o, k, w in (("curtain_left", 0.05, 0.9), ("curtain_right", 0.16, 1.25)):                     # a breath of air from the old window
        bpy.data.objects[o].data.shape_keys.key_blocks["air"].value = k * (1 + 0.8 * math.sin(t * w + 0.7) + 0.3 * math.sin(t * w * 2.3))
    door = 89.0
    if n == "back_out":
        cam = bpy.context.scene.camera
        k = ease(0.0, 3.3, t)                                                                # backwards, over the threshold
        p = np.array((2.72, 1.02, 1.42)) * (1 - k) + np.array((2.89, -1.10, 1.38)) * k
        p[2] += 0.006 * math.sin(t * 5.2) * 4 * k * (1 - k)                                  # somebody's steps, only just
        h = ease(0.3, 3.6, t)
        az, el = math.radians(-36.0 + 30.5 * h), math.radians(-5.5 + 1.5 * h)
        aim = p + 3 * np.array((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
        cam.matrix_world = g.look_matrix(tuple(p), tuple(aim))
        cam.data.dof.focus_object = None
        cam.data.dof.focus_distance = 2.2 * (1 - h) + 1.10 * h
        u = min(max((t - 2.35) / 1.95, 0.0), 1.0)                                            # drawn to, slower at the last
        door = 89.0 * (1 - (1 - (1 - u) ** 2.1) * ease(0.0, 0.35, u))
    SET["hinge"].rotation_euler.z = -math.radians(door)
    bpy.context.view_layer.update()
    return door


def one_light(mix=None):
    """For a clip: the gains go into the lamps and one light group is left, so each picture is cleaned once instead of four times."""
    k = dict(GAINS, **(mix or {}))
    vl, w, seen = bpy.context.view_layer, bpy.context.scene.world, set()
    w.node_tree.nodes["Background"].inputs[1].default_value *= k["sky"]
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.lightgroup:
            o.data.energy *= k[o.lightgroup]
        elif o.lightgroup == "view":
            for m in o.data.materials:
                if m.name not in seen:
                    seen.add(m.name)
                    for nd in m.node_tree.nodes:
                        if nd.type == "EMISSION":
                            nd.inputs["Strength"].default_value *= k["view"]
    for q in list(vl.lightgroups):
        vl.lightgroups.remove(q)
    vl.lightgroups.add(name="all")
    w.lightgroup = "all"
    for o in bpy.data.objects:
        if o.lightgroup or o.type == "LIGHT":
            o.lightgroup = "all"


def clay_state(n, c):
    pose(n, 0.0)


def render(path, spp=64, res=(1920, 1080), exposure=0.0, noise_threshold=0.02, **_):
    sc = bpy.context.scene
    n = sc.camera.get("stage_camera", "wide")
    n = CAMERAS[n].get("base", n)
    sc.camera.data.shift_y = CAMERAS[n].get("shift_y", 0.0)
    sc.camera.data.clip_start = 0.02
    lt.settings(spp, res, noise_threshold, 9, clamp=3.0)
    sc.cycles.diffuse_bounces = 6
    for i, t in enumerate(float(q) for q in os.environ.get("AT", "0").split(",")):          # AT=0,2.4,4.8: several moments from one build
        pose(n, t)
        L = lt.layers(res, keep=f"plain_room_{n}_{t:g}")
        mix = dict(GAINS, **TRIM.get(n, {}))
        mix.update({a.split(":")[0]: float(a.split(":")[1]) for a in os.environ.get("MIX", "").split(",") if ":" in a})
        lt.develop(L, mix, path if i == 0 else path.replace(".png", f"_t{t:g}.png"), exposure, halo=((2.2, 0.03),))
        name = os.path.splitext(os.path.basename(path))[0]
        if name.startswith("final_") and i == 0:
            dp.save(os.path.dirname(os.path.abspath(path)), name, "plain_room", solid=("pane", "glass"))
