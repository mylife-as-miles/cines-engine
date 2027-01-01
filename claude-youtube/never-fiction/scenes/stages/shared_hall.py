"""Stage: the inside of the ordinary shared house of `drive_night`, the same night: a narrow hall with one cheap ceiling light,
the street's cold lamp broken up in the front door's patterned glass, stairs with a worn carpet, coats, the post. Invented;
nobody there; clean and ordinary, nothing in it that says anything happened. Doors carry no numbers: the keys do.

Cameras
    door_in   down the hall to the front door, its glass lit from the street
    stairs    from the mat, low, up the stairs
    landing   the upstairs passage: a bedroom door standing a hand's width open, only dark inside
    shelf     the post and the keys, the door's cold glass out of focus behind

Light groups: bulb (the ceiling light), street (the glass and what it throws), air (a breath of fill). `street` can breathe
(a car's lights far off), `bulb` can flicker.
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
import drive_night_mats as mt  # noqa: E402
import shared_hall_mats as mm  # noqa: E402
import shared_hall_set as hs  # noqa: E402
from drive_night_geo import Frame, Parts  # noqa: E402

EXPOSURE = 0.0
BULB, COLD = (0.86, 1.0, 0.80), (0.50, 0.77, 1.0)
W, LONG, H, UP = hs.W, hs.LONG, hs.H, hs.UP


def aimed(loc, aim, lens, shift=0.0, fstop=4.0, focus=None, **kw):
    return dict(loc=loc, aim=aim, lens=lens, shift_y=shift, fstop=fstop, focus=focus, **kw)


CAMERAS = {
    "door_in": aimed((0.28, 4.95, 1.28), (0.92, 0.2, 1.28), 28, -0.035, 5.6, "f_door", final_res=(1920, 1080)),
    "stairs": aimed((0.33, 0.42, 1.02), (1.30, 3.30, 1.02), 24, 0.16, 5.6, "f_stairs", final_res=(1920, 1080)),
    "landing": aimed((0.66, 5.05, UP + 1.38), (0.40, 1.9, UP + 1.38), 32, -0.045, 4.0, "f_landing", final_res=(1920, 1080)),
    "shelf": aimed((0.60, 2.62, 1.22), (0.03, 1.30, 1.02), 45, 0.0, 2.8, "f_shelf", final_res=(1920, 1080)),
}
GAINS = dict(bulb=1.0, street=1.0, air=1.0)
TRIM = {}


def build(cast=True):
    t0 = time.time()
    for n in ("bulb", "street", "air"):
        lt.group(n)
    paper, upper, ceil = mm.woodchip("#CDC3A8", 0.6), mm.woodchip("#C3BFAE", 0.4), mm.emulsion("#D8D4C8", 0.1)
    X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    d0, d1, dh = hs.DOOR
    front = Frame((0, 0, 0), (1, 0, 0), (0, 1, 0))
    back = Frame((0, LONG, 0), (1, 0, 0), (0, -1, 0))
    right = Frame((W, 0, 0), (0, 1, 0), (-1, 0, 0))
    left = Frame((0, 0, 0), (0, 1, 0), (1, 0, 0))
    # ---- shell, downstairs
    D1, D2, D3 = (0.30, 1.062), (0.085, 0.847), (4.50, 5.262)
    hs.panel("wall_front", (0, 0, 0), X, Z, (W, H), [(d0, d1, 0, dh)], paper)
    hs.panel("wall_left", (0, 0, 0), Y, Z, (LONG, H), [], paper)
    hs.panel("wall_right", (W, 0, 0), Y, Z, (LONG, H), [(*D1, 0, 1.98), (*D3, 0, 1.98)], paper)
    hs.panel("wall_back", (0, LONG, 0), X, Z, (W, H), [(*D2, 0, 1.98)], paper)
    well = 1.95
    g.obj("ceiling", g.mesh("ceiling", [(0, 0, H), (W, 0, H), (W, well, H), (0, well, H), (hs.SX0 - 0.018, well, H), (hs.SX0 - 0.018, LONG, H), (0, LONG, H), (W, 4.16, H), (W, LONG, H), (hs.SX0 - 0.018, 4.16, H)],
                            polys=[(0, 1, 2, 4, 3), (3, 4, 9, 5, 6), (9, 7, 8, 5)], mats=ceil))
    hs.worn_floor("floor", 0, W, 0, LONG, 0.0, mm.floor_vinyl(), [(0.74, 0.0), (0.66, 0.9), (0.50, 1.6), (0.47, 3.0), (0.47, LONG)])
    B = Parts(80)
    hs.skirting(B, front, 0, W, gaps=[(d0 - 0.07, d1 + 0.07)])
    hs.skirting(B, back, 0, W, gaps=[(D2[0] - 0.07, D2[1] + 0.07)])
    hs.skirting(B, right, 0, hs.SY, gaps=[(D1[0] - 0.07, D1[1] + 0.07)])
    hs.skirting(B, right, 4.2, LONG, gaps=[(D3[0] - 0.07, D3[1] + 0.07)])
    hs.skirting(B, left, 0, LONG)
    hs.casing(B, right, *D1, 0, 1.98)
    hs.casing(B, right, *D3, 0, 1.98)
    hs.casing(B, back, *D2, 0, 1.98)
    for a, b in ((d0 - 0.075, d0 - 0.004), (d1 + 0.004, d1 + 0.075)):
        B.box((a, 0.0, 0), (b, 0.016, dh + 0.075), 0, 0.006, front)
    B.box((d0 - 0.075, 0.0, dh + 0.004), (d1 + 0.075, 0.0162, dh + 0.075), 0, 0.006, front)
    # ---- upstairs
    U1, U2, U3 = (0.10, 0.862), (0.98, 1.742), (4.36, 5.122)
    uf = Frame((0, well, UP), (1, 0, 0), (0, 1, 0))
    ub = Frame((0, LONG, UP), (1, 0, 0), (0, -1, 0))
    ur = Frame((W, 0, UP), (0, 1, 0), (-1, 0, 0))
    ul = Frame((0, 0, UP), (0, 1, 0), (1, 0, 0))
    HU = 2.36
    hs.panel("up_front", (0, well, UP), X, Z, (W, HU), [(*U1, 0, 1.98)], upper)
    hs.panel("up_left", (0, well, UP - 0.2), Y, Z, (LONG - well, HU + 0.2), [], upper)
    hs.panel("up_right", (W, well, H), Y, Z, (LONG - well, HU + 0.2), [(U3[0] - well, U3[1] - well, 0.2, 2.18)], upper)
    hs.panel("up_back", (0, LONG, UP), X, Z, (W, HU), [(*U2, 0, 1.98)], upper)
    hs.panel("up_ceiling", (0, well, UP + HU), X, Y, (W, LONG - well), [], ceil)
    nx = hs.SX0 - 0.018
    hs.worn_floor("up_floor", 0, nx + 0.02, well, 4.16, UP, mm.carpet(kind="hall"), [(0.48, well), (0.48, 4.2)], 0.24, (40, 110))
    hs.worn_floor("up_floor2", 0, W, 4.12, LONG, UP + 0.0006, mm.carpet(kind="hall"), [(0.48, 4.0), (0.62, 4.6), (1.5, 4.5)], 0.26, (60, 60))
    hs.skirting(B, uf, 0, nx, gaps=[(U1[0] - 0.07, U1[1] + 0.07)])
    hs.skirting(B, ub, 0, W, gaps=[(U2[0] - 0.07, U2[1] + 0.07)])
    hs.skirting(B, ur, 4.16, LONG, gaps=[(U3[0] - 0.07, U3[1] + 0.07)])
    hs.skirting(B, ul, well, LONG)
    hs.casing(B, uf, *U1, 0, 1.98)
    hs.casing(B, ub, *U2, 0, 1.98)
    hs.casing(B, ur, *U3, 0, 1.98)
    B.obj("woodwork", mm.gloss("#D3CDBA", 0.5), shade=True, sharp=32)
    # ---- doors
    _, glass, (gc, gw, gh) = hs.front_door(front, d0, d1, dh)
    hs.leaf("door_front_room", right, *D1, 0, 1.98, 1)
    hs.leaf("door_back_room", back, *D2, 0, 1.98, 0)
    hs.leaf("door_kitchen", right, *D3, 0, 1.98, 0)
    hs.leaf("door_up_back", ub, *U2, 0, 1.98, 1)
    hs.leaf("door_up_side", ur, *U3, 0, 1.98, 0)
    hs.leaf("door_ajar", uf, *U1, 0, 1.98, 0, math.radians(7.4))                                 # a hand's width: 98 mm
    dark = mt.dark(0.0015)
    g.obj("dark_room", g.mesh("dark_room", [(x, y, z) for x in (-0.6, 1.6) for y in (well - 2.4, well - 0.125) for z in (UP, UP + 2.3)],
                              [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (0, 2, 6, 4), (1, 5, 7, 3)], mats=dark))
    hs.stairs()
    hs.under_cupboard()
    # ---- what is left in a hall
    hs.mat_coir(0.33, 1.15, 0.07, 0.56)
    hs.radiator(0.0, 1.02, 1.94)
    hs.shelf(0.96, 2.00, 0.90)
    hs.post(0.095, 1.62, 0.9004)
    hs.dish(0.088, 1.20, 0.9004)
    hs.key_rack(0.0, 1.30, 1.32)
    hk = hs.hooks(2.38, 3.40, 1.70)
    hs.coat("parka", hk[0], 0.98, 0.215, mm.fabric("#26324A", 900, 0.72, 0.15, 0.20, tag="parka"), 3, hood=True, lining=mm.fabric("#3A3F48", 300, 0.95, 0.5, 0.2, 0.8, 0.002, "lining"))
    hs.coat("wool", hk[2], 1.02, 0.205, mm.fabric("#6B6660", 380, 0.95, 0.5, 0.25, 0.7, 0.0015, "wool"), 5)
    hs.coat("rain", hk[4], 0.84, 0.200, mm.fabric("#5E2F36", 1100, 0.55, 0.10, 0.15, tag="rain"), 8)
    S = Parts(81)
    hs.small(S)
    S.obj("fittings_in", [mm.plastic("#D8D3C4", 0.34), mm.plastic("#141414", 0.6)], shade=True, sharp=32)
    # ---- light
    shade = hs.ceiling_light(0.50, 2.18, H, BULB, 7.0)
    lamp = g.area("bulb_light", (0.50, 2.18, H - 0.098), (0.17, 0.17), 15.0, BULB, (0.50, 2.18, 0))
    lamp.data.shape = "DISK"
    side = g.point("bulb_side", (0.50, 2.18, H - 0.115), 4.0, BULB, 0.06)                          # what the drum gives sideways, up the well
    lt.group("bulb", shade, lamp, side)
    cold = g.area("street_in", (gc[0], 0.012, gc[2]), (gw * 0.96, gh * 0.96), 10.0, COLD, (gc[0] - 0.25, 1.6, 0.05), glossy=False)
    lt.group("street", cold, glass)
    for n, p in (("f_door", (0.8, 0.0, 1.3)), ("f_stairs", (1.1, 2.0, 0.9)), ("f_landing", (0.5, well, UP + 1.1)), ("f_shelf", (0.06, 1.52, 0.95))):
        g.empty(n, p)
    w = bpy.data.worlds.new("hall")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value, bg.inputs[1].default_value = (0.16, 0.30, 0.42, 1), 0.05
    w.lightgroup = "air"
    sk.render = render
    print(f"  hall {time.time() - t0:.0f} s, {sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')} faces", flush=True)


def render(path, spp=64, res=(1920, 1080), exposure=0.0, noise_threshold=0.02, **_):
    sc = bpy.context.scene
    n = sc.camera.get("stage_camera", "door_in")
    sc.camera.data.shift_y = CAMERAS[n].get("shift_y", 0.0)
    sc.camera.data.clip_start = 0.02
    lt.settings(spp, res, noise_threshold, 9, clamp=3.0)
    sc.cycles.diffuse_bounces = 5
    L = lt.layers(res, keep=f"shared_hall_{n}")
    lt.develop(L, dict(GAINS, **TRIM.get(n, {})), path, exposure, halo=((4, 0.03), (16, 0.03), (60, 0.025)))
