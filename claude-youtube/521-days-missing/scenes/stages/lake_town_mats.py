"""Materials for lake_town (Cycles, Principled BSDF). Patterns run in world space (or along a road's UV, in metres), so
repeated parts never repeat a stain. Node helpers follow house_exterior_mats / the last film's prison_exterior_mats
(copied, not imported).

The sky is one node group per TIME (dusk | night | dawn): the world draws it, and every surface's aerial haze fades
toward the same sky colour along the camera ray, so the far range melts into the sky it stands under. The only warm
colour in the stage is the dawn glow low in that sky; every lamp, window and the porch light is cold white.
"""
import math

import bpy  # noqa: F401

M = {}
SKY = {}           # "group": the sky node group for this TIME

COLD = (0.80, 0.885, 1.0)        # LED street lamps
PORCH = (0.86, 0.92, 1.0)        # the porch lamp: cold white, never amber
ROOM = (0.84, 0.9, 1.0)          # a lit room behind curtains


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


def _mixf(nt, fac, a, b):
    """A float mix (fac: socket or number; a, b: sockets or numbers)."""
    n = _n(nt, "ShaderNodeMix", data_type="FLOAT")
    for sock, v in (("Factor", fac), ("A", a), ("B", b)):
        s = [i for i in n.inputs if i.name == sock and i.type == "VALUE" and i.enabled] or \
            [i for i in n.inputs if i.name == sock and i.type == "VALUE"]
        s = s[0]
        if isinstance(v, (int, float)):
            s.default_value = v
        else:
            _link(nt, v, s)
    return [o for o in n.outputs if o.type == "VALUE"][0]


def _mix(nt, fac, a, b, blend="MIX"):
    if isinstance(a, (int, float)) or isinstance(b, (int, float)):
        return _mixf(nt, fac, a, b)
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


def _voronoi(nt, vec, scale, out="Distance", feature="F1"):
    n = _n(nt, "ShaderNodeTexVoronoi")
    n.feature = feature
    n.inputs["Scale"].default_value = scale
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


def _uv(nt):
    return _n(nt, "ShaderNodeTexCoord").outputs["UV"]


def _xyz(nt, vec):
    s = _n(nt, "ShaderNodeSeparateXYZ")
    _link(nt, vec, s.inputs["Vector"])
    return s.outputs["X"], s.outputs["Y"], s.outputs["Z"]


def _lines(nt, coord, period, half_width):
    """1 on thin lines every `period` metres along a coordinate, 0 between."""
    f = _math(nt, "FRACT", _math(nt, "DIVIDE", coord, period))
    a = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", f, 0.5))
    w = half_width / period
    return _maprange(nt, a, 0.5 - w * 1.6, 0.5 - w * 0.6, 0.0, 1.0)


def _band(nt, coord, centre, half, soft=0.01):
    """1 where |coord - centre| < half (soft edges)."""
    a = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", coord, centre))
    return _maprange(nt, a, half, half + soft, 1.0, 0.0)


def pbr(name, rgb, rough=(0.4, 0.55), metal=0.0, nscale=4.0, cvar=0.1, bump=0.0, bscale=90.0, spec=0.5, coat=0.0):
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
    return m


