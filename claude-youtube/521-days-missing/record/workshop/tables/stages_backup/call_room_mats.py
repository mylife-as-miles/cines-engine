"""Materials for the call room (Cycles, Principled BSDF): see call_room.py.

Copied from this film's courtroom_mats.py and cut down or changed (the node helpers, plaster, carpet, satin, clear
glass and matte are that file's; the rest is new). Patterns work in object or world space, in metres, and nothing
reads as one flat value.

    table_veneer  the long table's top: flat-cut walnut leaves along X, each leaf its own tone, long wandering grain,
                  short dark pores you can see at a metre, a satin lacquer whose gloss changes with the grain, rubbed
                  where forearms lie along the edges, faint hairlines and the smears of a wiped table
    plaster       painted board walls: roller texture, slow value drift, darker in the corners
    ceiling_tile  mineral-fibre tiles: pits and fissures
    carpet        loop-pile carpet tiles
    cloth         the chairs' upholstery: a fleck, a weave bump, a little sheen on the turned edges
    satin         painted metal and moulded plastic
    slat          the blinds' painted slats
    screen        the laptop's face: a plain soft light, brightest a little above the middle, nothing on it, ever
    lens          the speakerphone's small lamp
    night         what the windows look onto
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
    if isinstance(c, (int, float)):
        n.inputs["To Min"].default_value = c
    else:
        _link(nt, c, n.inputs["To Min"])
    if isinstance(d, (int, float)):
        n.inputs["To Max"].default_value = d
    else:
        _link(nt, d, n.inputs["To Max"])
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
    fs = [i for i in n.inputs if i.name == "Factor" and i.type == "VALUE"][0]
    sa = [i for i in n.inputs if i.name == "A" and i.type == "RGBA"][0]
    sb = [i for i in n.inputs if i.name == "B" and i.type == "RGBA"][0]
    for s, v in ((fs, fac), (sa, a), (sb, b)):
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


def _world(nt):
    return _n(nt, "ShaderNodeNewGeometry").outputs["Position"]


def _xyz(nt, vec):
    s = _n(nt, "ShaderNodeSeparateXYZ")
    _link(nt, vec, s.inputs["Vector"])
    return s.outputs["X"], s.outputs["Y"], s.outputs["Z"]


def _ao(nt, distance=0.35):
    n = _n(nt, "ShaderNodeAmbientOcclusion", samples=4)
    n.inputs["Distance"].default_value = distance
    return n.outputs["AO"]


def _rand(nt):
    return _n(nt, "ShaderNodeObjectInfo").outputs["Random"]


def _vadd(nt, vec, offset):
    n = _n(nt, "ShaderNodeVectorMath", operation="ADD")
    _link(nt, vec, n.inputs[0])
    if isinstance(offset, tuple):
        n.inputs[1].default_value = offset
    else:
        _link(nt, offset, n.inputs[1])
    return n.outputs["Vector"]


def _vscale(nt, vec, s):
    n = _n(nt, "ShaderNodeVectorMath", operation="SCALE")
    _link(nt, vec, n.inputs[0])
    if isinstance(s, (int, float)):
        n.inputs["Scale"].default_value = s
    else:
        _link(nt, s, n.inputs["Scale"])
    return n.outputs["Vector"]


def _brick(nt, vec, w, h, mortar, c1, c2, cm, offset=0.0, smooth=0.2):
    br = _n(nt, "ShaderNodeTexBrick", offset=offset, squash=1.0)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = mortar
    br.inputs["Mortar Smooth"].default_value = smooth
    br.inputs["Brick Width"].default_value = w
    br.inputs["Row Height"].default_value = h
    br.inputs["Bias"].default_value = 0.0
    br.inputs["Color1"].default_value = (*c1, 1)
    br.inputs["Color2"].default_value = (*c2, 1)
    br.inputs["Mortar"].default_value = (*cm, 1)
    _link(nt, vec, br.inputs["Vector"])
    return _out(br, "Color"), _out(br, "Fac")


# ---------------------------------------------------------------- surfaces
def table_veneer(name, light=(0.118, 0.092, 0.072), dark=(0.040, 0.030, 0.024), leaf=0.30, y0=-1.42, edges=(-1.42, -0.22),
                 rough=(0.30, 0.44), seam=0.0007):
    """The table top (object space = world, the grain along X). `leaf`: the width of a veneer leaf; `edges`: the y of
    the two long edges, where sleeves have rubbed the lacquer."""
    m, nt, b = _new(name)
    o = _obj(nt)
    x, y, z = _xyz(nt, o)
    u = _math(nt, "DIVIDE", _math(nt, "SUBTRACT", y, y0), leaf)
    idx = _math(nt, "FLOOR", u)
    wn = _n(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="1D")
    _link(nt, _math(nt, "ADD", _math(nt, "MULTIPLY", idx, 7.31), 2.17), wn.inputs["W"])
    rnd = _out(wn, "Value")
    # each leaf reads its own stretch of the log
    cv = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, _math(nt, "ADD", x, _math(nt, "MULTIPLY", rnd, 11.0)), cv.inputs["X"])
    _link(nt, _math(nt, "ADD", y, _math(nt, "MULTIPLY", idx, 3.7)), cv.inputs["Y"])
    v = cv.outputs["Vector"]
    # flat-cut figure: contour lines of a slow field stretched along the leaf, so they close into long cathedrals
    field = _noise(nt, v, 1.0, 2.0, 0.45, mapping=(0.55, 5.5, 1.0))
    wob = _noise(nt, v, 1.0, 3.0, 0.6, mapping=(5.0, 42.0, 1.0))
    f = _math(nt, "ADD", _math(nt, "MULTIPLY", field, 17.0), _math(nt, "MULTIPLY", wob, 0.75))
    t = _math(nt, "FRACT", f)
    late = _math(nt, "MULTIPLY", _maprange(nt, t, 0.35, 0.86, 0.0, 1.0), _maprange(nt, t, 0.97, 0.88, 0.0, 1.0))
    late = _math(nt, "MULTIPLY", late, _maprange(nt, _noise(nt, v, 1.0, 2.0, 0.5, mapping=(1.2, 9.0, 1.0)), 0.3, 0.7, 0.35, 1.0))
    # pores: short dashes along the grain, 2-4 cm long and under a millimetre wide, denser in the late wood
    p1 = _noise(nt, v, 1.0, 1.0, 0.5, mapping=(34.0, 820.0, 1.0))
    pore = _maprange(nt, p1, 0.60, 0.70, 0.0, 1.0)
    fibre = _noise(nt, v, 1.0, 3.0, 0.65, mapping=(9.0, 240.0, 1.0))
    k = _math(nt, "ADD", _math(nt, "MULTIPLY", late, 0.55), _math(nt, "MULTIPLY", _maprange(nt, fibre, 0.3, 0.7, 0.0, 1.0), 0.30),
              clamp=True)
    col = _mix(nt, k, light, dark)
    col = _mix(nt, _math(nt, "MULTIPLY", pore, 0.55), col, tuple(c * 0.45 for c in dark))
    tone = _math(nt, "MULTIPLY", _maprange(nt, rnd, 0.0, 1.0, 0.84, 1.16), _maprange(nt, _noise(nt, o, 1.3, 3.0, 0.5), 0.3, 0.7, 0.9, 1.08))
    gry = _n(nt, "ShaderNodeCombineColor")
    for s in ("Red", "Green", "Blue"):
        _link(nt, tone, gry.inputs[s])
    col = _mix(nt, 1.0, col, gry.outputs[0], "MULTIPLY")
    # the joint between leaves: a hairline
    fr = _math(nt, "FRACT", u)
    d = _math(nt, "MULTIPLY", _math(nt, "MINIMUM", fr, _math(nt, "SUBTRACT", 1.0, fr)), leaf)
    joint = _maprange(nt, d, 0.0, seam, 1.0, 0.0)
    col = _mix(nt, _math(nt, "MULTIPLY", joint, 0.6), col, tuple(c * 0.3 for c in dark))
    # gloss: the grain, slow drift, wiped smears, sleeves along the long edges
    rr = _maprange(nt, k, 0.0, 1.0, rough[0], rough[1])
    rr = _math(nt, "ADD", rr, _maprange(nt, _noise(nt, o, 2.4, 4.0, 0.6), 0.3, 0.7, -0.05, 0.07))
    turn = _n(nt, "ShaderNodeMapping")
    turn.inputs["Rotation"].default_value = (0.0, 0.0, 0.5)
    _link(nt, o, turn.inputs["Vector"])
    smear = _noise(nt, turn.outputs["Vector"], 1.0, 3.0, 0.55, mapping=(1.6, 14.0, 1.0))
    rr = _math(nt, "ADD", rr, _math(nt, "MULTIPLY", _maprange(nt, smear, 0.52, 0.72, 0.0, 1.0), 0.09))
    e0 = _maprange(nt, y, edges[0], edges[0] + 0.24, 1.0, 0.0)
    e1 = _maprange(nt, y, edges[1] - 0.24, edges[1], 0.0, 1.0)
    rub = _math(nt, "MULTIPLY", _math(nt, "MAXIMUM", e0, e1), _maprange(nt, _noise(nt, o, 3.1, 4.0, 0.6), 0.35, 0.65, 0.2, 1.0))
    rr = _math(nt, "ADD", rr, _math(nt, "MULTIPLY", rub, 0.10))
    col = _mix(nt, _math(nt, "MULTIPLY", rub, 0.16), col, tuple(min(1.0, c * 1.5) for c in light))
    # hairlines in the lacquer, clustered where things are slid about
    acc = None
    for j, ang in enumerate((0.38, -0.95, 1.3)):
        mp = _n(nt, "ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, ang)
        _link(nt, o, mp.inputs["Vector"])
        n = _noise(nt, mp.outputs["Vector"], 1.0, 2.0, 0.45, mapping=(1.5 + j, 210.0, 1.0))
        band = _math(nt, "SUBTRACT", 1.0, _math(nt, "DIVIDE", _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", n, 0.5)), 0.006), clamp=True)
        acc = band if acc is None else _math(nt, "MAXIMUM", acc, band)
    scr = _math(nt, "MULTIPLY", acc, _maprange(nt, _noise(nt, o, 3.3, 3.0, 0.55), 0.5, 0.68, 0.0, 1.0))
    rr = _math(nt, "ADD", rr, _math(nt, "MULTIPLY", scr, 0.16), clamp=True)
    col = _mix(nt, _math(nt, "MULTIPLY", scr, 0.16), col, tuple(min(1.0, c * 2.2) for c in light))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, rr, b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.45
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", pore, -1.0), _math(nt, "MULTIPLY", k, -0.35))
    h = _math(nt, "SUBTRACT", h, _math(nt, "MULTIPLY", joint, 1.5))
    h = _math(nt, "SUBTRACT", h, _math(nt, "MULTIPLY", scr, 0.5))
    fine = _bump(nt, b, h, 0.12, 0.0005)
    # the sheet is not dead flat: reflections lean a little across it
    slow = _n(nt, "ShaderNodeBump")
    slow.inputs["Strength"].default_value = 0.10
    slow.inputs["Distance"].default_value = 0.004
    _link(nt, _noise(nt, o, 3.0, 2.0, 0.5), slow.inputs["Height"])
    _link(nt, slow.outputs["Normal"], fine.inputs["Normal"])
    return m


def panel_veneer(name, light=(0.085, 0.067, 0.054), dark=(0.032, 0.024, 0.019), rough=(0.42, 0.56), axis="X"):
    """The same walnut for edges, the table's base and the low cabinet: grain along `axis`, each board its own part."""
    m, nt, b = _new(name)
    r = _rand(nt)
    off = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, _math(nt, "MULTIPLY", r, 37.0), off.inputs["X"])
    _link(nt, _math(nt, "MULTIPLY", r, 91.0), off.inputs["Y"])
    _link(nt, _math(nt, "MULTIPLY", r, 53.0), off.inputs["Z"])
    v = _vadd(nt, _obj(nt), off.outputs["Vector"])
    st = lambda a, c: tuple(a if k == axis else c for k in "XYZ")  # noqa: E731
    field = _noise(nt, v, 1.0, 3.0, 0.5, mapping=st(0.8, 9.0))
    fibre = _noise(nt, v, 1.0, 3.0, 0.65, mapping=st(8.0, 210.0))
    t = _math(nt, "FRACT", _math(nt, "MULTIPLY", field, 9.0))
    late = _math(nt, "MULTIPLY", _maprange(nt, t, 0.35, 0.86, 0.0, 1.0), _maprange(nt, t, 0.97, 0.88, 0.0, 1.0))
    k = _math(nt, "ADD", _math(nt, "MULTIPLY", late, 0.5), _math(nt, "MULTIPLY", _maprange(nt, fibre, 0.3, 0.7, 0.0, 1.0), 0.35), clamp=True)
    col = _mix(nt, k, light, dark)
    col = _mix(nt, _maprange(nt, r, 0.0, 1.0, 0.0, 0.25), col, dark)
    col = _mix(nt, _maprange(nt, _ao(nt, 0.2), 0.25, 1.0, 0.5, 0.0), col, tuple(c * 0.3 for c in dark))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, k, 0.0, 1.0, rough[0], rough[1]), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.4
    _bump(nt, b, k, 0.08, 0.0004)
    return m


