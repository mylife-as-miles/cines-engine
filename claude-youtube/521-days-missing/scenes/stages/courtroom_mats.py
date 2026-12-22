"""Materials for the courtroom of '521 Days Missing' (Cycles, Principled BSDF). Copied from the last film's
courtroom_mats.py (read-only there) and trimmed: no garment re-surfacing (this stage has no people), the frosted glass
replaced by a plain sky seen through clear glass and a backlit roller shade. Patterns work in object space, in metres;
nothing reads as one flat value (tone and roughness always vary), and every wooden part takes its own grain offset and
a slightly different tone from its object's random number, so panels and boards are told apart as real veneer leaves.

    veneer      lacquered wood veneer (a desaturated walnut for the millwork, a darker smoked oak for the panelling):
                a low-frequency figure and soft wandering latewood lines stretched along each board, per-board tone,
                grain-driven roughness and faint lacquer scratches on the table tops
    plaster     painted plaster walls and ceiling: trowel variation, fine bump, grime into the corners
    carpet      commercial loop-pile carpet tiles laid quarter-turned (the well, the gallery, the dais, the runner)
    leather     dark upholstery leather (every chair)
    felt        fabric-wrapped panels (kept from the last film; unused unless a panel needs it)
    satin / dark_metal / blank_panel / matte / screen_off   hardware, plastics, switched-off screens
    glass       thin window glass, each pane a little apart; clear_glass: solid glass and water (tumbler, carafe)
    glow / opal emitters (downlight lenses)
    sky         what the windows look onto: brightest at the horizon, falling off upward, emission only
    shade       a translucent roller-shade fabric, faintly backlit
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


def _ramp(nt, src, stops):
    """A pigment ramp: stops = ((position, linear rgb), ...)."""
    n = _n(nt, "ShaderNodeValToRGB")
    e = n.color_ramp.elements
    stops = sorted(stops)
    for el, (pos, rgb) in ((e[0], stops[0]), (e[1], stops[-1])):
        el.position, el.color = pos, (*rgb, 1.0)
    for pos, rgb in stops[1:-1]:
        e.new(pos).color = (*rgb, 1.0)
    _link(nt, src, n.inputs["Fac"])
    return n.outputs["Color"]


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
def veneer(name, base=(0.46, 0.37, 0.26), axis="Z", contrast=0.6, rough=(0.45, 0.6), coat=0.12, tone_var=0.15,
           hue_var=0.01, grime=0.25, figure=0.035, stretch=20.0, kick=0.45, scratch=0.0, grain_rough=False):
    """Lacquered wood veneer with a low-frequency figure (round 1 of the review: the old 11 mm growth rings aliased
    into fine vertical streaks, like ribbed plastic, and averaged out to flat laminate at 2-3 mm a pixel).

    Two noise fields in object space, stretched `stretch`:1 along the board's `axis`:
      figure   soft light and dark streaks about `figure` metres across (2-5 cm), half a metre and more long
      lines    the contours of a slower field: soft latewood lines 2-4 cm apart that wander, merge and split as
               flat-sawn grain does (a triangle profile, no hard edge to alias)
    Each board (object) samples its own part of both fields and takes a value +- `tone_var` and a hue +- `hue_var`.
    Roughness follows the grain (`grain_rough`: the whole `rough` range driven by figure and lines, for table tops);
    `scratch` adds a faint layer of hairline scratches in the lacquer (lighter, duller); a satin coat; darker into
    the corners (AO) and a scuffed kick band near the floor."""
    m, nt, b = _new(name)
    r = _rand(nt)
    r2 = _math(nt, "FRACT", _math(nt, "ADD", _math(nt, "MULTIPLY", r, 7.31), 0.17))
    r3 = _math(nt, "FRACT", _math(nt, "ADD", _math(nt, "MULTIPLY", r, 13.7), 0.41))
    off = _n(nt, "ShaderNodeCombineXYZ")             # each board reads its own part of the fields
    _link(nt, _math(nt, "MULTIPLY", r, 37.0), off.inputs["X"])
    _link(nt, _math(nt, "MULTIPLY", r2, 23.0), off.inputs["Y"])
    _link(nt, _math(nt, "MULTIPLY", r3, 29.0), off.inputs["Z"])
    v = _vadd(nt, _obj(nt), off.outputs["Vector"])
    st = _n(nt, "ShaderNodeVectorMath", operation="MULTIPLY")
    _link(nt, v, st.inputs[0])
    st.inputs[1].default_value = tuple(1.0 / stretch if k == axis else 1.0 for k in "XYZ")
    vs = st.outputs["Vector"]
    s_fig = 1.0 / figure
    fig = _maprange(nt, _noise(nt, vs, s_fig, 3.0, 0.55), 0.3, 0.7, -1.0, 1.0)        # -1..1, soft streaks
    g = _noise(nt, vs, s_fig * 0.42, 2.0, 0.5)
    t = _math(nt, "FRACT", _math(nt, "MULTIPLY", g, 9.0))
    lines = _math(nt, "SUBTRACT", 1.0, _math(nt, "DIVIDE", _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", t, 0.82)), 0.16),
                  clamp=True)                                                          # 0..1 soft latewood line
    val = _math(nt, "ADD", 1.0, _math(nt, "MULTIPLY", fig, contrast * 0.3))
    val = _math(nt, "SUBTRACT", val, _math(nt, "MULTIPLY", lines, contrast * 0.45))
    val = _math(nt, "MULTIPLY", val, _maprange(nt, r, 0.0, 1.0, 1.0 - tone_var, 1.0 + tone_var))
    scr = None
    if scratch:
        # hairlines: thin contour bands of two noises stretched 60:1 in two directions in the top's plane, clustered
        # by a slow mask where hands and papers wear the lacquer
        acc = None
        for k, ang in enumerate((0.42, -0.7)):
            mp = _n(nt, "ShaderNodeMapping")              # turn first, then stretch: each family its own direction
            mp.inputs["Rotation"].default_value = (0.0, 0.0, ang)
            _link(nt, v, mp.inputs["Vector"])
            n = _noise(nt, mp.outputs["Vector"], 3.0 + k, 2.0, 0.5,
                       mapping=(1.0, 60.0, 1.0) if axis != "Y" else (60.0, 1.0, 1.0))
            band = _math(nt, "SUBTRACT", 1.0, _math(nt, "DIVIDE", _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", n, 0.5)),
                                                    0.035), clamp=True)
            acc = band if acc is None else _math(nt, "MAXIMUM", acc, band)
        mask = _maprange(nt, _noise(nt, v, 1.6, 3.0, 0.55), 0.45, 0.7, 0.0, 1.0)
        scr = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", acc, mask), scratch)
        val = _math(nt, "ADD", val, _math(nt, "MULTIPLY", scr, 0.12))
    gry = _n(nt, "ShaderNodeCombineColor")
    for s in ("Red", "Green", "Blue"):
        _link(nt, val, gry.inputs[s])
    col = _mix(nt, 1.0, base, gry.outputs[0], "MULTIPLY")
    hs = _n(nt, "ShaderNodeHueSaturation")
    _link(nt, _maprange(nt, r2, 0.0, 1.0, 0.5 - hue_var, 0.5 + hue_var), hs.inputs["Hue"])
    _link(nt, col, hs.inputs["Color"])
    col = hs.outputs["Color"]
    # patina: slow clouds a metre across, red-brown and darker where polish has gathered, golden where the sun has faded it
    patina = _noise(nt, _world(nt), 0.9, 4.0, 0.6)
    col = _mix(nt, 1.0, col, _ramp(nt, patina, ((0.28, (0.62, 0.50, 0.50)), (0.50, (1.0, 1.0, 1.0)), (0.74, (1.24, 1.26, 1.18)))), "MULTIPLY")
    if grime:
        col = _mix(nt, _maprange(nt, _ao(nt, 0.25), 0.25, 1.0, grime, 0.0), col, tuple(c * 0.35 for c in base))
    band = None
    if kick:
        wz = _xyz(nt, _world(nt))[2]
        band = _maprange(nt, wz, 0.04, 0.22, 1.0, 0.0)
        scuff = _maprange(nt, _noise(nt, _world(nt), 7.0, 5.0, 0.65), 0.3, 0.72, 0.35, 1.0)
        col = _mix(nt, _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", band, scuff), kick), col,
                   tuple(c * 0.45 for c in base))
    _link(nt, col, b.inputs["Base Color"])
    if grain_rough:
        drive = _math(nt, "ADD", _math(nt, "MULTIPLY", _maprange(nt, fig, -1.0, 1.0, 0.0, 1.0), 0.5),
                      _math(nt, "MULTIPLY", lines, 0.5))
        rr = _maprange(nt, drive, 0.15, 0.85, rough[0], rough[1])
    else:
        rr = _maprange(nt, _noise(nt, v, 2.5, 4.0, 0.6), 0.3, 0.7, rough[0], rough[1])
        rr = _math(nt, "ADD", rr, _maprange(nt, lines, 0.0, 1.0, -0.05, 0.08), clamp=True)
    if scr is not None:
        rr = _math(nt, "ADD", rr, _math(nt, "MULTIPLY", scr, 0.18), clamp=True)
    if band is not None:
        rr = _math(nt, "ADD", rr, _math(nt, "MULTIPLY", band, 0.12), clamp=True)
    _link(nt, rr, b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.3
    b.inputs["Specular IOR Level"].default_value = 0.4
    pores = _noise(nt, vs, 400.0, 2.0, 0.5)
    height = _math(nt, "ADD", _math(nt, "MULTIPLY", lines, 0.6), _math(nt, "MULTIPLY", pores, 0.4))
    if scr is not None:
        height = _math(nt, "SUBTRACT", height, _math(nt, "MULTIPLY", scr, 0.5))
    _bump(nt, b, height, 0.02, 0.0004)
    return m


def plaster(name, rgb=(0.2, 0.205, 0.21), rough=(0.78, 0.92), grime=0.3, bump=0.06):
    """Painted plaster: broad trowel and paint variation from old cream to a dirtier ochre, faint tea-brown stains, a fine
    stipple bump, darker and browner into the corners."""
    m, nt, b = _new(name)
    o = _world(nt)
    big = _noise(nt, o, 0.35, 4.0, 0.55)
    mid = _noise(nt, o, 2.2, 5.0, 0.6)
    col = _mix(nt, _maprange(nt, big, 0.3, 0.7, 0.0, 1.0), (rgb[0] * 0.86, rgb[1] * 0.80, rgb[2] * 0.70),
               tuple(min(1, c * 1.06) for c in rgb))
    col = _mix(nt, _maprange(nt, mid, 0.45, 0.75, 0.0, 0.40), col, (rgb[0] * 0.84, rgb[1] * 0.78, rgb[2] * 0.68))
    stain = _noise(nt, o, 0.8, 6.0, 0.7)
    col = _mix(nt, _maprange(nt, stain, 0.62, 0.72, 0.0, 0.22), col, (rgb[0] * 0.66, rgb[1] * 0.52, rgb[2] * 0.38))
    if grime:
        col = _mix(nt, _maprange(nt, _ao(nt, 0.5), 0.3, 1.0, grime, 0.0), col, (rgb[0] * 0.46, rgb[1] * 0.34, rgb[2] * 0.24))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, mid, 0.3, 0.7, rough[0], rough[1]), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.35
    if bump:
        _bump(nt, b, _noise(nt, o, 160.0, 3.0, 0.6), bump, 0.0006)
    return m


def stone_floor(name, base=(0.075, 0.076, 0.078), tile=0.6, joint=0.002, walk=(), rough=(0.35, 0.55), ao=0.4):
    """Honed stone tiles (world XY, `tile` metres square): each tile a touch apart in tone, fine chips in the stone,
    the hone dulled along the walked lines (`walk`: rectangles x0, x1, y0, y1), grooved dark joints, and darkened by
    AO (`ao` of the way to a quarter of the base) where pew feet, plinths and the dais riser meet it."""
    m, nt, b = _new(name)
    o = _world(nt)
    sc = _vscale(nt, o, 1.0 / tile)
    c1 = base
    c2 = tuple(c * 0.86 for c in base)
    col, j = _brick(nt, sc, 1.0, 1.0, joint / tile, c1, c2, tuple(c * 0.35 for c in base), smooth=0.1)
    chips = _noise(nt, o, 70.0, 2.0, 0.7)
    col = _mix(nt, _maprange(nt, chips, 0.6, 0.75, 0.0, 0.25), col, tuple(min(1, c * 1.7) for c in base))
    cloud = _noise(nt, o, 1.3, 5.0, 0.62)
    col = _mix(nt, _maprange(nt, cloud, 0.35, 0.7, 0.0, 0.5), col, tuple(c * 0.75 for c in base))
    col = _mix(nt, _maprange(nt, _ao(nt, 0.3), 0.2, 1.0, ao, 0.0), col, tuple(c * 0.25 for c in base))
    _link(nt, col, b.inputs["Base Color"])
    rough = _maprange(nt, _noise(nt, o, 3.0, 4.0, 0.6), 0.3, 0.7, rough[0], rough[1])
    x, y, _ = _xyz(nt, o)
    for (x0, x1, y0, y1) in walk:
        inx = _math(nt, "MULTIPLY", _math(nt, "GREATER_THAN", x, x0), _math(nt, "LESS_THAN", x, x1))
        iny = _math(nt, "MULTIPLY", _math(nt, "GREATER_THAN", y, y0), _math(nt, "LESS_THAN", y, y1))
        rough = _math(nt, "ADD", rough, _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", inx, iny),
                                               _maprange(nt, _noise(nt, o, 4.0, 3.0, 0.6), 0.3, 0.7, 0.04, 0.14)))
    rough = _math(nt, "ADD", rough, _math(nt, "MULTIPLY", j, 0.4), clamp=True)
    _link(nt, rough, b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.5
    _bump(nt, b, _math(nt, "MULTIPLY", j, -1.0), 0.35, 0.002)
    return m


def felt(name, rgb=(0.05, 0.052, 0.056)):
    """Fabric-wrapped acoustic panel: fine fleck, matt, a faint slow shade."""
    m, nt, b = _new(name)
    o = _world(nt)
    fl = _noise(nt, o, 300.0, 2.0, 0.7)
    col = _mix(nt, _maprange(nt, fl, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.85 for c in rgb), tuple(c * 1.15 for c in rgb))
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.7, 3.0, 0.5), 0.3, 0.7, 0.0, 0.4), col, tuple(c * 0.8 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    b.inputs["Specular IOR Level"].default_value = 0.15
    b.inputs["Sheen Weight"].default_value = 0.3
    b.inputs["Sheen Roughness"].default_value = 0.5
    _bump(nt, b, fl, 0.15, 0.0008)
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
    v = _math(nt, "MULTIPLY", v, _maprange(nt, _noise(nt, o, 0.7, 4.0, 0.6), 0.3, 0.7, 0.66, 1.22))      # traffic and fading
    gry = _n(nt, "ShaderNodeCombineColor")
    for c in ("Red", "Green", "Blue"):
        _link(nt, v, gry.inputs[c])
    col = _mix(nt, 1.0, base, gry.outputs[0], "MULTIPLY")
    col = _mix(nt, _maprange(nt, _ao(nt, 0.3), 0.2, 1.0, 0.45, 0.0), col, tuple(c * 0.3 for c in base))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, chk, 0.0, 1.0, rough, min(1.0, rough + 0.04)), b.inputs["Roughness"])
    b.inputs["Sheen Weight"].default_value = 0.12
    b.inputs["Sheen Roughness"].default_value = 0.6
    b.inputs["Sheen Tint"].default_value = (min(1.0, base[0] * 3.2), base[1] * 5.0, base[2] * 5.0, 1.0)
    b.inputs["Specular IOR Level"].default_value = 0.12
    _bump(nt, b, _math(nt, "ADD", loops, _math(nt, "MULTIPLY", fleck, 0.5)), 0.3, 0.002)
    return m


def leather(name, rgb=(0.018, 0.095, 0.042), rough=0.50):
    """Bottle-green upholstery leather: a fine pebbled grain, a slow sheen variation, yellower and paler where it is worn."""
    m, nt, b = _new(name)
    o = _obj(nt)
    grain = _n(nt, "ShaderNodeTexVoronoi")
    grain.inputs["Scale"].default_value = 900.0
    _link(nt, o, grain.inputs["Vector"])
    wear = _maprange(nt, _noise(nt, o, 3.0, 4.0, 0.6), 0.5, 0.75, 0.0, 1.0)
    col = _mix(nt, wear, tuple(c * 0.80 for c in rgb), (rgb[0] * 2.4, rgb[1] * 1.55, rgb[2] * 1.45))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, wear, 0.0, 1.0, rough, rough - 0.12), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.45
    _bump(nt, b, _out(grain, "Distance"), 0.2, 0.0003)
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


def letter_enamel(name="letter enamel", rgb=(0.80, 0.72, 0.56)):
    """Cream vitreous enamel on cast bronze: ivory and butter clouds under a clear gloss, a little dust on every upper face,
    and the enamel rubbed off the letters' chamfered edges in places, down to the bronze."""
    m, nt, b = _new(name)
    o, w = _obj(nt), _world(nt)
    cloud = _maprange(nt, _noise(nt, w, 3.4, 4.0, 0.6), 0.32, 0.70, 0.0, 1.0)
    col = _mix(nt, cloud, tuple(c * k for c, k in zip(rgb, (0.94, 0.91, 0.84))), tuple(c * k for c, k in zip(rgb, (1.05, 1.06, 1.08))))
    nx, ny, nz = _xyz(nt, _out(_n(nt, "ShaderNodeTexCoord"), "Normal"))        # the face looks along -Y, the chamfer between
    f = _math(nt, "ABSOLUTE", ny)
    edge = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", f, _math(nt, "SUBTRACT", 1.0, f)), 4.0, clamp=True)
    rub = _maprange(nt, _noise(nt, w, 9.0, 5.0, 0.7), 0.47, 0.58, 0.0, 1.0)
    worn = _math(nt, "MULTIPLY", _maprange(nt, edge, 0.30, 0.70, 0.0, 1.0), rub, clamp=True)
    col = _mix(nt, _maprange(nt, nz, 0.4, 1.0, 0.0, 0.35), col, (0.42, 0.33, 0.21))
    col = _mix(nt, worn, col, (0.46, 0.27, 0.10))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _math(nt, "MULTIPLY", worn, 0.8), b.inputs["Metallic"])
    _link(nt, _maprange(nt, _noise(nt, o, 14.0, 4.0, 0.6), 0.3, 0.7, 0.30, 0.46), b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = 0.25
    b.inputs["Coat Roughness"].default_value = 0.22
    b.inputs["Specular IOR Level"].default_value = 0.45
    return m


def dark_metal(name, rgb=(0.36, 0.19, 0.055), rough=(0.20, 0.44)):
    """Old brass: brown where it has tarnished, bright gold where hands and cloths polish it."""
    m, nt, b = _new(name)
    o = _obj(nt)
    b.inputs["Metallic"].default_value = 0.9
    wear = _maprange(nt, _noise(nt, o, 30.0, 4.0, 0.6), 0.34, 0.60, 0.0, 1.0)
    _link(nt, _mix(nt, wear, rgb, (0.84, 0.56, 0.20)), b.inputs["Base Color"])
    _link(nt, _maprange(nt, wear, 0.0, 1.0, rough[1], rough[0]), b.inputs["Roughness"])
    return m


def blank_panel(name, rgb=(0.2, 0.2, 0.205)):
    """A plain matt panel, faintly mottled like honed limestone: carries nothing."""
    m, nt, b = _new(name)
    o = _obj(nt)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 3.0, 5.0, 0.6), 0.3, 0.7, 0.0, 1.0), tuple(c * 0.93 for c in rgb),
               tuple(min(1, c * 1.06) for c in rgb))
    col = _mix(nt, _maprange(nt, _noise(nt, o, 60.0, 2.0, 0.7), 0.62, 0.75, 0.0, 0.3), col, tuple(c * 0.8 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 8.0, 3.0, 0.6), 0.3, 0.7, 0.55, 0.7), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.35
    return m