def emit(name, rgb, strength, sampling="AUTO"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = _n(nt, "ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1.0)
    em.inputs["Strength"].default_value = strength
    _link(nt, em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.cycles.emission_sampling = sampling
    m["emitter"] = True
    return m


# ---------------------------------------------------------------- the sky (a node group per TIME)
SKYS = {
    # deep blue hour: the sun set behind the town (west); the east over the lake a deep cold blue, lighter low down
    "dusk": dict(zenith=(0.014, 0.028, 0.080), horizon=(0.090, 0.128, 0.215), west=(0.150, 0.178, 0.262),
                 strength=1.0, stars=0.0),
    # clear mountain night: near black overhead, a faint grey-blue band low over the range
    "night": dict(zenith=(0.0016, 0.0024, 0.0052), horizon=(0.016, 0.020, 0.031), west=(0.017, 0.021, 0.031),
                  strength=1.0, stars=2.5),
    # first light: cold blue overhead and at the edges, pale gold low behind the far range (the film's only warm sky)
    "dawn": dict(zenith=(0.030, 0.052, 0.120), horizon=(0.150, 0.180, 0.250), west=(0.070, 0.085, 0.130),
                 strength=1.0, stars=0.0, sun_az=63.0, sun_el=-3.0,
                 glow=(1.05, 0.70, 0.36), core=(1.35, 1.02, 0.62), glow_k=1.0),
}


def sky_group(time):
    """Node group: direction (x east, y north, z up) -> sky radiance for this TIME."""
    s = SKYS[time]
    ng = bpy.data.node_groups.new(f"sky {time}", "ShaderNodeTree")
    ng.interface.new_socket(name="Dir", in_out="INPUT", socket_type="NodeSocketVector")
    ng.interface.new_socket(name="Color", in_out="OUTPUT", socket_type="NodeSocketColor")
    gi = ng.nodes.new("NodeGroupInput")
    go = ng.nodes.new("NodeGroupOutput")
    nt = ng
    nrm = _n(nt, "ShaderNodeVectorMath", operation="NORMALIZE")
    _link(nt, gi.outputs["Dir"], nrm.inputs[0])
    d = nrm.outputs[0]
    dx, dy, dz = _xyz(nt, d)
    dzc = _math(nt, "MAXIMUM", dz, 0.0)
    hz = _maprange(nt, dzc, 0.0, 0.62, 1.0, 0.0, smooth=True)
    col = _mix(nt, hz, s["zenith"], s["horizon"])
    # the west (behind the town) keeps more light low down at dusk; at dawn it is the darker, cold side
    west = _math(nt, "MULTIPLY", _maprange(nt, dx, 0.25, -0.95, 0.0, 1.0, smooth=True),
                 _maprange(nt, dzc, 0.0, 0.4, 1.0, 0.0, smooth=True))
    col = _mix(nt, west, col, s["west"])
    if time == "dawn":
        az, el = math.radians(s["sun_az"]), math.radians(s["sun_el"])
        # closeness in azimuth to the hidden sun (horizontal directions only), and height above the horizon
        hx = _n(nt, "ShaderNodeCombineXYZ")
        _link(nt, dx, hx.inputs[0])
        _link(nt, dy, hx.inputs[1])
        hn = _n(nt, "ShaderNodeVectorMath", operation="NORMALIZE")
        _link(nt, hx.outputs[0], hn.inputs[0])
        dot = _n(nt, "ShaderNodeVectorMath", operation="DOT_PRODUCT")
        _link(nt, hn.outputs[0], dot.inputs[0])
        dot.inputs[1].default_value = (math.sin(az), math.cos(az), 0.0)
        near = _maprange(nt, dot.outputs["Value"], math.cos(math.radians(58)), 1.0, 0.0, 1.0, smooth=True)
        near = _math(nt, "POWER", near, 1.6)
        lift = _math(nt, "POWER", _maprange(nt, dzc, 0.0, 0.42, 1.0, 0.0, smooth=True), 2.4)
        glow = _math(nt, "MULTIPLY", near, lift)
        # thin streaks of high cloud low in the east catch a little more of it (low contrast, no shapes)
        streak = _noise(nt, d, 3.5, 4.0, 0.55, mapping=(1.0, 1.0, 16.0))
        band = _math(nt, "MULTIPLY", _maprange(nt, dzc, 0.025, 0.07, 0.0, 1.0, smooth=True),
                     _maprange(nt, dzc, 0.11, 0.2, 1.0, 0.0, smooth=True))
        glow = _math(nt, "MULTIPLY", glow, _math(nt, "ADD", 1.0,
                     _math(nt, "MULTIPLY", _maprange(nt, streak, 0.5, 0.68, 0.0, 0.35), band)))
        g = _n(nt, "ShaderNodeMix", data_type="RGBA", blend_type="ADD")
        gf = [i for i in g.inputs if i.name == "Factor" and i.type == "VALUE"][0]
        _link(nt, _math(nt, "MULTIPLY", glow, s["glow_k"]), gf)
        _link(nt, col, [i for i in g.inputs if i.name == "A" and i.type == "RGBA"][0])
        [i for i in g.inputs if i.name == "B" and i.type == "RGBA"][0].default_value = (*s["glow"], 1.0)
        col = [o for o in g.outputs if o.type == "RGBA"][0]
        # the pale core right on the horizon behind the range: narrow in azimuth and height
        core = _math(nt, "MULTIPLY", _math(nt, "POWER", near, 3.2),
                     _math(nt, "POWER", _maprange(nt, dzc, 0.0, 0.13, 1.0, 0.0, smooth=True), 2.0))
        c2 = _n(nt, "ShaderNodeMix", data_type="RGBA", blend_type="ADD")
        _link(nt, core, [i for i in c2.inputs if i.name == "Factor" and i.type == "VALUE"][0])
        _link(nt, col, [i for i in c2.inputs if i.name == "A" and i.type == "RGBA"][0])
        [i for i in c2.inputs if i.name == "B" and i.type == "RGBA"][0].default_value = (*s["core"], 1.0)
        col = [o for o in c2.outputs if o.type == "RGBA"][0]
    # soft, low-contrast variation (no cloud shapes: the sky stays clean for the supers)
    cl = _noise(nt, d, 2.2, 4.0, 0.55, mapping=(1.0, 1.0, 3.5))
    k = _maprange(nt, cl, 0.3, 0.7, 0.94, 1.06)
    sc = _n(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    [i for i in sc.inputs if i.name == "Factor" and i.type == "VALUE"][0].default_value = 1.0
    _link(nt, col, [i for i in sc.inputs if i.name == "A" and i.type == "RGBA"][0])
    kc = _n(nt, "ShaderNodeCombineColor")
    for i in range(3):
        _link(nt, k, kc.inputs[i])
    _link(nt, kc.outputs[0], [i for i in sc.inputs if i.name == "B" and i.type == "RGBA"][0])
    _link(nt, [o for o in sc.outputs if o.type == "RGBA"][0], go.inputs["Color"])
    SKY["group"] = ng
    SKY["time"] = time
    return ng


def _sky_node(nt, direction):
    g = _n(nt, "ShaderNodeGroup")
    g.node_tree = SKY["group"]
    _link(nt, direction, g.inputs["Dir"])
    return g.outputs["Color"]


def build_world(world, time):
    s = SKYS[time]
    world.use_nodes = True
    nt = world.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_WORLD":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    tc = _n(nt, "ShaderNodeTexCoord")
    col = _sky_node(nt, tc.outputs["Generated"])
    bg = _n(nt, "ShaderNodeBackground")
    _link(nt, col, bg.inputs["Color"])
    bg.inputs["Strength"].default_value = s["strength"]
    shader = bg.outputs[0]
    if s["stars"]:
        nrm = _n(nt, "ShaderNodeVectorMath", operation="NORMALIZE")
        _link(nt, tc.outputs["Generated"], nrm.inputs[0])
        dz = _xyz(nt, nrm.outputs[0])[2]
        vo = _n(nt, "ShaderNodeTexVoronoi")
        vo.inputs["Scale"].default_value = 300.0
        vo.inputs["Randomness"].default_value = 1.0
        _link(nt, nrm.outputs[0], vo.inputs["Vector"])
        pt = _maprange(nt, vo.outputs["Distance"], 0.0, 0.03, 1.0, 0.0)
        cs = _n(nt, "ShaderNodeSeparateColor")
        _link(nt, vo.outputs["Color"], cs.inputs[0])
        bright = _math(nt, "POWER", cs.outputs[0], 7.0)
        st = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", pt, bright), s["stars"])
        st = _math(nt, "MULTIPLY", st, _maprange(nt, dz, 0.06, 0.35, 0.0, 1.0))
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


# ---------------------------------------------------------------- aerial haze toward the sky colour
HAZE = {"dusk": dict(k=0.9, d0=120.0, dd=5200.0, tint=0.95),
        "night": dict(k=0.55, d0=120.0, dd=3600.0, tint=1.0),
        "dawn": dict(k=0.62, d0=150.0, dd=6500.0, tint=0.62)}


def haze_wrap(m, time):
    """Camera and glossy rays fade toward the sky colour seen in their own direction (held at or above the
    horizon), f = k (1 - exp(-(d - d0) / dd)): the range and its reflection in the lake melt into the sky alike.
    Diffuse light bounces are untouched."""
    h = HAZE[time]
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    if not out.inputs["Surface"].links:
        return m
    src = out.inputs["Surface"].links[0].from_socket
    lp = _n(nt, "ShaderNodeLightPath")
    geo = _n(nt, "ShaderNodeNewGeometry")
    neg = _n(nt, "ShaderNodeVectorMath", operation="SCALE")
    neg.inputs["Scale"].default_value = -1.0
    _link(nt, geo.outputs["Incoming"], neg.inputs[0])
    ix, iy, iz = _xyz(nt, neg.outputs[0])
    cz = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, ix, cz.inputs[0])
    _link(nt, iy, cz.inputs[1])
    _link(nt, _math(nt, "MAXIMUM", iz, 0.004), cz.inputs[2])
    fog = _sky_node(nt, cz.outputs[0])
    d = _math(nt, "MAXIMUM", _math(nt, "SUBTRACT", lp.outputs["Ray Length"], h["d0"]), 0.0)
    e = _math(nt, "EXPONENT", _math(nt, "DIVIDE", d, -h["dd"]))
    seen = _math(nt, "MAXIMUM", lp.outputs["Is Camera Ray"], lp.outputs["Is Glossy Ray"])
    f = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", 1.0, e), h["k"]), seen)
    em = _n(nt, "ShaderNodeEmission")
    _link(nt, fog, em.inputs["Color"])
    em.inputs["Strength"].default_value = h["tint"]
    mx = _n(nt, "ShaderNodeMixShader")
    _link(nt, f, mx.inputs[0])
    _link(nt, src, mx.inputs[1])
    _link(nt, em.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], out.inputs["Surface"])
    return m


def haze_all(time):
    for m in bpy.data.materials:
        if m.get("emitter") or m.get("no_haze") or m.get("hazed") or not m.use_nodes:
            continue
        haze_wrap(m, time)
        m["hazed"] = True


# ---------------------------------------------------------------- roads and ground
def asphalt(name, lines=(), dashes=(), wet=1.0, base=(0.085, 0.085, 0.083)):
    """Old two-lane asphalt along a road ribbon's UV (u along, v across, metres): grey aggregate, a darker polished
    track in each lane, sealed cracks, worn pale paint lines (never yellow), and the wet: darker, a sheen, and
    shallow puddles in the low spots that mirror the lamps and the sky."""
    m, nt, b = _new(name)
    uv = _uv(nt)
    u, v, _ = _xyz(nt, uv)
    o = _world(nt)
    agg = _voronoi(nt, o, 140.0, out="Color")
    cs = _n(nt, "ShaderNodeSeparateColor")
    _link(nt, agg, cs.inputs[0])
    col = _mix(nt, cs.outputs[0], tuple(c * 0.75 for c in base), tuple(c * 1.55 for c in base))
    blot = _maprange(nt, _noise(nt, o, 0.18, 4.0, 0.6), 0.35, 0.65, 0.0, 1.0)
    col = _mix(nt, _math(nt, "MULTIPLY", blot, 0.6), col, tuple(c * 1.3 for c in base))
    av = _math(nt, "ABSOLUTE", v)
    track = 0.0
    for c in (0.9, 2.6):
        t = _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", av, c)), 0.0, 0.45, 1.0, 0.0, smooth=True)
        track = t if track == 0.0 else _math(nt, "MAXIMUM", track, t)
    col = _mix(nt, _math(nt, "MULTIPLY", track, 0.45), col, tuple(c * 0.55 for c in base))
    # sealed cracks: wandering lines where a mask lets them through
    warp = _n(nt, "ShaderNodeVectorMath", operation="ADD")
    _link(nt, o, warp.inputs[0])
    wn = _n(nt, "ShaderNodeTexNoise")
    wn.inputs["Scale"].default_value = 1.1
    _link(nt, o, wn.inputs["Vector"])
    sc = _n(nt, "ShaderNodeVectorMath", operation="SCALE")
    sc.inputs["Scale"].default_value = 0.6
    _link(nt, wn.outputs["Color"], sc.inputs[0])
    _link(nt, sc.outputs[0], warp.inputs[1])
    edge_d = _voronoi(nt, warp.outputs[0], 0.35, out="Distance", feature="DISTANCE_TO_EDGE")
    mask = _maprange(nt, _noise(nt, o, 0.3, 3.0, 0.6), 0.5, 0.6, 0.0, 1.0)
    crack = _math(nt, "MULTIPLY", _maprange(nt, edge_d, 0.0, 0.012, 1.0, 0.0), mask)
    col = _mix(nt, _math(nt, "MULTIPLY", crack, 0.85), col, (0.018, 0.018, 0.018))
    # paint
    wear = _maprange(nt, _noise(nt, o, 2.2, 4.0, 0.65, mapping=(4.0, 4.0, 4.0)), 0.38, 0.62, 0.15, 1.0)
    paint = 0.0
    for c, hw in lines:
        p = _band(nt, v, c, hw, 0.012)
        paint = p if paint == 0.0 else _math(nt, "MAXIMUM", paint, p)
    for c, hw, period, on in dashes:
        p = _math(nt, "MULTIPLY", _band(nt, v, c, hw, 0.012),
                  _maprange(nt, _math(nt, "FRACT", _math(nt, "DIVIDE", u, period)), on, on + 0.01, 1.0, 0.0))
        paint = p if paint == 0.0 else _math(nt, "MAXIMUM", paint, p)
    if paint != 0.0:
        paint = _math(nt, "MULTIPLY", paint, wear)
        col = _mix(nt, _math(nt, "MULTIPLY", paint, 0.85), col, (0.40, 0.41, 0.41))
    # wet: puddles in the low spots and along the tracks
    pud = _maprange(nt, _noise(nt, o, 0.32, 4.0, 0.62, mapping=(1.0, 1.0, 1.0)), 0.56, 0.62, 0.0, 1.0)
    pud = _math(nt, "MAXIMUM", pud, _math(nt, "MULTIPLY", track,
                _maprange(nt, _noise(nt, o, 0.9, 3.0, 0.6), 0.58, 0.66, 0.0, 0.8)))
    pud = _math(nt, "MULTIPLY", pud, wet)
    col = _mix(nt, _math(nt, "MULTIPLY", pud, 0.55), col, tuple(c * 0.45 for c in base))
    _link(nt, col, b.inputs["Base Color"])
    rough = _maprange(nt, _noise(nt, o, 3.0, 2.0, 0.6), 0.3, 0.7, 0.24, 0.42)
    if paint != 0.0:
        rough = _math(nt, "ADD", rough, _math(nt, "MULTIPLY", paint, 0.12))
    rough = _mix(nt, pud, rough, 0.035)
    _link(nt, rough, b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.55
    h = _math(nt, "ADD", cs.outputs[0], _math(nt, "MULTIPLY", crack, -1.2))
    h = _math(nt, "MULTIPLY", h, _math(nt, "SUBTRACT", 1.0, pud))
    _bump(nt, b, h, 0.3, 0.004)
    return m


def gravel(name="gravel", base=(0.15, 0.148, 0.14)):
    """Crushed gravel, damp: stones of mixed tone, dark gaps, a faint sheen on the wet stones."""
    m, nt, b = _new(name)
    o = _world(nt)
    cell = _voronoi(nt, o, 34.0, out="Color")
    cs = _n(nt, "ShaderNodeSeparateColor")
    _link(nt, cell, cs.inputs[0])
    col = _mix(nt, cs.outputs[0], tuple(c * 0.55 for c in base), tuple(c * 1.3 for c in base))
    gap = _maprange(nt, _voronoi(nt, o, 34.0, out="Distance", feature="DISTANCE_TO_EDGE"), 0.0, 0.07, 1.0, 0.0)
    col = _mix(nt, _math(nt, "MULTIPLY", gap, 0.85), col, (0.025, 0.025, 0.024))
    rut = _maprange(nt, _noise(nt, o, 0.4, 3.0, 0.6), 0.5, 0.7, 0.0, 0.45)
    col = _mix(nt, rut, col, (0.07, 0.07, 0.068))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, gap, 0.0, 1.0, 0.42, 0.9), b.inputs["Roughness"])
    _bump(nt, b, _math(nt, "SUBTRACT", 1.0, gap), 0.7, 0.012)
    return m


def concrete(name="concrete", base=(0.24, 0.24, 0.235), joints=1.5, axis="y", wet=0.3):
    """Poured concrete (walks, steps, foundations): blotchy cure, a broom texture, tooled joints, grime."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 1.4, 5.0, 0.62), 0.3, 0.7, 0.0, 1.0),
               tuple(c * 0.72 for c in base), tuple(c * 1.1 for c in base))
    grime = _maprange(nt, _noise(nt, o, 0.5, 3.0, 0.6), 0.45, 0.7, 0.0, 0.5)
    col = _mix(nt, grime, col, tuple(c * 0.45 for c in base))
    if joints:
        jl = _lines(nt, y if axis == "y" else x, joints, 0.005)
        col = _mix(nt, _math(nt, "MULTIPLY", jl, 0.8), col, (0.03, 0.03, 0.03))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 6.0, 3.0, 0.6), 0.3, 0.7, 0.62 - wet * 0.3, 0.9 - wet * 0.3), b.inputs["Roughness"])
    pits = _maprange(nt, _voronoi(nt, o, 110.0), 0.0, 0.12, -1.0, 0.0)
    _bump(nt, b, _math(nt, "ADD", pits, _noise(nt, o, 45.0, 3.0, 0.6, mapping=(0.3, 5.0, 5.0))), 0.3, 0.0015)
    return m


def ground(name="ground"):
    """The bench above the lake: dry bunchgrass and bare dirt in drifts, darker sage patches, damp."""
    m, nt, b = _new(name)
    o = _world(nt)
    big = _maprange(nt, _noise(nt, o, 0.05, 5.0, 0.6), 0.35, 0.65, 0.0, 1.0)
    mid = _maprange(nt, _noise(nt, o, 0.6, 5.0, 0.6), 0.4, 0.62, 0.0, 1.0)
    col = _mix(nt, big, (0.11, 0.112, 0.096), (0.19, 0.185, 0.155))
    col = _mix(nt, _math(nt, "MULTIPLY", mid, 0.7), col, (0.065, 0.07, 0.06))
    fine = _noise(nt, o, 28.0, 6.0, 0.7)
    col = _mix(nt, _maprange(nt, fine, 0.35, 0.7, 0.0, 0.5), col, (0.23, 0.22, 0.19))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 3.0, 2.0, 0.6), 0.3, 0.7, 0.82, 0.96), b.inputs["Roughness"])
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", fine, 1.0), _noise(nt, o, 7.0, 6.0, 0.65))
    _bump(nt, b, h, 0.55, 0.02)
    return m


def lawn(name="lawn"):
    """A town lawn at the end of May, cut, damp; darker under the eaves (cold grade takes the green out)."""
    m, nt, b = _new(name)
    o = _world(nt)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.4, 5.0, 0.6), 0.3, 0.7, 0.0, 1.0), (0.05, 0.068, 0.042), (0.095, 0.112, 0.068))
    blades = _noise(nt, o, 160.0, 4.0, 0.7)
    col = _mix(nt, _maprange(nt, blades, 0.3, 0.7, 0.0, 0.45), col, (0.15, 0.16, 0.11))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.72
    b.inputs["Specular IOR Level"].default_value = 0.35
    _bump(nt, b, blades, 0.7, 0.01)
    return m


def sand(name="beach sand"):
    """The lake beach: pale grey-buff sand with shell grit and pebbles, rippled; darker and glossy where wet."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.25, 5.0, 0.6), 0.3, 0.7, 0.0, 1.0), (0.2, 0.195, 0.175), (0.3, 0.29, 0.26))
    peb = _voronoi(nt, o, 9.0)
    pebm = _maprange(nt, peb, 0.0, 0.12, 1.0, 0.0)
    col = _mix(nt, _math(nt, "MULTIPLY", pebm, 0.55), col, (0.1, 0.1, 0.095))
    wet = _maprange(nt, _math(nt, "ADD", z, _math(nt, "MULTIPLY", _noise(nt, o, 0.4, 3.0, 0.6), 0.15)), 0.08, 0.32, 1.0, 0.0,
                    smooth=True)
    col = _mix(nt, _math(nt, "MULTIPLY", wet, 0.7), col, (0.07, 0.072, 0.07))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, wet, 0.0, 1.0, 0.85, 0.18), b.inputs["Roughness"])
    rip = _noise(nt, o, 1.8, 3.0, 0.6, mapping=(5.0, 0.7, 1.0))
    _bump(nt, b, _math(nt, "ADD", rip, _math(nt, "MULTIPLY", pebm, 0.6)), 0.35, 0.015)
    return m


