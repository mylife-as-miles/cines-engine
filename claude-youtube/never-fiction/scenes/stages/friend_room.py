"""friend_room: a corner of somebody's sitting room at night, one standing lamp, a dark window. Her friend stands with her back to us and a
telephone at her ear; nobody's face, no name, nothing readable. Gold like all of Maria's people, blue in the glass.

Cameras: friend (her back, the lamp at her right hand, the window in front of her), past (past her shoulder to the glass, where the lamp stands
a second time over the roofs). She stands on `friend_spot`.
"""
import math
import sys
import traceback

import bpy  # first
import numpy as np

import her_kitchen_room as kr
import romania_table_kit as k
import romania_table_layers as layers
import romania_table_room as rr
import romania_table_soft as soft
import romania_table_ware as ware
from romania_table_kit import GOLD, M, SNOW, fractal, smooth

X0, X1, Y0, Y1, TOP = -1.75, 1.65, -2.30, 1.60, 2.45
WIN = dict(x0=-0.45, x1=0.80, z0=0.80, z1=2.08, deep=0.150)
LAMP = (0.78, 0.08)
BIG = (1280, 720)                                                  # delivered at 1920x1080 by romania_table_layers
_her = {"friend": ((-0.25, 0.35, 0.0), -13.0)}
CAMERAS = {
    "friend": dict(loc=(0.34, -1.75, 1.46), aim=(0.08, 0.60, 1.33), lens=35, focus="friend_back", fstop=3.5, state="night", spots=_her, pose={"friend": "phone"}, cast={"friend": "phone"}, final_res=BIG),
    "past": dict(loc=(0.34, -0.62, 1.47), aim=(0.12, 1.60, 1.42), lens=35, focus="sill_mark", fstop=2.8, state="night", spots=_her, pose={"friend": "phone"}, cast={"friend": "phone"}, final_res=BIG),
}
EXPOSURE = 0.0
GROUPS = [("lamp", "lamp"), ("wall_gold", "bounce"), ("room_gold", "bounce"), ("sky", "sky"), ("far_home", "homes"), ("window_blue", "blue")]
for _c in CAMERAS.values():
    _c["planes"] = (("out", "sky_night far_"), ("room", ""), ("sill", "f_aloe f_pot f_soil f_jar f_stalks f_coins f_mug"), ("curtains", "f_curtain_"), ("friend", "cast_friend"), ("lamp", "f_lamp f_shade lamp_bulb_f"))
    _c["sweep"] = ((X0 - 0.1, X1 + 0.1), (Y0 + 0.14, Y1 + 0.1), (-0.05, TOP + 0.1))
    _c["sweep_window"] = dict(x0=-1.00, x1=0.55, z0=0.80, z1=2.10, y=Y0, bars=(3, 2), behind=True, last=Y1 + 0.03)      # the street is on that side
    _c["gains"] = {"lamp": 1.5, "bounce": 1.9, "blue": 1.5, "homes": 1.0, **_c.get("gains", {})}


