"""Materials for lake_town (Cycles, Principled BSDF). Patterns run in world space (or along a road's UV, in metres), so
repeated parts never repeat a stain; parts built in lake_town_geo carry a "tone" per part (0..1) that their materials
read. Node helpers follow house_exterior_mats / the last film's prison_exterior_mats (copied, not imported).

The sky is one node group per TIME (night | dawn): the world draws it, and every surface's aerial haze fades toward the
same sky colour along the camera ray, with a denser layer near the ground, so far trees and the range sink into it.
The set is in full colour (the author, 22 Dec 2026): every painted surface takes its colour from PAL, in sRGB hex.
Practical lamps, lit windows and candles are pale gold; a deep orange-amber (1.0, 0.30, 0.03) belongs to the film's
signal alone and is used nowhere here.
"""
import math

import bpy  # noqa: F401

M = {}
SKY = {}           # "group": the sky node group for this TIME

def lin(h):
    """sRGB hex -> linear RGB."""
    v = [int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v)


GOLD = (1.0, 0.74, 0.44)         # every practical lamp: pale gold, never the signal's orange
STREET = (1.0, 0.78, 0.50)       # the street lamps, a little paler
PORCH = GOLD                     # the porch lamp
ROOM = (1.0, 0.72, 0.42)         # a lit room behind curtains
FLAME = (1.0, 0.68, 0.36)        # a candle's light on what is round it
MOON = (0.72, 0.82, 1.0)         # moonlight: the blue of the night is in the sky's light, so paint keeps its hue
SUNRISE = (1.0, 0.77, 0.58)      # the first sun

# the set's colours (sRGB): design/COLOR_V2.md, "Family street and porch", "Town at dawn", "Vigil"
PAL = dict(
    # the family house: butter-yellow clapboard, cream trim, a teal door, red-brown shingles
    siding="#E9CF93", trim="#F2E8D2", ceiling="#A7CBD2", floor="#7D5743", door="#178088", gdoor="#EFE3C8", swing="#8E6A4B",
    roof_dark="#3A2321", roof_light="#8C5446", brick_dark="#55261F", brick="#B65A44", brick_pale="#C98F74", mortar="#A09281",
    pot="#2F6E9E", curtain="#F5E9D2", curtain_dark="#7E6A84", room="#EBD5AE", mat="#7D6242",
    # the neighbours: barn red, sage, pale blue, cream (and a second paint for each design)
    n0="#B24A3E", n1="#8FA581", n2="#9DBDD3", n3="#EBDDBB", n0b="#5F7C9C", n1b="#C98F87", n2b="#E0C98C", n3b="#7C9A93",
    nroof0="#4C5668", nroof1="#7B4A3C", nroof2="#6A5347", nroof3="#6C7C66", nroof0b="#8A5546", nroof1b="#54687C", nroof2b="#93604A", nroof3b="#5A5560",
    ntrim="#F1E8D5", ndoor0="#E6D9BC", ndoor1="#23545F", ndoor2="#7C2F3A", nbrick="#A55E47", fence="#8C684A",
    # ground: asphalt is blue-black, concrete is ochre-grey
    asphalt="#3F4654", walk="#B9AA8E", drive="#BFAF91", kerb="#ADA088", foundation="#93876F", cap="#C6B493",
    lawn_dark="#215A22", lawn_light="#7DB043", dry_dark="#75662F", dry_light="#CBB568", soil_dark="#2A3F1B", soil_light="#4C7029",
    # planting
    leaf_dark="#1F4F22", leaf_light="#6FA23B", leaf_dark2="#3E5A1C", leaf_light2="#9CB044", shrub_dark="#184A28", shrub_light="#5A9A48",
    needle_dark="#123F37", needle_light="#3F8070", bloom_a="#D13F80", bloom_b="#F9A9C8", bloom_w="#EFE6EE", bloom_wb="#FFFBF4",
    bloom_h="#6F74C9", bloom_hb="#C2B7EE", bark="#65503E", pole="#6E543D", pole_light="#97795A",
    # vehicles: dark green, red-brown, silver-blue, sand
    car_a="#1E4D38", car_b="#6B2C20", car_c="#8AA4BA", car_d="#CDBF9F", suv="#1B3157", tail="#7A1418",
    # the jacket: denim blue, tan lining
    jacket="#3A6296", lining="#C49D6E", rib="#24406A",
    # the vigil
    white_a="#EDE6DC", white_b="#FFFCF4", pink_a="#E0528C", pink_b="#FBB9CF", magenta_a="#A8145F", magenta_b="#E24A9B", yellow_a="#E9BE2C", yellow_b="#FBE78B",
    purple_a="#4E2C97", purple_b="#A07FE0", eye="#D9A928", stem_dark="#265C28", stem_light="#74AC48", wax="#F1E3C6",
    paper="#EBDDBF", ribbon0="#E4A6BE", ribbon1="#A9B6E6",
    # the range, the river, and the town from the air
    sage_dark="#5E6B3E", sage_light="#A99A66", scrub="#47582F", rock="#A97F78", timber="#1C4032", snow="#F3EEF4",
    lot_dry="#AFA05C", lot_green="#4B8433", lot_mid="#7E9448", dirt="#B0916A", lot_dark="#2C5A26", gravel="#A99A84",
)


def P(k):
    return lin(PAL[k])


def dim(c, f):
    return tuple(min(1.0, v * f) for v in c)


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