def rock(name="rock"):
    m, nt, b = _new(name)
    o = _world(nt)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 2.0, 6.0, 0.62), 0.3, 0.7, 0.0, 1.0), (0.06, 0.06, 0.058), (0.16, 0.158, 0.15))
    lich = _maprange(nt, _noise(nt, o, 5.0, 4.0, 0.6), 0.55, 0.7, 0.0, 0.6)
    col = _mix(nt, lich, col, (0.2, 0.2, 0.19))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 8.0, 3.0, 0.6), 0.3, 0.7, 0.45, 0.85), b.inputs["Roughness"])
    _bump(nt, b, _noise(nt, o, 9.0, 8.0, 0.68), 0.6, 0.03)
    return m


def water(name="lake water", time="dusk"):
    """Bear Lake's milky, limestone-pale water: a faintly luminous grey-cyan body under a reflective surface; wind
    ripples near the shore fading to a smoother sheen far off (the ripple bump fades with distance so it never
    aliases). The surface is the same at every TIME so the night / dawn pair registers."""
    m, nt, b = _new(name)
    o = _world(nt)
    lp = _n(nt, "ShaderNodeLightPath")
    far = _maprange(nt, lp.outputs["Ray Length"], 40.0, 900.0, 1.0, 0.0, smooth=True)
    body = _mix(nt, _maprange(nt, _noise(nt, o, 0.004, 3.0, 0.6), 0.3, 0.7, 0.0, 1.0), (0.13, 0.185, 0.185), (0.16, 0.215, 0.205))
    _link(nt, body, b.inputs["Base Color"])
    calm = 1.0          # the same water at every TIME: the night and dawn lake frames differ only in light
    r_near, r_far = 0.06 * calm, 0.022 * calm + 0.012
    _link(nt, _maprange(nt, far, 0.0, 1.0, r_far, r_near), b.inputs["Roughness"])
    b.inputs["IOR"].default_value = 1.333
    b.inputs["Specular IOR Level"].default_value = 0.5
    w1 = _noise(nt, o, 0.55, 4.0, 0.58, mapping=(1.0, 3.0, 1.0))
    w2 = _noise(nt, o, 2.4, 3.0, 0.55, mapping=(1.0, 2.0, 1.0))
    h = _math(nt, "ADD", w1, _math(nt, "MULTIPLY", w2, 0.4))
    bump = _n(nt, "ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.05
    _link(nt, _math(nt, "MULTIPLY", far, 0.2 * calm), bump.inputs["Strength"])
    _link(nt, h, bump.inputs["Height"])
    _link(nt, bump.outputs["Normal"], b.inputs["Normal"])
    return m


def far_hills(name="far hills"):
    """The range across the lake: dry, bare, matt; scrub in long drifts, darker timber in the draws."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.0012, 6.0, 0.65), 0.35, 0.65, 0.0, 1.0), (0.06, 0.062, 0.055), (0.12, 0.118, 0.1))
    timber = _maprange(nt, _noise(nt, o, 0.004, 5.0, 0.62), 0.55, 0.66, 0.0, 1.0)
    timber = _math(nt, "MULTIPLY", timber, _maprange(nt, z, 120.0, 300.0, 0.0, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", timber, 0.8), col, (0.025, 0.03, 0.026))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    _bump(nt, b, _noise(nt, o, 0.02, 6.0, 0.65), 0.4, 4.0)
    return m


# ---------------------------------------------------------------- buildings
def siding(name="lap siding", paint=(0.30, 0.31, 0.31), lap=0.15, axis="z"):
    """Painted lap siding: a sawtooth lap and a dark shadow line every course, chalky paint whose tone drifts, dirt
    at the foot, a few vertical weather streaks. axis "v" gives board-and-batten (vertical battens every 0.4 m)."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    base = _mix(nt, _maprange(nt, _noise(nt, o, 0.7, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0),
                tuple(c * 0.86 for c in paint), tuple(c * 1.08 for c in paint))
    streak = _maprange(nt, _noise(nt, o, 3.0, 3.0, 0.6, mapping=(9.0, 9.0, 0.35)), 0.55, 0.75, 0.0, 0.3)
    col = _mix(nt, streak, base, tuple(c * 0.74 for c in paint))
    if axis == "z":
        saw = _math(nt, "FRACT", _math(nt, "DIVIDE", z, lap))
        groove = _lines(nt, z, lap, 0.005)
        col = _mix(nt, _math(nt, "MULTIPLY", groove, 0.75), col, tuple(c * 0.25 for c in paint))
        h = _math(nt, "ADD", saw, _math(nt, "MULTIPLY", _noise(nt, o, 140.0, 3.0, 0.6), 0.04))
        _bump(nt, b, h, 0.5, 0.01)
    else:
        diag = _math(nt, "ADD", x, y)
        batt = _lines(nt, diag, 0.4, 0.03)
        col = _mix(nt, _math(nt, "MULTIPLY", batt, 0.25), col, tuple(c * 0.8 for c in paint))
        grain = _noise(nt, o, 30.0, 6.0, 0.6, mapping=(1.0, 1.0, 0.06))
        _bump(nt, b, _math(nt, "ADD", _math(nt, "MULTIPLY", batt, 1.0), _math(nt, "MULTIPLY", grain, 0.25)), 0.5, 0.012)
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 6.0, 3.0, 0.6), 0.3, 0.7, 0.6, 0.84), b.inputs["Roughness"])
    return m


