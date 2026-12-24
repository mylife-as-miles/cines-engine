def tone(nt):
    """The part's own tone (0..1), written by lake_town_geo."""
    at = _n(nt, "ShaderNodeAttribute")
    at.attribute_name = "tone"
    return at.outputs["Fac"]


def _obj_random(nt):
    return _n(nt, "ShaderNodeObjectInfo").outputs["Random"]


# ---------------------------------------------------------------- the sky (a node group per TIME)
SKYS = {
    # a clear night with the moon up: a deep cold blue-grey, lighter toward the horizon, so roofs and trees stand dark on it
    "night": dict(zenith=(0.024, 0.034, 0.055), horizon=(0.074, 0.097, 0.140), top=0.70, glow_az=-62.0,
                  glow=(0.050, 0.062, 0.082), glow_w=80.0, glow_h=0.45),
    # first light, overcast-cold: pale grey-blue overhead, lighter low in the east; no warm colour in it
    "dawn": dict(zenith=(0.120, 0.150, 0.205), horizon=(0.300, 0.330, 0.375), top=0.55, glow_az=88.0,
                 glow=(0.260, 0.265, 0.270), glow_w=75.0, glow_h=0.40),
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
    hz = _math(nt, "POWER", _maprange(nt, dzc, 0.0, s["top"], 1.0, 0.0), 1.7)
    col = _mix(nt, hz, s["zenith"], s["horizon"])
    # the lighter side of the sky (where the moon or the sun is, below or beside the frame)
    az = math.radians(s["glow_az"])
    hx = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, dx, hx.inputs[0])
    _link(nt, dy, hx.inputs[1])
    hn = _n(nt, "ShaderNodeVectorMath", operation="NORMALIZE")
    _link(nt, hx.outputs[0], hn.inputs[0])
    dot = _n(nt, "ShaderNodeVectorMath", operation="DOT_PRODUCT")
    _link(nt, hn.outputs[0], dot.inputs[0])
    dot.inputs[1].default_value = (math.sin(az), math.cos(az), 0.0)
    near = _maprange(nt, dot.outputs["Value"], math.cos(math.radians(s["glow_w"])), 1.0, 0.0, 1.0, smooth=True)
    lift = _math(nt, "POWER", _maprange(nt, dzc, 0.0, s["glow_h"], 1.0, 0.0, smooth=True), 1.4)
    g = _n(nt, "ShaderNodeMix", data_type="RGBA", blend_type="ADD")
    _link(nt, _math(nt, "MULTIPLY", near, lift), [i for i in g.inputs if i.name == "Factor" and i.type == "VALUE"][0])
    _link(nt, col, [i for i in g.inputs if i.name == "A" and i.type == "RGBA"][0])
    [i for i in g.inputs if i.name == "B" and i.type == "RGBA"][0].default_value = (*s["glow"], 1.0)
    col = [o for o in g.outputs if o.type == "RGBA"][0]
    # very soft high cloud: a few per cent, no shapes (the sky carries the film's words)
    cl = _noise(nt, d, 1.9, 5.0, 0.55, mapping=(1.0, 1.0, 4.0))
    k = _maprange(nt, cl, 0.3, 0.7, 0.90 if time == "night" else 0.88, 1.10 if time == "night" else 1.12)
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
    world.use_nodes = True
    nt = world.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_WORLD":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    tc = _n(nt, "ShaderNodeTexCoord")
    bg = _n(nt, "ShaderNodeBackground")
    _link(nt, _sky_node(nt, tc.outputs["Generated"]), bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    _link(nt, bg.outputs[0], out.inputs["Surface"])


# ---------------------------------------------------------------- aerial haze toward the sky colour
# k: the most it may cover; dd: the even haze's length (m); rho, H: the ground layer's density (1/m) and height (m)
HAZE = {"night": dict(k=0.80, d0=18.0, dd=2300.0, rho=1 / 420.0, H=9.0, tint=0.80),
        "dawn": dict(k=0.90, d0=25.0, dd=7000.0, rho=1 / 900.0, H=38.0, tint=0.88)}


def haze_wrap(m, time):
    """Camera and glossy rays fade toward the sky colour seen low in their own direction: an even haze plus a layer that
    thins with height (its thickness integrated along the ray). Light bounces are untouched."""
    h = HAZE[time]
    nt = m.node_tree
    out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
    if out is None or not out.inputs["Surface"].links:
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
    cz.inputs[2].default_value = 0.05
    fog = _sky_node(nt, cz.outputs[0])
    raw = lp.outputs["Ray Length"]
    d = _math(nt, "MAXIMUM", _math(nt, "SUBTRACT", raw, h["d0"]), 0.0)
    zp = _xyz(nt, geo.outputs["Position"])[2]
    zc = _math(nt, "SUBTRACT", zp, _math(nt, "MULTIPLY", iz, raw))
    ep = _math(nt, "EXPONENT", _math(nt, "DIVIDE", _math(nt, "MAXIMUM", zp, 0.0), -h["H"]))
    ec = _math(nt, "EXPONENT", _math(nt, "DIVIDE", _math(nt, "MAXIMUM", zc, 0.0), -h["H"]))
    dz = _math(nt, "SUBTRACT", _math(nt, "MAXIMUM", zp, 0.0), _math(nt, "MAXIMUM", zc, 0.0))
    flat = _math(nt, "LESS_THAN", _math(nt, "ABSOLUTE", dz), 0.05)
    mean = _math(nt, "DIVIDE", _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", ec, ep), h["H"]),
                 _math(nt, "ADD", dz, _math(nt, "MULTIPLY", flat, 1.0)))
    mean = _mixf(nt, flat, mean, ec)
    tau = _math(nt, "ADD", _math(nt, "DIVIDE", d, h["dd"]), _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", d, h["rho"]), mean))
    e = _math(nt, "EXPONENT", _math(nt, "MULTIPLY", tau, -1.0))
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
    m.cycles.emission_sampling = "NONE"
    return m


def haze_all(time):
    for m in bpy.data.materials:
        if m.get("emitter") or m.get("no_haze") or m.get("hazed") or not m.use_nodes:
            continue
        haze_wrap(m, time)
        m["hazed"] = True


# ---------------------------------------------------------------- ground
def asphalt(name, base=(0.082, 0.083, 0.084), wet=1.0, patches=True):
    """A town street along a ribbon's UV (u along, v across, metres): stones in the binder, a polished track in each
    lane, sealed cracks, old square patches, and the wet: a sheen, and shallow puddles that mirror the lamps."""
    m, nt, b = _new(name)
    uv = _uv(nt)
    u, v, _ = _xyz(nt, uv)
    o = _world(nt)
    cs = _n(nt, "ShaderNodeSeparateColor")
    _link(nt, _voronoi(nt, o, 95.0, out="Color"), cs.inputs[0])
    stone = cs.outputs[0]
    fine = _noise(nt, o, 260.0, 3.0, 0.7)
    col = _mix(nt, _math(nt, "POWER", stone, 1.8), tuple(c * 0.55 for c in base), tuple(c * 2.3 for c in base))
    blot = _maprange(nt, _noise(nt, o, 0.35, 5.0, 0.62), 0.35, 0.65, 0.0, 1.0)
    col = _mix(nt, _math(nt, "MULTIPLY", blot, 0.55), col, tuple(c * 1.35 for c in base))
    av = _math(nt, "ABSOLUTE", v)
    track = 0.0
    for c in (0.95, 2.55):
        t = _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", av, c)), 0.0, 0.5, 1.0, 0.0, smooth=True)
        track = t if track == 0.0 else _math(nt, "MAXIMUM", track, t)
    col = _mix(nt, _math(nt, "MULTIPLY", track, 0.4), col, tuple(c * 0.6 for c in base))
    if patches:
        # utility patches: newer, darker rectangles with a tar edge
        bx = _n(nt, "ShaderNodeCombineXYZ")
        _link(nt, _math(nt, "DIVIDE", u, 7.3), bx.inputs[0])
        _link(nt, _math(nt, "DIVIDE", v, 2.1), bx.inputs[1])
        vo = _n(nt, "ShaderNodeTexVoronoi")
        vo.distance, vo.feature = "CHEBYCHEV", "F1"
        vo.inputs["Scale"].default_value = 1.0
        _link(nt, bx.outputs[0], vo.inputs["Vector"])
        pd = vo.outputs["Distance"]
        pc = _n(nt, "ShaderNodeSeparateColor")
        _link(nt, vo.outputs["Color"], pc.inputs[0])
        on = _maprange(nt, pc.outputs[1], 0.72, 0.74, 0.0, 1.0)
        inside = _math(nt, "MULTIPLY", _maprange(nt, pd, 0.235, 0.240, 1.0, 0.0), on)
        edge = _math(nt, "MULTIPLY", _band(nt, pd, 0.243, 0.006, 0.004), on)
        col = _mix(nt, _math(nt, "MULTIPLY", inside, 0.55), col, tuple(c * 0.5 for c in base))
        col = _mix(nt, _math(nt, "MULTIPLY", edge, 0.8), col, (0.014, 0.014, 0.015))
    warp = _n(nt, "ShaderNodeVectorMath", operation="ADD")
    _link(nt, o, warp.inputs[0])
    wn = _n(nt, "ShaderNodeTexNoise")
    wn.inputs["Scale"].default_value = 1.3
    wn.inputs["Detail"].default_value = 5.0
    _link(nt, o, wn.inputs["Vector"])
    sc = _n(nt, "ShaderNodeVectorMath", operation="SCALE")
    sc.inputs["Scale"].default_value = 0.8
    _link(nt, wn.outputs["Color"], sc.inputs[0])
    _link(nt, sc.outputs[0], warp.inputs[1])
    edge_d = _voronoi(nt, warp.outputs[0], 0.42, out="Distance", feature="DISTANCE_TO_EDGE")
    mask = _maprange(nt, _noise(nt, o, 0.22, 3.0, 0.6), 0.44, 0.56, 0.0, 1.0)
    crack = _math(nt, "MULTIPLY", _maprange(nt, edge_d, 0.004, 0.017, 1.0, 0.0), mask)
    col = _mix(nt, _math(nt, "MULTIPLY", crack, 0.9), col, (0.012, 0.012, 0.013))
    pud = _maprange(nt, _noise(nt, o, 0.33, 5.0, 0.6), 0.545, 0.60, 0.0, 1.0)
    pud = _math(nt, "MAXIMUM", pud, _math(nt, "MULTIPLY", track, _maprange(nt, _noise(nt, o, 0.8, 4.0, 0.6), 0.55, 0.64, 0.0, 0.85)))
    pud = _math(nt, "MULTIPLY", pud, wet)
    col = _mix(nt, _math(nt, "MULTIPLY", pud, 0.55), col, tuple(c * 0.45 for c in base))
    _link(nt, col, b.inputs["Base Color"])
    rough = _maprange(nt, _noise(nt, o, 2.4, 4.0, 0.65), 0.3, 0.7, 0.26 if wet > 0.5 else 0.55, 0.52 if wet > 0.5 else 0.8)
    _link(nt, _mix(nt, pud, rough, 0.05), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.5
    h = _math(nt, "ADD", _math(nt, "ADD", stone, _math(nt, "MULTIPLY", fine, 0.5)), _math(nt, "MULTIPLY", crack, -2.0))
    _bump(nt, b, _math(nt, "MULTIPLY", h, _math(nt, "SUBTRACT", 1.0, _math(nt, "MULTIPLY", pud, 0.97))), 0.45, 0.006)
    return m


def slab(name="slab concrete", base=(0.300, 0.300, 0.292), wet=0.45, stains=(), tracks=()):
    """Poured concrete outdoors, seen close: a slow cure blotch, each slab a tone of its own, broom lines, sand grains
    and pits, hairline cracks, grime in the low spots, damp that darkens and shines. stains: (x, y, r, strength) oil
    drips; tracks: x of tyre paths."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.9, 6.0, 0.65), 0.28, 0.72, 0.0, 1.0),
               tuple(c * 0.70 for c in base), tuple(c * 1.16 for c in base))
    col = _mix(nt, _maprange(nt, tone(nt), 0.0, 1.0, 0.0, 0.42), col, tuple(c * 0.62 for c in base))
    cs = _n(nt, "ShaderNodeSeparateColor")
    _link(nt, _voronoi(nt, o, 210.0, out="Color"), cs.inputs[0])
    col = _mix(nt, _maprange(nt, cs.outputs[0], 0.72, 1.0, 0.0, 0.5), col, tuple(c * 0.42 for c in base))
    col = _mix(nt, _maprange(nt, cs.outputs[1], 0.8, 1.0, 0.0, 0.4), col, tuple(min(1, c * 1.7) for c in base))
    grime = _maprange(nt, _noise(nt, o, 2.7, 6.0, 0.7), 0.5, 0.72, 0.0, 0.62)
    col = _mix(nt, grime, col, tuple(c * 0.40 for c in base))
    for tx in tracks:
        t = _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", x, tx)), 0.0, 0.24, 1.0, 0.0, smooth=True)
        t = _math(nt, "MULTIPLY", t, _maprange(nt, _noise(nt, o, 1.7, 4.0, 0.6), 0.35, 0.65, 0.05, 0.42))
        col = _mix(nt, t, col, tuple(c * 0.38 for c in base))
    wob = _noise(nt, o, 5.0, 4.0, 0.6)
    for sx, sy, r, k in stains:
        dx, dy = _math(nt, "SUBTRACT", x, sx), _math(nt, "SUBTRACT", y, sy)
        dd = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", dx, dx), _math(nt, "MULTIPLY", dy, dy)))
        dd = _math(nt, "ADD", dd, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", wob, 0.5), r * 1.5))
        col = _mix(nt, _maprange(nt, dd, r * 0.35, r, k, 0.0, smooth=True), col, (0.022, 0.022, 0.023))
    warp = _n(nt, "ShaderNodeVectorMath", operation="ADD")
    _link(nt, o, warp.inputs[0])
    wn = _n(nt, "ShaderNodeTexNoise")
    wn.inputs["Scale"].default_value = 2.2
    wn.inputs["Detail"].default_value = 6.0
    _link(nt, o, wn.inputs["Vector"])
    sc = _n(nt, "ShaderNodeVectorMath", operation="SCALE")
    sc.inputs["Scale"].default_value = 0.5
    _link(nt, wn.outputs["Color"], sc.inputs[0])
    _link(nt, sc.outputs[0], warp.inputs[1])
    crack = _math(nt, "MULTIPLY", _maprange(nt, _voronoi(nt, warp.outputs[0], 0.36, feature="DISTANCE_TO_EDGE"), 0.0, 0.0042, 1.0, 0.0),
                  _maprange(nt, _noise(nt, o, 0.27, 2.0, 0.5), 0.5, 0.54, 0.0, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", crack, 0.85), col, (0.02, 0.02, 0.02))
    damp = _math(nt, "MULTIPLY", _maprange(nt, _noise(nt, o, 0.55, 5.0, 0.62), 0.42, 0.62, 0.0, 1.0), wet)
    col = _mix(nt, _math(nt, "MULTIPLY", damp, 0.5), col, tuple(c * 0.42 for c in base))
    _link(nt, col, b.inputs["Base Color"])
    dry = _maprange(nt, _noise(nt, o, 9.0, 3.0, 0.6), 0.3, 0.7, 0.70, 0.90)
    _link(nt, _mix(nt, damp, dry, 0.30), b.inputs["Roughness"])
    broom = _noise(nt, o, 1.0, 3.0, 0.6, mapping=(1.5, 260.0, 1.0))
    pits = _maprange(nt, _voronoi(nt, o, 75.0), 0.0, 0.16, -1.0, 0.0)
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", broom, 0.9), _math(nt, "ADD", _math(nt, "MULTIPLY", pits, 0.8), _math(nt, "MULTIPLY", cs.outputs[0], 0.25)))
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", crack, -3.0))
    _bump(nt, b, h, 0.42, 0.0032)
    return m


def soil(name="lawn soil", a=(0.030, 0.034, 0.024), c=(0.062, 0.070, 0.045)):
    """What shows between the blades: thatch and damp earth; from a distance, a mown lawn's tone."""
    m, nt, b = _new(name)
    o = _world(nt)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.5, 5.0, 0.6), 0.3, 0.7, 0.0, 1.0), a, c)
    f = _noise(nt, o, 45.0, 6.0, 0.72)
    col = _mix(nt, _maprange(nt, f, 0.4, 0.75, 0.0, 0.7), col, tuple(v * 1.9 for v in c))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.92
    b.inputs["Specular IOR Level"].default_value = 0.2
    _bump(nt, b, f, 0.8, 0.02)
    return m


