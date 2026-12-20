"""Materials and the sky for the desert road (Cycles, Principled BSDF). Patterns run in world space, in metres.
Node helpers follow house_exterior_mats (copied, not imported), so the two Oregon stages share a hand.

Old two-lane chip seal (aggregate, tar-snake crack sealant, polished wheel paths, a dark oil band down each lane,
milled centre-line and shoulder rumble strips, a worn dashed centre line in a faded, desaturated yellow and worn
white edge lines), crushed-rock shoulder, pale high-desert soil with crust and pebbles (and, far off, the speckle of
the sage the instancing no longer reaches), silvery sagebrush leaves and grey wood, dry bunchgrass, fence steel and
wire, white delineator posts with blank reflectors, pole wood, the far hills, generic vehicle paint and glass, lamp
lenses and the light bar's emitters (cold white and blue, never red, never amber).

Aerial perspective is a shared node group on every outdoor surface (camera distance toward the horizon colour);
`set_air(time)` sets it per camera. The world (night, or the overcast afternoon) is built at render time by
`build_world(world, time)`.
"""
import math

import bpy  # noqa: F401

M = {}
AIR = {}


# ---------------------------------------------------------------- node helpers
def _new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes["Principled BSDF"]


def _n(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        if k in n.inputs:
            n.inputs[k].default_value = v
        else:
            setattr(n, k, v)
    return n


def _link(nt, a, b):
    nt.links.new(a, b)


def _maprange(nt, src, a, b, c, d, smooth=False):
    n = _n(nt, "ShaderNodeMapRange")
    if smooth:
        n.interpolation_type = "SMOOTHSTEP"
    n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = a, b
    n.inputs["To Min"].default_value, n.inputs["To Max"].default_value = c, d
    _link(nt, src, n.inputs["Value"])
    return n.outputs["Result"]


def _math(nt, op, a, b=0.0, clamp=False):
    n = _n(nt, "ShaderNodeMath", operation=op)
    n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            _link(nt, v, n.inputs[i])
    return n.outputs[0]


def _mix(nt, fac, a, b, blend="MIX"):
    n = _n(nt, "ShaderNodeMix", data_type="RGBA", blend_type=blend)
    for sock, v in (("Factor", fac), ("A", a), ("B", b)):
        if sock == "Factor":
            s = [i for i in n.inputs if i.name == "Factor" and i.type == "VALUE"][0]
        else:
            s = [i for i in n.inputs if i.name == sock and i.type == "RGBA"][0]
        if isinstance(v, (int, float)):
            s.default_value = v
        elif isinstance(v, tuple):
            s.default_value = (*v[:3], 1.0)
        else:
            _link(nt, v, s)
    return [o for o in n.outputs if o.type == "RGBA"][0]


def _noise(nt, vec, scale, detail=2.0, rough=0.5, mapping=None):
    n = _n(nt, "ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    if mapping:
        mp = _n(nt, "ShaderNodeMapping")
        mp.inputs["Scale"].default_value = mapping
        _link(nt, vec, mp.inputs["Vector"])
        vec = mp.outputs["Vector"]
    _link(nt, vec, n.inputs["Vector"])
    return n.outputs["Fac"]


def _voronoi(nt, vec, scale, out="Distance", feature="F1", rand=1.0):
    n = _n(nt, "ShaderNodeTexVoronoi")
    n.feature = feature
    n.inputs["Scale"].default_value = scale
    n.inputs["Randomness"].default_value = rand
    _link(nt, vec, n.inputs["Vector"])
    return n.outputs[out]


def _bump(nt, b, height, strength, distance, normal=None):
    n = _n(nt, "ShaderNodeBump")
    n.inputs["Strength"].default_value = strength
    n.inputs["Distance"].default_value = distance
    _link(nt, height, n.inputs["Height"])
    if normal is not None:
        _link(nt, normal, n.inputs["Normal"])
    _link(nt, n.outputs["Normal"], b.inputs["Normal"])
    return n


def _world(nt):
    return _n(nt, "ShaderNodeNewGeometry").outputs["Position"]


def _xyz(nt, vec):
    s = _n(nt, "ShaderNodeSeparateXYZ")
    _link(nt, vec, s.inputs["Vector"])
    return s.outputs["X"], s.outputs["Y"], s.outputs["Z"]


def _band(nt, coord, centre, half_width, soft=0.006):
    """1 inside |coord - centre| < half_width, with a soft edge."""
    a = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", coord, centre))
    return _maprange(nt, a, half_width, half_width + soft, 1.0, 0.0)


# ---------------------------------------------------------------- aerial perspective (one group, set per camera)
def air_group():
    if "desert air" in bpy.data.node_groups:
        return bpy.data.node_groups["desert air"]
    g = bpy.data.node_groups.new("desert air", "ShaderNodeTree")
    g.interface.new_socket(name="Shader", in_out="INPUT", socket_type="NodeSocketShader")
    g.interface.new_socket(name="Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    gi = g.nodes.new("NodeGroupInput")
    go = g.nodes.new("NodeGroupOutput")
    cam = g.nodes.new("ShaderNodeCameraData")
    k = g.nodes.new("ShaderNodeMath")
    k.operation, k.name = "DIVIDE", "air_D"
    g.links.new(cam.outputs["View Distance"], k.inputs[0])
    k.inputs[1].default_value = 9000.0
    e = g.nodes.new("ShaderNodeMath")
    e.operation = "MULTIPLY"
    g.links.new(k.outputs[0], e.inputs[0])
    e.inputs[1].default_value = -1.0
    x = g.nodes.new("ShaderNodeMath")
    x.operation = "EXPONENT"
    g.links.new(e.outputs[0], x.inputs[0])
    f = g.nodes.new("ShaderNodeMath")
    f.operation = "SUBTRACT"
    f.inputs[0].default_value = 1.0
    g.links.new(x.outputs[0], f.inputs[1])
    mx = g.nodes.new("ShaderNodeMath")
    mx.operation, mx.name = "MULTIPLY", "air_max"
    g.links.new(f.outputs[0], mx.inputs[0])
    mx.inputs[1].default_value = 0.9
    em = g.nodes.new("ShaderNodeEmission")
    em.name = "air_col"
    em.inputs["Color"].default_value = (0.5, 0.55, 0.6, 1)
    em.inputs["Strength"].default_value = 1.0
    ms = g.nodes.new("ShaderNodeMixShader")
    g.links.new(mx.outputs[0], ms.inputs[0])
    g.links.new(gi.outputs[0], ms.inputs[1])
    g.links.new(em.outputs[0], ms.inputs[2])
    g.links.new(ms.outputs[0], go.inputs[0])
    return g


def set_air(distance, maximum, colour):
    g = air_group()
    g.nodes["air_D"].inputs[1].default_value = distance
    g.nodes["air_max"].inputs[1].default_value = maximum
    g.nodes["air_col"].inputs["Color"].default_value = (*colour, 1)
    AIR.update(distance=distance, maximum=maximum, colour=colour)


def aired(m):
    """Route a material's surface through the shared aerial-perspective group."""
    nt = m.node_tree
    out = nt.nodes["Material Output"]
    src = out.inputs["Surface"].links[0].from_socket
    gn = nt.nodes.new("ShaderNodeGroup")
    gn.node_tree = air_group()
    nt.links.new(src, gn.inputs[0])
    nt.links.new(gn.outputs[0], out.inputs["Surface"])
    return m


def pbr(name, rgb, rough=(0.4, 0.55), metal=0.0, nscale=4.0, cvar=0.1, bump=0.0, bscale=90.0, spec=0.5, coat=0.0,
        air=True):
    """A principled surface whose tone and roughness vary (world space)."""
    m, nt, b = _new(name)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.06
    o = _world(nt)
    _link(nt, _maprange(nt, _noise(nt, o, nscale, 4.0, 0.6), 0.32, 0.68, rough[0], rough[1]), b.inputs["Roughness"])
    dark = tuple(c * (1 - cvar) for c in rgb)
    lite = tuple(min(1.0, c * (1 + cvar)) for c in rgb)
    col = _mix(nt, _maprange(nt, _noise(nt, o, nscale * 0.37, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), dark, lite)
    _link(nt, col, b.inputs["Base Color"])
    if bump:
        _bump(nt, b, _noise(nt, o, bscale, 3.0, 0.6), bump, 0.0008)
    M[name] = aired(m) if air else m
    return M[name]


def emit(name, rgb, strength, sampling="AUTO"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = _n(nt, "ShaderNodeEmission")
    em.name = "emit"
    em.inputs["Color"].default_value = (*rgb, 1.0)
    em.inputs["Strength"].default_value = strength
    _link(nt, em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.cycles.emission_sampling = sampling
    M[name] = m
    return m


# ---------------------------------------------------------------- road and ground
CENTRE_YELLOW = (0.33, 0.305, 0.205)   # faded, desaturated: reads as an old line, never as an amber accent
EDGE_WHITE = (0.50, 0.505, 0.50)


def asphalt(name="asphalt"):
    """Old two-lane chip seal across the high desert; the road runs along +Y, centred on x = 0."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    ax = _math(nt, "ABSOLUTE", x)
    agg_c = _voronoi(nt, o, 190.0, out="Color")
    cs = _n(nt, "ShaderNodeSeparateColor")
    _link(nt, agg_c, cs.inputs[0])
    agg = cs.outputs[0]
    base = _mix(nt, _maprange(nt, _noise(nt, o, 0.35, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), (0.068, 0.068, 0.07),
                (0.105, 0.104, 0.104))
    col = _mix(nt, _maprange(nt, agg, 0.55, 1.0, 0.0, 0.75), base, (0.20, 0.198, 0.192))
    # binder showing between the chips: a dark fine speckle
    gaps = _maprange(nt, _voronoi(nt, o, 190.0, out="Distance", feature="DISTANCE_TO_EDGE"), 0.0, 0.05, 0.5, 0.0)
    col = _mix(nt, gaps, col, (0.03, 0.03, 0.032))
    # polished wheel paths (lighter, smoother) and the dark oil band down the middle of each lane
    def near(c, w0, w1):
        return _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", ax, c)), w0, w1, 1.0, 0.0, smooth=True)
    wheel = _math(nt, "MAXIMUM", near(0.95, 0.18, 0.5), near(2.65, 0.18, 0.5))
    oil = near(1.8, 0.12, 0.45)
    oil = _math(nt, "MULTIPLY", oil, _maprange(nt, _noise(nt, o, 0.6, 3.0, 0.6, mapping=(3.0, 0.15, 1.0)), 0.3, 0.7, 0.25, 0.75))
    col = _mix(nt, _math(nt, "MULTIPLY", wheel, 0.4), col, (0.125, 0.124, 0.122))
    col = _mix(nt, oil, col, (0.035, 0.035, 0.037))
    # tar snakes: sealed cracks, black and glossy, longitudinal and transverse, in patches
    warp = _n(nt, "ShaderNodeVectorMath", operation="ADD")
    _link(nt, o, warp.inputs[0])
    wn = _n(nt, "ShaderNodeTexNoise")
    wn.inputs["Scale"].default_value = 0.9
    _link(nt, o, wn.inputs["Vector"])
    sc = _n(nt, "ShaderNodeVectorMath", operation="SCALE")
    sc.inputs["Scale"].default_value = 0.9
    _link(nt, wn.outputs["Color"], sc.inputs[0])
    _link(nt, sc.outputs[0], warp.inputs[1])
    crk = _voronoi(nt, warp.outputs[0], 0.32, out="Distance", feature="DISTANCE_TO_EDGE")
    seal = _maprange(nt, crk, 0.0, 0.018, 1.0, 0.0)
    seal = _math(nt, "MULTIPLY", seal, _maprange(nt, _noise(nt, o, 0.08, 2.0, 0.5), 0.45, 0.6, 0.0, 1.0))
    # a longitudinal joint sealed along the centre line, wandering a little
    joint = _band(nt, _math(nt, "ADD", x, _math(nt, "MULTIPLY", _noise(nt, o, 0.4, 2.0, 0.5), 0.12)), 0.06, 0.035, 0.02)
    seal = _math(nt, "MAXIMUM", seal, _math(nt, "MULTIPLY", joint, 0.8))
    col = _mix(nt, seal, col, (0.018, 0.018, 0.019))
    # milled rumble strips: across the centre line and on each shoulder, a groove every 0.305 m
    groove = _maprange(nt, _math(nt, "COSINE", _math(nt, "MULTIPLY", y, 2 * math.pi / 0.305)), -1.0, 1.0, 0.0, 1.0)
    crum = _band(nt, x, 0.0, 0.2, 0.02)
    srum = _band(nt, ax, 4.0, 0.15, 0.02)
    rum = _math(nt, "MAXIMUM", crum, srum)
    col = _mix(nt, _math(nt, "MULTIPLY", rum, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", 1.0, groove), 0.55)), col,
               (0.04, 0.04, 0.042))
    # paint: dashed centre line (3.05 m on, 9.15 off), solid edge lines; worn, the chips showing through
    wear = _maprange(nt, _noise(nt, o, 1.4, 5.0, 0.7, mapping=(4.0, 0.35, 1.0)), 0.3, 0.62, 0.2, 1.0)
    wear = _math(nt, "MULTIPLY", wear, _maprange(nt, agg, 0.2, 0.9, 1.0, 0.55))
    dash = _maprange(nt, _math(nt, "FRACT", _math(nt, "DIVIDE", _math(nt, "ADD", y, 3.0), 12.2)), 0.245, 0.252, 1.0, 0.0)
    yel = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", _band(nt, x, 0.0, 0.05, 0.008), dash), wear)
    wht = _math(nt, "MULTIPLY", _band(nt, ax, 3.66, 0.055, 0.008), wear)
    col = _mix(nt, yel, col, CENTRE_YELLOW)
    col = _mix(nt, wht, col, EDGE_WHITE)
    # the ravelled outer edge of the paved shoulder
    edge = _maprange(nt, _math(nt, "ADD", ax, _math(nt, "MULTIPLY", _noise(nt, o, 3.0, 4.0, 0.6), 0.12)), 4.08, 4.24,
                     0.0, 1.0)
    col = _mix(nt, _math(nt, "MULTIPLY", edge, 0.55), col, (0.15, 0.145, 0.135))
    _link(nt, col, b.inputs["Base Color"])
    rough = _maprange(nt, _noise(nt, o, 2.0, 3.0, 0.6), 0.3, 0.7, 0.62, 0.8)
    rough = _math(nt, "SUBTRACT", rough, _math(nt, "MULTIPLY", wheel, 0.14))
    rough = _math(nt, "SUBTRACT", rough, _math(nt, "MULTIPLY", seal, 0.32))
    rough = _math(nt, "SUBTRACT", rough, _math(nt, "MULTIPLY", oil, 0.1))
    _link(nt, rough, b.inputs["Roughness"])
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", agg, 0.6), _math(nt, "MULTIPLY", seal, 0.25))
    h = _math(nt, "SUBTRACT", h, _math(nt, "MULTIPLY", rum, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", 1.0, groove), 2.2)))
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", _math(nt, "ADD", yel, wht), 0.35))
    _bump(nt, b, h, 0.4, 0.004)
    M[name] = aired(m)
    return M[name]


def gravel(name="gravel", base=(0.19, 0.182, 0.165)):
    """Crushed rock on the shoulder: mixed-tone stones, dark gaps, a few weeds' dust."""
    m, nt, b = _new(name)
    o = _world(nt)
    cell = _voronoi(nt, o, 30.0, out="Color")
    cs = _n(nt, "ShaderNodeSeparateColor")
    _link(nt, cell, cs.inputs[0])
    col = _mix(nt, cs.outputs[0], tuple(c * 0.55 for c in base), tuple(c * 1.35 for c in base))
    gap = _maprange(nt, _voronoi(nt, o, 30.0, out="Distance", feature="DISTANCE_TO_EDGE"), 0.0, 0.07, 1.0, 0.0)
    col = _mix(nt, _math(nt, "MULTIPLY", gap, 0.8), col, (0.04, 0.04, 0.038))
    fine = _maprange(nt, _noise(nt, o, 0.7, 3.0, 0.6), 0.45, 0.7, 0.0, 0.55)
    col = _mix(nt, fine, col, (0.16, 0.152, 0.138))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 9.0, 2.0, 0.6), 0.3, 0.7, 0.82, 0.95), b.inputs["Roughness"])
    _bump(nt, b, _math(nt, "SUBTRACT", 1.0, gap), 0.8, 0.014)
    M[name] = aired(m)
    return M[name]


def ground(name="ground"):
    """Pale high-desert soil: dusty silt, dark patches of crust, pebbles; beyond the instanced sage, the dark speckle
    of shrubs so the far plain keeps its texture."""
    m, nt, b = _new(name)
    o = _world(nt)
    big = _maprange(nt, _noise(nt, o, 0.02, 5.0, 0.6), 0.35, 0.65, 0.0, 1.0)
    mid = _maprange(nt, _noise(nt, o, 0.5, 5.0, 0.62), 0.42, 0.66, 0.0, 1.0)
    col = _mix(nt, big, (0.15, 0.143, 0.128), (0.205, 0.195, 0.172))
    col = _mix(nt, _math(nt, "MULTIPLY", mid, 0.65), col, (0.085, 0.082, 0.074))
    peb = _voronoi(nt, o, 22.0)
    pebm = _maprange(nt, peb, 0.0, 0.16, 1.0, 0.0)
    pebm = _math(nt, "MULTIPLY", pebm, _maprange(nt, _noise(nt, o, 1.5, 2.0, 0.5), 0.4, 0.65, 0.0, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", pebm, 0.5), col, (0.24, 0.232, 0.215))
    # far shrub speckle, fading in with camera distance where the instances thin out
    cam = _n(nt, "ShaderNodeCameraData")
    far = _maprange(nt, cam.outputs["View Distance"], 180.0, 700.0, 0.0, 1.0, smooth=True)
    dots = _maprange(nt, _voronoi(nt, o, 0.55), 0.0, 0.32, 1.0, 0.0)
    dots = _math(nt, "MULTIPLY", dots, _maprange(nt, _noise(nt, o, 0.05, 3.0, 0.6), 0.3, 0.7, 0.45, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", dots, far), col, (0.095, 0.1, 0.088))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 3.0, 2.0, 0.6), 0.3, 0.7, 0.88, 0.98), b.inputs["Roughness"])
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", pebm, 0.7), _math(nt, "MULTIPLY", _noise(nt, o, 7.0, 6.0, 0.65), 1.0))
    _bump(nt, b, h, 0.55, 0.012)
    M[name] = aired(m)
    return M[name]


def litter(name="litter"):
    """The dark leaf litter and crust under each shrub (grounds it)."""
    m, nt, b = _new(name)
    o = _world(nt)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 14.0, 5.0, 0.65), 0.3, 0.7, 0.0, 1.0), (0.05, 0.048, 0.043),
               (0.11, 0.105, 0.095))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    _bump(nt, b, _noise(nt, o, 40.0, 4.0, 0.6), 0.6, 0.006)
    M[name] = aired(m)
    return M[name]


def leaves(name, a, c, sheen=0.6):
    """Silvery sage leaves: per-face tone from the 'tone' attribute, hairy sheen, matt."""
    m, nt, b = _new(name)
    at = _n(nt, "ShaderNodeAttribute")
    at.attribute_name = "tone"
    oi = _n(nt, "ShaderNodeObjectInfo")
    t = _math(nt, "ADD", _math(nt, "MULTIPLY", at.outputs["Fac"], 0.8), _math(nt, "MULTIPLY", oi.outputs["Random"], 0.35))
    col = _mix(nt, _math(nt, "MINIMUM", t, 1.0), a, c)
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.72
    b.inputs["Specular IOR Level"].default_value = 0.35
    try:
        b.inputs["Sheen Weight"].default_value = sheen
        b.inputs["Sheen Tint"].default_value = (0.85, 0.88, 0.9, 1)
        b.inputs["Sheen Roughness"].default_value = 0.4
    except KeyError:
        pass
    M[name] = aired(m)
    return M[name]


def blades(name, a, c):
    """Dry bunchgrass: per-blade tone, darker at the root."""
    m, nt, b = _new(name)
    at = _n(nt, "ShaderNodeAttribute")
    at.attribute_name = "tone"
    rt = _n(nt, "ShaderNodeAttribute")
    rt.attribute_name = "root"
    col = _mix(nt, at.outputs["Fac"], a, c)
    col = _mix(nt, _maprange(nt, rt.outputs["Fac"], 0.0, 1.0, 0.0, 0.7), col, (0.03, 0.03, 0.028))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.75
    b.inputs["Specular IOR Level"].default_value = 0.3
    M[name] = aired(m)
    return M[name]


def bark(name="sage wood"):
    m, nt, b = _new(name)
    o = _world(nt)
    shred = _maprange(nt, _noise(nt, o, 30.0, 6.0, 0.65, mapping=(1.0, 1.0, 0.12)), 0.4, 0.7, 0.0, 1.0)
    col = _mix(nt, shred, (0.06, 0.056, 0.05), (0.16, 0.152, 0.138))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    _bump(nt, b, shred, 0.5, 0.003)
    M[name] = aired(m)
    return M[name]


def pole_wood(name="pole wood"):
    """Old creosoted pole or fence post: dark grey-brown, long checks running with the grain."""
    m, nt, b = _new(name)
    o = _world(nt)
    cracks = _maprange(nt, _noise(nt, o, 18.0, 6.0, 0.65, mapping=(1.0, 1.0, 0.05)), 0.62, 0.7, 0.0, 1.0)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 2.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), (0.075, 0.07, 0.062),
               (0.15, 0.14, 0.125))
    col = _mix(nt, cracks, col, (0.02, 0.02, 0.02))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.88
    _bump(nt, b, _math(nt, "SUBTRACT", 1.0, cracks), 0.6, 0.004)
    M[name] = aired(m)
    return M[name]


def tpost(name="t-post"):
    """Studded steel T-post: faded green-grey paint, a white-painted top, rust bloom low down."""
    m, nt, b = _new(name)
    o = _world(nt)
    z = _xyz(nt, _n(nt, "ShaderNodeTexCoord").outputs["Object"])[2]     # height above the post's own ground
    col = _mix(nt, _maprange(nt, _noise(nt, o, 9.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), (0.05, 0.062, 0.055),
               (0.085, 0.1, 0.09))
    rust = _maprange(nt, _noise(nt, o, 14.0, 5.0, 0.65), 0.52, 0.72, 0.0, 0.8)
    rust = _math(nt, "MULTIPLY", rust, _maprange(nt, z, 0.0, 0.5, 1.0, 0.25))
    col = _mix(nt, rust, col, (0.08, 0.06, 0.05))
    top = _maprange(nt, z, 0.98, 0.99, 0.0, 1.0)
    at = _n(nt, "ShaderNodeAttribute")
    at.attribute_type = "OBJECT"
    at.attribute_name = "paint_top"
    col = _mix(nt, _math(nt, "MULTIPLY", top, at.outputs["Fac"]), col, (0.45, 0.45, 0.44))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.35
    _link(nt, _maprange(nt, _noise(nt, o, 20.0, 3.0, 0.6), 0.3, 0.7, 0.45, 0.7), b.inputs["Roughness"])
    M[name] = aired(m)
    return M[name]


def reflector(name="reflector"):
    """A delineator's blank reflector: a silvery prismatic face. Its glint (headlights far ahead at night) is an
    emission read from the object's 'glint' property, so each post can catch light on its own."""
    m, nt, b = _new(name)
    o = _world(nt)
    b.inputs["Base Color"].default_value = (0.55, 0.56, 0.58, 1)
    b.inputs["Metallic"].default_value = 0.7
    b.inputs["Roughness"].default_value = 0.22
    b.inputs["Emission Color"].default_value = (0.82, 0.88, 1.0, 1)
    at = _n(nt, "ShaderNodeAttribute")
    at.attribute_type = "OBJECT"
    at.attribute_name = "glint"
    _link(nt, at.outputs["Fac"], b.inputs["Emission Strength"])
    _bump(nt, b, _voronoi(nt, o, 400.0), 0.3, 0.001)
    m.cycles.emission_sampling = "NONE"
    M[name] = aired(m)
    return M[name]


def hills(name, rgb, rough=0.95):
    """Distant hills: matt scrub and rock, darker in the draws; the shared air does the rest."""
    m, nt, b = _new(name)
    o = _world(nt)
    z = _xyz(nt, o)[2]
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.004, 6.0, 0.65), 0.35, 0.65, 0.0, 1.0),
               tuple(c * 0.65 for c in rgb), tuple(c * 1.25 for c in rgb))
    rim = _maprange(nt, _noise(nt, o, 0.012, 4.0, 0.6, mapping=(1.0, 1.0, 6.0)), 0.55, 0.7, 0.0, 0.5)
    col = _mix(nt, rim, col, tuple(c * 0.55 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    _bump(nt, b, _noise(nt, o, 0.02, 6.0, 0.6), 0.6, 4.0)
    M[name] = aired(m)
    return M[name]


# ---------------------------------------------------------------- vehicles
def car_glass(name="car glass"):
    """Windscreen and windows: dark tinted glass, strong Fresnel reflection of the sky, a black ceramic frit border
    (from the face's own UV: 0..1 across each pane). Opaque behind: nothing inside reads through."""
    m, nt, b = _new(name)
    uv = _n(nt, "ShaderNodeUVMap").outputs["UV"]
    u, v, _ = _xyz(nt, uv)
    du = _math(nt, "MINIMUM", u, _math(nt, "SUBTRACT", 1.0, u))
    dv = _math(nt, "MINIMUM", v, _math(nt, "SUBTRACT", 1.0, v))
    frit = _maprange(nt, _math(nt, "MINIMUM", _math(nt, "MULTIPLY", du, 1.6), dv), 0.035, 0.045, 1.0, 0.0)
    col = _mix(nt, frit, (0.008, 0.009, 0.011), (0.004, 0.004, 0.0045))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _mix(nt, frit, (0.035, 0.035, 0.035), (0.35, 0.35, 0.35)), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 1.0
    b.inputs["IOR"].default_value = 1.52
    b.inputs["Coat Weight"].default_value = 0.6
    b.inputs["Coat Roughness"].default_value = 0.02
    # a faint film of road dust low on the glass
    o = _world(nt)
    M[name] = m
    return m


def paint(name, rgb, rough=(0.16, 0.26), dust=0.25):
    """Car paint with a clear coat; road dust settles low and along the sills."""
    m, nt, b = _new(name)
    o = _world(nt)
    z = _xyz(nt, o)[2]
    col = _mix(nt, _maprange(nt, _noise(nt, o, 2.0, 3.0, 0.6), 0.3, 0.7, 0.0, 1.0), tuple(c * 0.96 for c in rgb),
               tuple(min(1.0, c * 1.04) for c in rgb))
    at = _n(nt, "ShaderNodeAttribute")
    at.attribute_type = "OBJECT"
    at.attribute_name = "ground_z"
    hz = _math(nt, "SUBTRACT", z, at.outputs["Fac"])
    low = _maprange(nt, _math(nt, "ADD", hz, _math(nt, "MULTIPLY", _noise(nt, o, 6.0, 4.0, 0.6), 0.18)), 0.25, 0.7,
                    dust, 0.0, smooth=True)
    col = _mix(nt, low, col, (0.19, 0.18, 0.165))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _math(nt, "ADD", _maprange(nt, _noise(nt, o, 5.0, 3.0, 0.6), 0.3, 0.7, rough[0], rough[1]),
                    _math(nt, "MULTIPLY", low, 0.9)), b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = 1.0
    _link(nt, _maprange(nt, low, 0.0, 0.3, 0.03, 0.5), b.inputs["Coat Roughness"])
    M[name] = m
    return m


def lamp_lens(name, rgb, strength, ribs=90.0):
    """A lamp behind a ribbed lens: emission through a slightly glossy cover, brightest at its middle. The strength
    is a value node named 'strength' so it can be set per camera."""
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = (*[c * 0.3 for c in rgb], 1)
    b.inputs["Roughness"].default_value = 0.18
    b.inputs["Emission Color"].default_value = (*rgb, 1)
    gen = _n(nt, "ShaderNodeTexCoord").outputs["Generated"]
    gx = _xyz(nt, gen)[1]
    mid = _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", gx, 0.5)), 0.1, 0.5, 1.0, 0.55, smooth=True)
    rib = _maprange(nt, _math(nt, "SINE", _math(nt, "MULTIPLY", gx, ribs)), -1.0, 1.0, 0.82, 1.0)
    sv = _n(nt, "ShaderNodeValue")
    sv.name = "strength"
    sv.outputs[0].default_value = strength
    _link(nt, _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", mid, rib), sv.outputs[0]), b.inputs["Emission Strength"])
    m.cycles.emission_sampling = "FRONT"
    M[name] = m
    return m


def led(name, rgb, strength):
    """A light-bar module seen through its clear lens: a grid of LED dots, hot in the middle, on a chrome
    reflector. Strength is a value node named 'strength'."""
    m, nt, b = _new(name)
    gen = _n(nt, "ShaderNodeTexCoord").outputs["Generated"]
    gx, gy, gz = _xyz(nt, gen)
    b.inputs["Base Color"].default_value = (0.5, 0.52, 0.55, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.25
    b.inputs["Emission Color"].default_value = (*rgb, 1)
    # dots: 6 across the module, 2 rows
    du = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _math(nt, "FRACT", _math(nt, "MULTIPLY", gy, 6.0)), 0.5))
    dv = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _math(nt, "FRACT", _math(nt, "MULTIPLY", gz, 2.0)), 0.5))
    d = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", du, du), _math(nt, "MULTIPLY", dv, dv)))
    dot = _maprange(nt, d, 0.18, 0.42, 1.0, 0.12, smooth=True)
    sv = _n(nt, "ShaderNodeValue")
    sv.name = "strength"
    sv.outputs[0].default_value = strength
    _link(nt, _math(nt, "MULTIPLY", dot, sv.outputs[0]), b.inputs["Emission Strength"])
    m.cycles.emission_sampling = "FRONT"
    M[name] = m
    return m