def block_wall(name="painted block", paint=(0.24, 0.245, 0.24)):
    """Painted concrete block: mortar lines (0.2 m courses, 0.4 m blocks, running bond), paint over the pores."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    cc = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, _math(nt, "ADD", x, y), cc.inputs[0])
    _link(nt, z, cc.inputs[1])
    br = _n(nt, "ShaderNodeTexBrick")
    br.offset, br.squash = 0.5, 1.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.009
    br.inputs["Brick Width"].default_value = 0.4
    br.inputs["Row Height"].default_value = 0.2
    br.inputs["Color1"].default_value = (*paint, 1)
    br.inputs["Color2"].default_value = (*(c * 0.93 for c in paint), 1)
    br.inputs["Mortar"].default_value = (*(c * 0.62 for c in paint), 1)
    _link(nt, cc.outputs[0], br.inputs["Vector"])
    stain = _maprange(nt, _noise(nt, o, 0.8, 4.0, 0.6), 0.5, 0.7, 0.0, 0.4)
    col = _mix(nt, stain, br.outputs["Color"], tuple(c * 0.6 for c in paint))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 5.0, 3.0, 0.6), 0.3, 0.7, 0.7, 0.9), b.inputs["Roughness"])
    pores = _noise(nt, o, 120.0, 3.0, 0.6)
    _bump(nt, b, _math(nt, "ADD", _math(nt, "MULTIPLY", br.outputs["Fac"], -1.0), _math(nt, "MULTIPLY", pores, 0.2)), 0.5, 0.006)
    return m


def metal_roof(name="metal roof", rgb=(0.2, 0.205, 0.21), axis="x", pitch=0.45):
    """Standing-seam metal roof: raised seams every `pitch` metres running down the slope (seams spaced along the
    world `axis`), dull paint with a soft sheen that picks up the sky, a little chalking and streaking."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    c = x if axis == "x" else y
    seam = _lines(nt, c, pitch, 0.012)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.5, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0),
               tuple(v * 0.85 for v in rgb), tuple(v * 1.12 for v in rgb))
    streak = _maprange(nt, _noise(nt, o, 2.0, 3.0, 0.6, mapping=(12.0 if axis == "x" else 0.4, 0.4 if axis == "x" else 12.0, 1.0)),
                       0.55, 0.72, 0.0, 0.35)
    col = _mix(nt, streak, col, tuple(v * 1.35 for v in rgb))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.55
    _link(nt, _maprange(nt, _noise(nt, o, 3.0, 3.0, 0.6), 0.3, 0.7, 0.32, 0.5), b.inputs["Roughness"])
    _bump(nt, b, seam, 0.8, 0.012)
    return m


