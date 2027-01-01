"""romania_table's room: an old one-storey house in a small southern town. Limed walls with a roller pattern gone thin, a low window in a
deep wall, painted boards, a tiled stove with a towel drying over it, a rug on the wall, and outside a yard under snow at dusk.

Everything is used and looked after. No icon, no letter, no calendar, no maker's mark anywhere.
"""
import math

import bpy  # first
import numpy as np

import romania_table_kit as k
import romania_table_layers as la
import romania_table_shape as sh
from romania_table_kit import M, smooth, fractal, noise

X0, X1, Y0, Y1, TOP = -2.15, 2.15, -2.30, 1.80, 2.58
WIN = dict(x0=-1.36, x1=-0.16, z0=0.66, z1=1.93, deep=0.40)        # the hole in the far wall
DOOR = dict(y0=0.86, y1=1.70, z1=2.02)                             # in the right-hand wall, near the window
BARS = (0.335, 0.675)                                             # glazing bars: three small panes to a casement
STOVE = dict(x0=0.30, x1=1.02, y0=1.16, y1=1.74, h=1.96)


# ---------------------------------------------------------------- materials
def wall(name="lime wall", base=(0.285, 0.395, 0.335), print_=(0.480, 0.520, 0.390), uv="xz", strength=1.0, seed=0.0):
    """Lime wash over uneven plaster: trowel marks and dents, the colour cloudy, a roller pattern put on by hand that is thin in places,
    smoke above, scuffs below. `uv`: which two of the world's axes run over the wall."""
    m, nt, b = k.new(name)
    p = k.world_pos(nt)
    x, y, z = k.xyz(nt, p)
    a = x if uv == "xz" else y
    rep = k.vec(nt, k.math_(nt, "DIVIDE", k.add(nt, a, k.mul(nt, k.sub(nt, k.nz(nt, p, 1.1, 2), 0.5), 0.022)), sh.ROLLER[0]), k.math_(nt, "DIVIDE", k.add(nt, z, k.mul(nt, k.sub(nt, k.nz(nt, p, 0.9, 2, offset=(3, 1, 2)), 0.5), 0.022)), sh.ROLLER[1]))
    mask, _ = k.image(nt, "roller", rep, data=True)
    broad, mid, fine = k.nz(nt, p, 0.85, 4, 0.55, offset=(seed, 0, 0)), k.nz(nt, p, 6.0, 4, 0.6), k.nz(nt, p, 62.0, 4, 0.65)
    c = k.mix(nt, k.ramp(nt, broad, 0.30, 0.70), tuple(q * 0.80 for q in base), tuple(q * 1.10 for q in base))
    c = k.mix(nt, k.ramp(nt, mid, 0.42, 0.66, 0.0, 0.35), c, tuple(q * 0.72 for q in base))
    thin = k.mul(nt, k.ramp(nt, mid, 0.36, 0.58, 0.15, 1.0), k.ramp(nt, fine, 0.34, 0.54, 0.20, 1.0))
    c = k.mix(nt, k.mul(nt, k.mul(nt, mask, thin), 0.62 * strength), c, print_)
    c = k.mix(nt, k.ramp(nt, z, 0.9, 0.0, 0.0, 0.42), c, (0.120, 0.125, 0.100))           # where chairs and brooms touch it
    c = k.mix(nt, k.ramp(nt, k.add(nt, z, k.mul(nt, k.sub(nt, mid, 0.5), 0.9)), 1.9, 2.7, 0.0, 0.45), c, (0.165, 0.160, 0.120))    # forty winters of a stove
    k.put(nt, c, b.inputs["Base Color"])
    k.put(nt, k.ramp(nt, fine, 0.3, 0.7, 0.80, 0.95), b.inputs["Roughness"])
    k.set_(b, spec=0.22)
    h = k.add(nt, k.mul(nt, k.nz(nt, p, 3.2, 3, 0.5), 1.0), k.add(nt, k.mul(nt, mid, 0.42), k.mul(nt, fine, 0.055)))
    k.bump(nt, b, h, 0.85, 0.016)
    return m


def paint(name, rgb, under=(0.20, 0.13, 0.075), rough=0.42, wear=0.5, scale=1.0, grain=(1.0, 14.0, 14.0)):
    """Old oil paint on wood: brush marks along the grain, yellowed, chipped down to the wood at edges and where hands go."""
    m, nt, b = k.new(name)
    o = k.obj(nt)
    r = k.rand(nt)
    brush = k.nz(nt, o, 26.0 * scale, 4, 0.6, stretch=grain, offset=r)
    slow = k.nz(nt, o, 3.1 * scale, 3, 0.6, offset=r)
    chip = k.nz(nt, o, 34.0 * scale, 5, 0.68, stretch=(0.5, 1, 1), offset=r)
    c = k.mix(nt, k.ramp(nt, slow, 0.3, 0.7), tuple(q * 0.86 for q in rgb), tuple(min(1, q * 1.06) for q in rgb))
    c = k.mix(nt, k.ramp(nt, brush, 0.35, 0.7, 0.0, 0.22), c, tuple(q * 0.66 for q in rgb))
    gone = k.ramp(nt, k.add(nt, chip, k.mul(nt, slow, 0.35)), 0.90 - 0.14 * wear, 0.925 - 0.14 * wear)
    c = k.mix(nt, gone, c, under)
    c = k.mix(nt, k.ramp(nt, k.ao(nt, 0.025), 0.35, 0.95, 0.55, 0.0), c, tuple(q * 0.30 for q in rgb))
    k.put(nt, c, b.inputs["Base Color"])
    k.put(nt, k.add(nt, k.ramp(nt, brush, 0.3, 0.7, rough - 0.07, rough + 0.10), k.mul(nt, gone, 0.3)), b.inputs["Roughness"])
    k.set_(b, spec=0.45)
    k.bump(nt, b, k.sub(nt, k.mul(nt, brush, 0.5), k.mul(nt, gone, 0.8)), 0.35, 0.0011)
    return m


