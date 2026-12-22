"""Materials and the sky for the desert road (Cycles, Principled BSDF). Patterns run in world space, in metres.
Node helpers follow house_exterior_mats (copied, not imported), so the two Oregon stages share a hand.

Old two-lane chip seal (aggregate chips, newer-seal patches, darker smoother wheel tracks, tar snakes, milled
rumble strips on the shoulders only, a worn dashed centre line in faded near-neutral paint, 3 m on and 9 m off, and
worn white edge lines), crushed-rock shoulder, pale high-desert soil with crust and pebbles (and, far off, the speckle
of the sage the instancing no longer reaches), silvery sagebrush leaves broken into small rosettes and grey wood, dry
bunchgrass, fence steel and wire, white delineator posts with blank reflectors, pole wood, the far hills, generic
vehicle paint (clear coat, panel gaps, livery band, dust), glass (wiper-arc dust on the windscreens), dark smoked lamp
lenses and the light bar's emitters (cold white and blue, never red, never amber). A per-time albedo dial
(`set_albedo`) drops the soil and road at night so the road is the darkest thing in frame.

Aerial perspective is a shared node group on every outdoor surface (camera distance toward the horizon colour);
`set_air(time)` sets it per camera. The world (night, or the overcast afternoon) is built at render time by
`build_world(world, time)`.
"""
import math

import bpy  # noqa: F401

import house_exterior_sky as sky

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


def _mixf(nt, fac, a, b):
    """Float lerp a -> b by fac (a or b may be sockets or numbers)."""
    if isinstance(b, (int, float)) and isinstance(a, (int, float)):
        return _math(nt, "ADD", a, _math(nt, "MULTIPLY", fac, b - a))
    d = _math(nt, "SUBTRACT", b, a)
    return _math(nt, "ADD", a, _math(nt, "MULTIPLY", fac, d))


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
CENTRE_PAINT = (0.70, 0.37, 0.022)     # road yellow, worn: a pigment under the sky, never a light (the signal is a light)
EDGE_WHITE = (0.66, 0.61, 0.48)
ALBEDO = {}                             # material name -> its 'albedo_k' value node (a per-time multiplier)


def _albedo(nt, name, col):
    """Scale a base colour by a per-time value node (the night drops the soil and road so the road is darkest)."""
    v = _n(nt, "ShaderNodeValue")
    v.name = "albedo_k"
    v.outputs[0].default_value = 1.0
    ALBEDO[name] = v
    n = _n(nt, "ShaderNodeVectorMath", operation="SCALE")
    _link(nt, col, n.inputs[0])
    _link(nt, v.outputs[0], n.inputs["Scale"])
    return n.outputs[0]


def set_albedo(**k):
    for name, v in k.items():
        if name in ALBEDO:
            ALBEDO[name].outputs[0].default_value = v