def shingles(name="shingles", axis="x", pitch_sin=0.55):
    """Three-tab asphalt shingles: courses follow the slope, tabs offset, tone shifting tab to tab, granule grain."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    cc = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, x if axis == "x" else y, cc.inputs[0])
    _link(nt, _math(nt, "DIVIDE", z, pitch_sin), cc.inputs[1])
    br = _n(nt, "ShaderNodeTexBrick")
    br.offset, br.squash = 0.5, 1.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.006
    br.inputs["Brick Width"].default_value = 0.333
    br.inputs["Row Height"].default_value = 0.143
    br.inputs["Bias"].default_value = 0.0
    br.inputs["Color1"].default_value = (0.075, 0.078, 0.082, 1)
    br.inputs["Color2"].default_value = (0.1, 0.1, 0.104, 1)
    br.inputs["Mortar"].default_value = (0.015, 0.015, 0.017, 1)
    _link(nt, cc.outputs[0], br.inputs["Vector"])
    patch = _maprange(nt, _noise(nt, o, 0.7, 4.0, 0.6), 0.45, 0.7, 0.0, 0.5)
    col = _mix(nt, patch, br.outputs["Color"], (0.045, 0.047, 0.045))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 30.0, 2.0, 0.6), 0.3, 0.7, 0.66, 0.86), b.inputs["Roughness"])
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", br.outputs["Fac"], 0.6), _math(nt, "MULTIPLY", _noise(nt, o, 260.0, 2.0, 0.6), 0.3))
    _bump(nt, b, h, 0.45, 0.004)
    return m


def painted_wood(name, rgb, rough=(0.5, 0.72), grain_axis="z"):
    """Painted trim, posts, rails, doors: grain shows through the paint as bump, the tone chalks unevenly."""
    m, nt, b = _new(name)
    o = _world(nt)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 3.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0),
               tuple(c * 0.86 for c in rgb), tuple(min(1, c * 1.08) for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 7.0, 3.0, 0.6), 0.3, 0.7, *rough), b.inputs["Roughness"])
    mp = {"z": (1.0, 1.0, 0.08), "x": (0.08, 1.0, 1.0), "y": (1.0, 0.08, 1.0)}[grain_axis]
    _bump(nt, b, _noise(nt, o, 30.0, 6.0, 0.6, mapping=mp), 0.16, 0.002)
    return m


def boards(name="porch boards", rgb=(0.16, 0.165, 0.165), width=0.09, axis="x"):
    """Painted porch floor or deck boards: a dark gap every board (boards run across `axis`), paint worn pale on
    the path to the door, grain under the paint."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    c = x if axis == "x" else y
    gap = _lines(nt, c, width, 0.003)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 2.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0),
               tuple(v * 0.82 for v in rgb), tuple(v * 1.12 for v in rgb))
    wear = _maprange(nt, _noise(nt, o, 1.2, 4.0, 0.6), 0.5, 0.72, 0.0, 0.45)
    col = _mix(nt, wear, col, tuple(v * 1.45 for v in rgb))
    col = _mix(nt, _math(nt, "MULTIPLY", gap, 0.9), col, (0.012, 0.012, 0.012))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 9.0, 3.0, 0.6), 0.3, 0.7, 0.48, 0.74), b.inputs["Roughness"])
    mp = (1.0, 0.06, 1.0) if axis == "x" else (0.06, 1.0, 1.0)
    _bump(nt, b, _math(nt, "ADD", _math(nt, "MULTIPLY", gap, -1.0), _math(nt, "MULTIPLY", _noise(nt, o, 25.0, 5.0, 0.6, mapping=mp), 0.2)),
          0.45, 0.004)
    return m


