"""Stage: the inside of the ordinary shared house of `drive_night`: a narrow hall with one cheap ceiling light, the street's
cold lamp broken up in the front door's patterned glass, stairs with a worn carpet, coats, the post; upstairs a short landing
and a shut bedroom door. Invented; nobody there; clean and ordinary. Doors carry no numbers: the keys do.

What the narration says of this hall is never shown, and the pictures do not deny it either: `stairs`, `guest` and
`front_door` are framed above the floor.

Cameras (state)
    landing     (police)   coming up the stairs: a shut door, white light under it, room for an officer's back
    door_line   (evening)  the same door from the carpet: a line of light
    front_door  (night)    the front door swinging shut, the street's light going out of the hall with it
    stairs      (night)    the hall, empty, one cheap light
    key         (night)    the night latch from inside: somebody outside turns a key, so the knob turns and the bolt draws back
    mat         (night)    low over the mat: a key with a plain tag drops into the picture and lies still
                (police)   STATE=police: the same key, the same place, the door open, blue light, room for boots
    guest       (night)    from the doorstep: the guest at the foot of the stairs, seen from behind
    door_in, shelf         spares

Moving things run on one clock: pose(camera, t) sets everything to t seconds; AT=<t> in the environment does it for a still.
Lights that can move without a new render are light groups: bulb (can flicker), pane (the street in the glass), street (what
comes through the open door), blue (the patrol light), line0..line2 (a step behind the door darkens one after the other), air;
upstairs also rise_left, rise_right (the hall lamp coming up the stairs, with the shadows of the spindles) and touch (the patrol
light on one door frame). Every picture has one light that explains it; none is warm.
SPOTS says who stands where; the empties guest_spot, officer_a_spot, officer_b_spot go there, -y of the empty is their front.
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
import drive_night_mats as mt  # noqa: E402
import shared_hall_mats as mm  # noqa: E402
import shared_hall_set as hs  # noqa: E402
from drive_night_geo import Frame, Parts  # noqa: E402
from drive_night_nodes import Mat  # noqa: E402

EXPOSURE = 0.0
BULB, COLD = (0.82, 0.955, 1.0), (0.50, 0.77, 1.0)              # a cheap cold lamp: nothing in this house is warm
W, LONG, H, UP = hs.W, hs.LONG, hs.H, hs.UP


def aimed(loc, aim, lens, shift=0.0, fstop=4.0, focus=None, **kw):
    return dict(loc=loc, aim=aim, lens=lens, shift_y=shift, fstop=fstop, focus=focus, **kw)


def view(loc, az, el, lens, shift=0.0, fstop=4.0, focus=None, **kw):
    """Look az degrees to the right of +y (into the house), el up."""
    a, e = math.radians(az), math.radians(el)
    return aimed(loc, (loc[0] + 10 * math.sin(a) * math.cos(e), loc[1] + 10 * math.cos(a) * math.cos(e), loc[2] + 10 * math.sin(e)), lens, shift, fstop, focus, **kw)


CAMERAS = {
    "landing": view((1.62, 2.48, UP + 0.84), -9.5, 0.0, 22, 0.004, 4.0, "f_room", state="police"),
    "door_line": aimed((0.90, 4.36, UP + 0.17), (1.33, 5.40, UP + 0.13), 32, 0.03, 2.8, "f_line", state="evening"),
    "front_door": aimed((0.44, 3.60, 1.36), (0.80, 0.0, 1.33), 32, 0.030, 4.0, "f_door", state="night"),
    "stairs": aimed((0.33, 0.24, 1.46), (1.00, 3.00, 1.80), 24, 0.0, 5.6, "f_stairs", state="night"),
    "key": aimed((0.600, 0.370, 1.420), (0.408, -0.016, 1.338), 62, 0.0, 4.0, "f_latch", state="night"),
    "mat": view((0.634, 0.331, 0.1430), 163.8, -25.5, 38, 0.0, 11.0, "f_key", state="night"),            # down at the key at 31 degrees: edge-on, a key is a blade
    "guest": aimed((0.80, -1.08, 1.53), (0.94, 1.20, 1.53), 32, 0.060, 2.8, "guest_spot", state="night", focus_up=1.45),
    "door_in": aimed((0.28, 4.95, 1.28), (0.92, 0.2, 1.28), 28, -0.035, 5.6, "f_door", state="night"),
    "shelf": aimed((0.60, 2.62, 1.22), (0.03, 1.30, 1.02), 45, 0.0, 2.8, "f_shelf", state="night"),
}
for c in CAMERAS.values():
    c["final_res"] = (1280, 720)
for q in ("landing police", "door_line evening", "front_door night", "key night", "guest night", "mat night", "mat police"):    # the names of design/SHOTPLAN.md
    n, s = q.split()
    CAMERAS[f"{n}_{s}"] = dict(CAMERAS[n], base=n, state=s)

SPOTS = {                                                  # x, y, floor, the way they face (degrees right of +y)
    "landing": dict(officer_a=(0.70, 4.92, UP, 16.0)),
    "guest": dict(guest=(1.10, 1.04, 0.0, 12.0)),
    "key": dict(guest=(0.66, -0.62, 0.0, 0.0)),
    "mat": dict(officer_a=(0.92, -0.30, 0.0, 4.0), officer_b=(0.52, -0.85, -0.15, 0.0)),
}
LINE = ("line0", "line1", "line2")
UPSTAIRS = ("landing", "door_line")
SWEEP = tuple(f"sweep{k}{i}" for k in "ab" for i in range(7))
RISE_L, RISE_R = "rise_left", "rise_right"                  # the hall lamp coming up the stairs, past the spindles, or up the well itself
STATES = {
    "night": dict(groups=("bulb", "pane", "street", "air")),
    "evening": dict(groups=("bulb", "pane", "street", "air") + LINE),
    "police": dict(groups=("bulb", "pane", "street", "air", "blue") + LINE),
}
GAINS = dict()
STATE_GAINS = {"evening": dict(bulb=0.45)}
TRIM = {"landing": dict(blue=0.0, rise_left=0.60, rise_right=0.20), "door_line": dict(rise_left=0.32, rise_right=0.14), "mat": dict(bulb=2.8, pane=1.5, rake=0.45, glint=2.3, sill=1.0)}                          # upstairs the patrol light is one touch on the right-hand frame (touch), nowhere else
STILL = {"front_door": 1.45, "key": 1.10, "mat": 4.0}      # the moment a still shows, in seconds
SET = {}


def build(cast=True):
    t0 = time.time()
    SET["cast"] = cast
    lt.leash(float(os.environ.get("LEASH", 3.0)))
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
    hs.worn_floor("up_floor2", 0, W, 4.12, LONG + 0.07, UP + 0.0006, mm.carpet(kind="hall"), [(0.48, 4.0), (0.62, 4.6), (1.5, 4.5)], 0.26, (60, 60))
    hs.skirting(B, uf, 0, nx, gaps=[(U1[0] - 0.07, U1[1] + 0.07)])
    hs.skirting(B, ub, 0, W, gaps=[(U2[0] - 0.07, U2[1] + 0.07)])
    hs.skirting(B, ur, 4.16, LONG, gaps=[(U3[0] - 0.07, U3[1] + 0.07)])
    hs.skirting(B, ul, well, LONG)
    hs.casing(B, uf, *U1, 0, 1.98)
    hs.casing(B, ub, *U2, 0, 1.98)
    hs.casing(B, ur, *U3, 0, 1.98)
    B.obj("woodwork", mm.gloss("#D3CDBA", 0.5), shade=True, sharp=32)
    # ---- doors
    _, glass, blue, (gc, gw, gh), hinge = hs.front_door(front, d0, d1, dh)
    hs.outside()
    hs.leaf("door_front_room", right, *D1, 0, 1.98, 1)
    hs.leaf("door_back_room", back, *D2, 0, 1.98, 0)
    hs.leaf("door_kitchen", right, *D3, 0, 1.98, 0)
    hs.leaf("door_up_back", ub, *U2, 0, 1.98, 1, foot=0.0115)                                    # the room of `plain_room`
    SET["line"] = hs.light_under(ub, *U2, 0.0115)
    hs.leaf("door_up_side", ur, *U3, 0, 1.98, 0)
    hs.leaf("door_up_front", uf, *U1, 0, 1.98, 0)
    hs.stairs()
    hs.under_cupboard()
    # ---- what is left in a hall
    hs.mat_coir(0.33, 1.15, 0.07, 0.56)
    hs.radiator(0.0, 1.02, 1.94)
    hs.shelf(0.96, 2.00, 0.90)
    hs.post(0.095, 1.62, 0.9004)
    hs.dish(0.088, 1.20, 0.8960)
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
    cold_blue = g.area("blue_in", (gc[0], 0.013, gc[2]), (gw * 0.96, gh * 0.96), 9.0, (0.03, 0.17, 1.0), (gc[0] + 0.5, 2.2, 2.0), glossy=False)
    for o in (cold, cold_blue):
        hs.hang(o, hinge)
    lt.group("pane", cold, glass)
    lt.group("blue", cold_blue, blue)
    # the street lamp of drive_night, and a patrol car's light, for when the door stands open
    lamp_out = g.spot("lamp_out", (10.9, -6.4, 4.9), 2600, (0.74, 0.87, 1.0), (0.7, 0.3, 0.5), 60, 0.4, 0.11)
    near_out = g.area("sky_out", (1.6, -3.2, 3.4), (3.0, 2.0), 22.0, (0.55, 0.78, 1.0), (0.7, 0.4, 0.8), glossy=False)
    lt.group("street", lamp_out, near_out)
    # upstairs, the hall lamp as it comes up from below: two places for it, each its own group, one or both in a picture
    for name, p, q, watt in ((RISE_L, (0.62, 2.05, UP + 0.40), (1.30, LONG, UP + 0.95), 90.0), (RISE_R, (1.30, 1.90, UP - 0.30), (1.20, LONG, UP + 1.05), 90.0)):
        o = g.spot(name, p, watt, BULB, q, 74, 0.7, 0.018)
        o.visible_glossy = False                                                                 # a lamp nobody sees must not stand mirrored in the paint of the door
        lt.group(name, o)
    # under the front door: the street lamp through the gap, a thin cold line, as there is a white one upstairs
    a, b, cold_ = d0 + 0.066, d1 - 0.066, (0.74, 0.87, 1.0)
    lobe = lambda x: 0.10 + 0.90 * math.exp(-((x - 0.630) / (0.085 if x < 0.630 else 0.120)) ** 2)           # the lamp stands to one side: brightest in one place, gone to both sides
    V, rake, glint, n_ = [(a, -0.014, 0.0288), (b, -0.014, 0.0294), (b, -0.014, 0.0385), (a, -0.014, 0.0385)], [], [], 12      # it reaches up behind the bristles: their tips draw its edge
    for i in range(n_):
        x0, x1 = a + (b - a) * i / n_, a + (b - a) * (i + 1) / n_
        for name, lst in (("sill_rake", rake), ("sill_glint", glint)):
            lst.append(g.area(f"{name}{i}", ((x0 + x1) / 2, 0.016, 0.0345), (x1 - x0, 0.0025), 1.7 * 1.6 / n_ * lobe((x0 + x1) / 2), cold_, ((x0 + x1) / 2, 0.24, 0.014)))
    T = Mat("light under the front door")
    x = T.xyz()[0] - 0.630
    wide = T.math("EXPONENT", -((x / (0.085 + 0.035 * x.over(0.0))) ** 2))
    T.surface(T.shader("ShaderNodeEmission", Color=cold_, Strength=(0.10 + 0.90 * wide) * T.xyz()[2].ramp(0.0322, 0.0362, 1.0, 0.06) * 0.50))      # upwards it is gone before the brush begins: no white between the bristles
    T.m.cycles.emission_sampling = "NONE"
    strip = g.obj("sill_strip", g.mesh("sill", V, [(0, 1, 2, 3)], mats=T.m))
    strip.visible_diffuse = strip.visible_shadow = False
    lt.group("sill", strip)
    glint.append(g.area("sill_glint_low", (0.660, 0.013, 0.085), (0.34, 0.10), 0.042, cold_, (0.660, 0.30, 0.05)))      # the glow above it, for the flat sides of the keys
    for o in rake:
        o.visible_glossy = False                                                                  # what brass and plastic mirror of it is a group of its own, or the key is a white sheet
    for o in glint:
        o.visible_diffuse = False
    lt.group("glint", *glint)
    lt.group("rake", *rake)                                                                       # low over the mat: gone within twenty centimetres
    lt.group("touch", g.spot("touch", (1.66, 2.30, UP + 0.55), 60.0, (0.03, 0.17, 1.0), (1.850, 5.30, UP + 1.20), 6.5, 1.0, 0.05))
    # the patrol car's two lamps through the glass downstairs and up the well: each a wide soft beam in seven places, side by
    # side, each place its own group, so that a clip can let them pass over wall, banister and door (SWEEP=1 renders these alone)
    for name in SWEEP:                                                                            # both stand in the open well beside the landing: anywhere else the floor or the wall shuts them in
        k, i = name[5] == "b", int(name[6])
        o = g.spot(name, (1.42, 2.01, UP - 0.10) if k else (1.12, 2.03, UP + 0.04), 260.0, (0.03, 0.17, 1.0), (-0.75 + 0.45 * i, LONG, UP + (1.15 if k else 0.98)), 36, 1.0, 0.10)
        o.visible_glossy = False
        lt.group(name, o)
    lt.group("blue", g.spot("blue_out", (2.6, -9.0, 1.4), 2400, (0.03, 0.17, 1.0), (0.75, 0.0, 0.9), 40, 0.5, 0.10))
    for n, p in (("f_door", (0.8, 0.0, 1.3)), ("f_stairs", (1.0, 2.4, 1.4)), ("f_room", (1.36, LONG, UP + 0.4)), ("f_line", (1.33, LONG, UP + 0.02)), ("f_latch", tuple(hs.LATCH["knob_at"])), ("f_key", (hs.REST[0], hs.REST[1], 0.022)), ("f_shelf", (0.06, 1.52, 0.95))):
        g.empty(n, p)
    for who in ("guest", "officer_a", "officer_b"):
        g.empty(who + "_spot", (1.10, 1.04, 0.0))
    SET["key"], SET["tag"], SET["drop"] = hs.dropped_key()
    w = bpy.data.worlds.new("hall")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value, bg.inputs[1].default_value = (0.16, 0.30, 0.42, 1), 0.05
    w.lightgroup = "air"
    sk.render = render
    print(f"  hall {time.time() - t0:.0f} s", flush=True)
    lt.weigh(6)


# ---------------------------------------------------------------- what moves
def ease(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def pose(n, t, state="night"):
    """Everything that moves in the shot of camera n, t seconds in."""
    L = hs.LATCH
    door = knob = draw = flap = 0.0
    key = False
    if n == "front_door":                                                                        # it swings, slows on the air in the hall, and shuts
        k = min(max(t / 2.9, 0.0), 1.0)
        door = 64.0 * (1 - k) ** 1.35 * (1 + 0.25 * k)
        draw = 1.0 - ease(2.86, 2.93, t)
    elif n == "key":
        knob = 74.0 * ease(0.55, 1.25, t) + 8.0 * ease(1.30, 1.42, t)
        draw = ease(0.70, 1.28, t)
        door = 5.0 * ease(1.75, 2.6, t)
    elif n == "mat":
        key = True
        flap = 46.0 * ease(0.25, 0.52, t) * (1 - ease(0.66, 0.80, t)) + 5.0 * math.sin(max(t - 0.80, 0) * 34) * math.exp(-max(t - 0.80, 0) * 9) * (t > 0.80)
        p, r = hs.key_fall(t - 0.58)
        key = t > 0.45
        SET["key"].location, SET["key"].rotation_euler = p, r
        SET["tag"].rotation_euler.y = -math.radians(hs.tag_lift(t - 0.58))
    elif n == "guest":
        door = 97.0
    if state == "police" and n == "mat":
        door = 86.0
    L["hinge"].rotation_euler.z = -math.radians(door)
    L["knob"].rotation_euler.y = math.radians(knob)
    L["flap"].rotation_euler.x = math.radians(max(flap, 0.0))
    L["bolt"].location.x = 0.0150 * draw
    for o in SET["drop"]:
        o.hide_render = not key
    if n == "mat":
        hs.press()
    return door


def stand(n):
    for who in ("guest", "officer_a", "officer_b"):
        p = SPOTS.get(n, {}).get(who)
        if p:
            o = bpy.data.objects[who + "_spot"]
            o.location, o.rotation_euler = p[:3], (0, 0, math.radians(180 - p[3]))


WHO = {"guest": (("guest", "stairs"),)}                     # finished people of ../cast_link.py who stand in a camera's picture, on their own <who>_spot


def people(n):
    """Put them in, once; without the cast (build(cast=False), or --nocast) the hall stays empty."""
    for who, how in WHO.get(n, ()) if SET.get("cast") else ():
        if (who, how) not in SET.setdefault("people", {}):
            import cast_link
            bpy.context.view_layer.update()
            SET["people"][who, how] = cast_link.place(who, how, at=who + "_spot")


def dress(n):
    """Turn the hall to the state of this camera (a name of CAMERAS, or of the plan)."""
    state, n = os.environ.get("STATE") or CAMERAS[n].get("state", "night"), CAMERAS[n].get("base", n)
    k = STATES[state]
    names = k["groups"] + (((RISE_L, RISE_R) + (("touch",) if state == "police" else ())) if n in UPSTAIRS else ("sill", "rake", "glint") if n == "mat" and state == "night" else ())
    if os.environ.get("SWEEP"):
        names = SWEEP
    door = pose(n, float(os.environ.get("AT", STILL.get(n, 0.0))), state)
    lt.use(names)
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.hide_render = bool(o.lightgroup) and o.lightgroup not in names
    for name, grp in (("line0",) * 2, ("line1",) * 2, ("line2",) * 2, ("sill_strip", "sill")):
        bpy.data.objects[name].hide_render = grp not in names
    for name in ("front_door_blue", "blue_in"):                                                  # an open door has the street itself, not its picture in the glass
        bpy.data.objects[name].hide_render = "blue" not in names or door > 30
    stand(n)
    people(n)
    return n, state, door


def clay_state(n, c):
    dress(n if n in CAMERAS else "stairs")


def render(path, spp=64, res=(1920, 1080), exposure=0.0, noise_threshold=0.02, **_):
    sc = bpy.context.scene
    n, state, door = dress(sc.camera.get("stage_camera", "stairs"))
    sc.camera.data.shift_y = CAMERAS[n].get("shift_y", 0.0)
    sc.camera.data.clip_start = 0.02
    bpy.context.view_layer.update()
    lt.settings(spp, res, noise_threshold, 9, clamp=3.0)
    sc.cycles.diffuse_bounces = 5
    if os.environ.get("SWEEP"):
        lt.layers(res, keep=f"sweep_{n}_{state}")
        lt.write_png(path, np.zeros((8, 8, 3), np.float32))
        return
    L = lt.layers(res, keep=f"shared_hall_{n}_{state}")
    mix = dict(GAINS, **STATE_GAINS.get(state, {}), **TRIM.get(n, {}))
    mix["pane"] = mix.get("pane", 1.0) * max(0.12, 1.0 - door / 45.0)                            # the glass turns away from the street as the door opens
    mix.update({a.split(":")[0]: float(a.split(":")[1]) for a in os.environ.get("MIX", "").split(",") if ":" in a})
    lt.develop(L, mix, path, exposure, halo=((2.2, 0.03),))
    name = os.path.splitext(os.path.basename(path))[0]
    if name.startswith("final_"):
        dp.save(os.path.dirname(os.path.abspath(path)), name, "shared_hall", solid=("glass",))