def plaster(name, rgb=(0.2, 0.205, 0.21), rough=(0.78, 0.92), grime=0.3, bump=0.06):
    """Painted plaster: broad trowel and paint variation, a fine stipple bump, darker into the corners."""
    m, nt, b = _new(name)
    o = _world(nt)
    big = _noise(nt, o, 0.35, 4.0, 0.55)
    mid = _noise(nt, o, 2.2, 5.0, 0.6)
    col = _mix(nt, _maprange(nt, big, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.92 for c in rgb), tuple(min(1, c * 1.06) for c in rgb))
    col = _mix(nt, _maprange(nt, mid, 0.45, 0.75, 0.0, 0.35), col, tuple(c * 0.85 for c in rgb))
    if grime:
        col = _mix(nt, _maprange(nt, _ao(nt, 0.5), 0.3, 1.0, grime, 0.0), col, tuple(c * 0.4 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, mid, 0.3, 0.7, rough[0], rough[1]), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.35
    if bump:
        _bump(nt, b, _noise(nt, o, 160.0, 3.0, 0.6), bump, 0.0006)
    return m


def carpet(name, base=(0.04, 0.045, 0.055), tile=0.5, rough=0.95):
    """Commercial loop-pile carpet tiles (world XY, `tile` metres square, laid quarter-turned): each tile a touch
    apart in tone, the pile direction alternating so neighbouring tiles catch the light a little differently; a 2-3 mm
    loop texture in the bump and the colour; slow traffic shading; nearly no sheen (a strong sheen lit the sun's
    patches on the floor up like a pale stripe)."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, _ = _xyz(nt, o)
    ix = _math(nt, "FLOOR", _math(nt, "DIVIDE", x, tile))
    iy = _math(nt, "FLOOR", _math(nt, "DIVIDE", y, tile))
    chk = _math(nt, "MODULO", _math(nt, "ABSOLUTE", _math(nt, "ADD", ix, iy)), 2.0)        # 0/1 quarter-turned
    cell = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, ix, cell.inputs["X"])
    _link(nt, iy, cell.inputs["Y"])
    tid = _n(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="3D")
    _link(nt, cell.outputs["Vector"], tid.inputs["Vector"])
    tone = _maprange(nt, _out(tid, "Value"), 0.0, 1.0, 0.92, 1.08)
    tone = _math(nt, "MULTIPLY", tone, _maprange(nt, chk, 0.0, 1.0, 0.95, 1.05))
    # the loops: rows of small bumps along the pile (X on even tiles, Y on odd ones)
    lx = _noise(nt, o, 1.0, 1.0, 0.5, mapping=(380.0, 900.0, 1.0))
    ly = _noise(nt, o, 1.0, 1.0, 0.5, mapping=(900.0, 380.0, 1.0))
    loops = _math(nt, "ADD", _math(nt, "MULTIPLY", lx, _math(nt, "SUBTRACT", 1.0, chk)), _math(nt, "MULTIPLY", ly, chk))
    fleck = _noise(nt, o, 260.0, 2.0, 0.7)
    v = _math(nt, "MULTIPLY", tone, _maprange(nt, loops, 0.3, 0.7, 0.85, 1.12))
    v = _math(nt, "MULTIPLY", v, _maprange(nt, fleck, 0.3, 0.7, 0.9, 1.1))
    v = _math(nt, "MULTIPLY", v, _maprange(nt, _noise(nt, o, 0.7, 3.0, 0.5), 0.3, 0.7, 0.82, 1.08))
    gry = _n(nt, "ShaderNodeCombineColor")
    for c in ("Red", "Green", "Blue"):
        _link(nt, v, gry.inputs[c])
    col = _mix(nt, 1.0, base, gry.outputs[0], "MULTIPLY")
    col = _mix(nt, _maprange(nt, _ao(nt, 0.3), 0.2, 1.0, 0.45, 0.0), col, tuple(c * 0.3 for c in base))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, chk, 0.0, 1.0, rough, min(1.0, rough + 0.04)), b.inputs["Roughness"])
    b.inputs["Sheen Weight"].default_value = 0.12
    b.inputs["Sheen Roughness"].default_value = 0.6
    b.inputs["Sheen Tint"].default_value = (0.35, 0.38, 0.42, 1.0)
    b.inputs["Specular IOR Level"].default_value = 0.12
    _bump(nt, b, _math(nt, "ADD", loops, _math(nt, "MULTIPLY", fleck, 0.5)), 0.3, 0.002)
    return m


def satin(name, rgb, rough=(0.35, 0.5), metal=0.0, bump=0.0, grime=0.0, spec=0.5):
    """A principled surface with tone and roughness variation (painted metal, solid surface, plastic)."""
    m, nt, b = _new(name)
    o = _obj(nt)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    _link(nt, _maprange(nt, _noise(nt, o, 6.0, 4.0, 0.6), 0.3, 0.7, rough[0], rough[1]), b.inputs["Roughness"])
    col = _mix(nt, _maprange(nt, _noise(nt, o, 2.5, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), tuple(c * 0.9 for c in rgb),
               tuple(min(1, c * 1.08) for c in rgb))
    if grime:
        col = _mix(nt, _maprange(nt, _ao(nt, 0.2), 0.3, 1.0, grime, 0.0), col, tuple(c * 0.4 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    if bump:
        _bump(nt, b, _noise(nt, o, 180.0, 3.0, 0.6), bump, 0.0005)
    return m


def clear_glass(name, ior=1.5, rough=0.02):
    """Solid clear glass (a tumbler, a carafe) or water (ior 1.33): white base, full transmission."""
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = (1, 1, 1, 1)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = ior
    b.inputs["Roughness"].default_value = rough
    return m


def matte(name, rgb=(0.012, 0.012, 0.013), rough=0.9):
    """A plain matt surface with no variation (things far outside the windows, seen only as dark shapes)."""
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.1
    return m


def cloth(name, rgb=(0.040, 0.042, 0.047), rough=0.88, pitch=0.0016, sheen=0.35):
    """Upholstery cloth: a fleck in the yarn, a plain weave in the bump, a slow shade where it is sat on, a little
    sheen that catches the turned edges."""
    m, nt, b = _new(name)
    o = _obj(nt)
    fl = _noise(nt, o, 420.0, 2.0, 0.7)
    slow = _noise(nt, o, 5.0, 4.0, 0.6)
    col = _mix(nt, _maprange(nt, fl, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.7 for c in rgb), tuple(c * 1.45 for c in rgb))
    col = _mix(nt, _maprange(nt, slow, 0.35, 0.7, 0.0, 0.35), col, tuple(c * 1.5 for c in rgb))
    col = _mix(nt, _maprange(nt, _ao(nt, 0.05), 0.3, 1.0, 0.5, 0.0), col, tuple(c * 0.4 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.22
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Sheen Roughness"].default_value = 0.45
    x, y, z = _xyz(nt, o)
    w = 6.2832 / pitch
    s = _math(nt, "ADD", _math(nt, "MULTIPLY", _math(nt, "SINE", _math(nt, "MULTIPLY", x, w)), 0.5),
              _math(nt, "MULTIPLY", _math(nt, "SINE", _math(nt, "MULTIPLY", _math(nt, "ADD", y, z), w)), 0.5))
    _bump(nt, b, _math(nt, "ADD", s, _math(nt, "MULTIPLY", fl, 1.2)), 0.22, 0.0006)
    return m


def ceiling_tile(name, rgb=(0.30, 0.305, 0.31)):
    """Mineral-fibre ceiling tile: matt, pitted, a slow stain here and there."""
    m, nt, b = _new(name)
    o = _world(nt)
    pits = _maprange(nt, _noise(nt, o, 210.0, 2.0, 0.6), 0.62, 0.7, 0.0, 1.0)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 1.1, 4.0, 0.55), 0.3, 0.7, 0.0, 1.0), tuple(c * 0.9 for c in rgb), rgb)
    col = _mix(nt, _math(nt, "MULTIPLY", pits, 0.5), col, tuple(c * 0.4 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    b.inputs["Specular IOR Level"].default_value = 0.1
    _bump(nt, b, _math(nt, "MULTIPLY", pits, -1.0), 0.3, 0.002)
    return m


def slat(name, rgb=(0.50, 0.505, 0.51)):
    """The blinds' slats: a satin baked enamel with a night's dust on it."""
    m, nt, b = _new(name)
    o = _world(nt)
    dust = _noise(nt, o, 14.0, 5.0, 0.65)
    col = _mix(nt, _maprange(nt, dust, 0.35, 0.7, 0.0, 0.5), rgb, tuple(c * 0.72 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, dust, 0.3, 0.7, 0.36, 0.6), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.4
    return m


def paper(name, rgb=(0.40, 0.405, 0.41)):
    """Blank paper and card: matt, a little fibre."""
    m, nt, b = _new(name)
    o = _obj(nt)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 260.0, 3.0, 0.6), 0.3, 0.7, 0.0, 1.0), tuple(c * 0.94 for c in rgb), rgb)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 9.0, 3.0, 0.5), 0.45, 0.75, 0.0, 0.3), col, tuple(c * 0.86 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.92
    b.inputs["Specular IOR Level"].default_value = 0.15
    _bump(nt, b, _noise(nt, o, 700.0, 2.0, 0.6), 0.06, 0.0002)
    return m


def moulded(name, rgb=(0.026, 0.027, 0.030), rough=(0.40, 0.52), grain=1500.0, bump=0.10, spec=0.45):
    """Moulded plastic with a fine spark-eroded grain, polished a little where it is handled."""
    m, nt, b = _new(name)
    o = _obj(nt)
    wear = _noise(nt, o, 22.0, 4.0, 0.6)
    col = _mix(nt, _maprange(nt, wear, 0.35, 0.7, 0.0, 1.0), rgb, tuple(c * 1.25 for c in rgb))
    dust = _maprange(nt, _noise(nt, o, 900.0, 1.0, 0.5), 0.76, 0.80, 0.0, 0.5)       # a few specks
    col = _mix(nt, dust, col, (0.16, 0.165, 0.17))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, wear, 0.3, 0.7, rough[1], rough[0]), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = spec
    _bump(nt, b, _noise(nt, o, grain, 2.0, 0.6), bump, 0.0002)
    return m


def black_glass(name, rough=(0.10, 0.24)):
    """The speakerphone's touch disc and the laptop's bezel: black, with fingermarks in the gloss."""
    m, nt, b = _new(name)
    o = _obj(nt)
    b.inputs["Base Color"].default_value = (0.006, 0.006, 0.007, 1)
    marks = _math(nt, "ADD", _maprange(nt, _noise(nt, o, 38.0, 4.0, 0.65), 0.42, 0.62, 0.0, 1.0),
                  _maprange(nt, _noise(nt, o, 240.0, 2.0, 0.5), 0.55, 0.7, 0.0, 0.25), clamp=True)
    _link(nt, _maprange(nt, marks, 0.0, 1.0, rough[0], rough[1]), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.5
    return m


# ---------------------------------------------------------------- emitters
def screen(name, rgb, strength, w, h, edge=0.10):
    """The laptop's face: one soft light on it and nothing else. Local X, Y in metres on the face; brightest a little
    above the middle, falling all the way out, to about `edge` of that in the corners, so it reads as light and not as a
    coloured panel."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = _n(nt, "ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    x, y, _ = _xyz(nt, _obj(nt))
    dx = _math(nt, "DIVIDE", x, w * 0.52)
    dy = _math(nt, "DIVIDE", _math(nt, "SUBTRACT", y, h * 0.05), h * 0.58)
    r2 = _math(nt, "ADD", _math(nt, "MULTIPLY", dx, dx), _math(nt, "MULTIPLY", dy, dy))
    f = _math(nt, "EXPONENT", _math(nt, "MULTIPLY", r2, -1.0))
    _link(nt, _maprange(nt, f, 0.14, 1.0, strength * edge, strength), em.inputs["Strength"])
    _link(nt, em.outputs[0], nt.nodes["Material Output"].inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m


def lens(name, rgb, strength):
    """The speakerphone's lamp: a small frosted lens, dark smoke when it is out; lit, brightest in the middle."""
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = (0.020, 0.021, 0.023, 1)
    b.inputs["Roughness"].default_value = 0.28
    b.inputs["Emission Color"].default_value = (*rgb, 1)
    x, y, _ = _xyz(nt, _obj(nt))
    r2 = _math(nt, "ADD", _math(nt, "MULTIPLY", x, x), _math(nt, "MULTIPLY", y, y))
    _link(nt, _maprange(nt, r2, 0.0, 0.0024 ** 2, strength, strength * 0.7), b.inputs["Emission Strength"])
    m.cycles.emission_sampling = "NONE"
    return m


def night(name, rgb=(0.62, 0.76, 1.0), low=1.0, high=0.35, z0=0.0, z1=9.0):
    """What the windows look onto: a lit street's haze, brightest low down, with slow uneven patches. Emission only."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = _n(nt, "ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    o = _world(nt)
    wz = _xyz(nt, o)[2]
    cl = _maprange(nt, _noise(nt, o, 0.22, 3.0, 0.55), 0.3, 0.7, 0.72, 1.18)
    _link(nt, _math(nt, "MULTIPLY", _maprange(nt, wz, z0, z1, low, high), cl), em.inputs["Strength"])
    _link(nt, em.outputs[0], nt.nodes["Material Output"].inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m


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
    return m
