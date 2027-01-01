"""suitcase_hall's room: the narrow front hall of an English terrace. By night one small lamp on the shelf, a damp blue street behind the door
(the street of her_kitchen: it is the same house). In the morning a low sun through four reeded panes and under the door, the far end of the
house behind us still blue. Old tiled floor, a rag runner, a rail of hooks with a low bench under it.

Metres. The hall runs along y, its front door at y = Y1, hinged on the right. The sun stands SUN degrees to the right of the door's axis and as
many above the roofs as a December morning allows; a camera may shift it a little (`sun`).
"""
import math

import bpy  # first
import numpy as np

import her_kitchen_room as kr
import romania_table_kit as k
import romania_table_room as rr
import romania_table_shape as sh
import romania_table_soft as soft
import romania_table_ware as ware
from romania_table_kit import M, fractal, smooth

X0, X1, Y0, Y1, TOP = -0.56, 0.56, -2.60, 1.75, 2.50
DOOR = dict(w=0.86, h=2.040, top=2.400)                            # leaf and, above it, the fanlight's upper edge
PANES = [(-0.318, -0.034, 0.285, 0.940), (0.034, 0.318, 0.285, 0.940), (-0.318, -0.034, 1.105, 1.905), (0.034, 0.318, 1.105, 1.905)]
SUN = dict(az=15.0, el=14.0)
RAIL = dict(z=1.715, y0=-0.420, y1=0.620, hooks=(-0.300, -0.090, 0.120, 0.330, 0.520))
BENCH = dict(y0=-0.400, y1=0.610, d=0.285, h=0.452)                # the low bench under the rail
HINGE = (DOOR["w"] / 2 - 0.001, Y1 + 0.008)


# ---------------------------------------------------------------- materials
def floor_mat():
    """Clay tiles a hundred years old, laid in stars: worn glossy in the middle of the way, dirt in every joint."""
    m, nt, b = k.new("hall tiles")
    p = k.world_pos(nt)
    q = k.moved(nt, p, scale=(1 / 1.2, 1 / 1.2, 1), loc=(0.5, 0.15, 0))
    c, _ = k.image(nt, "hall_tiles", q)
    d, _ = k.image(nt, "hall_tiles_h", q, data=True)
    h, dirt, own = k.xyz(nt, d)
    slow, fine = k.nz(nt, p, 2.6, 4, 0.6), k.nz(nt, p, 140.0, 4, 0.66)
    c = k.mix(nt, k.mul(nt, k.ramp(nt, slow, 0.42, 0.70), 0.35), c, (0.085, 0.060, 0.042))
    k.put(nt, c, b.inputs["Base Color"])
    ro = k.add(nt, k.ramp(nt, k.add(nt, k.mul(nt, own, 0.5), slow), 0.4, 1.0, 0.16, 0.36), k.mul(nt, k.ramp(nt, fine, 0.45, 0.72), 0.16))
    k.put(nt, k.add(nt, ro, k.mul(nt, dirt, 0.5)), b.inputs["Roughness"])
    k.set_(b, spec=0.5)
    k.bump(nt, b, k.add(nt, h, k.mul(nt, fine, 0.035)), 0.8, 0.0022)
    return m


def rag_mat():
    m, nt, b = k.new("rag runner")
    uv = k.uvs(nt)
    c, _ = k.image(nt, "rag_rug", uv, extend="EXTEND")
    h, _ = k.image(nt, "rag_rug_h", uv, data=True, extend="EXTEND")
    k.put(nt, c, b.inputs["Base Color"])
    k.set_(b, rough=0.95, spec=0.12, sheen=0.30, sheen_rough=0.6)
    k.bump(nt, b, h, 0.8, 0.0035)
    return m


def dado():
    """Embossed paper under five coats of sage gloss."""
    m, nt, b = k.new("dado paper")
    p = k.world_pos(nt)
    x, y, z = k.xyz(nt, p)
    a = k.add(nt, x, y)
    mask, _ = k.image(nt, "roller", k.vec(nt, k.math_(nt, "DIVIDE", a, sh.ROLLER[0] * 0.5), k.math_(nt, "DIVIDE", z, sh.ROLLER[1] * 0.5)), data=True)
    slow, mid = k.nz(nt, p, 1.7, 4, 0.6), k.nz(nt, p, 24.0, 4, 0.65)
    c = k.mix(nt, k.ramp(nt, slow, 0.3, 0.7), (0.120, 0.205, 0.165), (0.165, 0.260, 0.205))
    c = k.mix(nt, k.ramp(nt, k.ao(nt, 0.01), 0.55, 0.98, 0.5, 0.0), c, (0.045, 0.060, 0.045))
    c = k.mix(nt, k.mul(nt, k.ramp(nt, z, 0.55, 0.10, 0.0, 1.0), k.ramp(nt, mid, 0.50, 0.66, 0.0, 0.6)), c, (0.070, 0.066, 0.050))       # shoes and bags
    k.put(nt, c, b.inputs["Base Color"])
    k.put(nt, k.ramp(nt, mid, 0.3, 0.7, 0.30, 0.46), b.inputs["Roughness"])
    k.set_(b, spec=0.45)
    k.bump(nt, b, k.add(nt, k.mul(nt, k.ramp(nt, mask, 0.15, 0.85, soft=True), 1.0), k.add(nt, k.mul(nt, k.nz(nt, p, 5.0, 3), 1.2), k.mul(nt, mid, 0.18))), 0.75, 0.0045)
    return m