def clear_lens(name="bar lens"):
    """The light bar's clear polycarbonate cover, as a thin shell: transparent with a Fresnel gloss and a faint
    haze, so the modules show through and their light passes out."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    o = _world(nt)
    tr = _n(nt, "ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.9, 0.92, 0.94, 1)
    gl = _n(nt, "ShaderNodeBsdfGlossy")
    _link(nt, _maprange(nt, _noise(nt, o, 30.0, 3.0, 0.6), 0.3, 0.7, 0.03, 0.1), gl.inputs["Roughness"])
    gl.inputs["Color"].default_value = (1, 1, 1, 1)
    fr = _n(nt, "ShaderNodeLayerWeight")
    fr.inputs["Blend"].default_value = 0.12
    f = _maprange(nt, fr.outputs["Fresnel"], 0.0, 1.0, 0.05, 0.9)
    mx = _n(nt, "ShaderNodeMixShader")
    _link(nt, f, mx.inputs[0])
    _link(nt, tr.outputs[0], mx.inputs[1])
    _link(nt, gl.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    M[name] = m
    return m


# ---------------------------------------------------------------- the sky (the world, rebuilt at render time)
SKY = {
    # a clear cold high-desert night: near black overhead, a faint grey-blue band low all round, faint stars,
    # a little brighter toward the moon (behind the night camera's left shoulder)
    "night": dict(zenith=(0.0085, 0.0115, 0.022), horizon=(0.045, 0.056, 0.078), band=0.5, stars=1.3,
                  clouds=0.25, toward=(-0.55, -0.83, 0.0), toward_k=0.5),
    # 1 November afternoon: a heavy grey stratocumulus deck overhead, lighter toward the horizon where it thins
    "afternoon": dict(zenith=(0.52, 0.56, 0.62), horizon=(1.55, 1.62, 1.72), band=0.32, stars=0.0,
                      clouds=1.0, toward=(-0.6, -0.55, 0.0), toward_k=0.35),
}
SKY["stop"] = SKY["afternoon"]
AIR_BY_TIME = {
    "night": dict(distance=5200.0, maximum=0.86, colour=(0.04, 0.05, 0.07)),
    "afternoon": dict(distance=7000.0, maximum=0.9, colour=(1.05, 1.1, 1.18)),
}
AIR_BY_TIME["stop"] = AIR_BY_TIME["afternoon"]


def build_world(world, time):
    s = SKY[time]
    world.use_nodes = True
    nt = world.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_WORLD":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    tc = _n(nt, "ShaderNodeTexCoord")
    nrm = _n(nt, "ShaderNodeVectorMath", operation="NORMALIZE")
    _link(nt, tc.outputs["Generated"], nrm.inputs[0])
    dx, dy, dz = _xyz(nt, nrm.outputs[0])
    hz = _maprange(nt, dz, -0.01, s["band"], 1.0, 0.0, smooth=True)
    col = _mix(nt, hz, s["zenith"], s["horizon"])
    # brighter toward one side (the moon, or the sun's place behind the cloud)
    tx, ty, _ = s["toward"]
    dot = _math(nt, "ADD", _math(nt, "MULTIPLY", dx, tx), _math(nt, "MULTIPLY", dy, ty))
    side = _maprange(nt, dot, -0.2, 1.0, 1.0 - s["toward_k"] * 0.4, 1.0 + s["toward_k"], smooth=True)
    strength = side
    # the cloud deck: directions projected onto a plane overhead, so the texture converges to the horizon
    clamp = _math(nt, "MAXIMUM", dz, 0.035)
    cc = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, _math(nt, "DIVIDE", dx, clamp), cc.inputs[0])
    _link(nt, _math(nt, "DIVIDE", dy, clamp), cc.inputs[1])
    deck = cc.outputs[0]
    big = _noise(nt, deck, 0.18, 3.0, 0.55, mapping=(0.7, 1.4, 1.0))
    rolls = _noise(nt, deck, 0.9, 7.0, 0.62, mapping=(0.55, 1.6, 1.0))
    dens = _math(nt, "ADD", _math(nt, "MULTIPLY", big, 0.55), _math(nt, "MULTIPLY", rolls, 0.45))
    # thick parts dark (undersides), thin parts light; the texture fades out toward the horizon (no aliasing)
    fade = _maprange(nt, dz, 0.03, 0.16, 0.0, 1.0, smooth=True)
    shade = _maprange(nt, dens, 0.36, 0.66, 1.0 + 0.32 * s["clouds"], 1.0 - 0.42 * s["clouds"], smooth=True)
    shade = _math(nt, "ADD", 1.0, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", shade, 1.0), fade))
    strength = _math(nt, "MULTIPLY", strength, shade)
    below = _maprange(nt, dz, -0.06, 0.0, 0.35, 1.0)
    strength = _math(nt, "MULTIPLY", strength, below)
    bg = _n(nt, "ShaderNodeBackground")
    _link(nt, col, bg.inputs["Color"])
    _link(nt, strength, bg.inputs["Strength"])
    shader = bg.outputs[0]
    if s["stars"]:
        vo = _n(nt, "ShaderNodeTexVoronoi")
        vo.inputs["Scale"].default_value = 300.0
        vo.inputs["Randomness"].default_value = 1.0
        _link(nt, nrm.outputs[0], vo.inputs["Vector"])
        pt = _maprange(nt, vo.outputs["Distance"], 0.0, 0.03, 1.0, 0.0)
        cs = _n(nt, "ShaderNodeSeparateColor")
        _link(nt, vo.outputs["Color"], cs.inputs[0])
        bright = _math(nt, "POWER", cs.outputs[0], 7.0)
        st = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", pt, bright), s["stars"])
        st = _math(nt, "MULTIPLY", st, _maprange(nt, dz, 0.04, 0.3, 0.0, 1.0))
        st = _math(nt, "MULTIPLY", st, _maprange(nt, rolls, 0.4, 0.62, 1.0, 0.3))     # thin cloud dims some
        em = _n(nt, "ShaderNodeBackground")
        em.inputs["Color"].default_value = (0.8, 0.88, 1.0, 1)
        _link(nt, st, em.inputs["Strength"])
        lp = _n(nt, "ShaderNodeLightPath")
        cam_only = _n(nt, "ShaderNodeMixShader")
        _link(nt, lp.outputs["Is Camera Ray"], cam_only.inputs[0])
        blk = _n(nt, "ShaderNodeBackground")
        blk.inputs["Strength"].default_value = 0.0
        _link(nt, blk.outputs[0], cam_only.inputs[1])
        _link(nt, em.outputs[0], cam_only.inputs[2])
        add = _n(nt, "ShaderNodeAddShader")
        _link(nt, shader, add.inputs[0])
        _link(nt, cam_only.outputs[0], add.inputs[1])
        shader = add.outputs[0]
    _link(nt, shader, out.inputs["Surface"])


# ---------------------------------------------------------------- all of them
COLD = (0.80, 0.88, 1.0)
BLUE = (0.06, 0.24, 1.0)
TAIL = (0.70, 0.32, 0.28)      # dull, desaturated: never a red accent (the shot plan)


def materials():
    M.clear()
    air_group()
    set_air(**AIR_BY_TIME["night"])
    asphalt()
    gravel()
    ground()
    litter()
    leaves("sage leaves", (0.20, 0.215, 0.19), (0.34, 0.355, 0.315))
    bark()
    blades("dry grass", (0.24, 0.228, 0.19), (0.40, 0.38, 0.32))
    pole_wood()
    pole_wood("post wood")
    tpost()
    pbr("fence wire", (0.30, 0.30, 0.31), rough=(0.35, 0.55), metal=1.0, nscale=30.0)
    pbr("barb", (0.25, 0.24, 0.23), rough=(0.4, 0.6), metal=1.0, nscale=30.0)
    pbr("power line", (0.05, 0.05, 0.052), rough=(0.4, 0.5), metal=0.5, nscale=30.0)
    pbr("insulator", (0.24, 0.26, 0.27), rough=(0.2, 0.3), nscale=30.0)
    pbr("galv", (0.36, 0.37, 0.38), rough=(0.38, 0.55), metal=1.0, nscale=12.0, cvar=0.15)
    pbr("delineator", (0.52, 0.53, 0.52), rough=(0.45, 0.6), nscale=6.0, cvar=0.15)
    reflector()
    hills("hills near", (0.13, 0.125, 0.11))
    hills("hills far", (0.11, 0.11, 0.105))
    # vehicles (no air on these: they are never far enough for it to matter... except at night, where they are tiny)
    paint("car dark", (0.016, 0.018, 0.022), rough=(0.22, 0.32), dust=0.35)
    paint("car white", (0.60, 0.61, 0.62), rough=(0.2, 0.3), dust=0.3)
    paint("car band", (0.018, 0.022, 0.032), rough=(0.25, 0.35), dust=0.3)
    car_glass()
    pbr("tyre", (0.022, 0.022, 0.022), rough=(0.7, 0.85), nscale=20.0, bump=0.2, bscale=200.0, air=False)
    pbr("rim", (0.25, 0.26, 0.27), rough=(0.3, 0.45), metal=1.0, nscale=20.0, air=False)
    pbr("steel wheel", (0.05, 0.05, 0.055), rough=(0.35, 0.5), metal=0.6, nscale=20.0, air=False)
    pbr("black trim", (0.016, 0.016, 0.017), rough=(0.45, 0.65), nscale=10.0, air=False)
    pbr("rubber", (0.01, 0.01, 0.011), rough=(0.6, 0.75), nscale=10.0, air=False)
    pbr("chrome", (0.55, 0.56, 0.58), rough=(0.12, 0.2), metal=1.0, nscale=10.0, air=False)
    pbr("interior", (0.012, 0.012, 0.013), rough=(0.7, 0.9), nscale=6.0, air=False)
    pbr("lens off", (0.06, 0.06, 0.065), rough=(0.05, 0.1), nscale=5.0, spec=0.9, air=False)
    pbr("tail off", (0.09, 0.03, 0.03), rough=(0.05, 0.1), nscale=5.0, spec=0.9, air=False)
    pbr("plate", (0.34, 0.34, 0.33), rough=(0.4, 0.5), nscale=20.0, air=False)
    pbr("bar housing", (0.02, 0.02, 0.022), rough=(0.3, 0.42), metal=0.5, nscale=10.0, air=False)
    pbr("module back", (0.03, 0.03, 0.033), rough=(0.3, 0.4), metal=0.6, nscale=10.0, air=False)
    clear_lens()
    lamp_lens("tail lamp", TAIL, 1.5)
    lamp_lens("head lamp", (0.86, 0.90, 1.0), 40.0, ribs=40.0)
    led("led white", COLD, 30.0)
    led("led white side", COLD, 30.0)
    led("led blue a", BLUE, 60.0)
    led("led blue b", BLUE, 8.0)
    return M
