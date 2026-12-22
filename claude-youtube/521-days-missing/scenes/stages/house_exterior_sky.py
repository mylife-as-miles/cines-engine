"""The sky over the two Oregon stages (house_exterior and desert_road), as one procedural node graph: no image files.

The method is ROMA's (daylight.py), written again for this film: the colour of the air is a ramp over elevation, two
decks of cloud are noise on the view direction (thin high streaks on a plane, and a low bank of heaped cloud whose
lit and shaded sides come from comparing its density a step toward the sun), the sun's or the moon's side of the
horizon is warmer and brighter, and the light that falls on the ground is a quiet two-colour dome, not the clouds
themselves, so a frame keeps one warm key and clean blue shade without noise. At night: stars sized to the lens
(about a pixel, some blue, some pale gold) and a faint broad band of star cloud.

    colour(nt, direction, spec, star_r)   the sky seen along a unit direction: works in a shader tree and in a geometry
                                          tree, so a sky can be drawn without a render
    build_world(world, spec, star_r)      the world: camera and glossy rays see colour(), diffuse rays the dome

spec: ramp [(sin elevation, rgb), ...]; sun (unit vector toward it); glow (rgb, power, k) round it; low (rgb, height,
k_all, k_sun) a warm band on the horizon; streaks dict(k, scale, lo, hi, rgb, seed); heaps dict(k, scale, lo, hi, lit,
shade, z0, z1, seed); stars, milk; dome (rgb overhead, rgb at the horizon, rgb from the ground).
All colours are scene-linear, for an exposure of 0.
"""
import math