def reeded():
    """Old reeded glass: the morning behind it pulled into upright streaks. Light and shadow go through it; only the eye is turned aside."""
    m = bpy.data.materials.new("reeded glass")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    o = k.obj(nt)
    x, _, z = k.xyz(nt, o)
    w = k.mul(nt, k.sub(nt, k.nz(nt, o, 9.0, 2), 0.5), 0.0014)
    reed = k.math_(nt, "POWER", k.math_(nt, "ABSOLUTE", k.math_(nt, "SINE", k.mul(nt, k.add(nt, x, w), math.pi / 0.0115))), 0.7)
    n = k.bump(nt, None, k.add(nt, reed, k.mul(nt, k.nz(nt, o, 26.0, 3), 0.25)), 1.0, 0.0030)
    re, gl, tr, a, c = (k.node(nt, s) for s in ("ShaderNodeBsdfRefraction", "ShaderNodeBsdfGlossy", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeMixShader"))
    re.inputs["IOR"].default_value, re.inputs["Roughness"].default_value = 1.38, 0.16
    re.inputs["Color"].default_value = (0.93, 0.91, 0.86, 1)
    gl.inputs["Roughness"].default_value = 0.12
    nt.links.new(n, re.inputs["Normal"])
    nt.links.new(n, gl.inputs["Normal"])
    a.inputs[0].default_value = 0.07
    nt.links.new(re.outputs[0], a.inputs[1])
    nt.links.new(gl.outputs[0], a.inputs[2])
    lp = k.node(nt, "ShaderNodeLightPath")
    k.put(nt, k.math_(nt, "MAXIMUM", lp.outputs["Is Shadow Ray"], lp.outputs["Is Diffuse Ray"]), c.inputs[0])
    k.put(nt, k.mix(nt, k.ramp(nt, reed, 0.0, 1.0), (0.62, 0.60, 0.55), (0.90, 0.88, 0.82)), tr.inputs[0])
    nt.links.new(a.outputs[0], c.inputs[1])
    nt.links.new(tr.outputs[0], c.inputs[2])
    nt.links.new(c.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def morning():
    """What stands outside: the other side of the road as dark shapes, the sky pale gold low down, the sun's glow to the right."""
    m = bpy.data.materials.new("morning outside")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    p = k.world_pos(nt)
    x, y, z = k.xyz(nt, p)
    D = 7.0
    sx, sz = D * math.tan(math.radians(SUN["az"])), 1.2 + D * math.tan(math.radians(SUN["el"]))
    c = k.mix(nt, k.ramp(nt, z, 0.8, 5.0), (1.00, 0.66, 0.34), (0.42, 0.56, 0.78))
    roofs = k.add(nt, 1.55, k.mul(nt, k.nz(nt, k.vec(nt, k.math_(nt, "FLOOR", k.mul(nt, x, 1.1)), 0.0, 0.0), 1.7, 1), 1.1))
    below = k.ramp(nt, k.sub(nt, roofs, z), -0.05, 0.05)
    c = k.mix(nt, below, c, (0.135, 0.120, 0.120))
    c = k.mix(nt, k.ramp(nt, z, 0.35, 0.15), c, (0.30, 0.25, 0.20))
    r = k.math_(nt, "SQRT", k.add(nt, k.math_(nt, "POWER", k.sub(nt, x, sx), 2.0), k.math_(nt, "POWER", k.sub(nt, z, sz), 2.0)))
    glow = k.math_(nt, "EXPONENT", k.mul(nt, r, -0.85))
    e, e2, ad = k.node(nt, "ShaderNodeEmission"), k.node(nt, "ShaderNodeEmission"), k.node(nt, "ShaderNodeAddShader")
    k.put(nt, c, e.inputs["Color"])
    e.inputs["Strength"].default_value = 1.25
    e2.inputs["Color"].default_value = (1.0, 0.66, 0.30, 1)
    k.put(nt, k.mul(nt, glow, 6.5), e2.inputs["Strength"])
    nt.links.new(e.outputs[0], ad.inputs[0])
    nt.links.new(e2.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    return m


def materials():
    k.textures(["roller", "rag_rug", "hall_tiles", "pottery", "line", "band"])
    M.update({
        "hall wall": kr.emulsion("hall emulsion", (0.520, 0.385, 0.215)), "hall ceiling": kr.emulsion("hall ceiling", (0.560, 0.520, 0.430), 5.0, False), "dado": dado(), "hall floor": floor_mat(), "rag": rag_mat(),
        "gloss": rr.paint("hall gloss", (0.560, 0.530, 0.440), (0.20, 0.13, 0.075), 0.30, 0.55), "door paint": rr.paint("front door paint", (0.500, 0.480, 0.410), (0.150, 0.095, 0.060), 0.28, 0.45, grain=(14.0, 14.0, 1.0)),
        "reeded": reeded(), "morning": morning(), "coir": ware.k_plain("coir mat", (0.170, 0.095, 0.040), 0.95, var=0.5, scale=420.0, bump=1.0, dist=0.006),
        "hook iron": rr.iron("hook iron", (0.022, 0.020, 0.019), 0.42), "radiator": kr.plastic("radiator", (0.560, 0.540, 0.460), 0.30, 0.8), "umbrella": rr.cloth("umbrella", (0.028, 0.050, 0.085), pitch=0.0008, uv=False, sheen=0.1, rough=0.55),
        "key": ware.metal("keys", (0.520, 0.500, 0.450), 0.22, (0.20, 0.16, 0.10), 0.5), "wall plate": ware.porcelain("wall plate", "pottery", 0.250, 0.12, gold=False), "bench": rr.paint("bench paint", (0.330, 0.150, 0.095), (0.260, 0.165, 0.090), 0.36, 0.9, grain=(14.0, 1.0, 14.0)), "leather": ware.k_plain("old leather", (0.050, 0.026, 0.016), 0.42, spec=0.5, var=0.35, scale=60.0, bump=0.35), "felt": ware.k_plain("felt slipper", (0.175, 0.060, 0.050), 0.95, var=0.2, scale=300.0, bump=0.5),
        "envelope": ware.k_plain("envelope", (0.620, 0.580, 0.490), 0.8, var=0.05, scale=300.0, bump=0.2)})


# ---------------------------------------------------------------- the shell
def shell():
    L = Y1 - Y0
    half, dr = DOOR["w"] / 2 + 0.045, 0.930
    rr.rough_wall("h_wall_far", (X0, Y1, 0), (1, 0, 0), (0, 0, 1), X1 - X0, TOP, M["hall wall"], hole=(-X0 - half, -X0 + half, -0.01, DOOR["top"] + 0.045), depth=0.003)
    for n, o, v, s in (("left", (X0, Y0), 1, 2), ("right", (X1, Y1), -1, 3)):
        rr.rough_wall(f"h_wall_{n}", (*o, dr), (0, v, 0), (0, 0, 1), L, TOP - dr, M["hall wall"], depth=0.006, seed=s)
        rr.rough_wall(f"h_dado_{n}", (*o, 0), (0, v, 0), (0, 0, 1), L, dr, M["dado"], depth=0.004, seed=s + 10)
    rr.rough_wall("h_wall_near", (X1, Y0, 0), (-1, 0, 0), (0, 0, 1), X1 - X0, TOP, M["hall wall"], depth=0.005, seed=4)
    rr.rough_wall("h_ceiling", (X0, Y1, TOP), (1, 0, 0), (0, -1, 0), X1 - X0, L, M["hall ceiling"], depth=0.006, seed=5)
    k.span("h_floor", (X0 - 0.1, X1 + 0.1), (Y0 - 0.1, Y1 + 0.10), (-0.04, 0.0), M["hall floor"], 0)
    for s, x in ((1, X0), (-1, X1)):
        P = np.array([(0.0, 0.0), (0.021, 0.0), (0.021, 0.128), (0.017, 0.136), (0.0175, 0.147), (0.010, 0.158), (0.0, 0.160)])
        ys = np.linspace(Y0, Y1, 2)
        V = np.array([(x + s * a, y, z) for y in ys for a, z in P])
        k.mesh("h_skirting", V, k.grid_faces(len(P), 2) if s > 0 else k.grid_faces(len(P), 2)[:, ::-1], M["gloss"], False)
        R = np.array([(0.0, -0.030), (0.010, -0.030), (0.014, -0.020), (0.024, -0.010), (0.026, 0.004), (0.018, 0.014), (0.012, 0.026), (0.0, 0.028)])
        V = np.array([(x + s * a, y, dr + z) for y in ys for a, z in R])
        k.soften(k.mesh("h_dado_rail", V, k.grid_faces(len(R), 2) if s > 0 else k.grid_faces(len(R), 2)[:, ::-1], M["gloss"], False), 0.002, 2)


def door():
    """The frame of an old painted door and the light over it. The leaf: four reeded panes, brass, a finger's breadth of outside under it."""
    w, h, y = DOOR["w"], DOOR["h"], Y1 + 0.030
    t = (y - 0.022, y + 0.022)
    # the frame
    for s in (-1, 1):
        k.span("d_jamb", sorted((s * w / 2 + s * 0.003, s * (w / 2 + 0.060))), (Y1 - 0.012, Y1 + 0.090), (0, DOOR["top"] + 0.050), M["gloss"], 0.004)
        k.span("d_trim", sorted((s * (w / 2 + 0.018), s * (w / 2 + 0.105))), (Y1 - 0.030, Y1 - 0.002), (0, DOOR["top"] + 0.105), M["gloss"], 0.008)
    k.span("d_head", (-w / 2 - 0.06, w / 2 + 0.06), (Y1 - 0.012, Y1 + 0.090), (h + 0.003, h + 0.062), M["gloss"], 0.004)
    k.span("d_top", (-w / 2 - 0.06, w / 2 + 0.06), (Y1 - 0.012, Y1 + 0.090), (DOOR["top"], DOOR["top"] + 0.050), M["gloss"], 0.004)
    k.span("d_trim_top", (-w / 2 - 0.105, w / 2 + 0.105), (Y1 - 0.030, Y1 - 0.002), (DOOR["top"] + 0.018, DOOR["top"] + 0.105), M["gloss"], 0.008)
    k.span("d_sill", (-w / 2, w / 2), (Y1 + 0.004, Y1 + 0.085), (-0.01, 0.0045), M["brass"], 0.002)
    a, b, c, d = -w / 2 + 0.03, w / 2 - 0.03, h + 0.092, DOOR["top"] - 0.030                      # the fanlight
    _glass(a, b, c, d, y)
    for xx, zz in (((-w / 2, a), (c - 0.03, d + 0.03)), ((b, w / 2), (c - 0.03, d + 0.03)), ((a, b), (c - 0.03, c)), ((a, b), (d, d + 0.03))):
        k.span("d_fan", xx, t, zz, M["gloss"], 0.005)
    k.block("d_keep", (0.030, 0.030, 0.066), (-w / 2 - 0.022, y - 0.034, 1.310), M["brass"], 0.004)
    k.block("d_chain_plate", (0.030, 0.006, 0.046), (-w / 2 - 0.040, y - 0.028, 1.545), M["brass"], 0.002)
    k.span("step", (-0.66, 0.66), (Y1 + 0.095, Y1 + 0.43), (-0.20, -0.004), M["concrete"], 0.010)


def _glass(a, b, c, d, y):
    g = k.mesh("d_glass", [(-(b - a) / 2, 0, -(d - c) / 2), ((b - a) / 2, 0, -(d - c) / 2), ((b - a) / 2, 0, (d - c) / 2), (-(b - a) / 2, 0, (d - c) / 2)], np.array([[0, 1, 2, 3]]), M["reeded"], False)
    g.location = ((a + b) / 2, y + 0.004, (c + d) / 2)


def leaf(swing=0.0):
    """The leaf with its glass and brass, shut, or swung so many degrees into the hall. Its outer face is the green the street sees."""
    if swing:
        T = k.Matrix.Translation
        return k.carried(T((*HINGE, 0)) @ k.Matrix.Rotation(math.radians(swing), 4, "Z") @ T((-HINGE[0], -HINGE[1], 0)), leaf)
    w, h, y, foot = DOOR["w"], DOOR["h"], Y1 + 0.030, 0.013
    t = (y - 0.022, y + 0.022)
    x0, x1 = -w / 2, w / 2
    for xx, zz in (((x0, PANES[0][0]), (foot, h)), ((PANES[1][1], x1), (foot, h)), ((PANES[0][1], PANES[1][0]), (PANES[0][2], PANES[2][3])), ((PANES[0][0], PANES[1][1]), (foot, PANES[0][2])), ((PANES[0][0], PANES[1][1]), (PANES[0][3], PANES[2][2])), ((PANES[0][0], PANES[1][1]), (PANES[2][3], h))):
        k.span("d_leaf", xx, t, zz, M["door paint"], 0.0012)
        k.span("d_leaf_out", xx, (t[1], t[1] + 0.0016), zz, M["door green"], 0.0004)
    for a, b, c, d in PANES:
        _glass(a, b, c, d, y)
        q = 0.016                                                  # the bead that holds the glass
        for xx, zz in (((a - 0.004, a + q), (c - 0.004, d + 0.004)), ((b - q, b + 0.004), (c - 0.004, d + 0.004)), ((a + q, b - q), (c - 0.004, c + q)), ((a + q, b - q), (d - q, d + 0.004))):
            k.span("d_bead", xx, (y - 0.027, y - 0.004), zz, M["door paint"], 0.006)
            k.span("d_bead_out", xx, (y + 0.012, y + 0.026), zz, M["door green"], 0.005)
    # the letter flap, latch, knob
    yb = y - 0.022
    k.block("d_flap_plate", (0.262, 0.006, 0.072), (0, yb - 0.003, 1.022), M["brass"], 0.0025)
    k.block("d_flap", (0.226, 0.006, 0.046), (0, yb - 0.008, 1.020), M["brass"], 0.0022, rot=(0.05, 0, 0))
    for s in (-1, 1):
        k.mesh("d_screw", *k.place_all(*k.ball_geo(0.0042, 14, 8), loc=(s * 0.122, yb - 0.0062, 1.022), scale=(1, 0.45, 1)), M["brass"])
    lx = -PANES[1][1] - 0.060
    k.block("d_latch", (0.086, 0.030, 0.066), (lx, yb - 0.015, 1.310), M["brass"], 0.005)
    n = k.lathe("d_latch_knob", [(0.0, 0.0), (0.010, 0.0), (0.010, 0.008), (0.016, 0.012), (0.017, 0.022), (0.013, 0.027), (0.0, 0.028)], M["brass"], 32)
    n.location, n.rotation_euler = (lx + 0.012, yb - 0.030, 1.310), (math.pi / 2, 0, 0)
    n = k.lathe("d_knob", k.curve([(0.0, 0.0), (0.028, 0.0), (0.028, 0.004), (0.012, 0.008), (0.010, 0.026), (0.024, 0.038), (0.029, 0.050), (0.022, 0.062), (0.0, 0.066)], 5), M["brass"], 48)
    n.location, n.rotation_euler = (lx - 0.006, yb, 1.045), (math.pi / 2, 0, 0)
    k.block("d_chain_plate", (0.088, 0.006, 0.020), (lx + 0.010, yb - 0.006, 1.480), M["brass"], 0.002)


def chain(hooked=True):
    """The safety chain: in a loop between frame and leaf, or let hang from the frame."""
    b = np.array((-DOOR["w"] / 2 - 0.040, Y1 + 0.002, 1.545))
    a = np.array((-PANES[1][1] - 0.080, Y1 + 0.002, 1.480)) if hooked else b + (0.004, -0.004, -0.170)
    sag = 0.075 if hooked else 0.0
    for i, s in enumerate(np.linspace(0, 1, 15)):                  # each link turned to the last
        p = a + (b - a) * s + np.array((0, -0.006, -sag * 4 * s * (1 - s)))
        an = np.linspace(0, 2 * np.pi, 16, endpoint=False)
        q = np.stack([0.0072 * np.cos(an), np.zeros(16), 0.0046 * np.sin(an)], 1)
        V, F = k.sweep_geo(q, k.ring(0.0011, 6), closed=True)
        dx = math.atan2((b - a)[2] - sag * 4 * (1 - 2 * s), (b - a)[0])
        k.mesh("d_link", k.place(V, tuple(p), (i % 2 * math.pi / 2, -dx, 0)), F, M["brass"])


def outside_morning():
    """The morning itself, as the reeded glass sees it."""
    o = k.mesh("outside", [(-6, Y1 + 7.0, -0.5), (6, Y1 + 7.0, -0.5), (6, Y1 + 7.0, 6.0), (-6, Y1 + 7.0, 6.0)], np.array([[3, 2, 1, 0]]), M["morning"], False)
    o.visible_diffuse = o.visible_shadow = False


def outside_night():
    """The road of her_kitchen, moved to stand before this door, and this house's own low wall with the gap where the path goes out."""
    k.carried(k.Matrix.Translation((-1.77, Y1 - kr.Y1, 0)), kr.street)
    gz = -0.28
    for xx in ((-5.5, -0.62), (0.70, 5.0)):
        k.span("low_wall", xx, (Y1 + 1.55, Y1 + 1.77), (gz, gz + 0.62), M["front brick"], 0.004)
        k.span("low_coping", (xx[0] - 0.02, xx[1] + 0.02), (Y1 + 1.52, Y1 + 1.80), (gz + 0.62, gz + 0.685), M["concrete"], 0.012)


def mat_and_runner():
    """A coir mat inside the door, and a rag runner whose edges have curled."""
    rng = np.random.default_rng(2)
    w, l, t = 0.62, 0.36, 0.017
    nu, nv = 120, 70
    u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(-1, 1, nv))
    e = np.minimum((1 - np.abs(u)) * w / 2, (1 - np.abs(v)) * l / 2)
    z = t * smooth(e / 0.010) ** 0.5 + 0.0022 * rng.random((nv, nu)) * (e > 0.004)
    o = k.mesh("coir_mat", np.stack([u * w / 2 + 0.0015 * rng.normal(0, 1, u.shape), v * l / 2 + 0.0015 * rng.normal(0, 1, u.shape), z], -1).reshape(-1, 3), k.grid_faces(nu, nv), M["coir"])
    o.location, o.rotation_euler = (0.015, 1.515, 0.0), (0, 0, 0.018)
    parts = []                                                     # its bristles at the edge
    for _ in range(2600):
        s = rng.integers(4)
        a, b = rng.uniform(-1, 1), rng.choice((-1, 1))
        p = np.array((a * w / 2, b * l / 2, rng.uniform(0.002, t)) if s < 2 else (b * w / 2, a * l / 2, rng.uniform(0.002, t)))
        d = np.array((0, b, 0) if s < 2 else (b, 0, 0), float) + rng.normal(0, 0.5, 3)
        d /= np.linalg.norm(d)
        parts.append(k.sweep_geo(np.array([p, p + d * rng.uniform(0.003, 0.009)]), k.ring(0.00035, 3)))
    f = k.mesh("coir_hairs", *k.join(parts), M["coir"])
    f.location, f.rotation_euler = o.location, o.rotation_euler
    w, l = 0.70, 2.40
    nu, nv = 90, 300
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv))
    x, y = (u - 0.5) * w, (v - 0.5) * l
    side = np.minimum(u, 1 - u) * w
    curl = np.exp(-side / 0.016) * (0.0045 + 0.0075 * np.clip(fractal(y / 0.34, np.sign(u - 0.5), 610, 3), 0, 1))
    end = np.exp(-np.minimum(v, 1 - v) * l / 0.020) * (0.004 + 0.008 * np.clip(fractal(x / 0.20, np.sign(v - 0.5), 611, 2), 0, 1))
    ruck = 0.011 * np.exp(-((y - 0.16 - 0.10 * x - 0.02 * np.sin(x * 9)) / 0.020) ** 2) * smooth((x + 0.28) / 0.30)       # a foot has pushed it up once
    z = 0.0085 + curl + end + ruck + 0.0012 * fractal(x / 0.05, y / 0.06, 612, 2)
    x = x + 0.006 * fractal(y / 0.5, u * 0.0, 613, 3) + 0.004 * fractal(y / 0.08, u * 2, 614, 2)
    o = k.mesh("rag_runner", np.stack([x, y, z], -1).reshape(-1, 3), k.grid_faces(nu, nv), M["rag"], uv=np.stack([u, v], -1).reshape(-1, 2))
    k.solid(o, 0.0080, -1.0)
    o.location, o.rotation_euler = (0.030, -0.640, 0), (0, 0, 0.012)


# ---------------------------------------------------------------- the left wall: hooks; the right wall: heat, a shelf
def hook(y, z):
    """One cast hook: a back plate, the long prong above, the short one below. Returns the place where a thing hangs on the long prong."""
    x = X0 + 0.024
    k.block("hook_plate", (0.006, 0.026, 0.088), (x + 0.003, y, z), M["hook iron"], 0.0025)
    up = k.curve([(x, y, z + 0.020), (x + 0.030, y, z + 0.008), (x + 0.060, y, z + 0.012), (x + 0.074, y, z + 0.036), (x + 0.072, y, z + 0.052)], 7)
    k.tube("hook_long", up, np.interp(np.linspace(0, 1, len(up)), (0, 1), (0.0060, 0.0046)), M["hook iron"], 12)
    dn = k.curve([(x, y, z - 0.022), (x + 0.022, y, z - 0.036), (x + 0.040, y, z - 0.030), (x + 0.045, y, z - 0.014)], 7)
    k.tube("hook_short", dn, np.interp(np.linspace(0, 1, len(dn)), (0, 1), (0.0056, 0.0044)), M["hook iron"], 12)
    for p in (up[-1], dn[-1]):
        k.mesh("hook_knob", *k.place_all(*k.ball_geo(0.0078, 18, 10), loc=tuple(p)), M["hook iron"])
    return np.array((x + 0.046, y, z + 0.016))


def rail():
    r = RAIL
    k.block("hook_board", (0.022, r["y1"] - r["y0"], 0.112), (X0 + 0.012, (r["y0"] + r["y1"]) / 2, r["z"]), M["gloss"], 0.006)
    return {i: hook(y, r["z"]) for i, y in enumerate(r["hooks"])}


def umbrella(p):
    """Furled, its strap done up, hung by its crook."""
    x, y, z = p
    crook = k.curve([(x + 0.012, y + 0.060, z - 0.055), (x + 0.008, y + 0.060, z - 0.010), (x + 0.004, y + 0.032, z + 0.017), (x + 0.004, y + 0.000, z + 0.012), (x + 0.010, y - 0.004, z - 0.040), (x + 0.012, y - 0.004, z - 0.140)], 8)
    k.tube("umbrella_crook", crook, 0.0088, M["wood up"], 16)
    L, n, rows = 0.60, 96, 46
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    V = []
    for q in np.linspace(0, 1, rows):
        r = np.interp(q, (0, 0.03, 0.10, 0.75, 0.97, 1.0), (0.010, 0.020, 0.030, 0.021, 0.012, 0.006))
        f = 1 + 0.16 * np.abs(np.sin(4 * (a + 1.6 * q))) - 0.08 + 0.03 * np.sin(11 * a + 9 * q)
        V.append(np.stack([x + 0.012 + r * f * np.cos(a), y - 0.004 + r * f * np.sin(a), np.full(n, z - 0.135 - q * L)], 1))
    k.mesh("umbrella", np.concatenate(V), k.grid_faces(n, rows, wrap=True)[:, ::-1], M["umbrella"])
    k.tube("umbrella_tip", [(x + 0.012, y - 0.004, z - 0.13 - L), (x + 0.012, y - 0.004, z - 0.19 - L)], [0.0050, 0.0036], M["hook iron"], 12)
    an = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    k.sweep("umbrella_strap", np.stack([x + 0.012 + 0.0262 * np.cos(an), y - 0.004 + 0.0262 * np.sin(an), np.full(40, z - 0.44)], 1), k.rrect(0.002, 0.014, 0.0008, 2), M["umbrella"], closed=True)


def right_wall():
    """A panel radiator, a shelf over it with keys in a dish and a letter nobody has opened, a plate from home on the wall."""
    x = X1
    y0, y1, z0, z1 = -0.560, 0.420, 0.140, 0.690
    n = 400
    y = np.linspace(y0, y1, n)
    f = 0.0065 * (np.abs(np.sin((y - y0) * math.pi / 0.0350)) ** 0.5)
    for d, s in ((0.072, 1), (0.036, -1)):
        V = np.array([np.stack([np.full(n, x - d) - s * f * q, y, np.full(n, z)], 1) for z, q in ((z0, 0.0), (z0 + 0.018, 0.0), (z0 + 0.034, 1.0), (z1 - 0.034, 1.0), (z1 - 0.018, 0.0), (z1, 0.0))])
        k.mesh("radiator", V.reshape(-1, 3), k.grid_faces(n, 6)[:, ::-1], M["radiator"])
    k.span("radiator_top", (x - 0.076, x - 0.030), (y0, y1), (z1 - 0.004, z1 + 0.006), M["radiator"], 0.003)
    for yy in (y0, y1):
        k.span("radiator_side", (x - 0.076, x - 0.030), (yy - 0.003, yy + 0.003), (z0, z1), M["radiator"], 0.002)
    k.tube("radiator_pipe", k.curve([(x - 0.054, y1 + 0.030, 0.0), (x - 0.054, y1 + 0.030, z0 + 0.03), (x - 0.054, y1 - 0.005, z0 + 0.045)], 6), 0.0078, M["radiator"], 14)
    v = k.lathe("radiator_valve", [(0.0, 0.0), (0.016, 0.0), (0.018, 0.010), (0.019, 0.060), (0.014, 0.068), (0.0, 0.070)], M["radiator"], 28)
    v.location = (x - 0.054, y1 + 0.030, z0 + 0.03)
    zs = 0.800
    k.span("shelf", (x - 0.150, x), (y0 + 0.04, y1 - 0.06), (zs, zs + 0.020), M["wood lie"], 0.004)
    for yy in (y0 + 0.16, y1 - 0.18):
        k.sweep("shelf_bracket", k.curve([(x - 0.003, yy, zs - 0.110), (x - 0.006, yy, zs - 0.010), (x - 0.020, yy, zs - 0.003), (x - 0.125, yy, zs - 0.003)], 6), k.rrect(0.020, 0.005, 0.0015, 2), M["hook iron"], up=(0, 1, 0))
    zt = zs + 0.020
    ware.bowl("key_dish", x - 0.082, 0.130, zt, 0.056, 0.026, "pottery", turn=20)
    rng = np.random.default_rng(4)
    for i in range(3):
        g = k.empty("key_at", (x - 0.086 + 0.006 * i, 0.128 + 0.006 * i, zt + 0.0169 + 0.0027 * i), 40 + 55 * i, tilt=(rng.uniform(-8, 8), rng.uniform(-8, 8)))
        an = np.linspace(0, 2 * np.pi, 24, endpoint=False)
        k.tube("key_bow", np.stack([0.0095 * np.cos(an) - 0.020, 0.0085 * np.sin(an), np.zeros(24)], 1), 0.0014, M["key"], 8, parent=g, closed=True)
        k.block("key_blade", (0.032, 0.0062, 0.0020), (0.0045, 0, 0), M["key"], 0.0005, parent=g)
    k.block("letter", (0.110, 0.160, 0.0016), (x - 0.080, 0.262, zt + 0.0010), M["envelope"], 0.0004, rot=(0, 0, 0.16))
    o = k.lathe("wall_plate", ware.plate_profile(0.118, 0.004), M["wall plate"], 110)
    o.location, o.rotation_euler = (x - 0.012, 0.000, 1.480), (0, -math.pi / 2 - 0.05, 0)
    # a switch by the door
    k.block("switch", (0.009, 0.084, 0.084), (x - 0.005, 1.335, 1.290), M["radiator"], 0.003)
    k.block("switch_rocker", (0.006, 0.014, 0.026), (x - 0.0115, 1.335, 1.290), M["radiator"], 0.002, rot=(0, 0.09, 0))


def bench():
    """A low bench under the coats, painted once and sat on since: a seat of two boards, a shelf near the floor."""
    q = BENCH
    y0, y1, d, h = q["y0"], q["y1"], q["d"], q["h"]
    for xx in ((X0 + 0.004, X0 + d * 0.48), (X0 + d * 0.49, X0 + d)):
        k.span("bench_seat", xx, (y0 - 0.012, y1 + 0.012), (h - 0.022, h), M["bench"], 0.005)
    k.span("bench_shelf", (X0 + 0.010, X0 + d - 0.020), (y0 + 0.02, y1 - 0.02), (0.100, 0.118), M["bench"], 0.004)
    k.span("bench_apron", (X0 + d - 0.030, X0 + d - 0.012), (y0 + 0.02, y1 - 0.02), (h - 0.090, h - 0.022), M["bench"], 0.004)
    for yy in (y0 + 0.006, y1 - 0.030):
        k.span("bench_end", (X0 + 0.006, X0 + d - 0.008), (yy, yy + 0.024), (0.0, h - 0.022), M["bench"], 0.005)
    for s, yy, turn in ((1, -0.255, 84), (-1, -0.150, 90), (1, 0.300, 92), (-1, 0.400, 87)):
        shoe("boot" if yy < 0 else "slipper", (X0 + 0.135, yy, 0.118), turn, s, boot=yy < 0)


def shoe(name, at, turn, side, boot=True, size=0.262):
    """One shoe seen from a few steps away: sole, vamp, and for a boot its shaft with a fold at the ankle. It points along +y of its own."""
    g = k.empty(name + "_at", at, turn)
    n = 30
    s = np.linspace(0, 1, 26)
    w = np.interp(s, (0, 0.06, 0.22, 0.45, 0.72, 0.92, 1.0), (0.030, 0.056, 0.066, 0.064, 0.090, 0.066, 0.022)) * size / 0.262
    off = side * 0.008 * np.sin(s * math.pi)
    hi = np.interp(s, (0, 0.08, 0.30, 0.48, 0.70, 0.92, 1.0), (0.070, 0.084, 0.088, 0.078, 0.052, 0.040, 0.022))
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    V = []
    for i in range(len(s)):
        c, e = np.cos(a), np.sin(a)
        x = off[i] + w[i] / 2 * np.sign(c) * np.abs(c) ** 0.75
        z = np.where(e > 0, 0.016 + (hi[i] - 0.016) * np.abs(e) ** 0.8, 0.016 * (1 - np.abs(e) ** 0.6))
        V.append(np.stack([x, np.full(n, (s[i] - 0.28) * size), z], 1))
    up = k.mesh(name, np.concatenate(V), [k.grid_faces(n, len(s), wrap=True), np.arange(n)[::-1][None].astype(np.int32), (np.arange(n) + (len(s) - 1) * n)[None].astype(np.int32)], M["leather" if boot else "felt"], parent=g)
    k.subdiv(up, 1)
    k.sweep(name + "_sole", np.stack([off, (s - 0.28) * size, np.full(26, 0.007)], 1)[1:-1], np.stack([k.rrect(q + 0.006, 0.014, 0.004, 2) for q in w[1:-1]]), M["wheel"], up=(0, 0, 1), parent=g)
    if boot:
        h = np.linspace(0, 1, 16)
        rx, ry = np.interp(h, (0, 0.3, 1.0), (0.032, 0.034, 0.046)), np.interp(h, (0, 0.3, 1.0), (0.046, 0.041, 0.056))
        V = []
        for q, x_, y_ in zip(h, rx, ry):
            f = 1 + 0.05 * math.sin(q * 15) * math.exp(-((q - 0.30) / 0.16) ** 2)
            V.append(np.stack([x_ * f * np.cos(a), -0.012 - 0.012 * q + y_ * f * np.sin(a), np.full(n, 0.055 + q * 0.150)], 1))
        o = k.mesh(name + "_shaft", np.concatenate(V), k.grid_faces(n, 16, wrap=True), M["leather"], parent=g)
        k.solid(o, 0.0035, -1.0)
    else:
        o = k.mesh(name + "_mouth", *k.place_all(*k.ball_geo(1.0, 28, 14), loc=(0, -0.016, 0.0840), scale=(0.024, 0.044, 0.0070)), M["hook iron"], parent=g)
    return g


# ---------------------------------------------------------------- light
def set_sun(az=None, el=None):
    az, el = math.radians(SUN["az"] if az is None else az), math.radians(SUN["el"] if el is None else el)
    for n, s in (("sun", 0), ("sun_was", -1), ("sun_will", 1)):    # where it stands, and where it stood and will stand ten minutes away from now
        a, b = az + math.radians(2.6 * s), el + math.radians(1.5 * s)
        d = k.Vector((-math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), -math.sin(b)))
        o = bpy.data.objects[n]
        o.location, o.rotation_euler = k.Vector((0.0, Y1, 1.1)) - d * 9.0, d.to_track_quat("-Z", "Y").to_euler()