def boards():
    """Floor boards under many coats of ox-blood paint, walked pale along the ways people take; every board its own."""
    m, nt, b = k.new("painted boards")
    p = k.world_pos(nt)
    x, y, _ = k.xyz(nt, p)
    w = 0.155
    row = k.math_(nt, "FLOOR", k.math_(nt, "DIVIDE", y, w))
    wn = k.node(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="1D")
    k.put(nt, k.mul(nt, row, 3.17), wn.inputs["W"])
    own = wn.outputs["Value"]
    v = k.vec(nt, k.add(nt, x, k.mul(nt, own, 13.0)), y, k.mul(nt, own, 9.0))
    grain = k.nz(nt, v, 1.0, 5, 0.6, stretch=(3.0, 70.0, 1.0))
    worn = k.nz(nt, p, 1.3, 4, 0.6)
    c = k.mix(nt, own, (0.145, 0.040, 0.020), (0.200, 0.062, 0.030))
    c = k.mix(nt, k.ramp(nt, grain, 0.40, 0.70, 0.0, 0.45), c, (0.090, 0.026, 0.014))
    walked = k.mul(nt, k.ramp(nt, worn, 0.48, 0.66), k.ramp(nt, grain, 0.35, 0.6, 0.2, 1.0))
    c = k.mix(nt, k.mul(nt, walked, 0.7), c, (0.270, 0.155, 0.085))
    f = k.math_(nt, "FRACT", k.math_(nt, "DIVIDE", y, w))
    gap = k.math_(nt, "MAXIMUM", k.ramp(nt, f, 0.0, 0.022, 1.0, 0.0), k.ramp(nt, f, 0.978, 1.0, 0.0, 1.0))
    c = k.mix(nt, k.mul(nt, gap, 0.9), c, (0.012, 0.007, 0.005))
    k.put(nt, c, b.inputs["Base Color"])
    k.put(nt, k.add(nt, k.ramp(nt, grain, 0.3, 0.7, 0.30, 0.42), k.mul(nt, walked, 0.22)), b.inputs["Roughness"])
    k.bump(nt, b, k.sub(nt, k.mul(nt, grain, 0.20), gap), 0.5, 0.0022)
    return m


def tiles():
    """Stove tiles: brown-honey glaze over fired clay. The glaze runs thin and pale on every raised edge, pools dark in the hollows, and is
    crazed; no two tiles came out of the kiln alike."""
    m, nt, b = k.new("stove tile")
    o = k.obj(nt)
    uv = k.uvs(nt)
    h, _ = k.image(nt, "tile", uv, data=True, extend="EXTEND")
    r = k.tone(nt)
    flow = k.nz(nt, o, 14.0, 4, 0.6, stretch=(1, 1, 0.45))
    c = k.mix(nt, r, (0.105, 0.036, 0.0105), (0.215, 0.090, 0.026))
    c = k.mix(nt, k.ramp(nt, flow, 0.35, 0.68, 0.0, 0.6), c, (0.070, 0.022, 0.0075))
    c = k.mix(nt, k.ramp(nt, h, 0.35, 0.95, 0.0, 0.62), c, (0.370, 0.190, 0.065))
    craze = k.cells(nt, o, 150.0, "DISTANCE_TO_EDGE")
    c = k.mix(nt, k.ramp(nt, craze, 0.0, 0.035, 0.30, 0.0), c, (0.030, 0.012, 0.006))
    k.put(nt, c, b.inputs["Base Color"])
    k.put(nt, k.ramp(nt, flow, 0.3, 0.7, 0.10, 0.24), b.inputs["Roughness"])
    k.set_(b, spec=0.55, coat=0.35, coat_rough=0.08)
    k.bump(nt, b, k.add(nt, h, k.mul(nt, flow, 0.10)), 0.9, 0.0085)
    return m


def glaze(name, rgb, dark, rough=0.14):
    """A plain glaze over clay or tin: uneven, pooled dark in the hollows."""
    m, nt, b = k.new(name)
    o = k.obj(nt)
    n = k.nz(nt, o, 11.0, 4, 0.6)
    c = k.mix(nt, k.ramp(nt, n, 0.32, 0.68), dark, rgb)
    c = k.mix(nt, k.ramp(nt, k.ao(nt, 0.02), 0.45, 0.95, 0.8, 0.0), c, tuple(q * 0.35 for q in dark))
    k.put(nt, c, b.inputs["Base Color"])
    k.put(nt, k.ramp(nt, n, 0.3, 0.7, rough, rough + 0.12), b.inputs["Roughness"])
    k.set_(b, spec=0.55, coat=0.35, coat_rough=0.08)
    k.bump(nt, b, n, 0.35, 0.003)
    return m


def iron(name="stove iron", rgb=(0.020, 0.019, 0.019), rough=0.52):
    m, nt, b = k.new(name)
    o = k.obj(nt)
    n, s = k.nz(nt, o, 120.0, 4, 0.65), k.nz(nt, o, 9.0, 3, 0.6)
    k.put(nt, k.mix(nt, k.ramp(nt, s, 0.45, 0.72, 0.0, 0.7), rgb, (0.085, 0.040, 0.022)), b.inputs["Base Color"])
    k.put(nt, k.ramp(nt, n, 0.3, 0.7, rough - 0.10, rough + 0.14), b.inputs["Roughness"])
    k.set_(b, metal=0.6)
    k.bump(nt, b, n, 0.35, 0.0010)
    return m


def snow(name="snow", glow=0.0):
    m, nt, b = k.new(name)
    o = k.world_pos(nt)
    n = k.nz(nt, o, 38.0, 4, 0.6)
    k.put(nt, k.mix(nt, n, (0.70, 0.76, 0.86), (0.84, 0.88, 0.94)), b.inputs["Base Color"])
    k.set_(b, rough=0.85, spec=0.2)
    k.bump(nt, b, k.add(nt, n, k.mul(nt, k.nz(nt, o, 5.0, 3), 2.0)), 0.5, 0.012)
    return m