def tone(nt):
    """The part's own tone (0..1), written by lake_town_geo."""
    at = _n(nt, "ShaderNodeAttribute")
    at.attribute_name = "tone"
    return at.outputs["Fac"]


def _obj_random(nt):
    return _n(nt, "ShaderNodeObjectInfo").outputs["Random"]


# ---------------------------------------------------------------- the sky (a node group per TIME)
SKYS = {
    # a clear night with the moon up: violet-blue overhead, bluer and lighter low down, so roofs stand dark on it
    "night": dict(zenith=(0.020, 0.0175, 0.080), mid=(0.042, 0.043, 0.170), horizon=(0.092, 0.106, 0.290), top=0.80, glow_az=-62.0,
                  glow=(0.045, 0.045, 0.100), glow_w=80.0, glow_h=0.45, cloud=(0.085, 0.085, 0.215), cloud_k=0.35, fill=(0.034, 0.044, 0.095)),
    # first sun: peach low down all the way round, then rose, then a clear pale blue; what it gives to the shade is blue
    "dawn": dict(zenith=(0.115, 0.310, 1.100), mid=(0.250, 0.550, 1.400), horizon=(2.700, 1.000, 0.390), top=0.33, glow_az=125.0,
                 glow=(0.600, 0.350, 0.060), glow_w=120.0, glow_h=0.35, cloud=(3.200, 1.150, 0.560), cloud_k=0.70, fill=(0.220, 0.280, 0.450), diffuse=0.10),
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
    col = _mix(nt, _maprange(nt, dzc, s["top"] * 0.30, s["top"], 1.0, 0.0, smooth=True), s["zenith"], s["mid"])
    col = _mix(nt, _math(nt, "POWER", _maprange(nt, dzc, 0.0, s["top"] * 0.62, 1.0, 0.0), 1.5), col, s["horizon"])
    # long thin high cloud, low in the sky only (higher up the sky stays plain: it carries the film's words)
    st = _noise(nt, d, 2.3, 6.0, 0.58, mapping=(1.0, 1.0, 9.0))
    st = _math(nt, "MULTIPLY", _maprange(nt, st, 0.50, 0.72, 0.0, s["cloud_k"], smooth=True),
               _math(nt, "MULTIPLY", _maprange(nt, dzc, 0.02, 0.10, 0.0, 1.0, smooth=True), _maprange(nt, dzc, 0.16, 0.42, 1.0, 0.0, smooth=True)))
    col = _mix(nt, st, col, s["cloud"])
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
    sky = _sky_node(nt, tc.outputs["Generated"])
    bg.inputs["Strength"].default_value = 1.0
    if time == "night":
        # stars: few, small, most of them faint, fading out toward the horizon; seen, never a light
        gen = _n(nt, "ShaderNodeVectorMath", operation="NORMALIZE")
        _link(nt, tc.outputs["Generated"], gen.inputs[0])
        sky_ = sky
        for scale, size, keep, k in ((46.0, 0.050, 0.66, 1.0), (90.0, 0.070, 0.80, 0.42)):
            vo = _n(nt, "ShaderNodeTexVoronoi")
            vo.inputs["Scale"].default_value = scale
            _link(nt, gen.outputs[0], vo.inputs["Vector"])
            cs = _n(nt, "ShaderNodeSeparateColor")
            _link(nt, vo.outputs["Color"], cs.inputs[0])
            on = _maprange(nt, cs.outputs[0], keep, 1.0, 0.0, 1.0)
            pt = _maprange(nt, vo.outputs["Distance"], size * 0.35, size, 1.0, 0.0, smooth=True)
            up = _maprange(nt, _xyz(nt, gen.outputs[0])[2], 0.12, 0.45, 0.0, 1.0, smooth=True)
            f = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", _math(nt, "POWER", on, 2.2), pt), _math(nt, "MULTIPLY", up, k))
            f = _math(nt, "MULTIPLY", f, _n(nt, "ShaderNodeLightPath").outputs["Is Camera Ray"])
            sky_ = _mix(nt, f, sky_, _mix(nt, cs.outputs[1], (0.55, 0.68, 1.0), (1.0, 0.86, 0.72)))
        sky = sky_
    if "diffuse" in SKYS[time]:                                    # bounced light sees little of the painted sky itself
        k = _mixf(nt, _n(nt, "ShaderNodeLightPath").outputs["Is Diffuse Ray"], 1.0, SKYS[time]["diffuse"])
        dm = _n(nt, "ShaderNodeVectorMath", operation="SCALE")
        _link(nt, sky, dm.inputs[0])
        _link(nt, k, dm.inputs["Scale"])
        sky = dm.outputs[0]
    # what the sky gives to the shade: a blue fill on top of what is seen, for bounced light only
    lift = _n(nt, "ShaderNodeMix", data_type="RGBA", blend_type="ADD")
    _link(nt, _n(nt, "ShaderNodeLightPath").outputs["Is Diffuse Ray"], [i for i in lift.inputs if i.name == "Factor" and i.type == "VALUE"][0])
    _link(nt, sky, [i for i in lift.inputs if i.name == "A" and i.type == "RGBA"][0])
    [i for i in lift.inputs if i.name == "B" and i.type == "RGBA"][0].default_value = (*SKYS[time]["fill"], 1.0)
    sky = [o for o in lift.outputs if o.type == "RGBA"][0]
    _link(nt, sky, bg.inputs["Color"])
    _link(nt, bg.outputs[0], out.inputs["Surface"])


# ---------------------------------------------------------------- aerial haze toward the sky colour
# k: the most it may cover; dd: the even haze's length (m); rho, H: the ground layer's density (1/m) and height (m)
HAZE = {"night": dict(k=0.74, d0=18.0, dd=6500.0, rho=1 / 420.0, H=9.0, tint=(0.62, 0.64, 0.86)),
        "dawn": dict(k=0.90, d0=60.0, dd=9000.0, rho=1 / 1500.0, H=38.0, tint=(0.20, 0.46, 1.30))}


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
    tn = _n(nt, "ShaderNodeVectorMath", operation="MULTIPLY")        # distance is bluer and more violet than the sky over it
    tn.inputs[1].default_value = h["tint"]
    _link(nt, fog, tn.inputs[0])
    _link(nt, tn.outputs[0], em.inputs["Color"])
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
def asphalt(name, base=P("asphalt"), wet=1.0, patches=True):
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


def slab(name="slab concrete", base=P("walk"), wet=0.45, stains=(), tracks=()):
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


def soil(name="lawn soil", a=P("soil_dark"), c=P("soil_light")):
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
    col = _mix(nt, cs.outputs[0], (0.026, 0.015, 0.010), (0.120, 0.072, 0.045))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    _bump(nt, b, _math(nt, "ADD", cs.outputs[1], _noise(nt, o, 90.0, 3.0, 0.6)), 0.9, 0.025)
    return m


def foliage(name, a, c, spec=0.35, rough=0.55, trans=0.3, back=0.75, a2=None, c2=None):
    """Leaves, needles, blades: a tone per leaf between a and c, a wet sheen, light passing through from behind."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    col = _mix(nt, tone(nt), a, c)
    if a2 is not None:                                             # some plants lean to a second hue
        col = _mix(nt, _maprange(nt, _obj_random(nt), 0.35, 0.95, 0.0, 1.0), col, _mix(nt, tone(nt), a2, c2))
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


def shingle_tabs(name="shingle tabs", a=P("roof_dark"), c=P("roof_light")):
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


def brick(name="brick", a=P("brick_dark"), c=P("brick"), pale=P("brick_pale")):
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


def mortar(name="mortar", rgb=P("mortar")):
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


def car_paint(name, rgb, spec):
    """Clear-coated paint with the body's panel gaps drawn from the car's own seam lines (object space, facing +x)."""
    m, nt, b = _new(name)
    x, y, z = _xyz(nt, _n(nt, "ShaderNodeTexCoord").outputs["Object"])
    ay = _math(nt, "ABSOLUTE", y)
    sm = spec["seams"]
    lines = []

    def band(c, at, half=0.0032):
        return _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", c, at)), half * 0.55, half, 1.0, 0.0)

    def between(c, a, d):
        return _math(nt, "MULTIPLY", _math(nt, "GREATER_THAN", c, min(a, d)), _math(nt, "LESS_THAN", c, max(a, d)))
    side = _math(nt, "GREATER_THAN", ay, spec["hw"] - 0.13)
    top = _math(nt, "LESS_THAN", ay, spec["hw"] - 0.11)
    for at, z0, z1 in sm["door"]:
        lines.append(_math(nt, "MULTIPLY", _math(nt, "MULTIPLY", band(x, at), between(z, z0, z1)), side))
    for at, x0, x1 in sm["side_h"]:
        lines.append(_math(nt, "MULTIPLY", _math(nt, "MULTIPLY", band(z, at), between(x, x0, x1)), side))
    for at, x0, x1 in sm["top_long"]:
        lines.append(_math(nt, "MULTIPLY", _math(nt, "MULTIPLY", band(ay, at), between(x, x0, x1)), 1.0))
    for at, yy in sm["top_across"]:
        lines.append(_math(nt, "MULTIPLY", band(x, at), _math(nt, "LESS_THAN", ay, yy)))
    L2 = spec["L"] / 2
    for at, sg in sm["face"]:
        lines.append(_math(nt, "MULTIPLY", band(z, at), _math(nt, "MULTIPLY", _math(nt, "GREATER_THAN", _math(nt, "MULTIPLY", x, float(sg)), L2 - 0.13), top)))
    s = lines[0]
    for l in lines[1:]:
        s = _math(nt, "MAXIMUM", s, l)
    o = _world(nt)
    col = _mix(nt, _maprange(nt, z, 0.35, 0.85, 0.45, 0.0), rgb, (0.060, 0.058, 0.054))          # road film low on it
    col = _mix(nt, _math(nt, "MULTIPLY", s, 0.95), col, (0.002, 0.002, 0.002))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, z, 0.35, 0.9, 0.55, 0.28), b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = 0.9
    _link(nt, _maprange(nt, _noise(nt, o, 3.0, 4.0, 0.6), 0.3, 0.7, 0.03, 0.12), b.inputs["Coat Roughness"])
    _bump(nt, b, _math(nt, "MULTIPLY", s, -1.0), 0.8, 0.004)
    return m


# ---------------------------------------------------------------- the vigil
def jar_glass(name="jar glass", tint=(0.93, 0.95, 0.95)):
    """Thin jar glass: clear, with a rim that catches light and a stronger mirror toward its edges."""
    m = window_glass(name, tint=tint, rough=0.03, face=0.035)
    m["no_haze"] = True
    return m


def wax(name="candle wax", rgb=P("wax"), glow=0.0):
    m, nt, b = _new(name)
    o = _world(nt)
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Subsurface Weight"].default_value = 0.6
    b.inputs["Subsurface Radius"].default_value = (0.014, 0.011, 0.009)
    b.inputs["Subsurface Scale"].default_value = 1.0
    _bump(nt, b, _noise(nt, o, 60.0, 3.0, 0.6), 0.15, 0.002)
    return m


def flame(name="flame", strength=17.0):
    """A small candle flame: gold, paler at its heart, thin and dimmer at the foot and tip (object z 0..1)."""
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
    _link(nt, _mix(nt, _maprange(nt, lw.outputs["Facing"], 0.05, 0.7, 1.0, 0.0), (1.0, 0.45, 0.095), (1.0, 0.60, 0.22)), em.inputs["Color"])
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
    col = _mix(nt, _maprange(nt, big, 0.32, 0.68, 0.0, 1.0), P("sage_dark"), P("sage_light"))
    col = _mix(nt, _maprange(nt, det, 0.42, 0.62, 0.0, 0.55), col, P("scrub"))
    rock = _math(nt, "MULTIPLY", _maprange(nt, nz, 0.62, 0.80, 1.0, 0.0), _maprange(nt, det, 0.35, 0.6, 0.35, 1.0))
    col = _mix(nt, rock, col, P("rock"))
    tim = _math(nt, "ADD", _maprange(nt, hol, -0.1, 0.55, 0.0, 0.75), _maprange(nt, _noise(nt, o, 0.0065, 7.0, 0.7), 0.44, 0.60, -0.35, 0.75))
    tim = _math(nt, "ADD", tim, _maprange(nt, ny, -0.35, 0.35, -0.25, 0.35))
    trees = _maprange(nt, _voronoi(nt, o, 0.16), 0.15, 0.75, 1.0, 0.25)
    tim = _math(nt, "MULTIPLY", _maprange(nt, tim, 0.30, 0.55, 0.0, 1.0), _math(nt, "MULTIPLY", trees, _maprange(nt, z, 25.0, 110.0, 0.0, 1.0)), clamp=True)
    col = _mix(nt, _math(nt, "MULTIPLY", tim, 0.92), col, P("timber"))
    snow = _math(nt, "ADD", _maprange(nt, z, 640.0, 1050.0, -0.45, 0.75), _maprange(nt, hol, 0.0, 0.7, 0.0, 0.7))
    snow = _maprange(nt, _math(nt, "ADD", snow, _maprange(nt, det, 0.3, 0.7, -0.22, 0.22)), 0.50, 0.62, 0.0, 1.0)
    col = _mix(nt, snow, col, P("snow"))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    b.inputs["Specular IOR Level"].default_value = 0.15
    _bump(nt, b, _math(nt, "ADD", _noise(nt, o, 0.05, 8.0, 0.68), _math(nt, "MULTIPLY", trees, _math(nt, "MULTIPLY", tim, 0.7))), 0.75, 7.0)
    return m


def lawn_far(name="lots from the air"):
    """Lawns seen from the air: a tone per lot (green, thin, dry), mower wander, bare patches, a darker foot by fences."""
    m, nt, b = _new(name)
    o = _world(nt)
    t = tone(nt)
    col = _mix(nt, _maprange(nt, t, 0.15, 0.85, 0.0, 1.0), P("lot_dry"), P("lot_green"))
    n1 = _noise(nt, o, 0.16, 5.0, 0.65)
    col = _mix(nt, _maprange(nt, n1, 0.38, 0.66, 0.0, 0.55), col, P("lot_mid"))
    n2 = _noise(nt, o, 1.3, 6.0, 0.72)
    col = _mix(nt, _maprange(nt, n2, 0.52, 0.74, 0.0, 0.65), col, P("dirt"))
    col = _mix(nt, _maprange(nt, _noise(nt, o, 9.0, 4.0, 0.7), 0.4, 0.7, 0.0, 0.4), col, P("lot_dark"))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.92
    b.inputs["Specular IOR Level"].default_value = 0.2
    _bump(nt, b, n2, 0.5, 0.05)
    return m


def field(name="town ground"):
    """The town's floor seen from the air or far down the street: yards, dry lots, worn dirt, pasture past the last
    houses."""
    m, nt, b = _new(name)
    o = _world(nt)
    a = _maprange(nt, _noise(nt, o, 0.021, 6.0, 0.62), 0.32, 0.68, 0.0, 1.0)
    col = _mix(nt, a, P("lot_dark"), P("lot_mid"))
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.18, 6.0, 0.7), 0.42, 0.66, 0.0, 0.75), col, P("lot_green"))
    f = _noise(nt, o, 2.6, 6.0, 0.72)
    col = _mix(nt, _maprange(nt, f, 0.45, 0.75, 0.0, 0.55), col, P("lot_dry"))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.93
    b.inputs["Specular IOR Level"].default_value = 0.2
    _bump(nt, b, f, 0.6, 0.12)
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


def pole_wood(name="pole wood"):
    """Old creosoted pole: dark grey-brown, long checks running up the pole."""
    m, nt, b = _new(name)
    o = _world(nt)
    cracks = _maprange(nt, _noise(nt, o, 18.0, 6.0, 0.65, mapping=(1.0, 1.0, 0.05)), 0.62, 0.7, 0.0, 1.0)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 2.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), P("pole"), P("pole_light"))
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


def curtain(name="sheer curtain", rgb=P("curtain"), lit=True):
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


def halo(name="halo", rgb=GOLD, strength=1.0, power=3.0):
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


def window_glass(name="window glass", tint=(0.9, 0.92, 0.93), rough=0.015, face=0.075):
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
    lw = _n(nt, "ShaderNodeLayerWeight")           # Schlick from the angle alone: a single pane has no inside
    lw.inputs["Blend"].default_value = 0.5
    k = _math(nt, "ADD", _math(nt, "MULTIPLY", _math(nt, "POWER", lw.outputs["Facing"], 5.0), 0.90), face)
    mx = _n(nt, "ShaderNodeMixShader")
    _link(nt, k, mx.inputs[0])
    _link(nt, tr.outputs[0], mx.inputs[1])
    _link(nt, gl.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def siding(name="lap siding", paint=(0.30, 0.31, 0.31), lap=0.15, axis="z", paint2=None):
    """Painted lap siding: a sawtooth lap and a dark shadow line every course, chalky paint whose tone drifts, dirt
    at the foot, a few vertical weather streaks. axis "v" gives board-and-batten (vertical battens every 0.4 m)."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    base = _mix(nt, _maprange(nt, _noise(nt, o, 0.7, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0),
                tuple(c * 0.86 for c in paint), tuple(c * 1.08 for c in paint))
    streak = _maprange(nt, _noise(nt, o, 3.0, 3.0, 0.6, mapping=(9.0, 9.0, 0.35)), 0.55, 0.75, 0.0, 0.3)
    col = _mix(nt, streak, base, tuple(c * 0.74 for c in paint))
    if paint2 is not None:                                         # half the houses of a design are painted another colour
        col = _mix(nt, _math(nt, "GREATER_THAN", _obj_random(nt), 0.5), col, _mix(nt, streak, paint2, tuple(c * 0.74 for c in paint2)))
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