def morning_light():
    for n in ("sun", "sun_was", "sun_will"):
        k.light(n, "SUN", (0, 9, 3), (1.0, 0.655, 0.330), 9.0, (0, 0, 0), angle=math.radians(1.6))
    set_sun()
    # the sky's share of what comes in at the glass, and the strip under the door
    k.light("door_sky", "AREA", (0.0, Y1 + 0.16, 1.22), (1.0, 0.80, 0.56), 7.0, (0.0, 0.0, 0.85), shape="RECTANGLE", size=0.70, size_y=1.70)
    k.light("under_door", "AREA", (0.0, Y1 + 0.150, 0.010), (1.0, 0.70, 0.38), 0.55, (0.0, 0.0, 0.0), shape="RECTANGLE", size=0.84, size_y=0.012)
    # behind us: the back of the house, still blue
    k.light("blue_house", "AREA", (0.10, Y0 + 0.15, 1.55), (0.300, 0.500, 1.0), 9.0, (-0.05, 1.0, 0.95), shape="RECTANGLE", size=0.95, size_y=1.60)


def lamp():
    """The small lamp on the shelf: always there, lit at night."""
    k.carried(k.Matrix.Translation((X1 - 0.090, -0.170, 0.820)) @ k.Matrix.Scale(0.66, 4), lambda: soft.lamp(0, 0, 0, 9.0))
    for o in bpy.data.objects:
        if o.name.startswith(("lamp_bulb", "lamp_light")):
            o["only"] = "night"


def night_light():
    """The small lamp's light as the ochre walls give it back; the blue of the road where the door lets it in."""
    o = k.light("hall_gold", "AREA", (0.05, -1.55, 2.38), (1.0, 0.66, 0.34), 9.0, (-0.05, 0.9, 0.95), shape="RECTANGLE", size=0.8, size_y=1.3)
    o.visible_glossy = False
    k.light("street_in", "AREA", (0.0, Y1 + 0.62, 1.50), (0.30, 0.50, 1.0), 8.0, (-0.05, 0.3, 0.55), shape="RECTANGLE", size=0.95, size_y=1.50)