def pane(name="window pane", frost=False):
    """Old window glass: seen through, a little wavy. The outer pair of casements carries the frost flowers (romania_table_tex.frost), lit through
    by the blue outside; the inner pair is only a little damp at its foot."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    o = k.obj(nt)
    _, _, z = k.xyz(nt, o)
    tr, gl, df, a, c = (k.node(nt, s) for s in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeBsdfTranslucent", "ShaderNodeMixShader", "ShaderNodeMixShader"))
    tr.inputs[0].default_value = (0.93, 0.95, 0.96, 1)
    gl.inputs["Roughness"].default_value = 0.02
    k.bump(nt, None, k.nz(nt, o, 7.0, 2), 0.25, 0.002)
    df.inputs[0].default_value = (0.56, 0.61, 0.68, 1)
    fr = k.node(nt, "ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.5
    k.put(nt, k.mul(nt, fr.outputs[0], 1.6), a.inputs[0])
    nt.links.new(tr.outputs[0], a.inputs[1])
    nt.links.new(gl.outputs[0], a.inputs[2])
    white = df
    if frost:
        low, _ = k.image(nt, "frost", k.uvs(nt), data=True, extend="EXTEND")
        low = k.mul(nt, low, 0.97)
        front, both = k.node(nt, "ShaderNodeBsdfDiffuse"), k.node(nt, "ShaderNodeMixShader")       # what the candles see of it
        front.inputs[0].default_value = (0.56, 0.59, 0.62, 1)
        both.inputs[0].default_value = 0.30
        nt.links.new(df.outputs[0], both.inputs[1])
        nt.links.new(front.outputs[0], both.inputs[2])
        white = both
    else:
        low = k.ramp(nt, k.add(nt, z, k.mul(nt, k.sub(nt, k.nz(nt, o, 9.0, 6, 0.70), 0.5), 0.30)), -0.56, -0.44, 0.16, 0.0, soft=True)
    k.put(nt, low, c.inputs[0])
    nt.links.new(a.outputs[0], c.inputs[1])
    nt.links.new(white.outputs[0], c.inputs[2])
    nt.links.new(c.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def rug_mat():
    m, nt, b = k.new("wall rug")
    uv = k.uvs(nt)
    c, _ = k.image(nt, "rug", uv, extend="EXTEND")
    h, _ = k.image(nt, "rug_h", uv, data=True, extend="EXTEND")
    k.put(nt, c, b.inputs["Base Color"])
    k.set_(b, rough=0.95, spec=0.12, sheen=0.35, sheen_rough=0.6)
    k.bump(nt, b, h, 0.5, 0.0018)
    return m


def lace_mat(name="lace", colour=(0.800, 0.780, 0.730)):
    """Cotton lace: threads that let some of the window through themselves, holes between them."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    uv = k.uvs(nt)
    a, _ = k.image(nt, "lace", uv, data=True, extend="CLIP")
    d, t, s, tr, out = (k.node(nt, q) for q in ("ShaderNodeBsdfDiffuse", "ShaderNodeBsdfTranslucent", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader"))
    d.inputs[0].default_value, t.inputs[0].default_value = (*colour, 1), (*[q * 0.92 for q in colour], 1)
    s.inputs[0].default_value = 0.52
    nt.links.new(d.outputs[0], s.inputs[1])
    nt.links.new(t.outputs[0], s.inputs[2])
    k.put(nt, a, out.inputs[0])
    nt.links.new(tr.outputs[0], out.inputs[1])
    nt.links.new(s.outputs[0], out.inputs[2])
    nt.links.new(out.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def cloth(name, rgb, second=None, stripe=None, rough=0.9, pitch=0.0011, sheen=0.25, uv=True, bump=0.35, trans=0.0):
    """A plain woven household cloth in its own flat coordinates (metres); `stripe`: [(from, to), ...] across v in the second colour."""
    m, nt, b = k.new(name)
    v = k.uvs(nt) if uv else k.obj(nt)
    x, y, _ = k.xyz(nt, v)
    sx, sy = k.math_(nt, "SINE", k.mul(nt, x, math.pi / pitch)), k.math_(nt, "SINE", k.mul(nt, y, math.pi / pitch))
    weave = k.ramp(nt, k.mul(nt, sx, sy), -1, 1)
    slub = k.nz(nt, v, 1.0, 3, 0.6, stretch=(22.0, 520.0, 1.0))
    slow = k.nz(nt, v, 7.0, 3, 0.6)
    c = k.mix(nt, k.ramp(nt, slow, 0.3, 0.7), tuple(q * 0.84 for q in rgb), tuple(q * 1.08 for q in rgb))
    for a, z in stripe or ():
        c = k.mix(nt, k.mul(nt, k.ramp(nt, y, a - 0.0006, a + 0.0006), k.ramp(nt, y, z - 0.0006, z + 0.0006, 1.0, 0.0)), c, second)
    c = k.mix(nt, k.ramp(nt, slub, 0.42, 0.72, 0.0, 0.30), c, tuple(q * 0.62 for q in rgb))
    k.put(nt, c, b.inputs["Base Color"])
    k.set_(b, rough=rough, spec=0.18, sheen=sheen, sheen_rough=0.5)
    k.bump(nt, b, k.add(nt, weave, k.mul(nt, slub, 0.8)), bump, 0.0006)
    return m


def materials():
    k.textures(["roller", "rug", "lace", "tile", "rag_rug", "frost"])
    M.update({
        "wall_far": wall("lime wall far", uv="xz"), "wall_side": wall("lime wall side", uv="yz", seed=4.0),
        "reveal": wall("window reveal", base=(0.470, 0.500, 0.470), strength=0.0),
        "ceiling": wall("ceiling", base=(0.520, 0.500, 0.430), strength=0.0),
        "white paint": paint("old white paint", (0.560, 0.535, 0.450), wear=0.75),
        "floor": boards(), "tile": tiles(), "iron": iron(), "snow": snow(), "pane": pane(), "pane frost": pane("frosted pane", True), "rug": rug_mat(), "lace": lace_mat(),
        "glaze plain": glaze("stove glaze", (0.200, 0.085, 0.026), (0.080, 0.027, 0.009)), "ember": k.glow_mat("stove ember", (1.0, 0.27, 0.035), 2.6),
        "neighbour": iron("neighbour's wall", (0.150, 0.165, 0.190), 0.9), "far window": k.glow_mat("neighbour's window", (1.0, 0.62, 0.26), 1.3),
        "fringe": cloth("rug fringe", (0.420, 0.350, 0.240), uv=False),
        "towel": cloth("drying towel", (0.560, 0.520, 0.430), (0.330, 0.040, 0.045), ((0.030, 0.036), (0.042, 0.062), (0.068, 0.074)), pitch=0.0016),
        "clay": iron("fired clay", (0.300, 0.120, 0.060), 0.85),
        "bark": iron("wet bark", (0.030, 0.024, 0.022), 0.85), "fence": paint("grey fence", (0.110, 0.105, 0.105), (0.07, 0.06, 0.055), 0.8, 0.9)})
    for q in ("bark", "clay", "neighbour"):
        M[q].node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.0


# ---------------------------------------------------------------- walls
def rough_wall(name, o, u, v, w, h, m, hole=None, step=0.05, depth=0.012, seed=1):
    """A hand-made wall: a grid from the corner `o` along the unit vectors u, v, its plaster never quite flat, with an optional hole
    (u0, u1, v0, v1) whose edge is soft. Faces u x v."""
    us = np.unique(np.concatenate([np.arange(0, w + 1e-6, step), [w]] + ([[hole[0], hole[1], hole[0] + 0.012, hole[1] - 0.012, hole[0] - 0.02, hole[1] + 0.02]] if hole else [])))
    vs = np.unique(np.concatenate([np.arange(0, h + 1e-6, step), [h]] + ([[hole[2], hole[3], hole[2] - 0.02, hole[3] + 0.02]] if hole else [])))
    us, vs = us[(us >= 0) & (us <= w)], vs[(vs >= 0) & (vs <= h)]
    U, V = np.meshgrid(us, vs)
    n = np.cross(u, v)
    d = depth * fractal(U / 0.9 + seed, V / 0.9, 300 + seed, 3)
    if hole:
        e = np.maximum(np.maximum(hole[0] - U, U - hole[1]), np.maximum(hole[2] - V, V - hole[3]))
        d = d * smooth((e - 0.005) / 0.25)
        d = d - 0.010 * np.exp(-np.maximum(e, 0) / 0.010)                            # the edge is rubbed round
    P = np.asarray(o, float) + U[..., None] * np.asarray(u) + V[..., None] * np.asarray(v) + d[..., None] * n
    F = k.grid_faces(len(us), len(vs))
    if hole:
        cu, cv = (us[:-1] + us[1:]) / 2, (vs[:-1] + vs[1:]) / 2
        CU, CV = np.meshgrid(cu, cv)
        F = F[~((CU > hole[0]) & (CU < hole[1]) & (CV > hole[2]) & (CV < hole[3])).ravel()]
    return k.mesh(name, P.reshape(-1, 3), F, m)


def shell():
    w = WIN
    rough_wall("wall_far", (X1, Y1, 0), (-1, 0, 0), (0, 0, 1), X1 - X0, TOP, M["wall_far"], hole=(X1 - w["x1"], X1 - w["x0"], w["z0"], w["z1"]))
    rough_wall("wall_left", (X0, Y1, 0), (0, -1, 0), (0, 0, 1), Y1 - Y0, TOP, M["wall_side"], seed=2)
    d = DOOR
    rough_wall("wall_right", (X1, Y0, 0), (0, 1, 0), (0, 0, 1), Y1 - Y0, TOP, M["wall_side"], hole=(d["y0"] - Y0, d["y1"] - Y0, -0.01, d["z1"]), seed=3)
    near = rough_wall("wall_near", (X0, Y0, 0), (1, 0, 0), (0, 0, 1), X1 - X0, TOP, M["wall_far"], seed=4)
    near.visible_camera = True
    rough_wall("ceiling", (X0, Y1, TOP), (1, 0, 0), (0, -1, 0), X1 - X0, Y1 - Y0, M["ceiling"], seed=5)
    k.span("floor", (X0 - 0.5, X1 + 1.6), (Y0 - 0.2, Y1 + 0.5), (-0.05, 0.0), M["floor"], 0)
    # the house round the room: without it the sky shines in where two walls meet
    O = M["bark"]
    for n, a, b_, c in (("fl", (X0 - 0.30, w["x0"] - 0.045), (Y1 + 0.03, Y1 + 0.07), (-0.1, TOP + 0.3)), ("fr", (w["x1"] + 0.045, X1 + 1.7), (Y1 + 0.03, Y1 + 0.07), (-0.1, TOP + 0.3)),
                        ("ft", (w["x0"] - 0.1, w["x1"] + 0.1), (Y1 + 0.03, Y1 + 0.07), (w["z1"] + 0.045, TOP + 0.3)), ("fb", (w["x0"] - 0.1, w["x1"] + 0.1), (Y1 + 0.03, Y1 + 0.07), (-0.1, w["z0"] - 0.045)),
                        ("l", (X0 - 0.09, X0 - 0.05), (-3.5, Y1 + 0.07), (-0.1, TOP + 0.3)), ("r", (X1 + 1.6, X1 + 1.7), (-3.5, Y1 + 0.07), (-0.1, TOP + 0.3)),
                        ("t", (X0 - 0.30, X1 + 1.7), (-3.5, Y1 + 0.07), (TOP + 0.05, TOP + 0.10)), ("n", (X0 - 0.30, X1 + 1.7), (-3.54, -3.5), (-0.1, TOP + 0.3))):
        k.span("outer_" + n, a, b_, c, O, 0)
    k.span("skirting_l", (X0, X0 + 0.022), (Y0, Y1), (0, 0.085), M["white paint"], 0.004)
    k.span("skirting_f", (X0, X1), (Y1 - 0.022, Y1), (0, 0.085), M["white paint"], 0.004)
    # the deep hole the window sits in
    D = Y1 + w["deep"]
    for n, V in (("l", [(w["x0"], Y1, w["z0"]), (w["x0"] + 0.03, D, w["z0"]), (w["x0"] + 0.03, D, w["z1"]), (w["x0"], Y1, w["z1"])]),
                 ("r", [(w["x1"], Y1, w["z1"]), (w["x1"] - 0.03, D, w["z1"]), (w["x1"] - 0.03, D, w["z0"]), (w["x1"], Y1, w["z0"])]),
                 ("t", [(w["x0"], Y1, w["z1"]), (w["x0"], D, w["z1"] - 0.02), (w["x1"], D, w["z1"] - 0.02), (w["x1"], Y1, w["z1"])])):
        k.mesh("reveal_" + n, V, np.array([[0, 1, 2, 3]]), M["reveal"], False)
    k.span("sill", (w["x0"] - 0.05, w["x1"] + 0.05), (Y1 - 0.055, D), (w["z0"] - 0.030, w["z0"] + 0.004), M["white paint"], 0.007)


def window():
    """Two old casements of three small panes each, in a frame; the outer pair stands a hand's breadth behind."""
    w = WIN
    z0, z1, x0, x1 = w["z0"] + 0.004, w["z1"] - 0.018, w["x0"] + 0.028, w["x1"] - 0.028
    for row, y in (("in", Y1 + 0.215), ("out", Y1 + 0.345)):
        f = 0.045
        for n, a, b_ in (("l", (x0, x0 + f), (z0, z1)), ("r", (x1 - f, x1), (z0, z1)), ("b", (x0, x1), (z0, z0 + f)), ("t", (x0, x1), (z1 - f, z1))):
            k.span(f"frame_{row}_{n}", a, (y - 0.032, y + 0.032), b_, M["white paint"], 0.005)
        mid = (x0 + x1) / 2
        for s, (a, b_) in enumerate(((x0 + f, mid), (mid, x1 - f))):
            s0, s1, q = z0 + f, z1 - f, 0.040
            for n, xx, zz in (("l", (a, a + q), (s0, s1)), ("r", (b_ - q, b_), (s0, s1)), ("b", (a + q, b_ - q), (s0, s0 + q * 1.3)), ("t", (a + q, b_ - q), (s1 - q, s1)),
                              *[(f"m{i}", (a + q, b_ - q), (s0 + (s1 - s0) * p, s0 + (s1 - s0) * p + 0.022)) for i, p in enumerate(BARS)]):
                k.span(f"sash_{row}{s}_{n}", xx, (y - 0.022, y + 0.018), zz, M["white paint"], 0.004)
            g = k.mesh(f"pane_{row}{s}", [(a + q - b_ / 2 - a / 2, 0, -(s1 - s0) / 2), (b_ / 2 - a / 2 - q, 0, -(s1 - s0) / 2), (b_ / 2 - a / 2 - q, 0, (s1 - s0) / 2), (a + q - b_ / 2 - a / 2, 0, (s1 - s0) / 2)], np.array([[0, 1, 2, 3]]), M["pane frost" if row == "out" else "pane"], False,
                       uv=[(s / 2, 0), (s / 2 + 0.5, 0), (s / 2 + 0.5, 1), (s / 2, 1)])
            g.location = ((a + b_) / 2, y, (s0 + s1) / 2)
            g.visible_shadow = False
        if row == "in":                                            # the latch
            k.span("latch_plate", (mid - 0.014, mid + 0.014), (y - 0.030, y - 0.022), (z0 + 0.50, z0 + 0.60), M["brass"], 0.003)
            k.tube("latch", k.curve([(mid, y - 0.030, z0 + 0.555), (mid, y - 0.060, z0 + 0.555), (mid - 0.012, y - 0.066, z0 + 0.540), (mid - 0.016, y - 0.066, z0 + 0.470)], 6), 0.0065, M["brass"])
    # snow that has settled on the outer bars and the outer sill
    rng = np.random.default_rng(2)
    half = ((x0 + 0.045, (x0 + x1) / 2), ((x0 + x1) / 2, x1 - 0.045))
    for (a, b_), z, h in [((x0, x1), z0 + 0.045, 0.055)] + [(half[i], z0 + 0.045 + (z1 - z0 - 0.09) * p + 0.022, 0.020 - 0.003 * i) for i in (0, 1) for p in BARS]:
        t = np.linspace(0, 1, 60)
        q = np.linspace(0, np.pi, 9)
        xx = a + (b_ - a) * t
        hh = h * (0.55 + 0.45 * np.abs(2 * t - 1) ** 2.2 + 0.18 * fractal(t * 5, 0.5, int(rng.integers(99)), 3))
        V = np.stack([np.repeat(xx[:, None], 9, 1), Y1 + 0.385 - 0.030 * np.cos(q)[None] * np.ones((60, 1)), z + hh[:, None] * np.sin(q)[None]], -1).reshape(-1, 3)
        k.mesh("bar_snow", V, k.grid_faces(9, 60), M["snow"])


def curtain():
    """The lace: a rail across the window, two halves gathered on it, one pushed half aside so that the yard shows. Both hang from their
    hooks by the cloth solver."""
    w = WIN
    z = w["z1"] + 0.155
    y = Y1 - 0.060
    k.tube("rail", [(w["x0"] - 0.24, y, z + 0.012), (w["x1"] + 0.24, y, z + 0.012)], 0.0085, M["brass"], 12)
    for s in (-1, 1):
        k.mesh("rail_end", *k.ball_geo(0.017, 20, 10), M["brass"]).location = ((w["x0"] - 0.245) if s < 0 else (w["x1"] + 0.245), y, z + 0.012)
    W, H = sh.LACE
    for side, (a, b_, hooks) in (("l", (w["x0"] - 0.20, -1.075, 15)), ("r", (-0.500, w["x1"] + 0.20, 15))):
        V, F, uv, nu, nv = k.sheet(W, H, 0.0125)
        t = V[:, 0] / W + 0.5
        hang = np.zeros_like(V)
        # gathered: between two hooks the cloth swings forward and back
        ph = t * hooks * math.pi
        hang[:, 0] = a + (b_ - a) * (t + 0.0)
        down = 1.0 - (V[:, 1] / H + 0.5)
        hang[:, 1] = y - 0.004 + (0.026 + 0.010 * np.sin(5.1 * t + (side == "r"))) * np.sin(ph) * (0.35 + 0.65 * smooth(down / 0.15)) + 0.006 * fractal(t * 6, down * 2, 7 if side == "l" else 8, 2)
        hang[:, 2] = z - down * H
        top = np.nonzero(down < 1e-6)[0]
        pins = top[::2]
        wall_ = k.block_geo((2.4, 0.04, 2.6), ((w["x0"] + w["x1"]) / 2, Y1 + 0.02, 1.3))
        P = k.drape("lace_" + side, hang, F, [(wall_[0], wall_[1], 0.003, 5.0)], frames=70, pins=pins, rest=V,
                    cloth=dict(mass=0.10, tension_stiffness=12.0, compression_stiffness=12.0, shear_stiffness=3.0, bending_stiffness=0.08, air_damping=2.5, quality=8), collide=dict(distance_min=0.003))
        ob = k.mesh("curtain_" + side, P, F, M["lace"], uv=uv / np.array((W, H)))
        k.subdiv(ob)


# ---------------------------------------------------------------- outside
def yard():
    """A yard at dusk under snow: a fence of laths, a plum tree, a neighbour's low roof with one window lit, snow in the air."""
    n = 90
    x, y = np.meshgrid(np.linspace(-9, 7, n), np.linspace(Y1 + 0.45, 17, n))
    z = 0.10 + 0.22 * fractal(x / 2.4, y / 2.4, 320, 3) + 0.16 * np.exp(-((y - 6.6) / 0.6) ** 2) + 0.010 * y
    k.mesh("yard_snow", np.stack([x, y, z], -1).reshape(-1, 3), k.grid_faces(n, n), M["snow"])
    rng = np.random.default_rng(5)
    parts, caps = [], []
    for i in range(74):                                            # the fence, its laths uneven, a cap of snow on each
        xx = -7.6 + 0.165 * i + rng.normal(0, 0.008)
        h = 1.16 + rng.normal(0, 0.030)
        parts.append(k.block_geo((0.085, 0.020, h), (xx, 6.6, 0.12 + h / 2), (0, rng.normal(0, 0.012), 0)))
        caps.append(k.block_geo((0.080, 0.045, 0.05), (xx, 6.6, 0.14 + h + 0.02)))
    for zz in (0.50, 1.00):
        parts.append(k.block_geo((12.4, 0.035, 0.07), (-1.5, 6.63, zz)))
        caps.append(k.block_geo((12.4, 0.050, 0.030), (-1.5, 6.63, zz + 0.05)))
    k.mesh("fence", *k.join(parts), M["fence"], False)
    k.subdiv(k.mesh("fence_snow", *k.join(caps), M["snow"]), 2)
    tree((-0.95, 4.9, 0.15), 2.9, 11)
    tree((-3.9, 8.8, 0.15), 3.6, 12)
    # the neighbour's house
    hx, hy = -3.2, 12.5
    k.span("neighbour", (hx - 2.4, hx + 2.8), (hy, hy + 3), (0, 2.45), M["neighbour"], 0)
    k.mesh("neighbour_roof", [(hx - 2.8, hy - 0.4, 2.35), (hx + 3.2, hy - 0.4, 2.35), (hx + 3.2, hy + 1.8, 4.0), (hx - 2.8, hy + 1.8, 4.0)], np.array([[0, 1, 2, 3]]), M["snow"])
    k.span("neighbour_window", (hx + 0.75, hx + 1.35), (hy - 0.02, hy), (1.0, 1.75), M["neighbour"], 0)      # dark: lit it was a hard pale square behind the curtain
    k.span("chimney", (hx - 1.2, hx - 0.75), (hy + 1.3, hy + 1.75), (3.2, 4.45), M["neighbour"], 0)
    # the air outside: its flakes are drawn by romania_table_alive, so they fall
    w = WIN
    y = Y1 + 0.345 + 0.03
    la.moving("snow", "snow", light="window", seed=5, count=1150, size=1.30, glass=Y1 + 0.345, box=((-5.2, 2.6), (Y1 + 0.42, Y1 + 7.5), (0.1, 3.9)), far=(0.400, 0.560, 0.860), warm=(1.50, 0.85, 0.34),
              pane=[[w["x0"], y, w["z0"]], [w["x1"], y, w["z0"]], [w["x1"], y, w["z1"]], [w["x0"], y, w["z1"]]])


def tree(at, height, seed):
    """A bare fruit tree, snow lying along its boughs."""
    rng = np.random.default_rng(seed)
    wood, white = [], []

    def grow(p, d, L, r, depth):
        n = 6
        pts, rad = [p], [r]
        for i in range(n):
            d = d + rng.normal(0, 0.16, 3) + np.array((0, 0, 0.05))
            d = d / np.linalg.norm(d)
            pts.append(pts[-1] + d * L / n)
            rad.append(r * (1 - 0.55 * (i + 1) / n))
        pts = np.array(pts)
        wood.append(k.sweep_geo(pts, k.ring(1.0, 6), scale=np.array(rad)))
        if abs(d[2]) < 0.92 and depth > 0:
            white.append(k.sweep_geo(pts + np.array((0, 0, 0.55)) * np.array(rad)[:, None] + (0, 0, 0.004), k.ring(1.0, 6), scale=np.array(rad) * 0.75 + 0.0035))
        if depth >= 5:
            return
        for _ in range(3 if depth else 4):
            t = rng.uniform(0.45, 1.0)
            q = pts[min(n, int(t * n))]
            side = np.cross(d, rng.normal(0, 1, 3))
            side /= np.linalg.norm(side)
            grow(q, d * 0.62 + side * rng.uniform(0.55, 0.95), L * rng.uniform(0.60, 0.78), r * rng.uniform(0.42, 0.60), depth + 1)
    grow(np.array(at, float), np.array((0.06, 0.02, 1.0)), height * 0.36, height * 0.026, 0)
    k.mesh("tree", *k.join(wood), M["bark"])
    k.mesh("tree_snow", *k.join(white), M["snow"])


# ---------------------------------------------------------------- the stove, the rug, the door
def stove():
    """A tiled stove the height of a man: a foot, a body of relief tiles, a cornice; an iron door with the fire low behind it; a string with a
    kitchen towel over the front."""
    s = STOVE
    w, d = s["x1"] - s["x0"], s["y1"] - s["y0"]
    cx, cy = (s["x0"] + s["x1"]) / 2, (s["y0"] + s["y1"]) / 2
    rng = np.random.default_rng(6)
    V, F, UV, T = [], [], [], []

    def put(o, u, v, n, a, b, out=0.010):
        """One tile from the corner o along u (a wide) and v (b high), standing out of the clay by `out`, its edges rounded."""
        r, m_ = 0.006, 7
        s_ = np.array((0, 0.25, 0.6, 1.0))
        us = np.concatenate([s_ * r, np.linspace(r, a - r, m_)[1:-1], a - s_[::-1] * r])
        vs = np.concatenate([s_ * r, np.linspace(r, b - r, m_)[1:-1], b - s_[::-1] * r])
        U, W = np.meshgrid(us, vs)
        e = np.minimum(np.minimum(U, a - U), np.minimum(W, b - W))
        h = out * np.sqrt(np.clip(1 - (1 - np.clip(e / r, 0, 1)) ** 2, 0, 1)) + rng.normal(0, 0.0008)
        tilt = rng.normal(0, 0.004, 2)
        P = np.asarray(o) + U[..., None] * u + W[..., None] * v + (h + tilt[0] * (U - a / 2) + tilt[1] * (W - b / 2))[..., None] * n
        base = sum(len(q) for q in V)
        V.append(P.reshape(-1, 3))
        F.append(k.grid_faces(len(us), len(vs)) + base)
        UV.append(np.stack([U / a, W / b], -1).reshape(-1, 2))
        T.append(np.full(P.shape[0] * P.shape[1], rng.random()))
    gx, gy, tz = 3, 2, 0.212
    gap = 0.004
    X_, Y_, Z_ = np.eye(3)
    for row in range(8):
        z = 0.155 + row * tz
        for i in range(gx):
            a = w / gx
            put((s["x0"] + i * a + gap / 2, s["y0"], z), X_, Z_, -Y_, a - gap, tz - gap)
        for j in range(gy):
            a = d / gy
            put((s["x1"], s["y0"] + j * a + gap / 2, z), Y_, Z_, X_, a - gap, tz - gap)
            put((s["x0"], s["y1"] - j * a - gap / 2, z), -Y_, Z_, -X_, a - gap, tz - gap)
    me = k.mesh("stove_tiles", np.concatenate(V), np.concatenate(F), M["tile"], uv=np.concatenate(UV), tone=np.concatenate(T))
    k.span("stove_core", (s["x0"] + 0.001, s["x1"] - 0.001), (s["y0"] + 0.001, s["y1"]), (0.14, 0.155 + 8 * tz), M["clay"], 0)
    # foot and cornice, glazed like the tiles but plain
    prof = [(0.030, 0.0), (0.030, 0.085), (0.024, 0.100), (0.012, 0.112), (0.008, 0.155)]
    corn = [(0.006, 0.0), (0.012, 0.012), (0.014, 0.030), (0.034, 0.052), (0.046, 0.060), (0.048, 0.085), (0.040, 0.095), (0.034, 0.120), (0.010, 0.128)]
    for name, pr, z in (("stove_foot", prof, 0.0), ("stove_cornice", corn, 0.155 + 8 * tz)):
        rows = []
        for e, h in k.curve(pr, 4):
            q = k.rrect(w + 2 * e, d + 2 * e, 0.014, 5)
            rows.append(np.stack([q[:, 0] + cx, q[:, 1] + cy, np.full(len(q), z + h)], 1))
        R = np.array(rows)
        f = [k.grid_faces(R.shape[1], R.shape[0], wrap=True), (np.arange(R.shape[1]) + (R.shape[0] - 1) * R.shape[1])[None].astype(np.int32)]
        k.mesh(name, R.reshape(-1, 3), f, M["glaze plain"])
    # the door
    dx, dz = cx - 0.02, 0.36
    k.block("stove_frame", (0.270, 0.020, 0.240), (dx, s["y0"] - 0.012, dz), M["iron"], 0.006)
    k.block("stove_door", (0.225, 0.018, 0.195), (dx, s["y0"] - 0.026, dz), M["iron"], 0.008)
    for i in range(5):
        k.block("stove_slot", (0.110, 0.004, 0.0055), (dx, s["y0"] - 0.0362, dz - 0.050 + 0.017 * i), M["ember"], 0.0)
    k.tube("stove_latch", k.curve([(dx + 0.085, s["y0"] - 0.034, dz + 0.02), (dx + 0.085, s["y0"] - 0.060, dz + 0.022), (dx + 0.088, s["y0"] - 0.066, dz - 0.03)], 6), 0.005, M["brass"])
    k.block("stove_ashdoor", (0.225, 0.018, 0.080), (dx, s["y0"] - 0.020, 0.205), M["iron"], 0.006)
    # a string between two nails in the wall and over the front, and the towel
    z = 1.62
    k.tube("stove_string", k.curve([(s["x0"] - 0.02, s["y0"] - 0.055, z + 0.01), (cx, s["y0"] - 0.060, z - 0.004), (s["x1"] + 0.03, s["y0"] - 0.055, z + 0.01)], 8), 0.0022, M["clay"], 6)
    W, H = 0.50, 0.82
    V, F, uv, nu, nv = k.sheet(W, H, 0.012, shake=0.004, seed=9)
    # folded over the string: the cloth starts as a narrow tent and falls shut
    t = V[:, 1] / H
    half = np.abs(t - 0.06) * H
    P = np.stack([cx - 0.015 + V[:, 0] * 0.86, s["y0"] - 0.060 - np.sign(t - 0.06) * (0.010 + 0.16 * half), z + 0.010 - half * 0.985], 1)
    P[:, 1] += 0.006 * fractal(V[:, 0] / 0.06, V[:, 1] / 0.3, 10, 2)
    st = k.block_geo((w, 0.05, 2.0), (cx, s["y0"] + 0.026 - 0.012, 1.0))
    line = k.sweep_geo([(s["x0"] - 0.1, s["y0"] - 0.060, z), (cx, s["y0"] - 0.060, z - 0.004), (s["x1"] + 0.1, s["y0"] - 0.060, z)], k.ring(0.005, 8))
    P = k.drape("stove_towel", P, F, [(st[0], st[1], 0.003, 10.0), (line[0], line[1], 0.003, 40.0)], frames=70, cloth=dict(mass=0.30, bending_stiffness=0.35, quality=10), collide=dict(use_self_collision=True, self_distance_min=0.002))
    tw = k.mesh("stove_towel", P, F, M["towel"], uv=uv)
    k.solid(tw, 0.0016, 0.0)
    k.subdiv(tw)


def wall_rug():
    """The rug on the left-hand wall, on a row of nails; it has hung there so long that it sags between them."""
    w, h = sh.RUG
    nu, nv = 84, 40
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv))
    nails = 7
    sag = 0.010 * np.abs(np.sin(u * nails * math.pi)) * smooth((v - 0.55) / 0.45)
    bow = 0.006 + 0.010 * (1 - np.abs(np.sin(u * nails * math.pi))) * smooth((v - 0.80) / 0.2) * 0 + 0.010 * (1 - v) + 0.007 * fractal(u * 3.1, v * 1.2, 330, 2) * (1 - v) + 0.004 * np.sin(u * 21 + 1.3 * v) * (1 - v) ** 1.5
    y = 0.52 - u * w                                              # from the window side toward the door side
    z = 1.02 + v * h - sag
    P = np.stack([X0 + 0.010 + bow, y + 0.004 * fractal(v * 3, u, 331, 2), z], -1).reshape(-1, 3)
    ob = k.mesh("wall_rug", P, k.grid_faces(nu, nv), M["rug"], uv=np.stack([u, v], -1).reshape(-1, 2))
    k.solid(ob, 0.005, 1.0)
    for i in range(nails + 1):
        o = k.mesh("nail", *k.ball_geo(0.0048, 12, 8), M["brass"])
        o.location = (X0 + 0.026, 0.52 - w * min(max(i / nails, 0.008), 0.992), 1.02 + h - 0.012)
    rng = np.random.default_rng(7)                                # the fringe at both ends
    parts = []
    for e in (0, 1):
        for i in range(110):
            z0 = 1.025 + h * (i + 0.5) / 110
            y0 = 0.52 + 0.004 if e == 0 else 0.52 - w - 0.004
            s = 1 if e == 0 else -1
            L = rng.uniform(0.045, 0.060)
            p = k.curve([(X0 + 0.016, y0, z0), (X0 + 0.018, y0 + s * 0.010, z0 - 0.004), (X0 + 0.014, y0 + s * 0.016 + rng.normal(0, 0.003), z0 - L * 0.55), (X0 + 0.013, y0 + s * 0.017 + rng.normal(0, 0.005), z0 - L)], 3)
            parts.append(k.sweep_geo(p, k.ring(0.0013, 5)))
    k.mesh("rug_fringe", *k.join(parts), M["fringe"])


def doorway():
    """The door she would come through: a painted frame, the leaf standing open into the room, the unlit hall behind."""
    d = DOOR
    x = X1
    for n, yy, zz in (("a", (d["y0"] - 0.075, d["y0"] + 0.012), (0, d["z1"] + 0.07)), ("b", (d["y1"] - 0.012, d["y1"] + 0.075), (0, d["z1"] + 0.07)), ("t", (d["y0"] + 0.012, d["y1"] - 0.012), (d["z1"] - 0.012, d["z1"] + 0.07))):
        k.span("door_case_" + n, (x - 0.018, x + 0.20), yy, zz, M["white paint"], 0.006)
    k.span("door_step", (x - 0.02, x + 0.20), (d["y0"], d["y1"]), (0.0, 0.018), M["white paint"], 0.006)
    for n, yy in (("n", (d["y0"] - 1.2, d["y0"] - 0.005)), ("f", (d["y1"] + 0.005, d["y1"] + 0.6))):
        k.span("hall_wall_" + n, (x + 0.18, x + 0.22), yy, (0, TOP), M["wall_side"], 0)