# ---------------------------------------------------------------- all of them
def materials(time):
    M.clear()
    sky_group(time)
    night = time == "night"
    wet = 1.0 if night else 0.55
    M["asphalt"] = asphalt("asphalt street", wet=wet)
    M["asphalt_far"] = asphalt("asphalt far streets", base=dim(P("asphalt"), 0.92), wet=0.35, patches=False)
    M["walk"] = slab("walk concrete", wet=0.95 if night else 0.5)
    M["drive"] = slab("drive concrete", base=P("drive"), wet=0.50 if not night else 0.9,
                      stains=((-3.55, -1.7, 0.42, 0.75), (-3.1, -2.5, 0.16, 0.6), (-4.4, -5.9, 0.12, 0.5)), tracks=(-4.95, -3.45, -1.85))
    M["kerb"] = slab("kerb concrete", base=P("kerb"), wet=0.6)
    M["foundation"] = slab("foundation concrete", base=P("foundation"), wet=0.2)
    M["cap"] = slab("cast stone", base=P("cap"), wet=0.35)
    M["soil"] = soil()
    M["mulch"] = mulch()
    M["field"] = field()
    M["range"] = range_rock()
    M["lawn_far"] = lawn_far()
    M["blade"] = foliage("lawn blades", P("lawn_dark"), P("lawn_light"), spec=0.5, rough=0.42, trans=0.28)
    M["blade_dry"] = foliage("dry stems", P("dry_dark"), P("dry_light"), spec=0.3, rough=0.6, trans=0.3)
    M["leaf"] = foliage("tree leaves", P("leaf_dark"), P("leaf_light"), spec=0.5, rough=0.45, trans=0.35, a2=P("leaf_dark2"), c2=P("leaf_light2"))
    M["leaf_shrub"] = foliage("shrub leaves", P("shrub_dark"), P("shrub_light"), spec=0.5, rough=0.40, trans=0.25)
    M["needle"] = foliage("spruce needles", P("needle_dark"), P("needle_light"), spec=0.3, rough=0.6, trans=0.12)
    M["bloom"] = foliage("pink bloom", P("bloom_a"), P("bloom_b"), spec=0.25, rough=0.6, trans=0.35, back=0.9)
    M["bloom_white"] = foliage("white bloom", P("bloom_w"), P("bloom_wb"), spec=0.25, rough=0.6, trans=0.35, back=0.9)
    M["bloom_blue"] = foliage("hydrangea bloom", P("bloom_h"), P("bloom_hb"), spec=0.25, rough=0.6, trans=0.35, back=0.9)
    M["bark"] = pbr("bark", P("bark"), rough=(0.8, 0.95), nscale=8.0, bump=0.8, bscale=34.0)
    # the family house
    M["lap_x"] = painted_boards("house siding x", P("siding"), axis="x")
    M["lap_y"] = painted_boards("house siding y", P("siding"), axis="y")
    M["trim"] = painted_boards("house trim", P("trim"), axis="z", cvar=0.06, dirt_z=(0.4, 1.0))
    M["trim_x"] = painted_boards("house trim x", P("trim"), axis="x", cvar=0.06, dirt_z=(0.4, 1.0))
    M["ceiling"] = painted_boards("porch ceiling", P("ceiling"), axis="x", cvar=0.08, dirt_z=(-2.0, -1.0))
    M["floor"] = painted_boards("porch floor", P("floor"), axis="y", rough=(0.34, 0.58), dirt_z=(-2.0, -1.0), cvar=0.22)
    M["door"] = painted_boards("door paint", P("door"), axis="z", rough=(0.36, 0.5), cvar=0.08, dirt_z=(0.6, 1.0))
    M["gdoor"] = painted_boards("garage door", P("gdoor"), axis="x", rough=(0.42, 0.6), cvar=0.05, dirt_z=(0.1, 0.75))
    M["swing"] = painted_boards("swing wood", P("swing"), axis="x", cvar=0.25, dirt_z=(-2.0, -1.0))
    M["shingle"] = shingle_tabs()
    M["brick"] = brick()
    M["mortar"] = mortar()
    M["dark_metal"] = pbr("dark metal", (0.022, 0.024, 0.027), rough=(0.34, 0.5), metal=0.6, nscale=12.0)
    M["galv"] = pbr("galvanised", (0.34, 0.35, 0.36), rough=(0.38, 0.55), metal=1.0, nscale=12.0, cvar=0.15)
    M["brass"] = pbr("worn brass", (0.55, 0.43, 0.25), rough=(0.25, 0.42), metal=1.0, nscale=20.0, cvar=0.1)
    M["pot"] = pbr("glazed pot", P("pot"), rough=(0.25, 0.5), nscale=6.0, cvar=0.2, bump=0.2, bscale=40.0)
    M["mat"] = pbr("coir mat", P("mat"), rough=(0.9, 0.97), nscale=30.0, cvar=0.3, bump=1.0, bscale=420.0)
    M["interior"] = pbr("interior dark", (0.014, 0.014, 0.015), rough=(0.8, 0.9))
    M["wglass"] = window_glass()
    M["glass"] = glass()
    M["room_wall"] = pbr("room wall", P("room"), rough=(0.7, 0.85), nscale=2.0)
    M["curtain"] = curtain()
    M["curtain_dark"] = curtain("dark curtain", rgb=P("curtain_dark"), lit=False)
    # the neighbours (seen from 15 m and more, and from the air)
    for k, p in enumerate((P("n0"), P("n1"), P("n2"), P("n3"))):
        M[f"nsiding{k}"] = siding(f"neighbour siding {k}", paint=p, lap=0.16, paint2=P(f"n{k}b"))
    M["nbrick"] = block_wall("neighbour block", paint=P("nbrick"))
    for k in range(4):
        c = P(f"nroof{k}")
        a = dim(c, 0.50)
        M[f"nroof{k}"] = roof_far(f"neighbour roof {k}", a, c, P(f"nroof{k}b"))
    M["ntrim"] = painted_boards("neighbour trim", P("ntrim"), axis="z", cvar=0.08, dirt_z=(-3.0, -2.0))
    for k in range(3):
        M[f"ndoor{k}"] = pbr(f"neighbour door {k}", P(f"ndoor{k}"), rough=(0.4, 0.6), nscale=3.0)
    M["pole"] = pole_wood()
    M["wire"] = pbr("power line", (0.022, 0.022, 0.024), rough=(0.35, 0.45), metal=0.5, nscale=30.0)
    M["insulator"] = pbr("insulator", (0.2, 0.22, 0.23), rough=(0.15, 0.25), nscale=30.0)
    M["lamp_body"] = pbr("lamp housing", (0.12, 0.125, 0.13), rough=(0.4, 0.55), metal=0.4, nscale=20.0)
    M["fence"] = painted_boards("fence boards", P("fence"), axis="z", cvar=0.3, dirt_z=(0.0, 0.7))
    # vehicles
    M["car_paint_a"] = pbr("car paint green", P("car_a"), rough=(0.24, 0.32), nscale=2.0, cvar=0.05, coat=1.0)
    M["car_paint_b"] = pbr("car paint red-brown", P("car_b"), rough=(0.22, 0.30), nscale=2.0, cvar=0.05, coat=1.0)
    M["car_paint_c"] = pbr("car paint silver-blue", P("car_c"), rough=(0.24, 0.32), nscale=2.0, cvar=0.05, coat=1.0)
    M["car_paint_d"] = pbr("car paint sand", P("car_d"), rough=(0.24, 0.32), nscale=2.0, cvar=0.05, coat=1.0)
    M["car_glass"] = glass("car glass", tint=(0.004, 0.0045, 0.005), rough=0.02)
    M["tyre"] = pbr("tyre", (0.018, 0.018, 0.018), rough=(0.8, 0.9), nscale=20.0, bump=0.3, bscale=60.0)
    M["black_trim"] = pbr("black trim", (0.012, 0.012, 0.013), rough=(0.45, 0.6), nscale=20.0)
    M["rim"] = pbr("wheel rim", (0.22, 0.22, 0.23), rough=(0.28, 0.4), metal=1.0, nscale=20.0)
    M["plate"] = pbr("blank plate", (0.30, 0.30, 0.29), rough=(0.5, 0.6), nscale=20.0)
    M["lens_off"] = pbr("lamp lens off", (0.085, 0.088, 0.092), rough=(0.05, 0.12), nscale=20.0, coat=1.0)
    M["tail_off"] = pbr("tail lens off", P("tail"), rough=(0.08, 0.13), nscale=20.0, coat=1.0)
    M["bar_lens"] = pbr("dark bar lens", (0.020, 0.022, 0.026), rough=(0.05, 0.12), nscale=20.0, coat=1.0)
    # the jacket
    M["jacket"] = cloth("jacket cotton", P("jacket"))
    M["lining"] = cloth("jacket lining", P("lining"), weave=0.0016, twill=False, sheen=0.1, var=0.12)
    M["rib"] = knit("jacket rib", P("rib"))
    M["zip"] = pbr("zip teeth", (0.40, 0.41, 0.42), rough=(0.25, 0.4), metal=1.0, nscale=40.0, bump=1.0, bscale=600.0)
    # the vigil
    M["jar"] = jar_glass()
    M["jar_base"] = pbr("jar foot", (0.35, 0.37, 0.38), rough=(0.05, 0.12), nscale=30.0, spec=0.8)
    M["wax"] = wax()
    M["wick"] = pbr("wick", (0.02, 0.018, 0.017), rough=(0.8, 0.9))
    M["flame"] = flame()
    M["petal"] = foliage("white petals", P("white_a"), P("white_b"), spec=0.25, rough=0.55, trans=0.38, back=0.95)
    M["petal_b"] = foliage("pink petals", P("pink_a"), P("pink_b"), spec=0.25, rough=0.55, trans=0.38, back=0.95)
    for k in ("magenta", "yellow", "purple"):
        M[f"petal_{k}"] = foliage(f"{k} petals", P(f"{k}_a"), P(f"{k}_b"), spec=0.25, rough=0.55, trans=0.38, back=0.95)
    M["stamen"] = pbr("flower eye", P("eye"), rough=(0.7, 0.9), nscale=200.0, bump=0.8, bscale=900.0)
    M["stem"] = foliage("stems", P("stem_dark"), P("stem_light"), spec=0.45, rough=0.45, trans=0.2)
    M["paper"] = pbr("cream wrap", P("paper"), rough=(0.7, 0.85), nscale=9.0, cvar=0.08, bump=0.4, bscale=70.0)
    for k in range(2):
        M[f"ribbon{k}"] = pbr(f"ribbon {k}", P(f"ribbon{k}"), rough=(0.3, 0.45), nscale=9.0, cvar=0.06)
    M["river"] = river_water()
    M["bank"] = bank()
    # the drone
    M["shell"] = pbr("drone shell", (0.235, 0.240, 0.248), rough=(0.38, 0.5), nscale=14.0, cvar=0.06, bump=0.08, bscale=300.0)
    M["shell_dark"] = pbr("drone parts", (0.030, 0.031, 0.034), rough=(0.4, 0.55), nscale=20.0)
    M["prop"] = blur_disc()
    # emitters (no haze)
    M["lens"] = emit("street lamp lens", STREET, 60.0, sampling="NONE")
    M["porch_glass"] = emit("porch lamp glass", PORCH, 9.0, sampling="NONE")
    M["porch_bulb"] = emit("porch lamp bulb", PORCH, 60.0, sampling="NONE")
    M["path_globe"] = emit("path lamp globe", GOLD, 30.0, sampling="NONE")
    M["town_light"] = emit("town light", GOLD, 26.0, sampling="NONE")
    M["window_dim"] = lit_window()
    M["strobe"] = emit("drone strobe", (0.86, 0.93, 1.0), 90.0, sampling="NONE")
    M["halo"] = halo("lamp halo", STREET, 0.55, 7.0)
    M["halo_porch"] = halo("porch halo", PORCH, 0.30, 5.0)
    M["halo_strobe"] = halo("strobe halo", (0.86, 0.93, 1.0), 1.5, 9.0)
    M["halo_flame"] = halo("flame halo", (1.0, 0.62, 0.26), 0.13, 4.0)
    return M