def weathered_wood(name="dock wood", rgb=(0.13, 0.125, 0.115)):
    m, nt, b = _new(name)
    o = _world(nt)
    cracks = _maprange(nt, _noise(nt, o, 14.0, 6.0, 0.65, mapping=(1.0, 0.06, 1.0)), 0.62, 0.7, 0.0, 1.0)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 1.5, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), tuple(c * 0.7 for c in rgb), tuple(c * 1.3 for c in rgb))
    col = _mix(nt, cracks, col, (0.02, 0.02, 0.02))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8
    _bump(nt, b, _math(nt, "SUBTRACT", 1.0, cracks), 0.6, 0.004)
    return m


def pole_wood(name="pole wood"):
    """Old creosoted pole: dark grey-brown, long checks running up the pole."""
    m, nt, b = _new(name)
    o = _world(nt)
    cracks = _maprange(nt, _noise(nt, o, 18.0, 6.0, 0.65, mapping=(1.0, 1.0, 0.05)), 0.62, 0.7, 0.0, 1.0)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 2.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), (0.06, 0.056, 0.05), (0.11, 0.104, 0.092))
    col = _mix(nt, cracks, col, (0.018, 0.018, 0.018))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    _bump(nt, b, _math(nt, "SUBTRACT", 1.0, cracks), 0.6, 0.004)
    return m


def glass(name="dark glass", tint=(0.006, 0.007, 0.008), rough=0.03):
    """Window glass seen from outside at night: near-black body, a clean reflection of the sky and the lamps."""
    m, nt, b = _new(name)
    o = _world(nt)
    b.inputs["Base Color"].default_value = (*tint, 1)
    b.inputs["Specular IOR Level"].default_value = 0.7
    _link(nt, _maprange(nt, _noise(nt, o, 3.0, 3.0, 0.6), 0.3, 0.7, rough, rough + 0.05), b.inputs["Roughness"])
    m["no_haze"] = False
    return m


