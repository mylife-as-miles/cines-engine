"""Materials for the girl's room (Cycles, Principled BSDF). Patterns run in object space in metres, or in a cloth
piece's UV (its flat pattern, in metres), so nothing reads as one flat value: tone and roughness always vary a little.

Matt latex walls over drywall, satin enamel trim and doors, laminate oak strip floor, birch veneer, painted wood,
woven upholstery, a stitched cotton quilt, percale pillowcases, a chunky knit throw, a low-pile rug, linen curtains
that let the dusk through, polyester backpack cloth, a cotton-twill zip jacket, powder-coated lamp metal, a white TPE
cable, paper and book cloth, window glass, the dusk outside and a frosted hall fixture. Node helpers are copied from
the last film's home stage (home_mats.py) so this stage owns its own copy.
"""
import bpy  # noqa: F401  (first: bmesh and mathutils only exist once bpy is loaded)

M = {}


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


def _out(n, name=None):
    alias = {"Fac": "Factor", "Factor": "Fac"}
    outs = [o for o in n.outputs if o.enabled and (name is None or name in (o.name, o.identifier)
                                                   or alias.get(name) in (o.name, o.identifier))]
    return outs[0]


def _link(nt, a, b):
    nt.links.new(a, b)


def _maprange(nt, src, a, b, c, d):
    n = _n(nt, "ShaderNodeMapRange")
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


def _mix(nt, fac, a, b, blend="MIX", *, data_type="RGBA"):
    n = _n(nt, "ShaderNodeMix", data_type=data_type, blend_type=blend)
    socket_type = "VALUE" if data_type == "FLOAT" else "RGBA"
    fs = [i for i in n.inputs if i.name == "Factor" and i.type == "VALUE"][0]
    sa = [i for i in n.inputs if i.name == "A" and i.type == socket_type][0]
    sb = [i for i in n.inputs if i.name == "B" and i.type == socket_type][0]
    for s, v in ((fs, fac), (sa, a), (sb, b)):
        if isinstance(v, (int, float)):
            s.default_value = v
        elif isinstance(v, tuple):
            s.default_value = (*v[:3], 1.0)
        else:
            _link(nt, v, s)
    return [o for o in n.outputs if o.type == socket_type][0]