def lit_window(name="a lit room far off", strength=1.5):
    """A neighbour's lit window: the lamp's warmth pools on drawn curtains; their folds stripe it, the rail end is darker."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    tc = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    x, y, z = _xyz(nt, tc)
    folds = _noise(nt, tc, 11.0, 3.0, 0.6, mapping=(1.0, 1.0, 0.03))
    pool = _noise(nt, tc, 0.9, 1.0, 0.5)
    k = _math(nt, "MULTIPLY", _maprange(nt, folds, 0.3, 0.7, 0.55, 1.15), _maprange(nt, pool, 0.3, 0.7, 0.45, 1.25))
    k = _math(nt, "MULTIPLY", k, _maprange(nt, _obj_random(nt), 0.0, 1.0, 0.6, 1.2))
    em = _n(nt, "ShaderNodeEmission")
    em.inputs["Color"].default_value = (*ROOM, 1)
    _link(nt, _math(nt, "MULTIPLY", k, strength), em.inputs["Strength"])
    _link(nt, em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    m["emitter"] = True
    return m


def bank(name="river bank"):
    """The river's green strip: grass, darker scrub, gravel where the ground drops to the water."""
    m, nt, b = _new(name)
    o = _world(nt)
    z = _xyz(nt, o)[2]
    f = _noise(nt, o, 0.9, 6.0, 0.72)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.045, 5.0, 0.62), 0.32, 0.68, 0.0, 1.0), P("lot_green"), P("lot_mid"))
    col = _mix(nt, _maprange(nt, f, 0.45, 0.7, 0.0, 0.7), col, P("lot_dark"))
    col = _mix(nt, _maprange(nt, z, -1.75, -0.95, 1.0, 0.0), col, _mix(nt, _maprange(nt, f, 0.35, 0.65, 0.0, 1.0), dim(P("gravel"), 0.7), P("gravel")))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.93
    b.inputs["Specular IOR Level"].default_value = 0.2
    _bump(nt, b, f, 0.6, 0.12)
    return m