def _n(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def _set(nt, sock, v):
    if isinstance(v, (int, float)):
        sock.default_value = v
    elif isinstance(v, (tuple, list)):
        sock.default_value = tuple(v) if len(v) == len(sock.default_value) else (*v[:3], 1.0)
    else:
        nt.links.new(v, sock)


def _m(nt, op, a, b=0.0, c=None, clamp=False):
    n = _n(nt, "ShaderNodeMath", operation=op, use_clamp=clamp)
    _set(nt, n.inputs[0], a)
    _set(nt, n.inputs[1], b)
    if c is not None:
        _set(nt, n.inputs[2], c)
    return n.outputs[0]


def _v(nt, op, a, b=None, scale=None):
    n = _n(nt, "ShaderNodeVectorMath", operation=op)
    _set(nt, n.inputs[0], a)
    if b is not None:
        _set(nt, n.inputs[1], b)
    if scale is not None:
        _set(nt, n.inputs["Scale"], scale)
    return n.outputs["Value"] if op in ("DOT_PRODUCT", "LENGTH", "DISTANCE") else n.outputs["Vector"]


def _step(nt, x, a, b, c=0.0, d=1.0):
    n = _n(nt, "ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
    for k, v in (("From Min", a), ("From Max", b), ("To Min", c), ("To Max", d)):
        _set(nt, n.inputs[k], v)
    _set(nt, n.inputs["Value"], x)
    return n.outputs["Result"]


def _mix(nt, f, a, b, blend="MIX"):
    n = _n(nt, "ShaderNodeMix", data_type="RGBA", blend_type=blend)
    _set(nt, next(i for i in n.inputs if i.name == "Factor" and i.type == "VALUE"), f)
    for nm, v in (("A", a), ("B", b)):
        _set(nt, next(i for i in n.inputs if i.name == nm and i.type == "RGBA"), v)
    return next(o for o in n.outputs if o.type == "RGBA")


def _noise(nt, vec, scale, detail, rough, distortion=0.0):
    n = _n(nt, "ShaderNodeTexNoise")
    _set(nt, n.inputs["Vector"], vec)
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    n.inputs["Distortion"].default_value = distortion
    return n.outputs[0]


def _ramp(nt, x, stops):
    n = _n(nt, "ShaderNodeValToRGB")
    n.color_ramp.interpolation = "B_SPLINE"
    els = n.color_ramp.elements
    for j, (p, c) in enumerate(stops):
        e = els[j] if j < 2 else els.new(p)
        e.position, e.color = p, (*c, 1.0)
    _set(nt, n.inputs[0], x)
    return n.outputs[0]


def _xyz(nt, v):
    n = _n(nt, "ShaderNodeSeparateXYZ")
    _set(nt, n.inputs[0], v)
    return n.outputs[0], n.outputs[1], n.outputs[2]


def colour(nt, d, s, star_r=0.0007):
    """The sky's radiance along the unit direction d (a vector socket)."""
    dx, dy, dz = _xyz(nt, d)
    up = _m(nt, "MAXIMUM", dz, 0.0)
    col = _ramp(nt, up, s["ramp"])
    sun = tuple(s["sun"])
    hl = math.hypot(sun[0], sun[1]) or 1.0
    side = _v(nt, "DOT_PRODUCT", d, (sun[0] / hl, sun[1] / hl, 0.0))         # -1 away from the sun .. 1 toward it
    near = _step(nt, side, -0.6, 1.0)
    rgb, height, k_all, k_sun = s["low"]
    lowf = _m(nt, "EXPONENT", _m(nt, "DIVIDE", up, -height))
    lowf = _m(nt, "MULTIPLY", lowf, _m(nt, "ADD", k_all, _m(nt, "MULTIPLY", near, k_sun)), clamp=True)
    col = _mix(nt, lowf, col, rgb)

    if s.get("milk"):
        rgb, axis, width, k = s["milk"]
        q = _m(nt, "DIVIDE", _v(nt, "DOT_PRODUCT", d, axis), width)
        band = _m(nt, "EXPONENT", _m(nt, "MULTIPLY", _m(nt, "MULTIPLY", q, q), -1.0))
        dust = _step(nt, _noise(nt, d, 5.0, 6.0, 0.62, 0.6), 0.36, 0.68)
        band = _m(nt, "MULTIPLY", band, _m(nt, "MULTIPLY", _m(nt, "ADD", 0.25, _m(nt, "MULTIPLY", dust, 0.9)), k))
        col = _mix(nt, band, col, rgb, blend="ADD")

    cover = 0.0
    st = s.get("streaks")
    if st:
        # high thin cloud on a flat deck: long combed streaks that crowd together toward the horizon
        w = _m(nt, "DIVIDE", 1.0, _m(nt, "ADD", up, 0.10))
        p = _v(nt, "ADD", _v(nt, "SCALE", d, scale=w), st["seed"])
        a = math.radians(st.get("turn", 25.0))
        u = _v(nt, "DOT_PRODUCT", p, (math.cos(a), math.sin(a), 0.0))
        v = _v(nt, "DOT_PRODUCT", p, (-math.sin(a), math.cos(a), 0.0))
        cv = _n(nt, "ShaderNodeCombineXYZ")
        _set(nt, cv.inputs[0], _m(nt, "MULTIPLY", u, st.get("stretch", 0.35)))
        _set(nt, cv.inputs[1], v)
        n1 = _noise(nt, cv.outputs[0], st["scale"], 8.0, 0.62, 0.9)
        f = _step(nt, n1, st["lo"], st["hi"])
        f = _m(nt, "MULTIPLY", _m(nt, "MULTIPLY", f, f), st["k"])
        f = _m(nt, "MULTIPLY", f, _step(nt, up, 0.0, 0.10))
        col = _mix(nt, f, col, _mix(nt, near, st["rgb"], st.get("rgb_sun", st["rgb"])))
        cover = f

    hp = s.get("heaps")
    if hp:
        # the low bank: heaped cloud, flattened, lit on the sun's side and blue-shaded on the other and underneath
        p = _v(nt, "ADD", _v(nt, "MULTIPLY", d, (hp["scale"], hp["scale"], hp["scale"] * hp.get("flat", 2.6))), hp["seed"])
        step = _v(nt, "ADD", p, tuple(c * 0.22 for c in (sun[0], sun[1], sun[2] * 2.0 + 0.55)))
        n0 = _noise(nt, p, 1.07, 8.0, 0.6, 0.3)
        n1 = _noise(nt, step, 1.07, 8.0, 0.6, 0.3)
        mask = _m(nt, "MULTIPLY", _step(nt, up, hp["z0"][0], hp["z0"][1]), _step(nt, up, hp["z1"][0], hp["z1"][1], 1.0, 0.0))
        bias = _m(nt, "MULTIPLY", _m(nt, "SUBTRACT", mask, 1.0), 0.22)
        dens = _m(nt, "ADD", n0, bias)
        f = _m(nt, "MULTIPLY", _step(nt, dens, hp["lo"], hp["hi"]), hp["k"])
        lit = _step(nt, _m(nt, "SUBTRACT", n0, n1), hp.get("shape", (0.0, 0.17))[0], hp.get("shape", (0.0, 0.17))[1])
        thick = _step(nt, dens, hp["lo"] + 0.03, hp["hi"] + 0.16)
        tone = _m(nt, "SUBTRACT", _m(nt, "ADD", 0.12, _m(nt, "MULTIPLY", lit, 1.0)), _m(nt, "MULTIPLY", thick, 0.50), clamp=True)
        body = _mix(nt, _m(nt, "POWER", tone, 2.4), hp["shade"], hp["lit"])      # an eased mix: these are radiances
        body = _mix(nt, _m(nt, "MULTIPLY", _m(nt, "EXPONENT", _m(nt, "DIVIDE", up, -0.05)), 0.55), body, s["low"][0])
        col = _mix(nt, f, col, body)
        cover = _m(nt, "MAXIMUM", cover, f)

    if s.get("glow"):
        rgb, power, k = s["glow"]
        q = _m(nt, "MAXIMUM", _v(nt, "DOT_PRODUCT", d, sun), 0.0)
        g = _m(nt, "ADD", _m(nt, "MULTIPLY", _m(nt, "POWER", q, power), k),
               _m(nt, "MULTIPLY", _m(nt, "POWER", q, power * 14.0), k * 1.6))
        col = _mix(nt, g, col, rgb, blend="ADD")

    if s.get("stars"):
        # points of light on the sphere, about `star_r` radians in radius whatever the lens
        vo = _n(nt, "ShaderNodeTexVoronoi")
        sc = 0.085 / star_r
        vo.inputs["Scale"].default_value = sc
        vo.inputs["Randomness"].default_value = 1.0
        _set(nt, vo.inputs["Vector"], d)
        pt = _step(nt, vo.outputs["Distance"], 0.03, 0.085, 1.0, 0.0)
        cs = _n(nt, "ShaderNodeSeparateXYZ")
        _set(nt, cs.inputs[0], vo.outputs["Color"])
        b = _m(nt, "ADD", _m(nt, "MULTIPLY", _m(nt, "POWER", cs.outputs[0], 7.0), 0.8),
               _m(nt, "MULTIPLY", _m(nt, "POWER", cs.outputs[1], 28.0), 6.0))
        b = _m(nt, "MULTIPLY", _m(nt, "MULTIPLY", pt, b), s["stars"])
        b = _m(nt, "MULTIPLY", b, _step(nt, up, *s.get("stars_from", (0.03, 0.30)), 0.0, 1.0))
        b = _m(nt, "MULTIPLY", b, _m(nt, "SUBTRACT", 1.0, _m(nt, "MULTIPLY", cover, 1.0), clamp=True))
        tint = _mix(nt, _step(nt, cs.outputs[2], 0.35, 0.95), (0.62, 0.82, 1.0), (1.0, 0.84, 0.62))
        col = _mix(nt, 1.0, col, _mix(nt, 1.0, tint, _grey(nt, b), blend="MULTIPLY"), blend="ADD")

    return _mix(nt, _step(nt, dz, -0.03, 0.0, 1.0, 0.0), col, s["dome"][2])


def _grey(nt, v):
    n = _n(nt, "ShaderNodeCombineXYZ")
    for i in range(3):
        _set(nt, n.inputs[i], v)
    return n.outputs[0]


def build_world(world, s, star_r=0.0007):
    world.use_nodes = True
    nt = world.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_WORLD":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    tc = _n(nt, "ShaderNodeTexCoord")
    d = _v(nt, "NORMALIZE", tc.outputs["Generated"])
    seen_col = colour(nt, d, s, star_r)
    dx, dy, dz = _xyz(nt, d)
    top, rim, floor = s["dome"]
    dome = _mix(nt, _step(nt, dz, 0.0, 0.7), rim, top)
    dome = _mix(nt, _step(nt, dz, -0.05, 0.02, 1.0, 0.0), dome, floor)
    lp = _n(nt, "ShaderNodeLightPath")
    seen = _m(nt, "MAXIMUM", lp.outputs["Is Camera Ray"], lp.outputs["Is Glossy Ray"])
    bg = _n(nt, "ShaderNodeBackground")
    _set(nt, bg.inputs["Color"], _mix(nt, seen, dome, seen_col))
    bg.inputs["Strength"].default_value = 1.0
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