def mulch(name="bark mulch"):
    m, nt, b = _new(name)
    o = _world(nt)
    cs = _n(nt, "ShaderNodeSeparateColor")
    _link(nt, _voronoi(nt, o, 38.0, out="Color"), cs.inputs[0])
    col = _mix(nt, cs.outputs[0], (0.018, 0.016, 0.014), (0.075, 0.066, 0.056))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    _bump(nt, b, _math(nt, "ADD", cs.outputs[1], _noise(nt, o, 90.0, 3.0, 0.6)), 0.9, 0.025)
    return m


def foliage(name, a, c, spec=0.35, rough=0.55, trans=0.3, back=0.75):
    """Leaves, needles, blades: a tone per leaf between a and c, a wet sheen, light passing through from behind."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    col = _mix(nt, tone(nt), a, c)
    rt = _n(nt, "ShaderNodeAttribute")
    rt.attribute_name = "root"
    col = _mix(nt, _maprange(nt, rt.outputs["Fac"], 0.0, 1.0, 0.0, 0.75), col, tuple(v * 0.25 for v in a))
    col = _mix(nt, _maprange(nt, _obj_random(nt), 0.0, 1.0, 0.0, 0.35), col, tuple(v * 0.6 for v in a))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    tl = _n(nt, "ShaderNodeBsdfTranslucent")
    k = _n(nt, "ShaderNodeVectorMath", operation="SCALE")
    k.inputs["Scale"].default_value = back
    _link(nt, col, k.inputs[0])
    _link(nt, k.outputs[0], tl.inputs["Color"])
    mx = _n(nt, "ShaderNodeMixShader")
    mx.inputs[0].default_value = trans
    _link(nt, b.outputs[0], mx.inputs[1])
    _link(nt, tl.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


# ---------------------------------------------------------------- the house's parts
def painted_boards(name, paint, axis="x", rough=(0.52, 0.72), dirt_z=(0.5, 1.5), cvar=0.16):
    """Painted boards built as geometry: a tone per board, grain along `axis` under the paint, chalk, dirt at the foot."""
    m, nt, b = _new(name)
    o = _world(nt)
    z = _xyz(nt, o)[2]
    col = _mix(nt, tone(nt), tuple(c * (1 - cvar) for c in paint), tuple(min(1, c * (1 + cvar * 0.6)) for c in paint))
    ch = _maprange(nt, _noise(nt, o, 1.1, 5.0, 0.65), 0.35, 0.7, 0.0, 0.35)
    col = _mix(nt, ch, col, tuple(c * 0.72 for c in paint))
    mp = {"x": (0.05, 1.0, 1.0), "y": (1.0, 0.05, 1.0), "z": (1.0, 1.0, 0.05)}[axis]
    gr = _noise(nt, o, 42.0, 6.0, 0.62, mapping=mp)
    col = _mix(nt, _maprange(nt, gr, 0.56, 0.74, 0.0, 0.30), col, tuple(c * 0.55 for c in paint))
    dirt = _math(nt, "MULTIPLY", _maprange(nt, z, dirt_z[0], dirt_z[1], 1.0, 0.0, smooth=True),
                 _maprange(nt, _noise(nt, o, 3.0, 5.0, 0.68), 0.3, 0.7, 0.1, 0.8))
    col = _mix(nt, dirt, col, tuple(c * 0.42 for c in paint))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 7.0, 3.0, 0.6), 0.3, 0.7, *rough), b.inputs["Roughness"])
    _bump(nt, b, gr, 0.30, 0.0022)
    return m


def shingle_tabs(name="shingle tabs", a=(0.028, 0.030, 0.034), c=(0.086, 0.089, 0.096)):
    """Laminated shingles built as geometry: a tone per tab, mineral granules, a few damp streaks down the slope."""
    m, nt, b = _new(name)
    o = _world(nt)
    col = _mix(nt, _math(nt, "POWER", tone(nt), 1.2), a, c)
    g = _noise(nt, o, 420.0, 2.0, 0.7)
    col = _mix(nt, _maprange(nt, g, 0.52, 0.7, 0.0, 0.6), col, tuple(v * 1.9 for v in c))
    st = _maprange(nt, _noise(nt, o, 1.6, 4.0, 0.6, mapping=(3.0, 0.3, 0.3)), 0.5, 0.72, 0.0, 0.5)
    col = _mix(nt, st, col, tuple(v * 0.7 for v in a))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, g, 0.3, 0.7, 0.58, 0.85), b.inputs["Roughness"])
    _bump(nt, b, g, 0.5, 0.0025)
    return m


def brick(name="brick", a=(0.058, 0.044, 0.040), c=(0.205, 0.150, 0.128), pale=(0.30, 0.27, 0.25)):
    """Wire-cut facing bricks built as geometry: a tone per brick (some burnt dark, a few pale), drag marks and pits."""
    m, nt, b = _new(name)
    o = _world(nt)
    t = tone(nt)
    col = _mix(nt, _maprange(nt, t, 0.05, 0.85, 0.0, 1.0), a, c)
    col = _mix(nt, _maprange(nt, t, 0.90, 0.95, 0.0, 0.6), col, pale)
    sp = _noise(nt, o, 26.0, 6.0, 0.7)
    col = _mix(nt, _maprange(nt, sp, 0.45, 0.72, 0.0, 0.65), col, tuple(v * 0.8 for v in a))
    lime = _maprange(nt, _noise(nt, o, 6.0, 5.0, 0.7), 0.58, 0.76, 0.0, 0.35)
    col = _mix(nt, lime, col, pale)
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, sp, 0.3, 0.7, 0.68, 0.92), b.inputs["Roughness"])
    pits = _maprange(nt, _voronoi(nt, o, 120.0), 0.0, 0.2, -1.0, 0.0)
    _bump(nt, b, _math(nt, "ADD", _math(nt, "MULTIPLY", sp, 1.2), pits), 0.6, 0.0045)
    return m


def mortar(name="mortar", rgb=(0.225, 0.218, 0.208)):
    m, nt, b = _new(name)
    o = _world(nt)
    n = _noise(nt, o, 9.0, 6.0, 0.7)
    col = _mix(nt, _maprange(nt, n, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.55 for c in rgb), rgb)
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.94
    _bump(nt, b, _noise(nt, o, 180.0, 4.0, 0.7), 0.7, 0.003)
    return m


def cloth(name, rgb, weave=0.0011, rough=0.86, sheen=0.25, twill=True, var=0.22):
    """Woven cotton on a mesh's UV (metres on the pattern piece): a diagonal twill, a slow wear in the tone, a fuzz."""
    m, nt, b = _new(name)
    uv = _uv(nt)
    u, v, _ = _xyz(nt, uv)
    d = _math(nt, "ADD", u, v) if twill else u
    tw = _math(nt, "SINE", _math(nt, "MULTIPLY", d, 2 * math.pi / weave / 1.5))
    wear = _noise(nt, uv, 9.0, 6.0, 0.7)
    col = _mix(nt, _maprange(nt, wear, 0.3, 0.72, 0.0, 1.0), tuple(c * (1 - var) for c in rgb), tuple(c * (1 + var * 2.0) for c in rgb))
    fuzz = _noise(nt, uv, 900.0, 2.0, 0.7)
    col = _mix(nt, _maprange(nt, fuzz, 0.5, 0.75, 0.0, 0.35), col, tuple(c * 2.0 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.25
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Sheen Roughness"].default_value = 0.45
    _bump(nt, b, _math(nt, "ADD", _math(nt, "MULTIPLY", tw, 0.35), fuzz), 0.35, 0.0009)
    return m


def knit(name, rgb, rib=0.0052):
    """Ribbed knit for cuffs and hem on the UV (u across the ribs)."""
    m, nt, b = _new(name)
    u, v, _ = _xyz(nt, _uv(nt))
    r = _math(nt, "SINE", _math(nt, "MULTIPLY", u, 2 * math.pi / rib))
    col = _mix(nt, _maprange(nt, r, -1.0, 1.0, 0.0, 1.0), tuple(c * 0.35 for c in rgb), tuple(c * 1.25 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.92
    b.inputs["Specular IOR Level"].default_value = 0.2
    _bump(nt, b, r, 0.8, 0.0016)
    return m


# ---------------------------------------------------------------- the vigil
def jar_glass(name="jar glass", tint=(0.93, 0.95, 0.95)):
    """Thin jar glass: clear, with a rim that catches light and a stronger mirror toward its edges."""
    m = window_glass(name, tint=tint, rough=0.03)
    m["no_haze"] = True
    return m


def wax(name="candle wax", rgb=(0.72, 0.70, 0.67), glow=0.0):
    m, nt, b = _new(name)
    o = _world(nt)
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Subsurface Weight"].default_value = 0.6
    b.inputs["Subsurface Radius"].default_value = (0.014, 0.011, 0.009)
    b.inputs["Subsurface Scale"].default_value = 1.0
    _bump(nt, b, _noise(nt, o, 60.0, 3.0, 0.6), 0.15, 0.002)
    return m


FLAME = (1.0, 0.905, 0.775)          # pale, near white: never the signal's amber


def flame(name="flame", strength=26.0):
    """A small candle flame: near white at its heart, thin and dimmer at the foot and the tip (object z 0..1)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    z = _xyz(nt, _n(nt, "ShaderNodeTexCoord").outputs["Generated"])[2]
    up = _maprange(nt, z, 0.02, 0.34, 0.10, 1.0, smooth=True)
    dn = _maprange(nt, z, 0.62, 1.0, 1.0, 0.45, smooth=True)
    lw = _n(nt, "ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    core = _maprange(nt, lw.outputs["Facing"], 0.0, 0.9, 1.0, 0.35)
    em = _n(nt, "ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.93, 0.83, 1.0)
    _link(nt, _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", up, dn), core), strength), em.inputs["Strength"])
    tr = _n(nt, "ShaderNodeBsdfTransparent")
    mx = _n(nt, "ShaderNodeMixShader")
    _link(nt, _maprange(nt, lw.outputs["Facing"], 0.35, 1.0, 1.0, 0.15), mx.inputs[0])
    _link(nt, tr.outputs[0], mx.inputs[1])
    _link(nt, em.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    m["emitter"] = True
    return m


# ---------------------------------------------------------------- the range and the town from the air
def range_rock(name="canyon range"):
    """The range behind the town: grass and sage low on the slopes, dark timber in the draws and on the shaded faces,
    pale rock where it is steep, the last snow in the high gullies."""
    m, nt, b = _new(name)
    o = _world(nt)
    geo = _n(nt, "ShaderNodeNewGeometry")
    nx, ny, nz = _xyz(nt, geo.outputs["True Normal"])
    x, y, z = _xyz(nt, o)
    at = _n(nt, "ShaderNodeAttribute")
    at.attribute_name = "hollow"                 # >0 in gullies, <0 on ribs
    hol = at.outputs["Fac"]
    big = _noise(nt, o, 0.004, 7.0, 0.62)
    det = _noise(nt, o, 0.03, 8.0, 0.68)
    col = _mix(nt, _maprange(nt, big, 0.32, 0.68, 0.0, 1.0), (0.066, 0.070, 0.058), (0.150, 0.146, 0.124))
    col = _mix(nt, _maprange(nt, det, 0.42, 0.62, 0.0, 0.55), col, (0.050, 0.054, 0.046))
    rock = _math(nt, "MULTIPLY", _maprange(nt, nz, 0.62, 0.80, 1.0, 0.0), _maprange(nt, det, 0.35, 0.6, 0.35, 1.0))
    col = _mix(nt, rock, col, (0.205, 0.200, 0.190))
    tim = _math(nt, "ADD", _maprange(nt, hol, -0.1, 0.55, 0.0, 0.75), _maprange(nt, _noise(nt, o, 0.0065, 7.0, 0.7), 0.44, 0.60, -0.35, 0.75))
    tim = _math(nt, "ADD", tim, _maprange(nt, ny, -0.35, 0.35, -0.25, 0.35))
    trees = _maprange(nt, _voronoi(nt, o, 0.16), 0.15, 0.75, 1.0, 0.25)
    tim = _math(nt, "MULTIPLY", _maprange(nt, tim, 0.30, 0.55, 0.0, 1.0), _math(nt, "MULTIPLY", trees, _maprange(nt, z, 25.0, 110.0, 0.0, 1.0)), clamp=True)
    col = _mix(nt, _math(nt, "MULTIPLY", tim, 0.92), col, (0.016, 0.021, 0.020))
    snow = _math(nt, "ADD", _maprange(nt, z, 640.0, 1050.0, -0.45, 0.75), _maprange(nt, hol, 0.0, 0.7, 0.0, 0.7))
    snow = _maprange(nt, _math(nt, "ADD", snow, _maprange(nt, det, 0.3, 0.7, -0.22, 0.22)), 0.50, 0.62, 0.0, 1.0)
    col = _mix(nt, snow, col, (0.62, 0.64, 0.68))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    b.inputs["Specular IOR Level"].default_value = 0.15
    _bump(nt, b, _math(nt, "ADD", _noise(nt, o, 0.05, 8.0, 0.68), _math(nt, "MULTIPLY", trees, _math(nt, "MULTIPLY", tim, 0.7))), 0.75, 7.0)
    return m


def field(name="town ground"):
    """The town's floor seen from the air or far down the street: yards, dry lots, worn dirt, pasture past the last
    houses."""
    m, nt, b = _new(name)
    o = _world(nt)
    a = _maprange(nt, _noise(nt, o, 0.021, 6.0, 0.62), 0.32, 0.68, 0.0, 1.0)
    col = _mix(nt, a, (0.040, 0.050, 0.032), (0.105, 0.104, 0.080))
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.18, 6.0, 0.7), 0.42, 0.66, 0.0, 0.75), col, (0.058, 0.066, 0.042))
    f = _noise(nt, o, 2.6, 6.0, 0.72)
    col = _mix(nt, _maprange(nt, f, 0.45, 0.75, 0.0, 0.55), col, (0.135, 0.130, 0.104))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.93
    b.inputs["Specular IOR Level"].default_value = 0.2
    _bump(nt, b, f, 0.6, 0.12)
    return m