def river_water(name="river"):
    """The river from the air (UV: metres along, -1..1 across): a pale bed seen through clear blue-green shallows at the
    edges, dark teal where it is deep, small wind and current ripples in three sizes, riffles, the sky lying in it."""
    m, nt, b = _new(name)
    u, v, _ = _xyz(nt, _uv(nt))
    o = _world(nt)
    wob = _maprange(nt, _noise(nt, o, 0.05, 4.0, 0.6), 0.3, 0.7, -0.22, 0.22)
    vv = _math(nt, "ADD", v, wob)
    depth = _math(nt, "MULTIPLY", _maprange(nt, _math(nt, "ABSOLUTE", vv), 1.0, 0.25, 0.0, 1.0, smooth=True), 2.6)
    cs = _n(nt, "ShaderNodeCombineColor")
    for i, k in enumerate((0.95, 0.40, 0.46)):                      # water takes red first, then blue, green last
        _link(nt, _math(nt, "EXPONENT", _math(nt, "MULTIPLY", depth, -k * 1.6)), cs.inputs[i])
    grav = _mix(nt, _maprange(nt, _noise(nt, o, 0.8, 5.0, 0.7), 0.3, 0.7, 0.0, 1.0), dim(P("gravel"), 0.45), dim(P("gravel"), 0.95))
    bed = _mix(nt, 1.0, grav, cs.outputs[0], blend="MULTIPLY")
    body = _mix(nt, _maprange(nt, depth, 0.0, 2.6, 0.0, 1.0), (0.010, 0.060, 0.055), (0.004, 0.040, 0.052))
    col = _mix(nt, 1.0, bed, body, blend="ADD")
    # riffles: broken white water over the shallow bars, stretched along the current
    uvw = _uv(nt)
    run = _noise(nt, uvw, 0.45, 5.0, 0.7, mapping=(0.35, 6.0, 1.0))
    zone = _maprange(nt, _noise(nt, uvw, 0.010, 2.0, 0.5, mapping=(1.0, 0.0, 1.0)), 0.55, 0.64, 0.0, 1.0)
    foam = _math(nt, "MULTIPLY", _maprange(nt, run, 0.56, 0.68, 0.0, 0.8), zone)
    col = _mix(nt, foam, col, (0.78, 0.80, 0.84))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["IOR"].default_value = 1.33
    _link(nt, _maprange(nt, foam, 0.0, 1.0, 0.045, 0.6), b.inputs["Roughness"])
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", _noise(nt, o, 0.55, 3.0, 0.55, mapping=(0.6, 1.0, 1.0)), 1.0),
              _math(nt, "ADD", _math(nt, "MULTIPLY", _noise(nt, o, 1.9, 3.0, 0.6), 0.30), _math(nt, "MULTIPLY", foam, 0.5)))
    _bump(nt, b, h, 0.35, 0.10)
    return m