# ---------------------------------------------------------------- materials
def glass():
    """Night in a window: clear, and as good a mirror as glass is; old enough to bend a lamp a little."""
    m = bpy.data.materials.new("night pane")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    tr, gl, fr, mx = (k.node(nt, s) for s in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeFresnel", "ShaderNodeMixShader"))
    tr.inputs[0].default_value = (0.86, 0.90, 0.92, 1)
    gl.inputs["Roughness"].default_value = 0.010
    fr.inputs["IOR"].default_value = 1.52
    nt.links.new(k.bump(nt, None, k.nz(nt, k.world_pos(nt), 2.6, 2), 0.25, 0.003), gl.inputs["Normal"])
    k.put(nt, k.mul(nt, fr.outputs[0], 2.0), mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def night_sky():
    m = bpy.data.materials.new("night over roofs")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    _, _, z = k.xyz(nt, k.world_pos(nt))
    c = k.mix(nt, k.ramp(nt, z, 1.0, 16.0), (0.060, 0.098, 0.190), (0.014, 0.034, 0.105))
    c = k.mix(nt, k.ramp(nt, k.nz(nt, k.world_pos(nt), 0.09, 4, 0.55, stretch=(1, 1, 3.0)), 0.44, 0.66, 0.0, 0.5), c, (0.046, 0.066, 0.118))
    e = k.node(nt, "ShaderNodeEmission")
    k.put(nt, c, e.inputs["Color"])
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    return m


def materials():
    M.update({
        "clay wall": kr.emulsion("clay emulsion", (0.580, 0.455, 0.325), 7.0), "room ceiling": kr.emulsion("room ceiling", (0.540, 0.490, 0.400), 8.0, False), "room gloss": rr.paint("window gloss", (0.560, 0.530, 0.440), (0.22, 0.15, 0.09), 0.30, 0.45),
        "room floor": ware.k_plain("room carpet", (0.150, 0.105, 0.070), 0.95, var=0.25, scale=220.0, bump=0.8, dist=0.004), "night pane": glass(), "night sky": night_sky(),
        "curtain": rr.cloth("ochre curtain", (0.400, 0.225, 0.075), pitch=0.0013, sheen=0.55, rough=0.85, bump=0.4),
        "far home": k.glow_mat("far window", (1.0, 0.62, 0.27), 0.9), "aloe": soft.leaf("aloe", (0.045, 0.105, 0.060), (0.085, 0.150, 0.085), 0.45), "stalk": ware.k_plain("dry stalk", (0.210, 0.140, 0.075), 0.8, var=0.3), "pod": soft.leaf("honesty", (0.560, 0.480, 0.340), (0.660, 0.580, 0.440), 0.40),
        "blue jar": rr.glaze("blue jar", (0.050, 0.105, 0.190), (0.016, 0.040, 0.090), 0.12)})
    for i, rgb in enumerate(((0.300, 0.055, 0.040), (0.440, 0.300, 0.120), (0.055, 0.120, 0.115), (0.560, 0.500, 0.380), (0.090, 0.085, 0.140), (0.230, 0.110, 0.050), (0.380, 0.190, 0.110))):
        M[f"book {i}"] = rr.cloth(f"book cloth {i}", rgb, pitch=0.0008, sheen=0.08, rough=0.7, uv=False, bump=0.25)
    M["page"] = ware.k_plain("page edges", (0.600, 0.530, 0.400), 0.9, var=0.12, scale=700.0, bump=0.5)


# ---------------------------------------------------------------- the room
def shell():
    w = WIN
    L = X1 - X0
    rr.rough_wall("f_wall_far", (X1, Y1, 0), (-1, 0, 0), (0, 0, 1), L, TOP, M["clay wall"], hole=(X1 - w["x1"], X1 - w["x0"], w["z0"], w["z1"]), depth=0.005)
    rr.rough_wall("f_wall_left", (X0, Y1, 0), (0, -1, 0), (0, 0, 1), Y1 - Y0, TOP, M["clay wall"], depth=0.005, seed=2)
    rr.rough_wall("f_wall_right", (X1, Y0, 0), (0, 1, 0), (0, 0, 1), Y1 - Y0, TOP, M["clay wall"], depth=0.005, seed=3)
    rr.rough_wall("f_wall_near", (X0, Y0, 0), (1, 0, 0), (0, 0, 1), L, TOP, M["clay wall"], depth=0.005, seed=4)
    rr.rough_wall("f_ceiling", (X0, Y1, TOP), (1, 0, 0), (0, -1, 0), L, Y1 - Y0, M["room ceiling"], depth=0.005, seed=5)
    k.span("f_floor", (X0 - 0.1, X1 + 0.1), (Y0 - 0.1, Y1 + 0.1), (-0.04, 0.0), M["room floor"], 0)
    k.span("f_skirting", (X0, X1), (Y1 - 0.018, Y1), (0, 0.150), M["room gloss"], 0.005)
    # the picture rail every such room has
    k.span("f_rail", (X0, X1), (Y1 - 0.022, Y1), (2.205, 2.240), M["room gloss"], 0.006)
    k.span("f_rail", (X0, X0 + 0.022), (Y0, Y1), (2.205, 2.240), M["room gloss"], 0.006)


def window():
    """A sash window: the upper half outside the lower, a catch where they meet, a board for a sill."""
    w = WIN
    x0, x1, z0, z1 = w["x0"], w["x1"], w["z0"], w["z1"]
    yo = Y1 + w["deep"]
    mid = (z0 + z1) / 2 + 0.02
    for xx in ((x0 - 0.002, x0 + 0.030), (x1 - 0.030, x1 + 0.002)):
        k.span("f_box", xx, (Y1 - 0.004, yo), (z0, z1 - 0.029), M["room gloss"], 0.004)
    k.span("f_box_top", (x0, x1), (Y1 - 0.004, yo), (z1 - 0.030, z1 + 0.002), M["room gloss"], 0.004)
    for s, xx in ((-1, (x0 - 0.085, x0 - 0.002)), (1, (x1 + 0.002, x1 + 0.085))):
        k.span("f_architrave", xx, (Y1 - 0.024, Y1 - 0.001), (z0 - 0.06, z1 + 0.003), M["room gloss"], 0.004)
    k.span("f_architrave_top", (x0 - 0.085, x1 + 0.085), (Y1 - 0.024, Y1 - 0.001), (z1 + 0.002, z1 + 0.085), M["room gloss"], 0.008)
    k.span("f_sill", (x0 - 0.11, x1 + 0.11), (Y1 - 0.085, yo), (z0 - 0.026, z0), M["room gloss"], 0.008)
    a, b = x0 + 0.030, x1 - 0.030
    for n, y, c, d, foot in (("low", yo - 0.070, z0, mid, 0.075), ("up", yo - 0.030, mid - 0.036, z1 - 0.030, 0.036)):
        t = (y - 0.018, y + 0.018)
        # stiles run through; the rails and the bar stand between them, a hair thinner, so that no two faces lie in one plane
        for xx, zz, th in (((a, a + 0.044), (c, d), 0.0), ((b - 0.044, b), (c, d), 0.0), ((a + 0.042, b - 0.042), (c, c + foot), 0.0008), ((a + 0.042, b - 0.042), (d - 0.040, d), 0.0008), (((a + b) / 2 - 0.010, (a + b) / 2 + 0.010), (c + foot - 0.003, d - 0.037), 0.0016)):
            k.span("f_sash_" + n, xx, (t[0] + th, t[1] - th), zz, M["room gloss"], 0.005)
        for p, q in ((a + 0.044, (a + b) / 2 - 0.010), ((a + b) / 2 + 0.010, b - 0.044)):
            g = k.mesh("f_pane_" + n, [(p, 0, c + foot), (q, 0, c + foot), (q, 0, d - 0.040), (p, 0, d - 0.040)], np.array([[0, 1, 2, 3]]), M["night pane"], False)
            g.location = (0, y, 0)
            g.visible_shadow = False
    k.block("f_catch", (0.060, 0.026, 0.012), ((a + b) / 2, yo - 0.074, mid + 0.006), M["brass"], 0.004)
    k.empty("sill_mark", (0.17, yo - 0.06, 1.35))


def curtains():
    """Heavy ochre cotton on a wooden pole, drawn well back; both hang from their hooks by the cloth solver."""
    w = WIN
    z, y = w["z1"] + 0.150, Y1 - 0.095
    k.tube("f_pole", [(w["x0"] - 0.44, y, z + 0.030), (w["x1"] + 0.40, y, z + 0.030)], 0.0140, M["wood lie"], 18)
    for x in (w["x0"] - 0.455, w["x1"] + 0.415):
        k.mesh("f_pole_end", *k.ball_geo(0.026, 24, 14), M["wood lie"]).location = (x, y, z + 0.030)
    W, H = 1.20, 1.98
    wall_ = k.block_geo((4.0, 0.04, 2.6), (0, Y1 + 0.02, 1.3))
    board = k.block_geo((1.50, 0.088, 0.030), ((w["x0"] + w["x1"]) / 2, Y1 - 0.042, w["z0"] - 0.013))
    for side, a, b in (("l", w["x0"] - 0.400, w["x0"] - 0.045), ("r", w["x1"] - 0.020, w["x1"] + 0.360)):
        V, F, uv, nu, nv = k.sheet(W, H, 0.0150, seed=5 if side == "l" else 6)
        t, down = V[:, 0] / W + 0.5, 0.5 - V[:, 1] / H
        ph = t * 11 * math.pi
        q = np.zeros_like(V)
        q[:, 0] = a + (b - a) * (0.5 + (t - 0.5) * (1 + 0.10 * down))
        q[:, 1] = y - 0.006 + (0.042 + 0.012 * np.sin(4.7 * t + (side == "r"))) * np.sin(ph) * (0.45 + 0.55 * smooth(down / 0.12)) + 0.008 * fractal(t * 5, down * 2, 17 if side == "l" else 18, 2)
        q[:, 2] = z - down * H
        top = np.nonzero(down < 1e-6)[0]
        P = k.drape("f_curtain_" + side, q, F, [(wall_[0], wall_[1], 0.003, 5.0), (board[0], board[1], 0.003, 8.0)], frames=70, pins=top[::2], rest=V,
                    cloth=dict(mass=0.38, tension_stiffness=16.0, compression_stiffness=16.0, shear_stiffness=5.0, bending_stiffness=1.1, air_damping=2.5, quality=8), collide=dict(distance_min=0.004))
        ob = k.mesh("f_curtain_" + side, P, F, M["curtain"], uv=uv)
        k.solid(ob, 0.0030, 0.0)
        k.subdiv(ob)


def outside():
    """From one floor up: roofs across some gardens, chimneys, few windows still lit, the sky of a town at night."""
    rng = np.random.default_rng(4)
    o = k.mesh("sky_night", [(-40, 34, -12), (40, 34, -12), (40, 34, 26), (-40, 34, 26)], np.array([[3, 2, 1, 0]]), M["night sky"], False)
    o.visible_diffuse = o.visible_shadow = False
    for row, (y, ze, zr, w, x) in enumerate(((13.0, 0.72, 2.25, 6.2, -12.6), (24.0, 1.3, 3.4, 7.4, -19.0))):
        while x < 20:
            e, r = ze + rng.uniform(-0.25, 0.25), zr + rng.uniform(-0.3, 0.3)
            k.mesh("far_roof", [(x, y, e), (x + w, y, e), (x + w, y + 3, r), (x, y + 3, r)], np.array([[0, 1, 2, 3]]), M["slate"], False)
            k.span("far_wall", (x, x + w), (y + 0.1, y + 0.3), (-9.0, e), M["brick"], 0)
            c = x + w * rng.uniform(0.3, 0.75)
            k.span("far_chimney", (c, c + 0.85), (y + 2.4, y + 3.0), (r - 0.9, r + 0.75), M["brick"], 0.01)
            for i in range(3):
                k.lathe("far_pot", [(0.10, 0.0), (0.085, 0.34), (0.10, 0.36)], M["brick"], 10).location = (c + 0.17 + 0.25 * i, y + 2.7, r + 0.75)
            for i in range(3):
                xa, za = x + 0.7 + 1.9 * i, e - rng.uniform(1.03, 1.10)
                lit = min(abs(xa - q) for q in (-3.8, 0.5)) < 0.75 if row == 0 else rng.random() < 0.34      # two near ones and a few far off
                k.span("far_home" if lit else "far_dark", (xa, xa + 0.72), (y + 0.06, y + 0.10), (za, za + 0.95), M["far home" if lit else "dark room"], 0)
                if lit:                                            # a curtain half across it
                    k.span("far_blind", (xa + 0.34, xa + 0.38), (y + 0.03, y + 0.06), (za, za + 0.95), M["slate"], 0)
                    k.span("far_blind", (xa, xa + 0.72), (y + 0.03, y + 0.06), (za + 0.44, za + 0.48), M["slate"], 0)
            x += w


# ---------------------------------------------------------------- what belongs to her
def standing_lamp():
    x, y = LAMP
    k.lathe("f_lamp_foot", k.curve([(0.0, 0.0), (0.128, 0.0), (0.132, 0.008), (0.124, 0.018), (0.050, 0.030), (0.018, 0.046), (0.0, 0.048)], 6), M["brass"], 64).location = (x, y, 0)
    k.tube("f_lamp_pole", [(x, y, 0.04), (x, y, 1.335)], 0.0095, M["brass"], 18)
    for z in (0.52, 1.02):
        k.lathe("f_lamp_ring", [(0.0095, -0.010), (0.0150, -0.006), (0.0165, 0.0), (0.0150, 0.006), (0.0095, 0.010)], M["brass"], 28).location = (x, y, z)
    zb = 1.275
    V, F = k.lathe_geo([(0.205, 0.0), (0.182, 0.080), (0.158, 0.165), (0.136, 0.245)], 120, jitter=lambda a, h: 1 + 0.008 * np.sin(44 * a))
    o = k.mesh("f_shade", V, F, M["shade"])
    o.location, o.rotation_euler = (x, y, zb), (math.radians(-1.0), math.radians(1.3), 0)
    k.solid(o, 0.0012, 0.0)
    a = np.linspace(0, 2 * np.pi, 80, endpoint=False)
    for r, h in ((0.2058, 0.0), (0.1366, 0.245)):
        k.tube("f_shade_rim", np.stack([x + r * np.cos(a), y + r * np.sin(a), np.full(80, zb + h)], 1), 0.0030, M["piping"], 8, closed=True)
    b = k.mesh("lamp_bulb_f", *k.ball_geo(0.029, 28, 18), M["lamp bulb"])
    b.location = (x, y, zb + 0.110)
    b.visible_shadow = b.visible_diffuse = False
    k.light("lamp_light_f", "POINT", (x, y, zb + 0.108), GOLD, 15.0, shadow_soft_size=0.030)


def shelf():
    """Two boards on the wall with what she reads and keeps; no spine says anything."""
    rng = np.random.default_rng(11)
    for zs, xa, xb in ((1.335, -1.62, -0.99), (1.690, -1.58, -1.03)):
        k.span("f_shelf", (xa, xb), (Y1 - 0.205, Y1), (zs - 0.024, zs), M["wood lie"], 0.004)
        for x in (xa + 0.09, xb - 0.09):
            k.sweep("f_bracket", k.curve([(x, Y1 - 0.003, zs - 0.150), (x, Y1 - 0.006, zs - 0.035), (x, Y1 - 0.020, zs - 0.027), (x, Y1 - 0.170, zs - 0.027)], 6), k.rrect(0.018, 0.005, 0.0015, 2), M["stove iron"] if "stove iron" in M else M["brass"], up=(1, 0, 0))
        x = xa + 0.02
        stop = xb - (0.20 if zs < 1.5 else 0.27)
        while x < stop:
            t, h, d = rng.uniform(0.014, 0.042), rng.uniform(0.165, 0.245), rng.uniform(0.120, 0.165)
            lean = rng.uniform(0.0, 0.02) if x < stop - 0.06 else -0.16
            b = k.empty("f_book", (x + t / 2 + (0.02 if lean < -0.1 else 0), Y1 - 0.020 - d / 2 - rng.uniform(0.0, 0.03), zs + 0.0001), 0.0)
            b.rotation_euler = (0, lean, rng.normal(0, 0.012))
            k.block("f_book_boards", (t, d, h), (0, 0, h / 2), M[f"book {rng.integers(7)}"], 0.0022, parent=b)
            k.block("f_book_pages", (t - 0.005, d - 0.003, h - 0.008), (0, 0.0035, h / 2), M["page"], 0.0004, parent=b)
            x += t + 0.0015 + (0.03 if lean < -0.1 else 0)
    ware.bowl("f_bowl", -1.085, Y1 - 0.105, 1.335, 0.066, 0.052, "pottery", turn=30)
    # two small frames that lean against the wall, turned away from us
    for x, h, w_, t in ((-1.105, 0.150, 0.110, 24), (-1.205, 0.118, 0.090, 12)):
        g = k.empty("f_frame_at", (x, Y1 - 0.085, 1.690), t)
        g.rotation_euler = (math.radians(-11), 0, math.radians(t))
        for xx, zz in (((-w_ / 2, w_ / 2), (0, 0.012)), ((-w_ / 2, w_ / 2), (h - 0.012, h)), ((-w_ / 2, -w_ / 2 + 0.012), (0, h)), ((w_ / 2 - 0.012, w_ / 2), (0, h))):
            k.span("f_frame", xx, (-0.008, 0.008), zz, M["wood up"], 0.002, parent=g)
        k.span("f_frame_card", (-w_ / 2 + 0.008, w_ / 2 - 0.008), (-0.001, 0.003), (0.008, h - 0.008), M["page"], 0, parent=g)


def on_the_sill():
    w = WIN
    z = w["z0"] + 0.0005
    yy = Y1 - 0.005
    # an aloe in a clay pot
    x = -0.235
    k.lathe("f_pot", k.curve([(0.0, 0.0), (0.040, 0.0), (0.052, 0.078), (0.058, 0.080), (0.059, 0.098), (0.053, 0.099), (0.050, 0.086), (0.0, 0.084)], 4), M["pot"], 56).location = (x, yy, z + 0.0049)
    k.mesh("f_soil", *k.place_all(*k.ball_geo(1.0, 30, 12), loc=(x, yy, z + 0.083), scale=(0.049, 0.049, 0.008)), M["soil"])
    rng = np.random.default_rng(3)
    for i in range(17):
        a, L = i * 2.39996, rng.uniform(0.13, 0.20) * (0.72 if i < 5 else 1.0)
        out = 0.35 + 0.65 * (i / 16)
        s = np.linspace(0, 1, 14)
        r = 0.008 + out * L * (0.55 * s + 0.35 * s ** 2)
        h = L * (1.05 * s - 0.50 * out * s ** 2)
        P = np.stack([x + r * np.cos(a), yy + r * np.sin(a), z + 0.082 + h], 1)
        wd = 0.0230 * np.sqrt(np.clip(1 - s, 0.0008, 1)) * (0.75 + 0.25 * np.sin(s * 3.1))
        k.sweep("f_aloe", P, np.stack([np.stack([w_ / 2 * np.cos(np.linspace(0, 2 * np.pi, 14, endpoint=False)), w_ * 0.20 * np.sin(np.linspace(0, 2 * np.pi, 14, endpoint=False)) - w_ * 0.10 * np.cos(np.linspace(0, 2 * np.pi, 14, endpoint=False)) ** 2], 1) for w_ in wd]), M["aloe"], up=(0, 0, 1))
    # honesty in a blue jar: dry stalks with their silver coins
    x = 0.560
    k.lathe("f_jar", k.curve([(0.0, 0.0), (0.030, 0.0), (0.044, 0.030), (0.046, 0.070), (0.030, 0.112), (0.021, 0.128), (0.026, 0.142), (0.022, 0.142), (0.018, 0.126), (0.0, 0.120)], 5), M["blue jar"], 60).location = (x, yy - 0.005, z + 0.0017)
    parts, coins = [], []
    V, F = k.ball_geo(1.0, 16, 8)
    for i in range(7):
        a, t = rng.uniform(0, 2 * np.pi), rng.uniform(0.05, 0.24)
        L = rng.uniform(0.30, 0.46)
        p0 = np.array((x, yy - 0.005, z + 0.10))
        d = np.array((t * math.cos(a) * 1.3, t * math.sin(a) * 0.35, 1.0))
        P = k.curve([p0, p0 + d * L * 0.5 + rng.normal(0, 0.006, 3), p0 + d * L + np.array((0.02 * math.cos(a), 0, -0.01))], 8)
        parts.append(k.sweep_geo(P, k.ring(0.0011, 6)))
        for j in range(5, len(P)):
            for s in (-1, 1):
                if rng.random() < 0.72:
                    e = P[j] + np.array((s * rng.uniform(0.014, 0.024), rng.normal(0, 0.006), rng.uniform(0.0, 0.014)))
                    parts.append(k.sweep_geo(np.array([P[j], e]), k.ring(0.0006, 4)))
                    coins.append(k.place_all(V, F, loc=tuple(e), rot=(rng.normal(math.pi / 2, 0.4), 0, rng.normal(0, 0.7)), scale=np.array((0.0125, 0.0165, 0.0006))))
    k.mesh("f_stalks", *k.join(parts), M["stalk"])
    k.mesh("f_coins", *k.join(coins), M["pod"])
    # a cup she put down when the phone rang
    import her_kitchen_things as ht
    ht.mug("f_mug", (0.235, yy - 0.012, z), 205, "mug cream" if "mug cream" in M else "pottery", fill=0.0)


# ---------------------------------------------------------------- light
def light():
    w = WIN
    cx = (w["x0"] + w["x1"]) / 2
    k.light("wall_gold", "AREA", (X1 - 0.05, 0.10, 1.40), (1.0, 0.66, 0.34), 4.5, (0.0, 0.25, 1.15), shape="RECTANGLE", size=1.5, size_y=1.2)
    k.light("room_gold", "AREA", (0.55, Y0 + 0.25, 2.05), (1.0, 0.64, 0.33), 9.0, (-0.20, 0.5, 1.15), shape="RECTANGLE", size=1.6, size_y=0.9)
    k.light("window_blue", "AREA", (cx, Y1 + 0.55, 1.50), SNOW, 12.0, (cx - 0.15, 0.0, 1.0), shape="RECTANGLE", size=1.15, size_y=1.15)
    for n in ("wall_gold", "room_gold"):
        bpy.data.objects[n].visible_glossy = False
    k.empty("friend_back", (_her["friend"][0][0], _her["friend"][0][1] - 0.13, 1.30))


def finish():
    sc = bpy.context.scene
    c = sc.cycles
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect, c.sample_clamp_direct = 4.0, 0.0
    c.transparent_max_bounces, c.max_bounces, c.transmission_bounces = 8, 7, 5
    c.diffuse_bounces, c.glossy_bounces = 4, 3
    sc.world = sc.world or bpy.data.worlds.new("night")
    k.glow_round_lights()


def by_lamp():
    layers.group_all(GROUPS, "bounce")
    layers.install(CAMERAS, None, EXPOSURE)
    k.by_camera(CAMERAS, lambda n, c: bpy.context.scene.frame_set(1))


def build(cast=True):
    import her_kitchen_things as ht
    for q in (ware, rr, kr, soft, ht, sys.modules[__name__]):
        q.materials()
    for f in (shell, window, curtains, outside, standing_lamp, shelf, on_the_sill, light, finish, by_lamp):
        try:
            f()
        except Exception:
            print("BROKEN", f.__name__, flush=True)
            traceback.print_exc(file=sys.stdout)
