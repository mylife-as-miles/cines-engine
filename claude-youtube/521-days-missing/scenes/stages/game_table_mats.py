"""Materials for the game table (Cycles, Principled BSDF): the round walnut table, the pawns in clear painted colours,
the dark block, the pendant lamp, the blank face-down cards, the haze and the matte-pass white.

Node helpers are copied from this film's evidence_table_mats.py (read, not imported, so that stage can change).
Every material works in object space (metres), so a part keeps its pattern wherever it is put and the chain's
renders register.
"""
import math  # noqa: F401

import bpy  # noqa: F401  (first: bmesh and mathutils only exist once bpy is loaded)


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


def _out(n, name=None):
    alias = {"Fac": "Factor", "Factor": "Fac"}
    outs = [o for o in n.outputs if o.enabled and (name is None or name in (o.name, o.identifier)
                                                     or alias.get(name) in (o.name, o.identifier))]
    return outs[0]


def _link(nt, a, b):
    nt.links.new(a, b)


def _maprange(nt, src, a, b, c, d, clamp=True):
    n = _n(nt, "ShaderNodeMapRange")
    n.clamp = clamp
    n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = a, b
    n.inputs["To Min"].default_value, n.inputs["To Max"].default_value = c, d
    _link(nt, src, n.inputs["Value"])
    return _out(n, "Result")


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
        s = n.inputs[sock]
        if isinstance(v, (int, float)):
            s.default_value = v
        elif isinstance(v, tuple):
            s.default_value = (*v[:3], 1.0)
        else:
            _link(nt, v, s)
    return _out(n)


def _noise(nt, vec, scale, detail=2.0, rough=0.5, mapping=None, rot=None, offset=None):
    n = _n(nt, "ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    if mapping or rot or offset:
        mp = _n(nt, "ShaderNodeMapping")
        if mapping:
            mp.inputs["Scale"].default_value = mapping
        if rot:
            mp.inputs["Rotation"].default_value = rot
        if offset:
            mp.inputs["Location"].default_value = offset
        _link(nt, vec, mp.inputs["Vector"])
        vec = mp.outputs["Vector"]
    _link(nt, vec, n.inputs["Vector"])
    return n.outputs["Fac"]


def _bump(nt, b, height, strength, distance):
    n = _n(nt, "ShaderNodeBump")
    n.inputs["Strength"].default_value = strength
    n.inputs["Distance"].default_value = distance
    _link(nt, height, n.inputs["Height"])
    _link(nt, n.outputs["Normal"], b.inputs["Normal"])
    return n


def _obj(nt):
    return _n(nt, "ShaderNodeTexCoord").outputs["Object"]


def _ramp(nt, src, stops):
    """A pigment ramp: stops = ((position, linear rgb), ...)."""
    n = _n(nt, "ShaderNodeValToRGB")
    n.color_ramp.interpolation = "EASE"
    e = n.color_ramp.elements
    stops = sorted(stops)
    for el, (pos, rgb) in ((e[0], stops[0]), (e[1], stops[-1])):
        el.position, el.color = pos, (*rgb, 1.0)
    for pos, rgb in stops[1:-1]:
        e.new(pos).color = (*rgb, 1.0)
    _link(nt, src, n.inputs["Fac"])
    return n.outputs["Color"]


# oiled walnut, linear: chocolate heartwood, red-brown, warm brown, honey sapwood
WALNUT = ((0.0, (0.030, 0.011, 0.006)), (0.36, (0.088, 0.034, 0.015)), (0.68, (0.175, 0.080, 0.036)),
          (1.0, (0.310, 0.165, 0.080)))


def _xyz(nt, vec):
    s = _n(nt, "ShaderNodeSeparateXYZ")
    _link(nt, vec, s.inputs["Vector"])
    return s.outputs["X"], s.outputs["Y"], s.outputs["Z"]


def _scratches(nt, o, angle, density, scale=(1.0, 260.0, 1.0)):
    """Fine scratches along a direction `angle` (radians about Z): thin lines that wander slightly, each broken
    into a short run of 2 to 6 cm, only where a sparse mask lets them through: a 0..1 mask."""
    turn = _n(nt, "ShaderNodeMapping")
    turn.inputs["Rotation"].default_value = (0.0, 0.0, angle)
    _link(nt, o, turn.inputs["Vector"])
    tv = turn.outputs["Vector"]
    # wander: the across-coordinate bent by a slow noise along the scratch, so no line is ruler-straight
    tx, ty, tz = _xyz(nt, tv)
    bend = _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", _noise(nt, tv, 9.0, 1.0, 0.5, mapping=(1.0, 0.2, 1.0)), 0.5),
                 0.006)
    wv = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, tx, wv.inputs["X"])
    _link(nt, _math(nt, "ADD", ty, bend), wv.inputs["Y"])
    _link(nt, tz, wv.inputs["Z"])
    line = _noise(nt, wv.outputs["Vector"], 1.0, 2.0, 0.4, mapping=scale)
    thin = _math(nt, "MULTIPLY", _maprange(nt, line, 0.493, 0.5, 0.0, 1.0), _maprange(nt, line, 0.507, 0.5, 0.0, 1.0))
    # runs: a noise stretched across the scratches (about 4 cm features along them, 6 mm across) lets short pieces
    # through, so each scratch is a separate 2-6 cm mark, not a hairline across the table
    run = _maprange(nt, _noise(nt, tv, 1.0, 1.0, 0.5, mapping=(24.0, 160.0, 1.0), offset=(angle, 0.3, 0.0)),
                    0.56, 0.64, 0.0, 1.0)
    mask = _maprange(nt, _noise(nt, o, 6.0, 2.0, 0.5, offset=(angle * 3.0, 1.7, 0.0)),
                     0.5 + 0.12 * (1 - density), 0.62, 0.0, 1.0)
    return _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", thin, run), mask)