def roof_far(name, a, c, c2=None):
    """A shingled roof seen from 15 m or from the air: courses and tabs as tone, weather patches, a tone per house."""
    m, nt, b = _new(name)
    tc = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    o = _world(nt)
    x, y, z = _xyz(nt, tc)
    cc = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, _math(nt, "ADD", x, y), cc.inputs[0])
    _link(nt, _math(nt, "MULTIPLY", z, 1.9), cc.inputs[1])
    br = _n(nt, "ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.010
    br.inputs["Brick Width"].default_value = 0.34
    br.inputs["Row Height"].default_value = 0.15
    br.inputs["Color1"].default_value = (*a, 1)
    br.inputs["Color2"].default_value = (*c, 1)
    br.inputs["Mortar"].default_value = (*(v * 0.35 for v in a), 1)
    _link(nt, cc.outputs[0], br.inputs["Vector"])
    col = br.outputs["Color"]
    if c2 is not None:                                             # and roofed with another shingle
        k = _math(nt, "GREATER_THAN", _math(nt, "FRACT", _math(nt, "MULTIPLY", _obj_random(nt), 7.0)), 0.5)
        t2 = _mix(nt, _maprange(nt, _noise(nt, tc, 5.0, 3.0, 0.6), 0.3, 0.7, 0.0, 1.0), dim(c2, 0.6), dim(c2, 1.15))
        col = _mix(nt, k, col, _mix(nt, _math(nt, "MULTIPLY", br.outputs["Fac"], 0.7), t2, dim(c2, 0.3)))
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.7, 5.0, 0.65), 0.42, 0.7, 0.0, 0.40), col, a)
    col = _mix(nt, _maprange(nt, _obj_random(nt), 0.0, 1.0, 0.0, 0.5), col, tuple(v * 1.25 for v in c))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 30.0, 2.0, 0.6), 0.3, 0.7, 0.6, 0.85), b.inputs["Roughness"])
    _bump(nt, b, br.outputs["Fac"], 0.5, 0.006)
    return m


def blur_disc(name="spinning propeller"):
    """A propeller caught turning: a faint grey disc, denser in two broad opposed sweeps, clear at the hub."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.05, 0.052, 0.056, 1)
    b.inputs["Roughness"].default_value = 0.4
    x, y, z = _xyz(nt, _n(nt, "ShaderNodeTexCoord").outputs["Object"])
    an = _math(nt, "ARCTAN2", y, x)
    r = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", x, x), _math(nt, "MULTIPLY", y, y)))
    sw = _math(nt, "POWER", _maprange(nt, _math(nt, "COSINE", _math(nt, "MULTIPLY", an, 2.0)), -1.0, 1.0, 0.0, 1.0), 2.5)
    a = _maprange(nt, sw, 0.0, 1.0, 0.10, 0.62)
    a = _math(nt, "MULTIPLY", a, _maprange(nt, r, 0.055, 0.105, 0.35, 1.0))
    _link(nt, a, b.inputs["Alpha"])
    return m