def _noise(nt, vec, scale, detail=2.0, rough=0.5, mapping=None, offset=None):
    n = _n(nt, "ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    if mapping or offset:
        mp = _n(nt, "ShaderNodeMapping")
        if mapping:
            mp.inputs["Scale"].default_value = mapping
        if offset:
            mp.inputs["Location"].default_value = offset
        _link(nt, vec, mp.inputs["Vector"])
        vec = mp.outputs["Vector"]
    _link(nt, vec, n.inputs["Vector"])
    return n.outputs["Fac"]


def _bump(nt, b, height, strength, distance, extra=None):
    n = _n(nt, "ShaderNodeBump")
    n.inputs["Strength"].default_value = strength
    n.inputs["Distance"].default_value = distance
    _link(nt, height, n.inputs["Height"])
    if extra is not None:
        _link(nt, extra, n.inputs["Normal"])
    _link(nt, n.outputs["Normal"], b.inputs["Normal"])
    return n


def _obj(nt):
    return _n(nt, "ShaderNodeTexCoord").outputs["Object"]


def _uv(nt):
    return _n(nt, "ShaderNodeTexCoord").outputs["UV"]


def _pos(nt):
    return _n(nt, "ShaderNodeNewGeometry").outputs["Position"]


def _xyz(nt, vec):
    s = _n(nt, "ShaderNodeSeparateXYZ")
    _link(nt, vec, s.inputs["Vector"])
    return s.outputs["X"], s.outputs["Y"], s.outputs["Z"]


def _combine(nt, v):
    c = _n(nt, "ShaderNodeCombineXYZ")
    for k in "XYZ":
        _link(nt, v, c.inputs[k])
    return c.outputs[0]


def _ao(nt, distance=0.35, inside=False):
    n = _n(nt, "ShaderNodeAmbientOcclusion", samples=4)
    n.inside = inside
    n.inputs["Distance"].default_value = distance
    return n.outputs["AO"]


def _band(nt, v, lo, hi, soft=0.002):
    """1 inside [lo, hi] along a scalar, soft edges."""
    return _math(nt, "MULTIPLY", _maprange(nt, v, lo - soft, lo + soft, 0.0, 1.0),
                 _maprange(nt, v, hi + soft, hi - soft, 0.0, 1.0))


def _weave(nt, vec, pitch=0.0007):
    """A plain-weave height field (0..1) from two crossed sines in a 2D coordinate (X, Y of `vec`)."""
    x, y, _ = _xyz(nt, vec)
    k = 3.14159 / pitch
    wa = _math(nt, "SINE", _math(nt, "MULTIPLY", x, k))
    we = _math(nt, "SINE", _math(nt, "MULTIPLY", y, k))
    return _maprange(nt, _math(nt, "MULTIPLY", wa, we), -1.0, 1.0, 0.0, 1.0)


def _remember(name, m):
    m.use_fake_user = True
    M[name] = m
    return m


# ---------------------------------------------------------------- general surfaces
def pbr(name, rgb, rough=(0.4, 0.55), metal=0.0, nscale=4.0, stretch=(1, 1, 1), cvar=0.1, bump=0.0, bscale=90.0,
        coat=0.0, sheen=0.0, grime=0.0, spec=0.5):
    """A principled surface with tone and roughness variation; `grime` darkens it into contact corners (AO)."""
    m, nt, b = _new(name)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.12
    b.inputs["Specular IOR Level"].default_value = spec
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
        b.inputs["Sheen Roughness"].default_value = 0.6
    o = _obj(nt)
    mp = _n(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = stretch
    _link(nt, o, mp.inputs["Vector"])
    v = mp.outputs["Vector"]
    _link(nt, _maprange(nt, _noise(nt, v, nscale, 4.0, 0.6), 0.32, 0.68, rough[0], rough[1]), b.inputs["Roughness"])
    dark = tuple(c * (1 - cvar) for c in rgb)
    lite = tuple(min(1.0, c * (1 + cvar)) for c in rgb)
    col = _mix(nt, _maprange(nt, _noise(nt, v, nscale * 0.37, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), dark, lite)
    if grime:
        col = _mix(nt, _maprange(nt, _ao(nt, 0.3), 0.3, 1.0, grime, 0.0), col, (0.0, 0.0, 0.0))
    _link(nt, col, b.inputs["Base Color"])
    if bump:
        _bump(nt, b, _noise(nt, v, bscale, 3.0, 0.6), bump, 0.0008)
    return _remember(name, m)


def wall_paint(name, rgb, rough=0.86, grime=0.25):
    """Matt latex on drywall: the roller's stipple (fine, 3 mm, visible at a raking light), broad waviness at the
    taped seams, a touch of grime into the corners. (20 Dec round 1: the earlier peel bump was too weak to show, and
    the walls read as clay.)"""
    m, nt, b = _new(name)
    o = _obj(nt)
    broad = _noise(nt, o, 1.4, 3.0, 0.55)
    stip = _noise(nt, o, 300.0, 4.0, 0.62)
    col = _mix(nt, _maprange(nt, broad, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.95 for c in rgb), tuple(min(1, c * 1.03) for c in rgb))
    col = _mix(nt, _maprange(nt, stip, 0.35, 0.65, 0.0, 0.06), col, tuple(c * 0.9 for c in rgb))
    if grime:
        col = _mix(nt, _maprange(nt, _ao(nt, 0.25), 0.35, 1.0, grime, 0.0), col, tuple(c * 0.45 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    r = _maprange(nt, broad, 0.3, 0.7, rough - 0.04, rough + 0.04)
    _link(nt, _math(nt, "ADD", r, _maprange(nt, stip, 0.3, 0.7, 0.03, -0.03)), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.3
    wave = _bump(nt, b, broad, 0.05, 0.0015)
    _bump(nt, b, stip, 0.6, 0.0002, extra=wave.outputs["Normal"])
    return _remember(name, m)


def enamel(name, rgb, rough=0.34, grime=0.3):
    """Satin enamel on wood or MDF: a gentle orange peel, sheen that varies, grey in the routed corners."""
    m, nt, b = _new(name)
    o = _obj(nt)
    var = _noise(nt, o, 7.0, 3.0, 0.6)
    col = _mix(nt, _maprange(nt, var, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.95 for c in rgb), rgb)
    col = _mix(nt, _maprange(nt, _ao(nt, 0.03), 0.4, 1.0, grime, 0.0), col, tuple(c * 0.5 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, var, 0.3, 0.7, rough - 0.06, rough + 0.08), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.42
    _bump(nt, b, _noise(nt, o, 140.0, 2.0, 0.5), 0.05, 0.0006)
    return _remember(name, m)


def oak_floor(name, strip=0.12, light=(0.16, 0.105, 0.065), dark=(0.07, 0.045, 0.028), rough=0.4):
    """Oak-look laminate strip flooring along local X: 12 cm strips, staggered butt joints, each strip its own tone
    and figure, a satin finish worn duller in the traffic lane, dark bevelled seams."""
    m, nt, b = _new(name)
    o = _obj(nt)
    x, y, z = _xyz(nt, o)
    row = _math(nt, "FLOOR", _math(nt, "DIVIDE", y, strip))
    wn = _n(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="1D")
    _link(nt, _math(nt, "MULTIPLY", row, 3.17), wn.inputs["W"])
    rnd = _out(wn, "Value")
    xs = _math(nt, "ADD", x, _math(nt, "MULTIPLY", rnd, 7.3))
    blen = 1.22
    bi = _math(nt, "FLOOR", _math(nt, "DIVIDE", xs, blen))
    wn2 = _n(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="2D")
    cv = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, row, cv.inputs["X"])
    _link(nt, bi, cv.inputs["Y"])
    _link(nt, cv.outputs[0], wn2.inputs["Vector"])
    brnd = _out(wn2, "Value")
    gv = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, _math(nt, "ADD", x, _math(nt, "MULTIPLY", brnd, 31.0)), gv.inputs["X"])
    _link(nt, _math(nt, "ADD", y, _math(nt, "MULTIPLY", brnd, 5.0)), gv.inputs["Y"])
    _link(nt, z, gv.inputs["Z"])
    grain = _noise(nt, gv.outputs[0], 1.0, 6.0, 0.62, mapping=(2.2, 70.0, 70.0))
    fleck = _noise(nt, gv.outputs[0], 1.0, 2.0, 0.6, mapping=(14.0, 600.0, 600.0))
    col = _mix(nt, _maprange(nt, grain, 0.3, 0.7, 0.0, 1.0), light, dark)
    col = _mix(nt, _maprange(nt, fleck, 0.6, 0.72, 0.0, 0.5), col, tuple(c * 0.6 for c in dark))
    tone = _maprange(nt, brnd, 0.0, 1.0, 0.8, 1.15)
    col = _mix(nt, 1.0, col, _combine(nt, tone), "MULTIPLY")
    fy = _math(nt, "FRACT", _math(nt, "DIVIDE", y, strip))
    seam_y = _math(nt, "MAXIMUM", _maprange(nt, fy, 0.0, 0.01, 1.0, 0.0), _maprange(nt, fy, 0.99, 1.0, 0.0, 1.0))
    fx = _math(nt, "FRACT", _math(nt, "DIVIDE", xs, blen))
    seam_x = _math(nt, "MAXIMUM", _maprange(nt, fx, 0.0, 0.0015, 1.0, 0.0), _maprange(nt, fx, 0.9985, 1.0, 0.0, 1.0))
    seam = _math(nt, "MAXIMUM", seam_y, seam_x)
    col = _mix(nt, _math(nt, "MULTIPLY", seam, 0.8), col, (0.01, 0.007, 0.005))
    wear = _maprange(nt, _noise(nt, o, 0.8, 3.0, 0.6), 0.45, 0.7, 0.0, 1.0)
    _link(nt, col, b.inputs["Base Color"])
    r = _math(nt, "ADD", rough, _math(nt, "MULTIPLY", wear, 0.16))
    r = _math(nt, "ADD", r, _maprange(nt, _noise(nt, o, 20.0, 3.0, 0.6), 0.3, 0.7, -0.05, 0.05))
    _link(nt, _math(nt, "ADD", r, _math(nt, "MULTIPLY", seam, 0.3), clamp=True), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.42
    h = _math(nt, "SUBTRACT", _math(nt, "MULTIPLY", grain, 0.25), _math(nt, "MULTIPLY", seam, 1.0))
    _bump(nt, b, h, 0.25, 0.0008)
    return _remember(name, m)


def veneer(name, light=(0.42, 0.34, 0.25), dark=(0.33, 0.255, 0.18), rough=0.38):
    """Birch veneer under a satin lacquer, grain along local X: fine growth lines about 3 mm apart (a wave texture
    bent by a slow noise), a broad soft figure, pores, low contrast, and the lacquer duller where hands rest along
    the front edge (local -Y). (20 Dec round 1: the earlier figure was one noise stretched 56:1, which read as streaky
    horizontal banding at the cable's close-up. Round 1 preview: at the cable camera's grazing angle the 3 mm lines
    foreshortened to under a pixel and the desk read as flat grey plastic, so the lines are 4.5 mm and darker and the
    figure broader and fuller.)"""
    m, nt, b = _new(name)
    o = _obj(nt)
    x, y, z = _xyz(nt, o)
    warp = _noise(nt, o, 1.0, 3.0, 0.55, mapping=(1.0, 4.0, 4.0))
    gv = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, _math(nt, "MULTIPLY", x, 0.06), gv.inputs["X"])
    _link(nt, _math(nt, "ADD", y, _math(nt, "MULTIPLY", warp, 0.035)), gv.inputs["Y"])
    _link(nt, z, gv.inputs["Z"])
    wv = _n(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="Y", wave_profile="SIN")
    wv.inputs["Scale"].default_value = 70.0           # Blender bands: period 0.314 / scale (4.5 mm)
    wv.inputs["Distortion"].default_value = 1.2
    wv.inputs["Detail"].default_value = 2.0
    wv.inputs["Detail Scale"].default_value = 1.5
    _link(nt, gv.outputs[0], wv.inputs["Vector"])
    lines = _out(wv, "Fac")
    figure = _noise(nt, o, 1.0, 3.0, 0.55, mapping=(1.0, 12.0, 12.0))
    pore = _noise(nt, o, 1.0, 2.0, 0.6, mapping=(150.0, 400.0, 400.0))
    col = _mix(nt, _maprange(nt, figure, 0.32, 0.68, 0.0, 1.0), light, dark)
    col = _mix(nt, _maprange(nt, lines, 0.5, 1.0, 0.0, 0.24), col, tuple(c * 0.8 for c in dark))
    col = _mix(nt, _maprange(nt, pore, 0.62, 0.72, 0.0, 0.18), col, tuple(c * 0.7 for c in dark))
    _link(nt, col, b.inputs["Base Color"])
    handwear = _maprange(nt, y, -0.27, -0.12, 1.0, 0.0)
    r = _maprange(nt, _noise(nt, o, 9.0, 3.0, 0.6), 0.3, 0.7, 0.33, 0.45)
    r = _math(nt, "ADD", r, _math(nt, "MULTIPLY", handwear, 0.1), clamp=True)
    _link(nt, r, b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.45
    b.inputs["Coat Weight"].default_value = 0.12
    b.inputs["Coat Roughness"].default_value = 0.3
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", lines, 0.3), _math(nt, "MULTIPLY", pore, -0.5))
    _bump(nt, b, h, 0.25, 0.0002)
    return _remember(name, m)


def fabric(name, rgb, rough=0.85, pitch=0.0008, sheen=0.35, bump=0.12, cvar=0.08, slub=0.25, uv=False, spec=0.25):
    """A woven cloth (upholstery, cotton, linen): a plain-weave bump at `pitch`, slubs along the warp, a slow
    tonal mottle and fibre sheen. `uv` follows a cloth piece's flat pattern instead of object space."""
    m, nt, b = _new(name)
    o = _uv(nt) if uv else _obj(nt)
    weave = _weave(nt, o, pitch)
    sl = _noise(nt, o, 1.0, 2.0, 0.5, mapping=(4.0, 160.0, 4.0))
    mott = _noise(nt, o, 3.0, 3.0, 0.6)
    col = _mix(nt, _maprange(nt, mott, 0.3, 0.7, 0.0, 1.0), tuple(c * (1 - cvar) for c in rgb), tuple(c * (1 + cvar) for c in rgb))
    col = _mix(nt, _maprange(nt, sl, 0.4, 0.7, 0.0, slub), col, tuple(c * 0.8 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, mott, 0.3, 0.7, rough - 0.04, rough + 0.04), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Sheen Roughness"].default_value = 0.5
    _bump(nt, b, _math(nt, "ADD", weave, _math(nt, "MULTIPLY", sl, 0.5)), bump, 0.0005)
    return _remember(name, m)


def quilt(name, rgb, box=0.24, rough=0.82):
    """A cotton comforter quilted in boxes (in the cloth's UV, metres): stitch lines sunk, the fill puffed between
    them, a percale weave, a little sheen. A tone darker in the stitch valleys."""
    m, nt, b = _new(name)
    o = _uv(nt)
    u, v, _ = _xyz(nt, o)
    fu = _math(nt, "FRACT", _math(nt, "DIVIDE", u, box))
    fv = _math(nt, "FRACT", _math(nt, "DIVIDE", v, box))
    du = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", fu, 0.5))     # 0.5 at a stitch, 0 mid-box
    dv = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", fv, 0.5))
    d = _math(nt, "MAXIMUM", du, dv)
    puff = _maprange(nt, _math(nt, "POWER", _math(nt, "MULTIPLY", d, 2.0), 3.0), 0.0, 1.0, 1.0, 0.0)
    stitch = _maprange(nt, d, 0.485, 0.5, 0.0, 1.0)
    weave = _weave(nt, o, 0.0005)
    mott = _noise(nt, o, 2.0, 3.0, 0.6)
    col = _mix(nt, _maprange(nt, mott, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.95 for c in rgb), tuple(c * 1.04 for c in rgb))
    col = _mix(nt, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", 1.0, puff), 0.25), col, tuple(c * 0.75 for c in rgb))
    col = _mix(nt, _math(nt, "MULTIPLY", stitch, 0.35), col, tuple(c * 0.7 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.25
    b.inputs["Sheen Weight"].default_value = 0.4
    b.inputs["Sheen Roughness"].default_value = 0.45
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", puff, 1.0), _math(nt, "MULTIPLY", weave, 0.02))
    _bump(nt, b, h, 0.55, 0.012)
    return _remember(name, m)


def knit(name, rgb, col_w=0.014, row_h=0.011, uv=False):
    """A chunky knit throw: columns of V stitches (knit side), purl gaps between the columns, heathered yarn."""
    m, nt, b = _new(name)
    o = _uv(nt) if uv else _obj(nt)
    x, y, _ = _xyz(nt, o)
    c = _math(nt, "FRACT", _math(nt, "DIVIDE", x, col_w))
    s = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", c, 0.5))
    phase = _math(nt, "ADD", _math(nt, "DIVIDE", y, row_h), _math(nt, "MULTIPLY", s, 1.1))
    vee = _maprange(nt, _math(nt, "SINE", _math(nt, "MULTIPLY", phase, 6.2832)), -1.0, 1.0, 0.0, 1.0)
    gap = _maprange(nt, s, 0.42, 0.5, 1.0, 0.0)
    h = _math(nt, "MULTIPLY", vee, gap)
    heather = _noise(nt, o, 220.0, 2.0, 0.6)
    col = _mix(nt, _maprange(nt, heather, 0.3, 0.7, 0.0, 1.0), tuple(cc * 0.85 for cc in rgb), tuple(cc * 1.15 for cc in rgb))
    col = _mix(nt, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", 1.0, h), 0.5), col, tuple(cc * 0.45 for cc in rgb))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.92
    b.inputs["Specular IOR Level"].default_value = 0.15
    b.inputs["Sheen Weight"].default_value = 0.6
    b.inputs["Sheen Roughness"].default_value = 0.6
    _bump(nt, b, h, 0.6, 0.004)
    return _remember(name, m)


def rug(name, field=(0.2, 0.2, 0.195), border=(0.09, 0.092, 0.095), size=(1.7, 1.15), band=(0.05, 0.09), lattice=0.2,
        lines=0.22, edge=(0.05, 0.05, 0.05)):
    """A low-pile wool rug, matt: a pale field with a slow mottle and a faint, worn diamond lattice (a few per cent
    darker, broken by wear), one plain darker band in from the edge, a dark binding, a dense pile bump and fibre
    sheen. No motif that reads as a picture or a letter."""
    m, nt, b = _new(name)
    o = _obj(nt)
    x, y, _ = _xyz(nt, o)
    ex = _math(nt, "SUBTRACT", size[0] / 2, _math(nt, "ABSOLUTE", x))
    ey = _math(nt, "SUBTRACT", size[1] / 2, _math(nt, "ABSOLUTE", y))
    e = _math(nt, "MINIMUM", ex, ey)
    inband = _band(nt, e, band[0], band[1], 0.003)
    binding = _maprange(nt, e, 0.012, 0.009, 0.0, 1.0)
    pile = _noise(nt, o, 900.0, 2.0, 0.6)
    mott = _noise(nt, o, 2.5, 4.0, 0.6)
    pair = []
    for sgn in (1.0, -1.0):
        d = _math(nt, "ADD", x, _math(nt, "MULTIPLY", y, sgn))
        f = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _math(nt, "FRACT", _math(nt, "DIVIDE", d, lattice)), 0.5))
        pair.append(_maprange(nt, f, 0.43, 0.47, 0.0, 1.0))
    lat = _math(nt, "MAXIMUM", pair[0], pair[1])
    lat = _math(nt, "MULTIPLY", lat, _band(nt, e, band[1] + 0.03, 9.0, 0.01))
    wear = _maprange(nt, _noise(nt, o, 6.0, 3.0, 0.6), 0.35, 0.65, 0.3, 1.0)
    col = _mix(nt, _maprange(nt, mott, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.88 for c in field), tuple(c * 1.08 for c in field))
    col = _mix(nt, _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", lat, wear), lines), col, border)
    col = _mix(nt, inband, col, border)
    col = _mix(nt, binding, col, edge)
    col = _mix(nt, _maprange(nt, pile, 0.3, 0.7, 0.0, 0.3), col, tuple(c * 1.25 for c in field))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.94
    b.inputs["Sheen Weight"].default_value = 0.45
    b.inputs["Sheen Roughness"].default_value = 0.5
    b.inputs["Specular IOR Level"].default_value = 0.0
    _bump(nt, b, _math(nt, "SUBTRACT", pile, _math(nt, "MULTIPLY", lat, 0.25)), 0.3, 0.001)
    return _remember(name, m)


def curtain(name, rgb=(0.3, 0.31, 0.32), trans=0.35):
    """Linen curtain: woven, matt, and translucent so the dusk glows through where it hangs beside the glass."""
    fabric(name + "_f", rgb, rough=0.88, pitch=0.0009, sheen=0.3, bump=0.1)
    m = M.pop(name + "_f")
    m.name = name
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tl = _n(nt, "ShaderNodeBsdfTranslucent")
    tl.inputs["Color"].default_value = (rgb[0] * 0.9, rgb[1] * 0.95, rgb[2], 1)
    mx = _n(nt, "ShaderNodeMixShader")
    mx.inputs[0].default_value = trans
    out = nt.nodes["Material Output"]
    _link(nt, b.outputs[0], mx.inputs[1])
    _link(nt, tl.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], out.inputs["Surface"])
    return _remember(name, m)


def nylon(name, rgb, rough=(0.6, 0.75), pitch=0.0009, strength=0.15):
    """Backpack cloth, 600D polyester: a coarse basket weave (crossed sines at `pitch` in all three object planes, so
    it reads on every face), the yarn's irregularity (a wave texture along the warp plus a fine noise at ~600 per
    metre), a slow tone mottle, a little synthetic sheen, dust low down. Zips, piping and straps are geometry
    (girl_room_props.backpack)."""
    m, nt, b = _new(name)
    o = _obj(nt)
    x, y, z = _xyz(nt, o)
    k = 3.14159 / pitch
    sx, sy, sz = (_math(nt, "SINE", _math(nt, "MULTIPLY", c, k)) for c in (x, y, z))
    weave = _math(nt, "ADD", _math(nt, "ADD", _math(nt, "MULTIPLY", sx, sz), _math(nt, "MULTIPLY", sy, sz)),
                  _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", sx, sy), 0.5))
    weave = _maprange(nt, weave, -1.5, 1.5, 0.0, 1.0)
    wv = _n(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="DIAGONAL", wave_profile="SIN")
    wv.inputs["Scale"].default_value = 90.0
    wv.inputs["Distortion"].default_value = 3.0
    wv.inputs["Detail"].default_value = 2.0
    _link(nt, o, wv.inputs["Vector"])
    yarn = _out(wv, "Fac")
    fine = _noise(nt, o, 600.0, 2.0, 0.6)
    mott = _noise(nt, o, 6.0, 3.0, 0.6)
    col = _mix(nt, _maprange(nt, mott, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.88 for c in rgb), tuple(c * 1.1 for c in rgb))
    col = _mix(nt, _maprange(nt, weave, 0.2, 0.8, 0.0, 0.25), col, tuple(c * 1.3 for c in rgb))
    col = _mix(nt, _maprange(nt, z, 0.0, 0.06, 0.3, 0.0), col, (0.1, 0.1, 0.098))
    _link(nt, col, b.inputs["Base Color"])
    rgh = _maprange(nt, mott, 0.3, 0.7, rough[0], rough[1])
    rgh = _math(nt, "ADD", rgh, _maprange(nt, weave, 0.0, 1.0, 0.03, -0.03))
    _link(nt, rgh, b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.4
    b.inputs["Sheen Weight"].default_value = 0.25
    b.inputs["Sheen Roughness"].default_value = 0.45
    h = _math(nt, "ADD", weave, _math(nt, "ADD", _math(nt, "MULTIPLY", yarn, 0.35), _math(nt, "MULTIPLY", fine, 0.4)))
    _bump(nt, b, h, strength, 0.0006)
    return _remember(name, m)


def zip_coil(name, rgb=(0.014, 0.014, 0.015)):
    """A coil zip's teeth: dark nylon, ridged across its length (object space), a little glossier than the cloth."""
    m, nt, b = _new(name)
    o = _obj(nt)
    x, y, z = _xyz(nt, o)
    ridge = _maprange(nt, _math(nt, "SINE", _math(nt, "MULTIPLY", _math(nt, "ADD", _math(nt, "ADD", x, y), z), 1500.0)),
                      -1.0, 1.0, 0.0, 1.0)
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = 0.4
    b.inputs["Specular IOR Level"].default_value = 0.5
    _bump(nt, b, ridge, 0.5, 0.0006)
    return _remember(name, m)


def roof_dark(name, rgb=(0.03, 0.032, 0.036), sky=(0.2, 0.3, 0.46), body=0.035, rim=0.12, ridge_z=3.0, rim_h=0.25):
    """A neighbour's dark roof and walls seen against the dusk: dark asphalt, holding a value above black from the
    sky's light on faces that look up (an emission term standing in for the sky dome), and a faint cold rim along
    the ridge, where the sky behind catches the shingle edges."""
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = 0.85
    geo = _n(nt, "ShaderNodeNewGeometry")
    _, _, nz = _xyz(nt, geo.outputs["Normal"])
    _, _, pz = _xyz(nt, geo.outputs["Position"])
    up = _maprange(nt, nz, 0.0, 1.0, 0.25, 1.0)
    rimf = _maprange(nt, pz, ridge_z - rim_h, ridge_z, 0.0, 1.0)
    s = _math(nt, "ADD", _math(nt, "MULTIPLY", up, body), _math(nt, "MULTIPLY", _math(nt, "POWER", rimf, 3.0), rim))
    b.inputs["Emission Color"].default_value = (*sky, 1)
    _link(nt, s, b.inputs["Emission Strength"])
    return _remember(name, m)


def leaf(name, rgb=(0.03, 0.05, 0.036), rough=0.45):
    """A succulent's leaf (the shelf's snake plant): waxy, darker banding across the blade, a paler margin."""
    m, nt, b = _new(name)
    o = _obj(nt)
    x, y, z = _xyz(nt, o)
    band = _maprange(nt, _math(nt, "SINE", _math(nt, "ADD", _math(nt, "MULTIPLY", z, 140.0),
                                                 _math(nt, "MULTIPLY", _noise(nt, o, 30.0, 2.0, 0.5), 4.0))), -1.0, 1.0, 0.0, 1.0)
    col = _mix(nt, _math(nt, "MULTIPLY", band, 0.4), rgb, tuple(c * 0.55 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.5
    b.inputs["Coat Weight"].default_value = 0.2
    b.inputs["Coat Roughness"].default_value = 0.3
    return _remember(name, m)


def jacket(name, rgb, zip_u=0.0, zip_v=(-0.56, -0.03), hem=0.5, cuff=0.72, collar=(0.035, 0.1)):
    """A cotton-twill zip jacket, in its flat pattern's UV (metres; u across the shoulders, v down the body, v = 0 at
    the shoulder fold, the front half at v < 0): a diagonal twill, ribbed bands at the hem (|v| > hem) and the cuffs
    (|u| > cuff), a collar band, and a dark metal zip down the front's centre with its tape and teeth."""
    m, nt, b = _new(name)
    o = _uv(nt)
    u, v, _ = _xyz(nt, o)
    tw = _maprange(nt, _math(nt, "SINE", _math(nt, "MULTIPLY", _math(nt, "ADD", u, v), 2400.0)), -1.0, 1.0, 0.0, 1.0)
    au, av = _math(nt, "ABSOLUTE", u), _math(nt, "ABSOLUTE", v)
    body = _maprange(nt, au, 0.245, 0.235, 0.0, 1.0)
    hem_m = _math(nt, "MULTIPLY", _maprange(nt, av, hem - 0.002, hem + 0.002, 0.0, 1.0), body)
    cuff_m = _maprange(nt, au, cuff - 0.002, cuff + 0.002, 0.0, 1.0)
    rib_band = _math(nt, "MAXIMUM", hem_m, cuff_m)
    coll = _math(nt, "MULTIPLY", _band(nt, au, -1.0, collar[1], 0.003), _band(nt, av, -1.0, collar[0], 0.003))
    rib_band = _math(nt, "MAXIMUM", rib_band, coll)
    rib_coord = _math(nt, "ADD", _math(nt, "MULTIPLY", u, _math(nt, "SUBTRACT", 1.0, cuff_m)), _math(nt, "MULTIPLY", v, cuff_m))
    rib = _maprange(nt, _math(nt, "SINE", _math(nt, "MULTIPLY", rib_coord, 1300.0)), -1.0, 1.0, 0.0, 1.0)
    dz = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", u, zip_u))
    on_front = _band(nt, v, zip_v[0], zip_v[1], 0.002)
    tape = _math(nt, "MULTIPLY", _maprange(nt, dz, 0.009, 0.007, 0.0, 1.0), on_front)
    teeth_zone = _math(nt, "MULTIPLY", _maprange(nt, dz, 0.0035, 0.0025, 0.0, 1.0), on_front)
    teeth = _maprange(nt, _math(nt, "SINE", _math(nt, "MULTIPLY", v, 1900.0)), -0.2, 0.6, 0.0, 1.0)
    mott = _noise(nt, o, 4.0, 3.0, 0.6)
    col = _mix(nt, _maprange(nt, mott, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.86 for c in rgb), tuple(c * 1.12 for c in rgb))
    col = _mix(nt, _math(nt, "MULTIPLY", rib_band, 0.25), col, tuple(c * 0.78 for c in rgb))
    col = _mix(nt, tape, col, (0.012, 0.012, 0.013))
    col = _mix(nt, teeth_zone, col, (0.09, 0.09, 0.095))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _mix(nt, teeth_zone, 0.86, 0.38, data_type="FLOAT"), b.inputs["Roughness"])
    _link(nt, _math(nt, "MULTIPLY", teeth_zone, 0.8), b.inputs["Metallic"])
    b.inputs["Specular IOR Level"].default_value = 0.3
    b.inputs["Sheen Weight"].default_value = 0.35
    b.inputs["Sheen Roughness"].default_value = 0.5
    h = _mix(nt, rib_band, _math(nt, "MULTIPLY", tw, 0.4), rib, data_type="FLOAT")
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", teeth_zone, teeth), 1.5))
    h = _math(nt, "SUBTRACT", h, _math(nt, "MULTIPLY", tape, 0.3))
    _bump(nt, b, h, 0.25, 0.0008)
    return _remember(name, m)


def powder(name, rgb, rough=0.48):
    """Powder-coated steel (the lamp): a fine orange-peel texture, satin, slightly paler where worn on edges."""
    m, nt, b = _new(name)
    o = _obj(nt)
    peel = _noise(nt, o, 260.0, 3.0, 0.6)
    var = _noise(nt, o, 12.0, 3.0, 0.6)
    _link(nt, _mix(nt, _maprange(nt, var, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.9 for c in rgb), tuple(c * 1.1 for c in rgb)),
          b.inputs["Base Color"])
    _link(nt, _maprange(nt, var, 0.3, 0.7, rough - 0.05, rough + 0.06), b.inputs["Roughness"])
    b.inputs["Metallic"].default_value = 0.15
    b.inputs["Specular IOR Level"].default_value = 0.5
    _bump(nt, b, peel, 0.06, 0.0003)
    return _remember(name, m)


def plastic(name, rgb, rough=0.45, spec=0.4):
    m, nt, b = _new(name)
    o = _obj(nt)
    _link(nt, _maprange(nt, _noise(nt, o, 60.0, 3.0, 0.6), 0.3, 0.7, rough - 0.06, rough + 0.06), b.inputs["Roughness"])
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Specular IOR Level"].default_value = spec
    return _remember(name, m)


def metal(name, rgb=(0.55, 0.56, 0.57), rough=0.3, brushed=True):
    """Brushed nickel / steel: metallic, the brush along local Z, faint smudges."""
    m, nt, b = _new(name)
    o = _obj(nt)
    b.inputs["Metallic"].default_value = 1.0
    br = _noise(nt, o, 1.0, 2.0, 0.5, mapping=(800.0, 800.0, 6.0)) if brushed else _noise(nt, o, 400.0, 2.0, 0.5)
    smear = _maprange(nt, _noise(nt, o, 18.0, 4.0, 0.6), 0.5, 0.75, 0.0, 1.0)
    r = _math(nt, "ADD", rough, _maprange(nt, br, 0.3, 0.7, -0.05, 0.05))
    _link(nt, _math(nt, "ADD", r, _math(nt, "MULTIPLY", smear, 0.12)), b.inputs["Roughness"])
    _link(nt, _mix(nt, smear, rgb, tuple(c * 0.85 for c in rgb)), b.inputs["Base Color"])
    return _remember(name, m)


def paper(name, rgb=(0.62, 0.6, 0.55), rough=0.88, pages=False):
    """Matt paper, slightly warm: felted tooth, faint mottling. `pages`: the edge of a book block, fine lines of
    leaves along local Z."""
    m, nt, b = _new(name)
    o = _obj(nt)
    mott = _noise(nt, o, 30.0, 4.0, 0.6)
    col = _mix(nt, _maprange(nt, mott, 0.3, 0.7, 0.0, 0.08), rgb, tuple(c * 0.86 for c in rgb))
    h = _noise(nt, o, 1400.0, 3.0, 0.65)
    if pages:
        lines = _noise(nt, o, 1.0, 2.0, 0.5, mapping=(3.0, 3.0, 2500.0))
        col = _mix(nt, _maprange(nt, lines, 0.35, 0.65, 0.0, 0.25), col, tuple(c * 0.7 for c in rgb))
        h = _math(nt, "ADD", h, lines)
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.3
    _bump(nt, b, h, 0.05, 0.00015)
    return _remember(name, m)


def contact(name, radius, alpha=0.3, rgb=(0.004, 0.004, 0.004), aspect=1.0):
    """A soft contact-shadow decal: a dark disc (ellipse with `aspect` = y / x) fading from `alpha` to nothing."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    o = _obj(nt)
    x, y, _ = _xyz(nt, o)
    y = _math(nt, "DIVIDE", y, aspect)
    r = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", x, x), _math(nt, "MULTIPLY", y, y)))
    t = _maprange(nt, r, 0.0, radius, 1.0, 0.0)
    a = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", t, t), alpha)
    df = _n(nt, "ShaderNodeBsdfDiffuse")
    df.inputs["Color"].default_value = (*rgb, 1)
    tr = _n(nt, "ShaderNodeBsdfTransparent")
    mx = _n(nt, "ShaderNodeMixShader")
    _link(nt, a, mx.inputs[0])
    _link(nt, tr.outputs[0], mx.inputs[1])
    _link(nt, df.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return _remember(name, m)


def glass(name, tint=(0.9, 0.92, 0.94), refl=0.05):
    """Window glass: transparent, reflecting the room by Fresnel, a faint film of grime."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    tr = _n(nt, "ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (*tint, 1)
    gl = _n(nt, "ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.02
    lw = _n(nt, "ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.1
    smudge = _maprange(nt, _noise(nt, _obj(nt), 3.0, 5.0, 0.6), 0.4, 0.75, 0.0, 0.03)
    fac = _math(nt, "ADD", _math(nt, "ADD", _math(nt, "MULTIPLY", _out(lw, "Fresnel"), 0.85), refl), smudge, clamp=True)
    mx = _n(nt, "ShaderNodeMixShader")
    _link(nt, fac, mx.inputs[0])
    _link(nt, tr.outputs[0], mx.inputs[1])
    _link(nt, gl.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return _remember(name, m)


def glow(name, rgb, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = _n(nt, "ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    em.inputs["Strength"].default_value = strength
    _link(nt, em.outputs[0], nt.nodes["Material Output"].inputs[0])
    m.cycles.emission_sampling = "NONE"
    return _remember(name, m)


def frosted(name, rgb, strength):
    """A frosted glass dome lit from inside: brightest at its centre (facing down), dimmer to the rim."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = _n(nt, "ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    geo = _n(nt, "ShaderNodeNewGeometry")
    _, _, nz = _xyz(nt, geo.outputs["Normal"])
    s = _maprange(nt, nz, -1.0, 0.0, strength, strength * 0.35)
    mott = _maprange(nt, _noise(nt, _obj(nt), 60.0, 2.0, 0.5), 0.3, 0.7, 0.92, 1.05)
    _link(nt, _math(nt, "MULTIPLY", s, mott), em.inputs["Strength"])
    _link(nt, em.outputs[0], nt.nodes["Material Output"].inputs[0])
    m.cycles.emission_sampling = "NONE"
    return _remember(name, m)


def dusk(name, horizon=(0.2, 0.3, 0.46), zenith=(0.03, 0.06, 0.15), ridge=(0.012, 0.018, 0.032), strength=1.0,
         z_h=-1.0, z_top=22.0, ridge_base=0.0, ridge_amp=5.0):
    """The sky outside at the end of dusk, as an emitting backdrop in world space (X along, Z up): pale cold blue
    at the horizon deepening to dark blue overhead, and a far mountain range as a dark blue-grey silhouette along
    the bottom whose ridge line wanders (noise in X), a touch paler at its crest (air between)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = _n(nt, "ShaderNodeEmission")
    p = _pos(nt)
    x, _, z = _xyz(nt, p)
    t = _math(nt, "POWER", _maprange(nt, z, z_h, z_top, 0.0, 1.0), 0.6)
    sky = _mix(nt, t, horizon, zenith)
    rv = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, _math(nt, "MULTIPLY", x, 0.06), rv.inputs["X"])
    n1 = _noise(nt, rv.outputs[0], 1.0, 4.0, 0.55)
    line = _math(nt, "ADD", ridge_base, _math(nt, "MULTIPLY", _maprange(nt, n1, 0.25, 0.75, 0.0, 1.0), ridge_amp))
    below = _maprange(nt, _math(nt, "SUBTRACT", z, line), 0.05, -0.05, 0.0, 1.0)
    crest = _maprange(nt, _math(nt, "SUBTRACT", line, z), 0.0, 2.5, 1.0, 0.0)
    mount = _mix(nt, crest, ridge, tuple(c * 1.8 for c in ridge))
    col = _mix(nt, below, sky, mount)
    _link(nt, col, em.inputs["Color"])
    em.inputs["Strength"].default_value = strength
    _link(nt, em.outputs[0], nt.nodes["Material Output"].inputs[0])
    m.cycles.emission_sampling = "NONE"
    return _remember(name, m)