def glass(name, tint=(0.82, 0.86, 0.88), refl=0.08, vary=0.0):
    """Thin window glass: lets light through without bending it, a faint Fresnel reflection of the room (glossy,
    roughness 0.05). `vary`: each pane (object) a little apart in tint and reflection, with a faint smear, so a grid
    of panes is not one even lightbox."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    tr = _n(nt, "ShaderNodeBsdfTransparent")
    if vary:
        r = _rand(nt)
        smear = _maprange(nt, _noise(nt, _obj(nt), 3.0, 4.0, 0.6), 0.3, 0.75, 1.0 - vary * 0.5, 1.0)
        k = _math(nt, "MULTIPLY", _maprange(nt, r, 0.0, 1.0, 1.0 - vary, 1.0), smear)
        _link(nt, _mix(nt, k, (0, 0, 0), tint), tr.inputs["Color"])
    else:
        tr.inputs["Color"].default_value = (*tint, 1)
    gl = _n(nt, "ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.05
    lw = _n(nt, "ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.1
    mx = _n(nt, "ShaderNodeMixShader")
    fac = _math(nt, "ADD", _out(lw, "Fresnel"), refl, clamp=True)
    if vary:
        fac = _math(nt, "MULTIPLY", fac, _maprange(nt, _rand(nt), 0.0, 1.0, 0.7, 1.3), clamp=True)
    _link(nt, fac, mx.inputs[0])
    _link(nt, tr.outputs[0], mx.inputs[1])
    _link(nt, gl.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def clear_glass(name, ior=1.5, rough=0.02):
    """Solid clear glass (a tumbler, a carafe) or water (ior 1.33): white base, full transmission."""
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = (1, 1, 1, 1)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = ior
    b.inputs["Roughness"].default_value = rough
    return m


def matte(name, rgb=(0.012, 0.012, 0.013), rough=0.9, air=None):
    """A plain matt surface with no variation (things far outside the windows). `air`: the evening light on it, as an
    emission (nothing out there is lit by the room's lights)."""
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.1
    if air is not None:
        n = _noise(nt, _world(nt), 0.5, 4.0, 0.6)
        _link(nt, _mix(nt, _maprange(nt, n, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.7 for c in air), tuple(c * 1.3 for c in air)),
              b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 1.0
        m.cycles.emission_sampling = "NONE"
    return m


def screen_off(name):
    """A switched-off flat screen: black glass, roughness 0.1, a faint smear in its reflection."""
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = (0.004, 0.004, 0.005, 1)
    _link(nt, _maprange(nt, _noise(nt, _obj(nt), 8.0, 4.0, 0.6), 0.3, 0.7, 0.08, 0.14), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.5
    return m


# ---------------------------------------------------------------- emitters
def glow(name, rgb, strength, falloff=0.0, axes=("X", "Z")):
    """An emitter. With `falloff` brightest in the middle, dimmer to its edges (generated coordinates over `axes`)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = _n(nt, "ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    if falloff:
        g = _n(nt, "ShaderNodeTexCoord").outputs["Generated"]
        comps = dict(zip("XYZ", _xyz(nt, g)))
        acc = None
        for ax in axes:
            d = _math(nt, "SUBTRACT", comps[ax], 0.5)
            sq = _math(nt, "MULTIPLY", d, d)
            acc = sq if acc is None else _math(nt, "ADD", acc, sq)
        _link(nt, _maprange(nt, acc, 0.0, 0.5, strength, strength * (1 - falloff)), em.inputs["Strength"])
    else:
        em.inputs["Strength"].default_value = strength
    _link(nt, em.outputs[0], nt.nodes["Material Output"].inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m


def opal(name, rgb, strength, off_rgb=(0.3, 0.31, 0.32)):
    """A lay-in light panel's opal diffuser: brighter toward the middle, a faint prismatic texture; with strength 0
    an unlit diffuser (pale satin plastic)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*off_rgb, 1)
    b.inputs["Roughness"].default_value = 0.4
    if strength > 0:
        g = _n(nt, "ShaderNodeTexCoord").outputs["Generated"]
        gx, gy, _ = _xyz(nt, g)
        dx = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", gx, 0.5))
        dy = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", gy, 0.5))
        d = _math(nt, "MAXIMUM", dx, dy)
        s = _maprange(nt, d, 0.3, 0.5, strength, strength * 0.72)
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        _link(nt, s, b.inputs["Emission Strength"])
    m.cycles.emission_sampling = "NONE"
    return m


def sky(name, stops, z0=0.0, z1=30.0):
    """The evening sky beyond the windows: a gradient by world height (stops = ((0..1 between z0 and z1, linear rgb), ...)),
    warm at the horizon and blue above, with long soft clouds; emission only."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = _n(nt, "ShaderNodeEmission")
    wz = _xyz(nt, _world(nt))[2]
    drift = _noise(nt, _world(nt), 1.0, 4.0, 0.55, mapping=(0.05, 0.05, 0.16))
    t = _math(nt, "ADD", _maprange(nt, wz, z0, z1, 0.0, 1.0), _maprange(nt, drift, 0.3, 0.7, -0.10, 0.10))
    cloud = _noise(nt, _world(nt), 1.0, 5.0, 0.6, mapping=(0.04, 0.04, 0.30))
    col = _ramp(nt, t, stops)
    col = _mix(nt, _maprange(nt, cloud, 0.50, 0.70, 0.0, 0.42), col, (2.3, 1.55, 1.10))
    _link(nt, col, em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.0
    _link(nt, em.outputs[0], nt.nodes["Material Output"].inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m


def shade(name, rgb=(0.62, 0.48, 0.28), glow=0.62):
    """A translucent roller shade with daylight behind it: matt woven fabric that glows faintly (the light through
    it), a fine weave bump, a slow mottle."""
    m, nt, b = _new(name)
    o = _obj(nt)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 3.0, 3.0, 0.55), 0.3, 0.7, 0.0, 1.0), tuple(c * 0.92 for c in rgb),
               tuple(min(1, c * 1.06) for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.92
    b.inputs["Specular IOR Level"].default_value = 0.15
    b.inputs["Emission Color"].default_value = (1.0, 0.70, 0.38, 1)
    _link(nt, _maprange(nt, _noise(nt, o, 1.2, 3.0, 0.5), 0.3, 0.7, glow * 0.85, glow * 1.1), b.inputs["Emission Strength"])
    warp = _noise(nt, o, 1.0, 1.0, 0.5, mapping=(500.0, 30.0, 30.0))
    weft = _noise(nt, o, 1.0, 1.0, 0.5, mapping=(30.0, 30.0, 500.0))
    _bump(nt, b, _math(nt, "ADD", warp, weft), 0.08, 0.0004)
    m.cycles.emission_sampling = "NONE"
    return m


def lamp_glass(name, rgb, strength):
    """A lamp's green glass shade lit from inside: a glossy skin over light that is yellower and stronger in the middle."""
    m, nt, b = _new(name)
    g = _n(nt, "ShaderNodeTexCoord").outputs["Generated"]
    u = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _xyz(nt, g)[0], 0.5))
    b.inputs["Base Color"].default_value = (0.006, 0.105, 0.042, 1.0)
    b.inputs["Roughness"].default_value = 0.12
    b.inputs["Coat Weight"].default_value = 0.5
    _link(nt, _ramp(nt, u, ((0.0, (rgb[0] * 6.0, rgb[1] * 1.25, rgb[2] * 1.1)), (0.22, rgb), (0.5, tuple(c * 0.45 for c in rgb)))),
          b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = strength
    m.cycles.emission_sampling = "NONE"
    return m