def curtain(name="sheer curtain", rgb=(0.82, 0.84, 0.86), lit=True):
    """Sheer curtain: a fine weave that passes the room's light (translucent) and scatters a little of it back."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    o = _world(nt)
    weave = _math(nt, "MULTIPLY", _lines(nt, _xyz(nt, o)[2], 0.004, 0.0012), 0.5)
    tl = _n(nt, "ShaderNodeBsdfTranslucent")
    tl.inputs["Color"].default_value = (*rgb, 1)
    df = _n(nt, "ShaderNodeBsdfDiffuse")
    df.inputs["Color"].default_value = (*(c * 0.7 for c in rgb), 1)
    mx = _n(nt, "ShaderNodeMixShader")
    _link(nt, _maprange(nt, weave, 0.0, 1.0, 0.55 if lit else 0.2, 0.75), mx.inputs[0])
    _link(nt, tl.outputs[0], mx.inputs[1])
    _link(nt, df.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def halo(name="halo", rgb=COLD, strength=1.0, power=3.0):
    """A camera-only glow round a bare lamp (the eye's and the lens's bloom): brightest at the middle of a sphere,
    gone at its rim, transparent everywhere else. Lights nothing."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    lw = _n(nt, "ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    fac = _math(nt, "POWER", _math(nt, "SUBTRACT", 1.0, lw.outputs["Facing"]), power)
    em = _n(nt, "ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    _link(nt, _math(nt, "MULTIPLY", fac, strength), em.inputs["Strength"])
    tr = _n(nt, "ShaderNodeBsdfTransparent")
    add = _n(nt, "ShaderNodeAddShader")
    _link(nt, tr.outputs[0], add.inputs[0])
    _link(nt, em.outputs[0], add.inputs[1])
    _link(nt, add.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m["emitter"] = True
    return m


def sign_panel(name="sign blank", rgb=(0.84, 0.9, 1.0), strength=2.0):
    """A blank lit sign face: an even cold glow, a touch brighter in the middle, nothing written on it."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    tc = _n(nt, "ShaderNodeTexCoord")
    gen = tc.outputs["Generated"]
    gx, gy, gz = _xyz(nt, gen)
    c = _math(nt, "MULTIPLY", _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", gx, 0.5)), 0.2, 0.5, 1.0, 0.8),
              _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", gz, 0.5)), 0.2, 0.5, 1.0, 0.8))
    em = _n(nt, "ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    _link(nt, _math(nt, "MULTIPLY", c, strength), em.inputs["Strength"])
    _link(nt, em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m["emitter"] = True
    return m


def room_glow(name="room glow", rgb=ROOM, strength=1.0):
    """The back of a lit room seen through a window: a soft uneven glow, brighter high (a ceiling light)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    o = _world(nt)
    z = _xyz(nt, o)[2]
    v = _maprange(nt, _noise(nt, o, 1.5, 3.0, 0.6), 0.3, 0.7, 0.75, 1.15)
    em = _n(nt, "ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    _link(nt, _math(nt, "MULTIPLY", v, strength), em.inputs["Strength"])
    _link(nt, em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m["emitter"] = True
    return m


def blades(name, a, c):
    """Dry grass/sage: per-blade tone from the 'tone' attribute, darker at the root."""
    m, nt, b = _new(name)
    at = _n(nt, "ShaderNodeAttribute")
    at.attribute_name = "tone"
    rt = _n(nt, "ShaderNodeAttribute")
    rt.attribute_name = "root"
    col = _mix(nt, at.outputs["Fac"], a, c)
    col = _mix(nt, _maprange(nt, rt.outputs["Fac"], 0.0, 1.0, 0.0, 0.7), col, (0.02, 0.02, 0.018))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.72
    b.inputs["Specular IOR Level"].default_value = 0.3
    return m


def foliage(name, rgb, rough=0.8):
    """Clumped foliage masses (sage, spruce, poplars): darker in the gaps, lighter tips, leaf-scale bump."""
    m, nt, b = _new(name)
    o = _world(nt)
    clump = _voronoi(nt, o, 3.5)
    col = _mix(nt, _maprange(nt, clump, 0.0, 0.5, 1.0, 0.0), tuple(c * 0.45 for c in rgb), tuple(c * 1.15 for c in rgb))
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.6, 3.0, 0.6), 0.35, 0.65, 0.0, 0.4), col, tuple(c * 0.6 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.3
    _bump(nt, b, _math(nt, "ADD", _noise(nt, o, 22.0, 4.0, 0.7), _maprange(nt, clump, 0.0, 0.5, 0.6, 0.0)), 0.8, 0.06)
    return m


def window_glass(name="window glass", tint=(0.9, 0.92, 0.93), rough=0.015):
    """Thin window glass: transparent (the room or the dark behind shows through, the room's light passes out) with a
    Fresnel-weighted mirror on top that picks up the sky and the porch lamp."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    tr = _n(nt, "ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (*tint, 1)
    gl = _n(nt, "ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = rough
    gl.inputs["Color"].default_value = (1, 1, 1, 1)
    fr = _n(nt, "ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.52
    k = _math(nt, "ADD", _math(nt, "MULTIPLY", fr.outputs[0], 0.9), 0.04)
    mx = _n(nt, "ShaderNodeMixShader")
    _link(nt, k, mx.inputs[0])
    _link(nt, tr.outputs[0], mx.inputs[1])
    _link(nt, gl.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


# ---------------------------------------------------------------- all of them
def materials(time):
    M.clear()
    sky_group(time)
    M["asphalt_shore"] = asphalt("asphalt shore", lines=((3.72, 0.055), (-3.72, 0.055), (0.11, 0.05), (-0.11, 0.05)))
    M["asphalt_main"] = asphalt("asphalt main", lines=((6.45, 0.06), (-6.45, 0.06), (1.85, 0.05), (-1.85, 0.05)),
                                dashes=((1.62, 0.05, 6.0, 0.5), (-1.62, 0.05, 6.0, 0.5)))
    M["asphalt_side"] = asphalt("asphalt side", base=(0.075, 0.075, 0.073))
    M["asphalt_lot"] = asphalt("asphalt lot", lines=(), base=(0.07, 0.07, 0.069))
    M["gravel"] = gravel()
    M["concrete"] = concrete()
    M["step"] = concrete("step concrete", base=(0.27, 0.27, 0.262), joints=0.0)
    M["foundation"] = concrete("foundation concrete", base=(0.2, 0.2, 0.195), joints=0.0)
    M["ground"] = ground()
    M["lawn"] = lawn()
    M["sand"] = sand()
    M["rock"] = rock()
    M["water"] = water(time=time)
    M["hills"] = far_hills()
    M["siding_house"] = siding("house siding", paint=(0.46, 0.48, 0.49), lap=0.15)
    M["siding_grey"] = siding("grey siding", paint=(0.2, 0.205, 0.2), lap=0.2)
    M["siding_dark"] = siding("dark siding", paint=(0.1, 0.1, 0.098), lap=0.2)
    M["batten"] = siding("batten siding", paint=(0.16, 0.15, 0.135), axis="v")
    M["batten_pale"] = siding("pale batten", paint=(0.3, 0.3, 0.29), axis="v")
    M["block"] = block_wall()
    M["stucco"] = pbr("stucco", (0.26, 0.26, 0.252), rough=(0.75, 0.92), nscale=3.0, cvar=0.12, bump=0.5, bscale=70.0)
    M["roof_x"] = metal_roof("metal roof x", axis="x")
    M["roof_y"] = metal_roof("metal roof y", axis="y")
    M["roof_dark_x"] = metal_roof("dark roof x", rgb=(0.085, 0.09, 0.095), axis="x")
    M["roof_dark_y"] = metal_roof("dark roof y", rgb=(0.085, 0.09, 0.095), axis="y")
    M["shingle_y"] = shingles("shingles y", axis="y")
    M["shingle_x"] = shingles("shingles x", axis="x")
    M["trim"] = painted_wood("trim paint", (0.63, 0.64, 0.63))
    M["trim_dark"] = painted_wood("dark trim", (0.08, 0.085, 0.09))
    M["door"] = painted_wood("door paint", (0.07, 0.08, 0.09), rough=(0.38, 0.55))
    M["porch_floor"] = boards("porch boards", rgb=(0.15, 0.155, 0.158), axis="y")
    M["tread"] = boards("step treads", rgb=(0.17, 0.172, 0.172), width=0.14, axis="x")
    M["dock"] = weathered_wood()
    M["pole"] = pole_wood()
    M["galv"] = pbr("galvanised", (0.34, 0.35, 0.36), rough=(0.38, 0.55), metal=1.0, nscale=12.0, cvar=0.15)
    M["dark_metal"] = pbr("dark metal", (0.025, 0.027, 0.03), rough=(0.35, 0.5), metal=0.6, nscale=12.0)
    M["lamp_body"] = pbr("lamp housing", (0.12, 0.125, 0.13), rough=(0.4, 0.55), metal=0.4, nscale=20.0)
    M["wire"] = pbr("power line", (0.03, 0.03, 0.032), rough=(0.35, 0.45), metal=0.6, nscale=30.0)
    M["insulator"] = pbr("insulator", (0.2, 0.22, 0.23), rough=(0.15, 0.25), nscale=30.0)
    M["glass"] = glass()
    M["glass_shop"] = glass("shop glass", tint=(0.01, 0.011, 0.013), rough=0.05)
    M["blind"] = pbr("blind", (0.05, 0.05, 0.05), rough=(0.7, 0.8))
    M["interior"] = pbr("interior dark", (0.012, 0.012, 0.013), rough=(0.8, 0.9))
    M["wglass"] = window_glass()
    M["room_wall"] = pbr("room wall", (0.32, 0.33, 0.34), rough=(0.7, 0.85), nscale=2.0)
    M["curtain"] = curtain()
    M["curtain_dark"] = curtain("dark curtain", rgb=(0.1, 0.1, 0.1), lit=False)
    M["car_paint_a"] = pbr("car paint dark blue", (0.03, 0.036, 0.046), rough=(0.25, 0.32), nscale=2.0, cvar=0.05, coat=1.0)
    M["car_paint_b"] = pbr("car paint black", (0.016, 0.016, 0.017), rough=(0.25, 0.32), nscale=2.0, cvar=0.05, coat=1.0)
    M["car_paint_c"] = pbr("car paint slate", (0.07, 0.075, 0.075), rough=(0.25, 0.32), nscale=2.0, cvar=0.05, coat=1.0)
    M["car_paint_d"] = pbr("car paint grey", (0.13, 0.135, 0.14), rough=(0.25, 0.33), nscale=2.0, cvar=0.05, coat=1.0)
    M["car_glass"] = glass("car glass", tint=(0.004, 0.004, 0.005), rough=0.02)
    M["tyre"] = pbr("tyre", (0.018, 0.018, 0.018), rough=(0.8, 0.9), nscale=20.0)
    M["black_trim"] = pbr("black trim", (0.012, 0.012, 0.013), rough=(0.5, 0.6), nscale=20.0)
    M["rim"] = pbr("wheel rim", (0.2, 0.2, 0.21), rough=(0.3, 0.4), metal=1.0, nscale=20.0)
    M["plate"] = pbr("blank plate", (0.3, 0.3, 0.29), rough=(0.5, 0.6), nscale=20.0)
    M["lens_off"] = pbr("lamp lens off", (0.05, 0.05, 0.052), rough=(0.08, 0.15), nscale=20.0)
    M["tail_off"] = pbr("tail lens off", (0.026, 0.024, 0.024), rough=(0.1, 0.15), nscale=20.0)
    M["sign_face"] = pbr("blank sign face", (0.35, 0.355, 0.35), rough=(0.5, 0.65), nscale=3.0)
    M["sage"] = foliage("sage", (0.07, 0.078, 0.068))
    M["spruce"] = foliage("spruce", (0.022, 0.034, 0.03), rough=0.85)
    M["leaves"] = foliage("cottonwood", (0.035, 0.045, 0.032))
    M["bark"] = pbr("bark", (0.05, 0.048, 0.045), rough=(0.8, 0.95), nscale=8.0, bump=0.6, bscale=40.0)
    M["grass"] = blades("dry grass", (0.13, 0.125, 0.105), (0.25, 0.24, 0.205))
    M["fence_wire"] = pbr("fence wire", (0.25, 0.26, 0.27), rough=(0.35, 0.5), metal=1.0, nscale=30.0)
    # emitters (no haze)
    M["lens"] = emit("street lamp lens", COLD, 60.0, sampling="NONE")
    M["porch_glass"] = emit("porch lamp glass", PORCH, 14.0, sampling="NONE")
    M["porch_bulb"] = emit("porch lamp bulb", PORCH, 90.0, sampling="NONE")
    M["room"] = room_glow("room glow", ROOM, 1.6)
    M["room_dim"] = room_glow("room glow dim", ROOM, 0.35)
    M["sign_lit"] = sign_panel("blank sign lit", strength=0.95)
    M["far_light"] = emit("far light", COLD, 700.0, sampling="NONE")
    M["town_light"] = emit("town light", COLD, 60.0, sampling="NONE")
    M["halo"] = halo("lamp halo", COLD, 0.9, 11.0)
    M["halo_porch"] = halo("porch halo", PORCH, 0.7, 12.0)
    return M