def _spec(b, level):
    for key in ("Specular IOR Level", "Specular"):
        if key in b.inputs:
            b.inputs[key].default_value = level
            return


# ---------------------------------------------------------------- the table

def table_wood(name, plank=0.22, radius=0.46, joint_y=-0.031, clear=None):
    """An oiled walnut top glued from boards running along X: flat-sawn arches, grain and pores along X, each board its own
    value and warmth, hairline joints (one at y = joint_y, then every `plank`), a satin finish worn paler and
    rougher in a band near the edge where arms rest, a few short fine scratches, and the end grain of the rounded
    rim a little paler and rougher than the top. `clear` = ((x0, y0), (x1, y1), r): no scratch within r of that
    segment (where the graphics draw a thread). The colour is in the wood (WALNUT, clouds, boards), not in the light."""
    m, nt, b = _new(name)
    o = _obj(nt)
    x, y, z = _xyz(nt, o)
    # boards: an index per plank (white noise on floor(y / plank)), and the joint lines between them
    yb = _math(nt, "DIVIDE", _math(nt, "ADD", y, 7.0 * plank - joint_y), plank)
    idx = _math(nt, "FLOOR", yb)
    wn = _n(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="1D")
    _link(nt, idx, wn.inputs["W"])
    board = _out(wn, "Value")
    frac = _math(nt, "FRACT", yb)
    joint = _math(nt, "MAXIMUM", _maprange(nt, frac, 0.0, 0.006, 1.0, 0.0), _maprange(nt, frac, 0.994, 1.0, 0.0, 1.0))
    # grain: long stretched noise (figure) and fine pores along X, offset per board so the boards do not match
    shift = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, _math(nt, "MULTIPLY", board, 3.7), shift.inputs["X"])
    _link(nt, _math(nt, "MULTIPLY", board, 1.3), shift.inputs["Z"])
    ob = _n(nt, "ShaderNodeVectorMath", operation="ADD")
    _link(nt, o, ob.inputs[0])
    _link(nt, shift.outputs["Vector"], ob.inputs[1])
    ov = ob.outputs["Vector"]
    figure = _noise(nt, ov, 3.0, 6.0, 0.55, mapping=(0.35, 9.0, 9.0))
    wave = _n(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="Y")
    wave.inputs["Scale"].default_value = 23.0
    wave.inputs["Distortion"].default_value = 11.0
    wave.inputs["Detail"].default_value = 4.0
    wave.inputs["Detail Scale"].default_value = 1.6
    wave.inputs["Detail Roughness"].default_value = 0.6
    mp = _n(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.12, 1.0, 1.0)
    _link(nt, ov, mp.inputs["Vector"])
    _link(nt, mp.outputs["Vector"], wave.inputs["Vector"])
    rings = _out(wave, "Fac")
    pores = _noise(nt, ov, 40.0, 2.0, 0.6, mapping=(0.08, 6.0, 6.0))
    pore = _maprange(nt, pores, 0.58, 0.72, 0.0, 1.0)
    # flat-sawn figure: growth rings round a pith that lies below each board, off its middle, so every board shows its own
    # long arches (tight at the edges, open in the middle) and no regular stripes run across the top
    yc = _math(nt, "ADD", _math(nt, "SUBTRACT", _math(nt, "MULTIPLY", _math(nt, "ADD", idx, 0.5), plank), 7.0 * plank - joint_y),
               _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", board, 0.5), plank * 0.7))
    dy = _math(nt, "SUBTRACT", y, yc)
    dz = _math(nt, "ADD", z, _math(nt, "ADD", 0.13, _math(nt, "MULTIPLY", board, 0.16)))
    rad = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", dy, dy), _math(nt, "MULTIPLY", dz, dz)))
    warp = _noise(nt, ov, 1.0, 3.0, 0.55, mapping=(0.9, 6.0, 6.0))
    rad = _math(nt, "ADD", rad, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", warp, 0.5), 0.055))
    rad = _math(nt, "ADD", rad, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", _noise(nt, ov, 1.0, 2.0, 0.5, mapping=(5.0, 38.0, 38.0)), 0.5), 0.005))
    t = _math(nt, "FRACT", _math(nt, "MULTIPLY", rad, 120.0))
    late = _math(nt, "MULTIPLY", _maprange(nt, t, 0.35, 0.88, 0.0, 1.0), _maprange(nt, t, 1.0, 0.9, 0.0, 1.0))
    fine = _noise(nt, ov, 11.0, 5.0, 0.6, mapping=(0.25, 14.0, 14.0))
    tone = _math(nt, "ADD", _math(nt, "MULTIPLY", figure, 0.52), _math(nt, "ADD", _math(nt, "MULTIPLY", rings, 0.08),
                                                                       _math(nt, "MULTIPLY", fine, 0.40)))
    # the pigment: oiled walnut in four tones, from near-black chocolate heart to honey sapwood, darker in the latewood
    col = _ramp(nt, _maprange(nt, tone, 0.30, 0.70, 0.0, 1.0), WALNUT)
    col = _mix(nt, _math(nt, "MULTIPLY", late, 0.62), col, _mix(nt, 1.0, col, (0.34, 0.27, 0.24), "MULTIPLY"))
    # slow violet-brown and golden clouds a hand or two across, and each board its own value and warmth
    cloud = _noise(nt, ov, 1.0, 3.0, 0.55, mapping=(3.0, 8.0, 8.0), offset=(2.1, 0.4, 0.0))
    col = _mix(nt, 1.0, col, _ramp(nt, cloud, ((0.30, (0.80, 0.70, 0.86)), (0.52, (1.0, 1.0, 1.0)), (0.72, (1.22, 1.12, 0.88)))), "MULTIPLY")
    col = _mix(nt, 1.0, col, _ramp(nt, board, ((0.0, (0.74, 0.70, 0.72)), (0.5, (1.0, 1.0, 1.0)), (1.0, (1.26, 1.16, 1.02)))), "MULTIPLY")
    col = _mix(nt, _math(nt, "MULTIPLY", pore, 0.55), col, (0.020, 0.008, 0.004))
    col = _mix(nt, _math(nt, "MULTIPLY", joint, 0.9), col, (0.008, 0.003, 0.002))
    # wear: a band near the rim where the finish has gone dull and greyish, broken up by noise
    rr = _n(nt, "ShaderNodeVectorMath", operation="LENGTH")
    flat = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, x, flat.inputs["X"])
    _link(nt, y, flat.inputs["Y"])
    _link(nt, flat.outputs["Vector"], rr.inputs[0])
    r = _out(rr, "Value")
    band = _math(nt, "MULTIPLY", _maprange(nt, r, radius - 0.15, radius - 0.06, 0.0, 1.0),
                 _maprange(nt, r, radius - 0.01, radius - 0.03, 0.0, 1.0))
    patch = _maprange(nt, _noise(nt, o, 7.0, 3.0, 0.6), 0.42, 0.62, 0.0, 1.0)
    wear = _math(nt, "MULTIPLY", band, patch)
    col = _mix(nt, _math(nt, "MULTIPLY", wear, 0.45), col, (0.21, 0.125, 0.068))
    # fine scratches in two directions, slightly paler (half the old density), none along the thread's path
    scr = _math(nt, "ADD", _scratches(nt, o, 0.35, 0.25), _scratches(nt, o, -0.9, 0.2))
    if clear is not None:
        (x0, y0), (x1, y1), cr = clear
        seg = _n(nt, "ShaderNodeVectorMath", operation="DISTANCE")
        # distance from the segment: project onto it with a clamped parameter
        dx, dy = x1 - x0, y1 - y0
        ll = dx * dx + dy * dy
        tpar = _math(nt, "DIVIDE", _math(nt, "ADD", _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", x, x0), dx),
                                         _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", y, y0), dy)), ll)
        tpar = _math(nt, "MINIMUM", _math(nt, "MAXIMUM", tpar, 0.0), 1.0)
        near = _n(nt, "ShaderNodeCombineXYZ")
        _link(nt, _math(nt, "ADD", x0, _math(nt, "MULTIPLY", tpar, dx)), near.inputs["X"])
        _link(nt, _math(nt, "ADD", y0, _math(nt, "MULTIPLY", tpar, dy)), near.inputs["Y"])
        here = _n(nt, "ShaderNodeCombineXYZ")
        _link(nt, x, here.inputs["X"])
        _link(nt, y, here.inputs["Y"])
        _link(nt, here.outputs["Vector"], seg.inputs[0])
        _link(nt, near.outputs["Vector"], seg.inputs[1])
        scr = _math(nt, "MULTIPLY", scr, _maprange(nt, _out(seg, "Value"), cr * 0.6, cr, 0.0, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", scr, 0.35), col, (0.30, 0.19, 0.11))
    # the rim: end grain on the rounded edge and the side, paler and duller than the oiled top
    geo = _n(nt, "ShaderNodeNewGeometry")
    side = _maprange(nt, _math(nt, "ABSOLUTE", _xyz(nt, geo.outputs["Normal"])[2]), 0.92, 0.55, 0.0, 1.0)
    endg = _noise(nt, o, 160.0, 3.0, 0.6, mapping=(1.0, 1.0, 4.0))
    col = _mix(nt, _math(nt, "MULTIPLY", side, 0.7), col,
                _mix(nt, _maprange(nt, endg, 0.35, 0.65, 0.0, 1.0), (0.10, 0.045, 0.020), (0.22, 0.115, 0.055)))
    _link(nt, col, b.inputs["Base Color"])
    # finish: satin, rougher in the pores, the joints, the worn band and along scratches; never a mirror
    rough = _math(nt, "ADD", 0.47, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", figure, 0.5), 0.10))
    rough = _math(nt, "ADD", rough, _math(nt, "MULTIPLY", pore, 0.10))
    rough = _math(nt, "ADD", rough, _math(nt, "MULTIPLY", wear, 0.16))
    rough = _math(nt, "ADD", rough, _math(nt, "MULTIPLY", scr, 0.12))
    rough = _math(nt, "ADD", rough, _math(nt, "MULTIPLY", joint, 0.3))
    rough = _math(nt, "ADD", rough, _math(nt, "MULTIPLY", side, 0.12))
    _link(nt, _math(nt, "MINIMUM", rough, 0.85), b.inputs["Roughness"])
    _spec(b, 0.42)
    height = _math(nt, "SUBTRACT", _math(nt, "MULTIPLY", figure, 0.25), _math(nt, "ADD", _math(nt, "MULTIPLY", pore, 0.6),
                                                                         _math(nt, "MULTIPLY", joint, 1.0)))
    height = _math(nt, "SUBTRACT", height, _math(nt, "MULTIPLY", scr, 0.3))
    height = _math(nt, "SUBTRACT", height, _math(nt, "MULTIPLY", late, 0.12))
    _bump(nt, b, height, 0.22, 0.0006)
    # an oiled, hand-rubbed top: a thin film over the wood that takes the lamp as gold and the night as blue
    b.inputs["Coat Weight"].default_value = 0.22
    b.inputs["Coat Roughness"].default_value = 0.34
    return m


def filament(name, rgb, core, edge):
    """A glowing thread: one colour all through, several times brighter along its middle than at its sides. Seen by the
    camera and in the lacquer; the light it throws on the table comes from its own small lamps (game_table.thread)."""
    m = glow(name, rgb, core)
    nt = m.node_tree
    em = next(n for n in nt.nodes if n.type == "EMISSION")
    lw = _n(nt, "ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    k = _math(nt, "POWER", _math(nt, "SUBTRACT", 1.0, _out(lw, "Facing")), 3.0)
    _link(nt, _maprange(nt, k, 0.0, 1.0, edge, core), em.inputs["Strength"])
    return m


def night_plaster(name):
    """An old painted wall at night: teal paint in slow clouds, bluer and darker where it is dirty."""
    m, nt, b = _new(name)
    g = _n(nt, "ShaderNodeNewGeometry").outputs["Position"]
    big = _noise(nt, g, 1.1, 4.0, 0.6)
    small = _noise(nt, g, 6.0, 4.0, 0.6)
    col = _ramp(nt, big, ((0.28, (0.030, 0.070, 0.105)), (0.50, (0.055, 0.115, 0.130)), (0.74, (0.075, 0.150, 0.145))))
    col = _mix(nt, _maprange(nt, small, 0.50, 0.75, 0.0, 0.35), col, (0.030, 0.060, 0.085))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.88
    _spec(b, 0.3)
    return m


def dark_matte(name, rgb, rough=0.75):
    m, nt, b = _new(name)
    o = _obj(nt)
    n = _noise(nt, o, 9.0, 3.0, 0.6)
    col = _mix(nt, _maprange(nt, n, 0.35, 0.65, 0.0, 1.0), tuple(c * 0.8 for c in rgb), tuple(c * 1.15 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, n, 0.3, 0.7, rough - 0.08, rough + 0.08), b.inputs["Roughness"])
    _spec(b, 0.35)
    return m


# ---------------------------------------------------------------- pawns and the block

def pawn_paint(name, rgb, seed=0.0, rough=0.40, scale=1.0):
    """Coloured lacquer on a turned wooden pawn: real pigment that pools deeper in places and has faded in others, a faint
    mottle in the tone, the lathe's fine rings (about 1 mm apart)
    in the bump, roughness that wanders +-0.08, and the paint worn about 10% paler and duller on the two edges
    that get handled and pushed: the base lip and the collar under the head (the profile's own z bands, scaled
    with the piece), broken up so it reads as wear, not a stripe."""
    m, nt, b = _new(name)
    o = _obj(nt)
    x, y, z = _xyz(nt, o)
    zs = _math(nt, "DIVIDE", z, scale)                 # the unscaled profile height
    mott = _noise(nt, o, 260.0, 3.0, 0.55, offset=(seed, seed * 0.7, 0.0))
    broad = _noise(nt, o, 45.0, 2.0, 0.5, offset=(seed * 1.3, 0.0, seed))
    var = _noise(nt, o, 60.0, 3.0, 0.55, offset=(seed * 0.4, seed, 0.0))
    base = tuple(rgb)
    grey = sum(base) / 3.0
    deep = tuple(c * 0.70 for c in base)                                        # where the lacquer pooled
    faded = tuple(min(0.92, c * 1.10 + 0.035 * grey) for c in base)             # where hands and sun thinned it
    col = _ramp(nt, broad, ((0.30, deep), (0.50, base), (0.72, faded)))
    col = _mix(nt, _math(nt, "MULTIPLY", _maprange(nt, mott, 0.4, 0.7, 0.0, 1.0), 0.3), col,
               tuple(c * 0.74 for c in base))
    # handled edges: the base lip (z 0.3-4.2 mm) and the collar ridge (z 29.8-33.4 mm)
    lip = _math(nt, "MULTIPLY", _maprange(nt, zs, 0.0002, 0.0008, 0.0, 1.0), _maprange(nt, zs, 0.0046, 0.0036, 0.0, 1.0))
    collar = _math(nt, "MULTIPLY", _maprange(nt, zs, 0.0294, 0.0302, 0.0, 1.0), _maprange(nt, zs, 0.0336, 0.0328, 0.0, 1.0))
    brk = _maprange(nt, _noise(nt, o, 340.0, 3.0, 0.6, offset=(seed * 2.1, 0.0, 0.0)), 0.40, 0.58, 0.0, 1.0)
    edge = _math(nt, "MULTIPLY", _math(nt, "MAXIMUM", lip, collar), _math(nt, "ADD", 0.45, _math(nt, "MULTIPLY", brk, 0.55)))
    col = _mix(nt, _math(nt, "MULTIPLY", edge, 0.8), col, tuple(min(0.95, c * 1.12 + 0.02) for c in base))
    # a few deeper chips on the lip, pale bare wood
    chip = _maprange(nt, _noise(nt, o, 520.0, 2.0, 0.6, offset=(seed * 2.1, 0.0, 0.0)), 0.66, 0.72, 0.0, 1.0)
    col = _mix(nt, _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", lip, chip), 0.8), col, (0.46, 0.31, 0.17))
    _link(nt, col, b.inputs["Base Color"])
    r = _maprange(nt, var, 0.25, 0.75, rough - 0.08, rough + 0.08)
    r = _math(nt, "ADD", r, _math(nt, "MULTIPLY", edge, 0.09))
    _link(nt, r, b.inputs["Roughness"])
    _spec(b, 0.42)
    # lathe rings: fine bands along the turning axis, slightly irregular, plus the mottle
    wave = _n(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z")
    wave.inputs["Scale"].default_value = 300.0 / scale
    wave.inputs["Distortion"].default_value = 1.5
    wave.inputs["Detail"].default_value = 1.0
    _link(nt, o, wave.inputs["Vector"])
    height = _math(nt, "ADD", _math(nt, "MULTIPLY", _out(wave, "Fac"), 0.5), _math(nt, "MULTIPLY", mott, 0.35))
    _bump(nt, b, height, 0.16, 0.00010)
    b.inputs["Coat Weight"].default_value = 0.30
    b.inputs["Coat Roughness"].default_value = 0.16
    return m


def block_paint(name, rgb=(0.022, 0.034, 0.085)):
    """The plain dark block: dense dark-painted wood, satin, edges rubbed slightly paler (pointiness)."""
    m, nt, b = _new(name)
    o = _obj(nt)
    geo = _n(nt, "ShaderNodeNewGeometry")
    edge = _maprange(nt, geo.outputs["Pointiness"], 0.52, 0.6, 0.0, 1.0)
    n = _noise(nt, o, 180.0, 3.0, 0.55)
    col = _mix(nt, _maprange(nt, n, 0.35, 0.65, 0.0, 1.0), tuple(c * 0.85 for c in rgb), tuple(c * 1.15 for c in rgb))
    col = _mix(nt, _math(nt, "MULTIPLY", edge, 0.5), col, (0.07, 0.072, 0.075))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _math(nt, "ADD", _maprange(nt, n, 0.3, 0.7, 0.51, 0.59), _math(nt, "MULTIPLY", edge, 0.08)),
          b.inputs["Roughness"])
    _spec(b, 0.4)
    grain = _noise(nt, o, 60.0, 4.0, 0.6, mapping=(1.0, 1.0, 0.12))
    _bump(nt, b, grain, 0.05, 0.0002)
    return m


# ---------------------------------------------------------------- the lamp

def painted_metal(name, rgb=(0.010, 0.075, 0.045), rough=0.36):
    m, nt, b = _new(name)
    o = _obj(nt)
    n = _noise(nt, o, 90.0, 3.0, 0.6)
    _link(nt, _mix(nt, _maprange(nt, n, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.85 for c in rgb), tuple(c * 1.12 for c in rgb)),
          b.inputs["Base Color"])
    _link(nt, _maprange(nt, n, 0.3, 0.7, rough - 0.06, rough + 0.08), b.inputs["Roughness"])
    _spec(b, 0.5)
    _bump(nt, b, n, 0.03, 0.0002)
    return m


def enamel(name, rgb=(0.74, 0.68, 0.55), rough=0.32):
    m, nt, b = _new(name)
    o = _obj(nt)
    n = _noise(nt, o, 70.0, 3.0, 0.6)
    _link(nt, _mix(nt, _maprange(nt, n, 0.4, 0.7, 0.0, 1.0), rgb, tuple(c * 0.86 for c in rgb)), b.inputs["Base Color"])
    _link(nt, _maprange(nt, n, 0.3, 0.7, rough - 0.05, rough + 0.08), b.inputs["Roughness"])
    _spec(b, 0.5)
    return m


def fabric_cord(name, rgb=(0.16, 0.020, 0.022)):
    m, nt, b = _new(name)
    o = _obj(nt)
    x, y, z = _xyz(nt, o)
    weave = _math(nt, "SINE", _math(nt, "MULTIPLY", z, 2600.0))
    _link(nt, _mix(nt, _maprange(nt, weave, -1.0, 1.0, 0.0, 1.0), rgb, tuple(c * 1.6 for c in rgb)), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    _spec(b, 0.25)
    _bump(nt, b, weave, 0.2, 0.0002)
    return m


def glow(name, rgb, strength):
    """A frosted bulb: emission seen by the camera and in reflections (the lamp's light itself is the spot)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    em = _n(nt, "ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1.0)
    em.inputs["Strength"].default_value = strength
    _link(nt, em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    try:
        m.cycles.emission_sampling = "NONE"
    except AttributeError:
        pass
    return m


# ---------------------------------------------------------------- cards

def card_stack(name, back=(0.030, 0.075, 0.26), edge=(0.62, 0.55, 0.42)):
    """Face-down plain cards: the top is a plain dark back (no print, no pattern, no text), the sides show the
    layered paper edges; matt and slightly warm-grey paper, slightly dirtied."""
    m, nt, b = _new(name)
    o = _obj(nt)
    x, y, z = _xyz(nt, o)
    geo = _n(nt, "ShaderNodeNewGeometry")
    nz = _xyz(nt, geo.outputs["Normal"])[2]
    up = _maprange(nt, _math(nt, "ABSOLUTE", nz), 0.6, 0.9, 0.0, 1.0)
    layers = _math(nt, "SINE", _math(nt, "MULTIPLY", z, 2.0 * math.pi / 0.00032))
    side = _mix(nt, _maprange(nt, layers, -1.0, 1.0, 0.0, 1.0), tuple(c * 0.55 for c in edge), edge)
    dirt = _noise(nt, o, 120.0, 3.0, 0.6)
    side = _mix(nt, _maprange(nt, dirt, 0.4, 0.7, 0.0, 0.35), side, tuple(c * 0.6 for c in edge))
    top = _mix(nt, _maprange(nt, dirt, 0.35, 0.7, 0.0, 1.0), back, tuple(c * 1.25 for c in back))
    _link(nt, _mix(nt, up, side, top), b.inputs["Base Color"])
    _link(nt, _maprange(nt, dirt, 0.3, 0.7, 0.62, 0.78), b.inputs["Roughness"])
    _spec(b, 0.32)
    fibre = _noise(nt, o, 900.0, 2.0, 0.6)
    _bump(nt, b, fibre, 0.04, 0.0001)
    return m


# ---------------------------------------------------------------- passes

def matte_white(name="chain matte white"):
    """For the matte passes: white diffuse for camera rays, black for every other ray, so a light's matte is its
    direct light only (no bounce reaching a neighbour's pool)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    white = _n(nt, "ShaderNodeBsdfDiffuse")
    white.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    black = _n(nt, "ShaderNodeBsdfDiffuse")
    black.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1.0)
    lp = _n(nt, "ShaderNodeLightPath")
    mx = _n(nt, "ShaderNodeMixShader")
    _link(nt, lp.outputs["Is Camera Ray"], mx.inputs[0])
    _link(nt, black.outputs[0], mx.inputs[1])
    _link(nt, white.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def matte_emit(name="chain matte piece", value=1.0):
    """For the matte passes: the lit piece itself, white over its whole silhouette (value 1) or black (value 0, the
    other pieces). Camera rays only: a bounce ray that meets it sees black, so the white piece does not light the
    table or its neighbours in the matte."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    em = _n(nt, "ShaderNodeEmission")
    em.inputs["Color"].default_value = (value, value, value, 1.0)
    em.inputs["Strength"].default_value = 6.0         # through AgX at +2.5 EV: the piece lands on 255, not 240
    black = _n(nt, "ShaderNodeBsdfDiffuse")
    black.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1.0)
    lp = _n(nt, "ShaderNodeLightPath")
    mx = _n(nt, "ShaderNodeMixShader")
    _link(nt, lp.outputs["Is Camera Ray"], mx.inputs[0])
    _link(nt, black.outputs[0], mx.inputs[1])
    _link(nt, em.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    try:
        m.cycles.emission_sampling = "NONE"
    except AttributeError:
        pass
    return m