def asphalt(name="asphalt"):
    """Old two-lane chip seal across the high desert; the road runs along +Y, centred on x = 0. Fine aggregate as
    bump, chips of lighter stone, darker newer-seal patches, darker smoother wheel tracks (flushed binder), glossy
    tar snakes, a milled rumble strip on each shoulder only, a worn yellow centre line (one solid, one dashed 3.05 m on,
    9.15 off) and cream edge lines. Blue-black binder, ochre and rust chips, red-brown dust blown in at the edges."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    ax = _math(nt, "ABSOLUTE", x)
    agg_c = _voronoi(nt, o, 190.0, out="Color")
    cs = _n(nt, "ShaderNodeSeparateColor")
    _link(nt, agg_c, cs.inputs[0])
    agg = cs.outputs[0]
    fine = _voronoi(nt, o, 620.0, out="Distance")
    base = _mix(nt, _maprange(nt, _noise(nt, o, 0.35, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), (0.040, 0.049, 0.068),
                (0.070, 0.083, 0.108))
    col = _mix(nt, _maprange(nt, agg, 0.6, 1.0, 0.0, 0.55), base, (0.215, 0.180, 0.145))
    gaps = _maprange(nt, _voronoi(nt, o, 190.0, out="Distance", feature="DISTANCE_TO_EDGE"), 0.0, 0.05, 0.45, 0.0)
    col = _mix(nt, gaps, col, (0.017, 0.021, 0.031))
    # patches of newer seal: low-frequency, long along the road, darker and a little smoother
    patch = _maprange(nt, _noise(nt, o, 0.05, 2.0, 0.5, mapping=(1.0, 0.22, 1.0)), 0.58, 0.6, 0.0, 1.0)
    col = _mix(nt, _math(nt, "MULTIPLY", patch, 0.55), col, (0.026, 0.033, 0.050))
    # wheel tracks: two per lane, darker and smoother where tyres flush the binder up
    def near(c, w0, w1):
        return _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", ax, c)), w0, w1, 1.0, 0.0, smooth=True)
    wheel = _math(nt, "MAXIMUM", near(0.9, 0.2, 0.5), near(2.75, 0.2, 0.5))
    wheel = _math(nt, "MULTIPLY", wheel, _maprange(nt, _noise(nt, o, 0.7, 3.0, 0.6, mapping=(2.0, 0.2, 1.0)),
                                                   0.3, 0.7, 0.55, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", wheel, 0.5), col, (0.022, 0.028, 0.041))
    # tar snakes: sealed cracks, black and glossy, in patches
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
    seal = _maprange(nt, crk, 0.0, 0.02, 1.0, 0.0)
    seal = _math(nt, "MULTIPLY", seal, _maprange(nt, _noise(nt, o, 0.08, 2.0, 0.5), 0.45, 0.6, 0.0, 1.0))
    col = _mix(nt, seal, col, (0.009, 0.011, 0.018))
    # milled rumble strips on each shoulder (none on the centre line: it read as a dark stripe), a groove every 0.305 m
    groove = _maprange(nt, _math(nt, "COSINE", _math(nt, "MULTIPLY", y, 2 * math.pi / 0.305)), -1.0, 1.0, 0.0, 1.0)
    rum = _band(nt, ax, 4.0, 0.15, 0.02)
    col = _mix(nt, _math(nt, "MULTIPLY", rum, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", 1.0, groove), 0.5)), col,
               (0.024, 0.027, 0.037))
    # paint, worn, the chips showing through
    wear = _maprange(nt, _noise(nt, o, 1.4, 5.0, 0.7, mapping=(4.0, 0.35, 1.0)), 0.3, 0.62, 0.35, 1.0)
    wear = _math(nt, "MULTIPLY", wear, _maprange(nt, agg, 0.2, 0.9, 1.0, 0.6))
    dash = _maprange(nt, _math(nt, "FRACT", _math(nt, "DIVIDE", _math(nt, "ADD", y, 3.0), 12.2)), 0.245, 0.252, 1.0, 0.0)
    dash = _math(nt, "MULTIPLY", _band(nt, x, 0.11, 0.052, 0.008), dash)
    cen = _math(nt, "MULTIPLY", _math(nt, "MAXIMUM", dash, _band(nt, x, -0.11, 0.052, 0.008)), wear)
    wht = _math(nt, "MULTIPLY", _band(nt, ax, 3.66, 0.055, 0.008), wear)
    col = _mix(nt, cen, col, CENTRE_PAINT)
    col = _mix(nt, wht, col, EDGE_WHITE)
    edge = _maprange(nt, _math(nt, "ADD", ax, _math(nt, "MULTIPLY", _noise(nt, o, 3.0, 4.0, 0.6), 0.12)), 4.08, 4.24,
                     0.0, 1.0)
    col = _mix(nt, _math(nt, "MULTIPLY", edge, 0.6), col, (0.33, 0.190, 0.108))
    _link(nt, _albedo(nt, name, col), b.inputs["Base Color"])
    paint = _math(nt, "MAXIMUM", cen, wht)
    rough = _maprange(nt, _noise(nt, o, 2.0, 3.0, 0.6), 0.3, 0.7, 0.74, 0.88)
    rough = _math(nt, "SUBTRACT", rough, _math(nt, "MULTIPLY", wheel, 0.14))
    rough = _math(nt, "SUBTRACT", rough, _math(nt, "MULTIPLY", patch, 0.06))
    sheen = _n(nt, "ShaderNodeValue", name="sheen")          # night: the traffic polish takes the low light as a sheen
    M["_sheen"] = sheen
    rough = _math(nt, "SUBTRACT", rough, _math(nt, "MULTIPLY", sheen.outputs[0], _mixf(nt, wheel, 0.6, 1.0)))
    rough = _mixf(nt, seal, rough, 0.3)
    rough = _mixf(nt, paint, rough, 0.7)
    _link(nt, rough, b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.42
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", agg, 0.5), _math(nt, "MULTIPLY", _maprange(nt, fine, 0.0, 0.5, 0.0, 1.0), 0.5))
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", seal, 0.25))
    h = _math(nt, "SUBTRACT", h, _math(nt, "MULTIPLY", rum, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", 1.0, groove), 2.2)))
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", paint, 0.35))
    _bump(nt, b, h, 0.2, 0.004)
    M[name] = aired(m)
    return M[name]


def gravel(name="gravel", base=(0.36, 0.205, 0.125)):
    """Crushed red-brown rock on the shoulder: brick, tan and a few slate-blue stones, dark gaps, ochre dust."""
    m, nt, b = _new(name)
    o = _world(nt)
    cell = _voronoi(nt, o, 30.0, out="Color")
    cs = _n(nt, "ShaderNodeSeparateColor")
    _link(nt, cell, cs.inputs[0])
    col = _mix(nt, cs.outputs[0], tuple(c * 0.55 for c in base), tuple(c * 1.35 for c in base))
    col = _mix(nt, _maprange(nt, cs.outputs[1], 0.66, 0.70, 0.0, 0.85), col, (0.55, 0.395, 0.235))
    col = _mix(nt, _maprange(nt, cs.outputs[2], 0.78, 0.82, 0.0, 0.85), col, (0.175, 0.195, 0.235))
    gap = _maprange(nt, _voronoi(nt, o, 30.0, out="Distance", feature="DISTANCE_TO_EDGE"), 0.0, 0.07, 1.0, 0.0)
    col = _mix(nt, _math(nt, "MULTIPLY", gap, 0.8), col, (0.060, 0.034, 0.024))
    fine = _maprange(nt, _noise(nt, o, 0.7, 3.0, 0.6), 0.45, 0.7, 0.0, 0.55)
    col = _mix(nt, fine, col, (0.40, 0.245, 0.135))
    _link(nt, _albedo(nt, name, col), b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 9.0, 2.0, 0.6), 0.3, 0.7, 0.82, 0.95), b.inputs["Roughness"])
    _bump(nt, b, _math(nt, "SUBTRACT", 1.0, gap), 0.8, 0.014)
    M[name] = aired(m)
    return M[name]


def ground(name="ground"):
    """High-desert soil: ochre silt over red-brown earth, dark patches of crust, pebbles; beyond the instanced sage, the dark speckle
    of shrubs so the far plain keeps its texture."""
    m, nt, b = _new(name)
    o = _world(nt)
    big = _maprange(nt, _noise(nt, o, 0.02, 5.0, 0.6), 0.35, 0.65, 0.0, 1.0)
    mid = _maprange(nt, _noise(nt, o, 0.5, 5.0, 0.62), 0.42, 0.66, 0.0, 1.0)
    col = _mix(nt, big, (0.36, 0.185, 0.095), (0.52, 0.335, 0.165))
    col = _mix(nt, _math(nt, "MULTIPLY", mid, 0.65), col, (0.205, 0.105, 0.060))
    peb = _voronoi(nt, o, 22.0)
    pebm = _maprange(nt, peb, 0.0, 0.16, 1.0, 0.0)
    pebm = _math(nt, "MULTIPLY", pebm, _maprange(nt, _noise(nt, o, 1.5, 2.0, 0.5), 0.4, 0.65, 0.0, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", pebm, 0.5), col, (0.60, 0.45, 0.30))
    # far shrub speckle, fading in with camera distance where the instances thin out
    cam = _n(nt, "ShaderNodeCameraData")
    far = _maprange(nt, cam.outputs["View Distance"], 180.0, 700.0, 0.0, 1.0, smooth=True)
    dots = _maprange(nt, _voronoi(nt, o, 0.55), 0.0, 0.32, 1.0, 0.0)
    dots = _math(nt, "MULTIPLY", dots, _maprange(nt, _noise(nt, o, 0.05, 3.0, 0.6), 0.3, 0.7, 0.45, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", dots, far), col, (0.200, 0.215, 0.125))
    _link(nt, _albedo(nt, name, col), b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 3.0, 2.0, 0.6), 0.3, 0.7, 0.88, 0.98), b.inputs["Roughness"])
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", pebm, 0.7), _math(nt, "MULTIPLY", _noise(nt, o, 7.0, 6.0, 0.65), 1.0))
    _bump(nt, b, h, 0.55, 0.012)
    M[name] = aired(m)
    return M[name]


def litter(name="litter"):
    """The dark leaf litter and crust under each shrub (grounds it)."""
    m, nt, b = _new(name)
    o = _world(nt)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 14.0, 5.0, 0.65), 0.3, 0.7, 0.0, 1.0), (0.120, 0.068, 0.040),
               (0.250, 0.145, 0.080))
    _link(nt, _albedo(nt, name, col), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    _bump(nt, b, _noise(nt, o, 40.0, 4.0, 0.6), 0.6, 0.006)
    M[name] = aired(m)
    return M[name]


def leaves(name, a, c, sheen=0.12):
    """Sage foliage: per-face tone from the 'tone' attribute (each clump +/-15 % round silver green, darker
    inside and underneath), broken into small leaf rosettes (3 cm voronoi cells with dark gaps between them) and
    coarser shadowed pockets, both also as bump, so a near clump reads as foliage, not a smooth puff; a fine leaf
    speckle; a faint hairy sheen; matt."""
    m, nt, b = _new(name)
    at = _n(nt, "ShaderNodeAttribute")
    at.attribute_name = "tone"
    o = _world(nt)
    speck = _maprange(nt, _noise(nt, o, 60.0, 2.0, 0.5), 0.3, 0.7, -0.08, 0.08)
    t = _math(nt, "ADD", at.outputs["Fac"], speck, clamp=True)
    col = _mix(nt, t, a, c)
    edge = _voronoi(nt, o, 30.0, feature="DISTANCE_TO_EDGE")
    gap = _maprange(nt, edge, 0.0, 0.13, 0.0, 1.0)                       # 0 in the gaps between rosettes
    pocket = _maprange(nt, _noise(nt, o, 8.0, 3.0, 0.6), 0.36, 0.64, 0.0, 1.0)   # open pockets, deep shade
    k = _math(nt, "MULTIPLY", _mixf(nt, gap, 0.38, 1.0), _mixf(nt, pocket, 0.55, 1.0))
    col = _mix(nt, 1.0, col, k, blend="MULTIPLY")
    _link(nt, col, b.inputs["Base Color"])
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", gap, 0.6), _math(nt, "MULTIPLY", pocket, 0.4))
    _bump(nt, b, h, 0.65, 0.02)
    b.inputs["Roughness"].default_value = 0.88
    b.inputs["Specular IOR Level"].default_value = 0.3
    try:
        b.inputs["Sheen Weight"].default_value = sheen
        b.inputs["Sheen Tint"].default_value = (0.86, 0.92, 0.80, 1)
        b.inputs["Sheen Roughness"].default_value = 0.5
    except KeyError:
        pass
    M[name] = aired(m)
    return M[name]


def blades(name, a, c, bleach=(0.82, 0.68, 0.42), root=(0.10, 0.062, 0.026), head=None, translucent=0.3):
    """Dry grass, or the stems of a rabbitbrush: per-blade tone from a (rust and brown) through c (gold) to bleached
    straw, darker at the root, translucent, so blades glow against a low sun. `head`: the colour of flower heads
    (faces with the 'head' attribute)."""
    m, nt, b = _new(name)

    def attr(key):
        at = _n(nt, "ShaderNodeAttribute")
        at.attribute_name = key
        return at.outputs["Fac"]
    t = attr("tone")
    col = _mix(nt, _maprange(nt, t, 0.05, 0.55, 0.0, 1.0), a, c)
    if bleach is not None:
        col = _mix(nt, _maprange(nt, t, 0.70, 0.95, 0.0, 0.85), col, bleach)
    col = _mix(nt, _maprange(nt, attr("root"), 0.0, 1.0, 0.0, 0.7), col, root)
    if head is not None:
        hc = _mix(nt, t, tuple(k * 0.72 for k in head), tuple(min(1.0, k * 1.2) for k in head))
        col = _mix(nt, attr("head"), col, hc)
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.75
    b.inputs["Specular IOR Level"].default_value = 0.3
    tl = _n(nt, "ShaderNodeBsdfTranslucent")
    _link(nt, col, tl.inputs["Color"])
    mx = _n(nt, "ShaderNodeMixShader")
    mx.inputs[0].default_value = translucent
    _link(nt, b.outputs[0], mx.inputs[1])
    _link(nt, tl.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    M[name] = aired(m)
    return M[name]


def bark(name="sage wood"):
    m, nt, b = _new(name)
    o = _world(nt)
    shred = _maprange(nt, _noise(nt, o, 30.0, 6.0, 0.65, mapping=(1.0, 1.0, 0.12)), 0.4, 0.7, 0.0, 1.0)
    col = _mix(nt, shred, (0.105, 0.066, 0.045), (0.270, 0.195, 0.140))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    _bump(nt, b, shred, 0.5, 0.003)
    M[name] = aired(m)
    return M[name]


def pole_wood(name="pole wood"):
    """Old creosoted pole or fence post: weathered brown, long checks running with the grain."""
    m, nt, b = _new(name)
    o = _world(nt)
    cracks = _maprange(nt, _noise(nt, o, 18.0, 6.0, 0.65, mapping=(1.0, 1.0, 0.05)), 0.62, 0.7, 0.0, 1.0)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 2.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), (0.105, 0.062, 0.040),
               (0.260, 0.175, 0.112))
    col = _mix(nt, cracks, col, (0.030, 0.018, 0.013))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.88
    _bump(nt, b, _math(nt, "SUBTRACT", 1.0, cracks), 0.6, 0.004)
    M[name] = aired(m)
    return M[name]


def tpost(name="t-post"):
    """Studded steel T-post: faded green paint, a cream-painted top, rust bloom low down."""
    m, nt, b = _new(name)
    o = _world(nt)
    z = _xyz(nt, _n(nt, "ShaderNodeTexCoord").outputs["Object"])[2]     # height above the post's own ground
    col = _mix(nt, _maprange(nt, _noise(nt, o, 9.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), (0.052, 0.110, 0.060),
               (0.105, 0.185, 0.105))
    rust = _maprange(nt, _noise(nt, o, 14.0, 5.0, 0.65), 0.52, 0.72, 0.0, 0.8)
    rust = _math(nt, "MULTIPLY", rust, _maprange(nt, z, 0.0, 0.5, 1.0, 0.25))
    col = _mix(nt, rust, col, (0.270, 0.095, 0.038))
    top = _maprange(nt, z, 0.98, 0.99, 0.0, 1.0)
    at = _n(nt, "ShaderNodeAttribute")
    at.attribute_type = "OBJECT"
    at.attribute_name = "paint_top"
    col = _mix(nt, _math(nt, "MULTIPLY", top, at.outputs["Fac"]), col, (0.68, 0.63, 0.50))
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
    """Distant hills: red-brown earth and rock, ochre grass on the shoulders, plum-dark draws, a pale ledge of rock here
    and there along the contours; the shared air does the rest."""
    m, nt, b = _new(name)
    o = _world(nt)
    z = _xyz(nt, o)[2]
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.004, 6.0, 0.65), 0.35, 0.65, 0.0, 1.0),
               tuple(c * 0.65 for c in rgb), tuple(c * 1.25 for c in rgb))
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.0022, 5.0, 0.62), 0.47, 0.60, 0.0, 0.8), col, (0.52, 0.335, 0.130))
    ledge = _maprange(nt, _noise(nt, o, 0.0035, 4.0, 0.6, mapping=(1.0, 1.0, 9.0)), 0.60, 0.68, 0.0, 0.55)
    col = _mix(nt, ledge, col, (0.50, 0.315, 0.200))
    rim = _maprange(nt, _noise(nt, o, 0.012, 4.0, 0.6, mapping=(1.0, 1.0, 6.0)), 0.55, 0.7, 0.0, 0.65)
    col = _mix(nt, rim, col, (0.120, 0.070, 0.085))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    _bump(nt, b, _noise(nt, o, 0.02, 6.0, 0.6), 0.6, 4.0)
    M[name] = aired(m)
    return M[name]


# ---------------------------------------------------------------- vehicles
def car_glass(name="car glass"):
    """Windscreen and windows: near-black tinted glass with a clean Fresnel reflection (roughness 0.02, IOR 1.52), so
    the sky, the horizon and a lit light bar mirror in it. Opaque behind: nothing inside reads through. On a
    windscreen whose greenhouse carries the ws_* object properties (see cars.vehicle): a film of ochre road dust
    everywhere except the two arcs the wipers have swept clean."""
    m, nt, b = _new(name)
    o = _world(nt)
    tc = _n(nt, "ShaderNodeTexCoord")

    def prop(key):
        a = _n(nt, "ShaderNodeAttribute")
        a.attribute_type = "OBJECT"
        a.attribute_name = key
        return a.outputs["Fac"]

    x0, x1, z0, R = prop("ws_x0"), prop("ws_x1"), prop("ws_z0"), prop("ws_r")
    X, Y, Z = _xyz(nt, tc.outputs["Object"])
    _, NY, _ = _xyz(nt, tc.outputs["Normal"])
    u = _math(nt, "DIVIDE", _math(nt, "SUBTRACT", X, x0), _math(nt, "SUBTRACT", x1, x0))
    ws = _math(nt, "MULTIPLY", _inside(nt, u, 0.03, 1.2, soft=0.04),
               _maprange(nt, _math(nt, "ABSOLUTE", NY), 0.42, 0.58, 1.0, 0.0))
    clean = None
    for key in ("ws_p1", "ws_p2"):
        piv = _n(nt, "ShaderNodeCombineXYZ")
        _link(nt, x1, piv.inputs["X"])
        _link(nt, prop(key), piv.inputs["Y"])
        _link(nt, z0, piv.inputs["Z"])
        dist = _n(nt, "ShaderNodeVectorMath", operation="DISTANCE")
        _link(nt, tc.outputs["Object"], dist.inputs[0])
        _link(nt, piv.outputs["Vector"], dist.inputs[1])
        c = _maprange(nt, _math(nt, "DIVIDE", dist.outputs["Value"], R), 0.95, 1.02, 1.0, 0.0)
        clean = c if clean is None else _math(nt, "MAXIMUM", clean, c)
    grain = _maprange(nt, _noise(nt, o, 16.0, 4.0, 0.6), 0.3, 0.7, 0.45, 1.0)
    dust = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", ws, _math(nt, "SUBTRACT", 1.0, clean)), grain)
    _link(nt, _mix(nt, _math(nt, "MULTIPLY", dust, 0.55), (0.007, 0.011, 0.015), (0.36, 0.245, 0.150)), b.inputs["Base Color"])
    # a faint film of road dust: a touch rougher in patches, and matt where the dust lies
    rough = _maprange(nt, _noise(nt, o, 3.0, 3.0, 0.6), 0.45, 0.75, 0.02, 0.06)
    _link(nt, _mixf(nt, dust, rough, 0.55), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.5
    b.inputs["IOR"].default_value = 1.52
    M[name] = m
    return m


def _line(nt, d, w=0.0025, soft=0.0015):
    """1 on a thin line where |d| < w."""
    return _maprange(nt, _math(nt, "ABSOLUTE", d), w, w + soft, 1.0, 0.0)


def _inside(nt, v, lo, hi, soft=0.004):
    a = _maprange(nt, v, lo - soft, lo, 0.0, 1.0)
    c = _maprange(nt, v, hi, hi + soft, 1.0, 0.0)
    return _math(nt, "MULTIPLY", a, c)


def paint(name, rgb, rough=(0.3, 0.4), dust=0.25, seams=None, band=None, coat=0.7):
    """Car paint: base roughness about 0.35 under a clear coat (weight 0.7, roughness 0.05), so the sky and the
    horizon slide across the panels. In the car's own coordinates (every painted part is modelled at the car's
    origin): panel gaps as 5 mm dark grooves (`seams`), an optional dark livery band along the sides (`band`), and
    road dust that settles low and along the sills.

    seams = dict(door=[(x, z0, z1)], side_h=[(z, x0, x1)], top_long=[(|y|, x0, x1)], top_across=[(x, |y| max)],
                 face=[(z, sign)])          # face: a line across the front (+1) or rear (-1) face at height z
    band = (z0, z1, x0, x1, rgb)"""
    m, nt, b = _new(name)
    o = _world(nt)
    z = _xyz(nt, o)[2]
    tc = _n(nt, "ShaderNodeTexCoord")
    lx, ly, lz = _xyz(nt, tc.outputs["Object"])
    nx, ny, nz = _xyz(nt, tc.outputs["Normal"])
    aly = _math(nt, "ABSOLUTE", ly)
    side = _maprange(nt, _math(nt, "ABSOLUTE", ny), 0.5, 0.65, 0.0, 1.0)
    top = _maprange(nt, nz, 0.55, 0.7, 0.0, 1.0)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 2.0, 3.0, 0.6), 0.3, 0.7, 0.0, 1.0), tuple(c * 0.97 for c in rgb),
               tuple(min(1.0, c * 1.03) for c in rgb))
    if band is not None:
        z0, z1, x0, x1, brgb = band
        bm = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", _inside(nt, lz, z0, z1, 0.003), _inside(nt, lx, x0, x1, 0.003)), side)
        col = _mix(nt, bm, col, brgb)
    gap = None
    seams = seams or {}
    terms = []
    for xs, z0, z1 in seams.get("door", []):
        terms.append(_math(nt, "MULTIPLY", _math(nt, "MULTIPLY", _line(nt, _math(nt, "SUBTRACT", lx, xs)), side),
                           _inside(nt, lz, z0, z1)))
    for zs, x0, x1 in seams.get("side_h", []):
        terms.append(_math(nt, "MULTIPLY", _math(nt, "MULTIPLY", _line(nt, _math(nt, "SUBTRACT", lz, zs)), side),
                           _inside(nt, lx, x0, x1)))
    for ys, x0, x1 in seams.get("top_long", []):
        terms.append(_math(nt, "MULTIPLY", _math(nt, "MULTIPLY", _line(nt, _math(nt, "SUBTRACT", aly, ys)), top),
                           _inside(nt, lx, x0, x1)))
    for xs, ymax in seams.get("top_across", []):
        terms.append(_math(nt, "MULTIPLY", _math(nt, "MULTIPLY", _line(nt, _math(nt, "SUBTRACT", lx, xs)), top),
                           _maprange(nt, aly, ymax, ymax + 0.01, 1.0, 0.0)))
    for zs, sg in seams.get("face", []):
        fm = _maprange(nt, _math(nt, "MULTIPLY", nx, float(sg)), 0.45, 0.6, 0.0, 1.0)
        terms.append(_math(nt, "MULTIPLY", _line(nt, _math(nt, "SUBTRACT", lz, zs)), fm))
    for t in terms:
        gap = t if gap is None else _math(nt, "MAXIMUM", gap, t)
    if gap is not None:
        col = _mix(nt, gap, col, tuple(c * 0.12 for c in rgb))
    at = _n(nt, "ShaderNodeAttribute")
    at.attribute_type = "OBJECT"
    at.attribute_name = "ground_z"
    hz = _math(nt, "SUBTRACT", z, at.outputs["Fac"])
    low = _maprange(nt, _math(nt, "ADD", hz, _math(nt, "MULTIPLY", _noise(nt, o, 6.0, 4.0, 0.6), 0.18)), 0.25, 0.7,
                    dust, 0.0, smooth=True)
    col = _mix(nt, low, col, (0.42, 0.255, 0.140))
    _link(nt, col, b.inputs["Base Color"])
    r = _math(nt, "ADD", _maprange(nt, _noise(nt, o, 5.0, 3.0, 0.6), 0.3, 0.7, rough[0], rough[1]),
              _math(nt, "MULTIPLY", low, 0.9))
    if gap is not None:
        r = _mixf(nt, gap, r, 0.9)
    _link(nt, r, b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = coat
    cr = _maprange(nt, low, 0.0, 0.3, 0.05, 0.5)
    if gap is not None:
        cr = _mixf(nt, gap, cr, 0.9)
        bn = _bump(nt, b, _math(nt, "SUBTRACT", 1.0, gap), 0.6, 0.002)
        _link(nt, bn.outputs["Normal"], b.inputs["Coat Normal"])
    _link(nt, cr, b.inputs["Coat Roughness"])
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


def led(name, rgb, strength, cell):
    """A light-bar module seen through its lens: a grid of LED dots, hot in the middle, in a cell whose unlit colour is
    `cell`. Strength is a value node named 'strength' (0: dark, as the film shows it)."""
    m, nt, b = _new(name)
    gen = _n(nt, "ShaderNodeTexCoord").outputs["Generated"]
    gx, gy, gz = _xyz(nt, gen)
    # the unlit cell: coloured plastic over a reflector, a paler dot at every diode
    b.inputs["Metallic"].default_value = 0.0
    b.inputs["Roughness"].default_value = 0.28
    b.inputs["Coat Weight"].default_value = 0.6
    b.inputs["Coat Roughness"].default_value = 0.08
    b.inputs["Emission Color"].default_value = (*rgb, 1)
    # dots: 6 across the module, 2 rows
    du = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _math(nt, "FRACT", _math(nt, "MULTIPLY", gy, 6.0)), 0.5))
    dv = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _math(nt, "FRACT", _math(nt, "MULTIPLY", gz, 2.0)), 0.5))
    d = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", du, du), _math(nt, "MULTIPLY", dv, dv)))
    dot = _maprange(nt, d, 0.16, 0.4, 1.0, 0.03, smooth=True)
    _link(nt, _mix(nt, dot, cell, tuple(min(1.0, c * 1.5 + 0.04) for c in cell)), b.inputs["Base Color"])
    sv = _n(nt, "ShaderNodeValue")
    sv.name = "strength"
    sv.outputs[0].default_value = strength
    _link(nt, _math(nt, "MULTIPLY", dot, sv.outputs[0]), b.inputs["Emission Strength"])
    m.cycles.emission_sampling = "FRONT"
    M[name] = m
    return m


def bar_lens(name="bar lens"):
    """The light bar's cover: polycarbonate, red over the driver's end, blue over the other, clear in the middle. Part
    of it scatters daylight in its own colour, so an unlit bar still reads red and blue from any side; a Fresnel gloss."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    o = _world(nt)
    gy = _xyz(nt, _n(nt, "ShaderNodeTexCoord").outputs["Generated"])[1]
    red, blue = _maprange(nt, gy, 0.645, 0.65, 0.0, 1.0), _maprange(nt, gy, 0.35, 0.355, 1.0, 0.0)
    ends = _math(nt, "MAXIMUM", red, blue)
    tr = _n(nt, "ShaderNodeBsdfTransparent")
    _link(nt, _mix(nt, blue, _mix(nt, red, (0.92, 0.93, 0.92), (0.90, 0.045, 0.030)), (0.045, 0.16, 0.92)), tr.inputs["Color"])
    df = _n(nt, "ShaderNodeBsdfDiffuse")
    body = _mix(nt, blue, _mix(nt, red, (0.60, 0.58, 0.52), (0.62, 0.016, 0.012)), (0.012, 0.060, 0.60))
    body = _mix(nt, _maprange(nt, _noise(nt, o, 14.0, 4.0, 0.6), 0.45, 0.75, 0.0, 0.25), body, (0.40, 0.26, 0.16))     # dust
    _link(nt, body, df.inputs["Color"])
    skin = _n(nt, "ShaderNodeMixShader")
    _link(nt, _mixf(nt, ends, 0.10, 0.55), skin.inputs[0])
    _link(nt, tr.outputs[0], skin.inputs[1])
    _link(nt, df.outputs[0], skin.inputs[2])
    gl = _n(nt, "ShaderNodeBsdfGlossy")
    _link(nt, _maprange(nt, _noise(nt, o, 30.0, 3.0, 0.6), 0.3, 0.7, 0.03, 0.1), gl.inputs["Roughness"])
    gl.inputs["Color"].default_value = (1, 1, 1, 1)
    fr = _n(nt, "ShaderNodeLayerWeight")
    fr.inputs["Blend"].default_value = 0.12
    mx = _n(nt, "ShaderNodeMixShader")
    _link(nt, _maprange(nt, fr.outputs["Fresnel"], 0.0, 1.0, 0.05, 0.8), mx.inputs[0])
    _link(nt, skin.outputs[0], mx.inputs[1])
    _link(nt, gl.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    M[name] = m
    return m


# ---------------------------------------------------------------- the sky and the air (house_exterior_sky, rebuilt at
# render time)
def _toward(x, y, elev):
    n, e = math.hypot(x, y), math.radians(elev)
    return (x / n * math.cos(e), y / n * math.cos(e), math.sin(e))


SUN_DIR = _toward(-0.96, -0.28, 14.0)          # late afternoon, low over the left verge and a little behind the lens
STOP_SUN_DIR = _toward(-0.88, -0.47, 14.0)     # the stop: a little further behind the lens, on the cars and the word
MOON_DIR = _toward(-0.80, 0.60, 22.0)          # ahead and to the left: its light rakes the road
SKY = {
    # a clear blue night: violet low on the hills, stars, thin moonlit cloud
    "night": dict(
        ramp=[(0, (0.1194, 0.094, 0.3123)), (0.03, (0.0676, 0.0693, 0.2372)), (0.09, (0.0336, 0.0459, 0.1584)), (0.2, (0.0163, 0.0261, 0.0964)), (0.42, (0.0088, 0.0128, 0.0535)), (0.85, (0.0056, 0.0066, 0.0274))],
        sun=MOON_DIR,
        low=((0.2203, 0.1537, 0.4594), 0.024, 0.2, 0.4),
        glow=((0.0308, 0.0461, 0.1289), 9.0, 0.3),
        milk=((0.06, 0.0735, 0.2579), (-0.62, -0.35, 0.7), 0.22, 0.12),
        streaks=dict(k=0.4, scale=1.0, lo=0.48, hi=0.78, rgb=(0.2336, 0.3127, 1.1639), seed=(6.6, 2.9, 0), turn=70, stretch=0.3),
        heaps=dict(k=0.85, scale=3.4, flat=3.4, lo=0.57, hi=0.69, lit=(0.2447, 0.29, 1.0281), shade=(0.0317, 0.0379, 0.1358), z0=(0.02, 0.08), z1=(0.14, 0.3), seed=(7.7, 1.1, 2.6)),
        stars=1.2,
        dome=((0.012, 0.03, 0.09), (0.02, 0.04, 0.095), (0.01, 0.01, 0.013))),
    # 1 November, late afternoon: blue going to gold at the plain's edge, a low bank of lit cloud, high streaks
    "afternoon": dict(
        ramp=[(0, (1.2554, 0.5575, 0.1285)), (0.014, (1.2166, 0.6801, 0.2779)), (0.045, (0.377, 0.5384, 0.7675)), (0.1, (0.0969, 0.2703, 0.6462)), (0.2, (0.0486, 0.1324, 0.4018)), (0.42, (0.0285, 0.0818, 0.2482)), (0.8, (0.0191, 0.049, 0.1616))],
        sun=SUN_DIR,
        low=((2.0526, 0.9234, 0.0909), 0.016, 0.25, 0.4),
        glow=None,
        streaks=dict(k=0.5, scale=1.0, lo=0.49, hi=0.74, rgb=(4.3792, 3.224, 3.8086), rgb_sun=(6.2215, 2.4799, 0.143), seed=(1.2, 9.3, 0), turn=60, stretch=0.35),
        heaps=dict(k=0.96, scale=3.2, flat=2.6, lo=0.52, hi=0.61, lit=(6.4332, 3.4331, 1.0149), shade=(0.2074, 0.2085, 0.4785), z0=(0.03, 0.09), z1=(0.26, 0.48), seed=(4.1, 3.3, 0.2)),
        dome=((0.115, 0.22, 0.5), (0.24, 0.27, 0.34), (0.16, 0.12, 0.08))),
}
SKY["stop"] = dict(SKY["afternoon"], sun=STOP_SUN_DIR)
AIR_BY_TIME = {
    # the air between the lens and the hills is violet at both times of day; the far bands take the most of it
    "night": dict(distance=5200.0, maximum=0.82, colour=(0.0627, 0.0466, 0.1653)),
    "afternoon": dict(distance=11000.0, maximum=0.80, colour=(0.4056, 0.2638, 0.4966)),
}
AIR_BY_TIME["stop"] = AIR_BY_TIME["afternoon"]


def build_world(world, time, star_r=0.0007):
    sky.build_world(world, SKY[time], star_r)


# ---------------------------------------------------------------- all of them
COLD = (0.80, 0.88, 1.0)
BLUE = (0.05, 0.20, 1.0)
RED = (1.0, 0.030, 0.016)
TAIL = (1.0, 0.022, 0.012)


def materials():
    M.clear()
    air_group()
    set_air(**AIR_BY_TIME["night"])
    asphalt()
    gravel()
    ground()
    litter()
    leaves("sage leaves", (0.135, 0.180, 0.105), (0.425, 0.490, 0.345))     # silver green
    bark()
    blades("dry grass", (0.46, 0.205, 0.075), (0.70, 0.455, 0.140))
    blades("rabbitbrush", (0.165, 0.200, 0.065), (0.330, 0.350, 0.115), bleach=None, root=(0.085, 0.070, 0.030),
           head=(0.80, 0.475, 0.040), translucent=0.25)
    pole_wood()
    pole_wood("post wood")
    tpost()
    pbr("fence wire", (0.44, 0.35, 0.27), rough=(0.35, 0.55), metal=1.0, nscale=30.0)
    pbr("barb", (0.36, 0.22, 0.14), rough=(0.4, 0.6), metal=1.0, nscale=30.0)
    pbr("power line", (0.030, 0.034, 0.046), rough=(0.4, 0.5), metal=0.5, nscale=30.0)
    pbr("insulator", (0.13, 0.30, 0.31), rough=(0.2, 0.3), nscale=30.0)
    pbr("galv", (0.42, 0.43, 0.42), rough=(0.38, 0.55), metal=1.0, nscale=12.0, cvar=0.15)
    pbr("delineator", (0.70, 0.66, 0.55), rough=(0.45, 0.6), nscale=6.0, cvar=0.15)
    reflector()
    hills("hills near", (0.330, 0.140, 0.075))
    hills("hills far", (0.300, 0.140, 0.095))
    # vehicles (no air on these); each vehicle's paint is made by desert_road_cars with its own panel gaps
    car_glass()
    pbr("tyre", (0.030, 0.027, 0.026), rough=(0.55, 0.68), nscale=20.0, bump=0.2, bscale=200.0, air=False)
    pbr("rim", (0.30, 0.30, 0.29), rough=(0.3, 0.45), metal=1.0, nscale=20.0, air=False)
    pbr("steel wheel", (0.040, 0.042, 0.050), rough=(0.35, 0.5), metal=0.6, nscale=20.0, air=False)
    pbr("black trim", (0.015, 0.016, 0.020), rough=(0.45, 0.65), nscale=10.0, air=False)
    pbr("rubber", (0.011, 0.010, 0.011), rough=(0.6, 0.75), nscale=10.0, air=False)
    pbr("chrome", (0.58, 0.58, 0.57), rough=(0.12, 0.2), metal=1.0, nscale=10.0, air=False)
    pbr("interior", (0.020, 0.015, 0.012), rough=(0.7, 0.9), nscale=6.0, air=False)
    pbr("lens off", (0.12, 0.11, 0.085), rough=(0.05, 0.1), nscale=5.0, spec=0.9, air=False)
    pbr("tail off", (0.26, 0.010, 0.007), rough=(0.10, 0.15), nscale=5.0, cvar=0.12, spec=0.7, air=False)      # red plastic
    pbr("plate", (0.44, 0.42, 0.34), rough=(0.4, 0.5), nscale=20.0, air=False)
    pbr("bar housing", (0.020, 0.021, 0.026), rough=(0.3, 0.42), metal=0.5, nscale=10.0, air=False)
    pbr("module back", (0.012, 0.012, 0.015), rough=(0.45, 0.55), metal=0.2, nscale=10.0, air=False)
    bar_lens()
    lamp_lens("tail lamp", TAIL, 1.5)
    lamp_lens("head lamp", (1.0, 0.90, 0.72), 40.0, ribs=40.0)
    led("led white", COLD, 0.0, cell=(0.52, 0.53, 0.50))
    led("led white side", COLD, 0.0, cell=(0.52, 0.53, 0.50))
    led("led red", RED, 0.0, cell=(0.60, 0.014, 0.010))
    led("led blue", BLUE, 0.0, cell=(0.010, 0.050, 0.58))
    return M
