"""Materials for the other family's home (gamer_room; Cycles, Principled BSDF). Patterns run in object space in metres
(or in a mesh's UV where a function says so), at two scales, so nothing near a camera reads as one flat value.

Full colour (design/COLOR_V2.md): every pigment is in the paint, with fading, dirt and roughness inside it; the values are set
in gamer_room_set.materials().

Matt wall latex, satin enamel, the kitchen table's oak boards (grain, pores, cup rings, a worn front edge), oak strip
floor, laminate worktop, glazed wall tile, stoneware, chrome, plastics, upholstery cloth, canvas, a runner, a lamp's
fabric shade, the phone's glass back and its amber leak, and the monitor's flat white face. Node helpers and the
general surfaces are copies of girl_room_mats.py, home_mats.py (the last film) and game_table_mats.py, so this stage owns
its own.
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


def _brick(nt, vec, w, h, mortar, c1, c2, cm, offset=0.5, smooth=0.2):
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


def _remember(name, m):
    m.use_fake_user = True
    M[name] = m
    return m


# ---------------------------------------------------------------- general surfaces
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
    lap = _noise(nt, o, 1.0, 4.0, 0.6, mapping=(2.6, 2.6, 0.9), offset=(3.1, 1.7, 0.4))          # laps of the roller, sun-faded and denser passages
    g_ = sum(rgb) / 3
    col = _mix(nt, _maprange(nt, lap, 0.5, 0.72, 0.0, 0.32), col, tuple(min(1.0, 0.82 * c * 1.22 + 0.18 * g_) for c in rgb))
    col = _mix(nt, _maprange(nt, lap, 0.46, 0.3, 0.0, 0.30), col, tuple(max(0.0, 1.12 * c - 0.12 * g_) * 0.78 for c in rgb))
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
    brush = _noise(nt, o, 1.0, 3.0, 0.6, mapping=(160.0, 160.0, 5.0))
    col = _mix(nt, _maprange(nt, brush, 0.4, 0.68, 0.0, 0.16), col, tuple(min(1.0, c * 1.3) for c in rgb))
    slow = _noise(nt, o, 1.7, 4.0, 0.6, offset=(5.0, 2.0, 1.0))
    col = _mix(nt, _maprange(nt, slow, 0.52, 0.72, 0.0, 0.35), col, tuple(c * 0.78 for c in rgb))
    col = _mix(nt, _maprange(nt, _ao(nt, 0.03), 0.4, 1.0, grime, 0.0), col, tuple(c * 0.4 for c in rgb))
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


def laminate_counter(name, rgb=(0.2, 0.195, 0.185)):
    """A speckled laminate countertop: fine chips, satin, a few glossy wipe arcs and dull patches."""
    m, nt, b = _new(name)
    o = _obj(nt)
    chips = _noise(nt, o, 380.0, 2.0, 0.5)
    col = _mix(nt, _maprange(nt, chips, 0.55, 0.62, 0.0, 1.0), rgb, tuple(c * 0.55 for c in rgb))
    col = _mix(nt, _maprange(nt, chips, 0.38, 0.32, 0.0, 0.6), col, tuple(min(1, c * 1.6) for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 2.0, 4.0, 0.6), 0.3, 0.7, 0.3, 0.52), b.inputs["Roughness"])
    return _remember(name, m)


def wall_tile(name, rgb=(0.64, 0.55, 0.40), grout=(0.30, 0.24, 0.165), accents=((0.055, 0.26, 0.27), (0.10, 0.34, 0.31)), share=0.09, w=0.2, h=0.1):
    """Glazed wall tile, 20 x 10 cm in running bond (object X along, Z up): each tile its own faint tone and wave in the
    glaze, a few (`share`) in blue-green glazes, matt sunken grout a little dirtier low down."""
    m, nt, b = _new(name)
    o = _obj(nt)
    x, y, z = _xyz(nt, o)
    v = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, x, v.inputs["X"])
    _link(nt, z, v.inputs["Y"])
    col, mortar = _brick(nt, v.outputs[0], w, h, 0.0028, rgb, tuple(c * 0.86 for c in rgb), grout)
    # which tile this is: the brick texture shifts every even row by half a tile
    row = _math(nt, "FLOOR", _math(nt, "DIVIDE", z, h))
    even = _math(nt, "SUBTRACT", 1.0, _math(nt, "ABSOLUTE", _math(nt, "MODULO", row, 2.0)))
    ix = _math(nt, "FLOOR", _math(nt, "DIVIDE", _math(nt, "ADD", x, _math(nt, "MULTIPLY", even, w * 0.5)), w))
    cell = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, ix, cell.inputs["X"])
    _link(nt, row, cell.inputs["Y"])
    wn = _n(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="2D")
    _link(nt, cell.outputs[0], wn.inputs["Vector"])
    rnd = _out(wn, "Value")
    tile_only = _maprange(nt, mortar, 0.0, 0.5, 1.0, 0.0)
    warm = _math(nt, "MULTIPLY", _maprange(nt, rnd, 0.3, 0.75, 0.0, 0.45), tile_only)
    col = _mix(nt, warm, col, (rgb[0] * 0.92, rgb[1] * 0.80, rgb[2] * 0.62))                     # some fired warmer than others
    pool = _maprange(nt, _noise(nt, o, 11.0, 3.0, 0.6), 0.3, 0.7, 0.0, 1.0)
    acc = _mix(nt, pool, accents[0], accents[1])
    col = _mix(nt, _math(nt, "MULTIPLY", _math(nt, "GREATER_THAN", rnd, 1.0 - share), tile_only), col, acc)
    film = _maprange(nt, _noise(nt, o, 5.0, 4.0, 0.6), 0.45, 0.75, 0.0, 0.12)
    col = _mix(nt, film, col, tuple(c * 0.55 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    wav = _noise(nt, o, 26.0, 2.0, 0.5)
    r = _math(nt, "ADD", _maprange(nt, mortar, 0.0, 1.0, 0.16, 0.8), _maprange(nt, _noise(nt, o, 9.0, 3.0, 0.6), 0.4, 0.75, 0.0, 0.16))
    _link(nt, r, b.inputs["Roughness"])
    hgt = _math(nt, "SUBTRACT", _math(nt, "MULTIPLY", wav, 0.1), mortar)
    _bump(nt, b, hgt, 0.4, 0.002)
    b.inputs["Specular IOR Level"].default_value = 0.45
    return _remember(name, m)


def ceramic(name, rgb, rough=0.18, speck=0.0, dip=None, dip_z=0.045):
    """Glazed stoneware: a glossy glaze with a slight wave, thicker (darker) where it pools; optional iron specks; `dip`: a second
    glaze below a slightly wandering line at local Z `dip_z`."""
    m, nt, b = _new(name)
    o = _obj(nt)
    wav = _noise(nt, o, 40.0, 3.0, 0.6)
    col = _mix(nt, _maprange(nt, wav, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.9 for c in rgb), rgb)
    if dip:
        z = _math(nt, "ADD", _xyz(nt, o)[2], _maprange(nt, _noise(nt, o, 14.0, 2.0, 0.5), 0.3, 0.7, -0.004, 0.004))
        col = _mix(nt, _maprange(nt, z, dip_z - 0.0008, dip_z + 0.0008, 1.0, 0.0), col, _mix(nt, _maprange(nt, wav, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.75 for c in dip), dip))
    if speck:
        sp = _noise(nt, o, 900.0, 1.0, 0.5)
        col = _mix(nt, _maprange(nt, sp, 0.66, 0.7, 0.0, speck), col, (0.03, 0.025, 0.02))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, wav, 0.3, 0.7, rough - 0.04, rough + 0.06), b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = 0.25
    b.inputs["Coat Roughness"].default_value = 0.06
    _bump(nt, b, wav, 0.04, 0.001)
    return _remember(name, m)


def chrome(name, rgb=(0.62, 0.63, 0.64), rough=0.12):
    m, nt, b = _new(name)
    o = _obj(nt)
    b.inputs["Metallic"].default_value = 1.0
    sp = _maprange(nt, _noise(nt, o, 25.0, 4.0, 0.6), 0.55, 0.75, 0.0, 1.0)
    _link(nt, _math(nt, "ADD", rough, _math(nt, "MULTIPLY", sp, 0.2)), b.inputs["Roughness"])
    _link(nt, _mix(nt, sp, rgb, tuple(c * 0.8 for c in rgb)), b.inputs["Base Color"])
    return _remember(name, m)


# ---------------------------------------------------------------- this stage's own surfaces
def oak_top(name, light=(0.30, 0.215, 0.14), dark=(0.135, 0.09, 0.056), plank=0.16, joint_y=0.0, rings=(), wear_y=(0.3, 0.4),
            rough=0.4):
    """The kitchen table's top: solid oak boards along local X (centre of the top at the origin), an oiled satin
    finish. Cathedral figure and straight grain, open pores as short dark dashes, hairline joints, each board its own
    tone; two scales of wear: cup rings (`rings` = (x, y, radius, strength)), short scratches in two directions, and the
    band where forearms rest (|y| inside `wear_y`, the near edge) gone paler and duller. End grain on the ends."""
    m, nt, b = _new(name)
    o = _obj(nt)
    x, y, z = _xyz(nt, o)
    yb = _math(nt, "DIVIDE", _math(nt, "ADD", y, 9.0 * plank - joint_y), plank)
    idx = _math(nt, "FLOOR", yb)
    wn = _n(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="1D")
    _link(nt, idx, wn.inputs["W"])
    board = _out(wn, "Value")
    fr = _math(nt, "FRACT", yb)
    joint = _math(nt, "MAXIMUM", _maprange(nt, fr, 0.0, 0.007, 1.0, 0.0), _maprange(nt, fr, 0.993, 1.0, 0.0, 1.0))
    sh = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, _math(nt, "ADD", x, _math(nt, "MULTIPLY", board, 5.3)), sh.inputs["X"])
    _link(nt, _math(nt, "ADD", y, _math(nt, "MULTIPLY", board, 1.9)), sh.inputs["Y"])
    _link(nt, z, sh.inputs["Z"])
    ov = sh.outputs["Vector"]
    # growth rings: bands across Y about 9 mm apart, bent into long cathedrals by a slow noise along the board
    bend = _noise(nt, ov, 1.0, 3.0, 0.5, mapping=(1.3, 5.0, 5.0))
    gv = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, _math(nt, "MULTIPLY", _xyz(nt, ov)[0], 0.05), gv.inputs["X"])
    _link(nt, _math(nt, "ADD", _xyz(nt, ov)[1], _math(nt, "MULTIPLY", bend, 0.11)), gv.inputs["Y"])
    wv = _n(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="Y", wave_profile="SAW")
    wv.inputs["Scale"].default_value = 62.0
    wv.inputs["Distortion"].default_value = 1.0
    wv.inputs["Detail"].default_value = 3.0
    wv.inputs["Detail Scale"].default_value = 2.0
    _link(nt, gv.outputs[0], wv.inputs["Vector"])
    ring = _out(wv, "Fac")
    streak = _noise(nt, ov, 1.0, 5.0, 0.6, mapping=(4.0, 330.0, 330.0))
    pores = _noise(nt, ov, 1.0, 2.0, 0.55, mapping=(55.0, 900.0, 900.0))
    pore = _maprange(nt, pores, 0.57, 0.66, 0.0, 1.0)
    broad = _noise(nt, ov, 1.0, 3.0, 0.55, mapping=(1.1, 16.0, 16.0))
    tone = _math(nt, "ADD", _math(nt, "ADD", _math(nt, "MULTIPLY", ring, 0.26), _math(nt, "MULTIPLY", streak, 0.42)), _math(nt, "MULTIPLY", broad, 0.32))
    col = _mix(nt, _maprange(nt, tone, 0.25, 0.75, 0.0, 1.0), light, dark)
    col = _mix(nt, _math(nt, "MULTIPLY", pore, _maprange(nt, ring, 0.2, 0.8, 0.25, 0.8)), col, tuple(c * 0.45 for c in dark))
    col = _mix(nt, 1.0, col, _combine(nt, _maprange(nt, board, 0.0, 1.0, 0.78, 1.14)), "MULTIPLY")
    col = _mix(nt, _math(nt, "MULTIPLY", joint, 0.85), col, (0.02, 0.014, 0.01))
    # wear along both long edges, broken up; scratches; cup rings
    ay = _math(nt, "ABSOLUTE", y)
    patch = _maprange(nt, _noise(nt, o, 6.0, 4.0, 0.62), 0.38, 0.66, 0.0, 1.0)
    wear = _math(nt, "MULTIPLY", _maprange(nt, ay, wear_y[0] - 0.09, wear_y[1] - 0.02, 0.0, 1.0), patch)
    col = _mix(nt, _math(nt, "MULTIPLY", wear, 0.4), col, tuple(min(1.0, c * 1.35) for c in light))
    scr = _math(nt, "ADD", _scratches(nt, o, 0.4, 0.5), _math(nt, "ADD", _scratches(nt, o, -0.7, 0.45), _scratches(nt, o, 1.35, 0.3)),
                clamp=True)
    col = _mix(nt, _math(nt, "MULTIPLY", scr, 0.4), col, tuple(min(1.0, c * 1.5) for c in light))
    stain = None
    for k, (rx, ry, rr, st) in enumerate(rings):
        dx, dy = _math(nt, "SUBTRACT", x, rx), _math(nt, "SUBTRACT", y, ry)
        d = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", dx, dx), _math(nt, "MULTIPLY", dy, dy)))
        r1 = _math(nt, "MULTIPLY", _band(nt, d, rr - 0.0022, rr + 0.0012, 0.0012),
                   _maprange(nt, _noise(nt, o, 22.0, 2.0, 0.5, offset=(k * 3.1, 0.0, 0.0)), 0.38, 0.55, 0.0, st))
        stain = r1 if stain is None else _math(nt, "MAXIMUM", stain, r1)
    if stain is not None:
        col = _mix(nt, stain, col, tuple(c * 0.55 for c in dark))
    geo = _n(nt, "ShaderNodeNewGeometry")
    side = _maprange(nt, _math(nt, "ABSOLUTE", _xyz(nt, geo.outputs["Normal"])[0]), 0.55, 0.92, 0.0, 1.0)
    endg = _noise(nt, o, 1.0, 3.0, 0.6, mapping=(1.0, 260.0, 90.0))
    col = _mix(nt, side, col, _mix(nt, _maprange(nt, endg, 0.35, 0.65, 0.0, 1.0), tuple(c * 0.9 for c in dark), tuple(c * 0.75 for c in light)))
    _link(nt, col, b.inputs["Base Color"])
    r = _maprange(nt, _noise(nt, o, 11.0, 4.0, 0.6), 0.3, 0.7, rough - 0.06, rough + 0.06)
    r = _math(nt, "ADD", r, _math(nt, "MULTIPLY", wear, 0.14))
    r = _math(nt, "ADD", r, _math(nt, "MULTIPLY", pore, 0.14))
    r = _math(nt, "ADD", r, _math(nt, "MULTIPLY", scr, 0.1))
    _link(nt, _math(nt, "ADD", r, _math(nt, "MULTIPLY", joint, 0.3), clamp=True), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.42
    h = _math(nt, "SUBTRACT", _math(nt, "MULTIPLY", streak, 0.12), _math(nt, "ADD", _math(nt, "MULTIPLY", pore, 0.5), joint))
    h = _math(nt, "SUBTRACT", h, _math(nt, "MULTIPLY", scr, 0.35))
    _bump(nt, b, h, 0.22, 0.0004)
    return _remember(name, m)


def chair_wood(name, rgb=(0.15, 0.105, 0.07), rough=0.42):
    """Turned chair parts, seat and rails in the table's oak, a tone darker: grain along whichever way the part runs is
    a noise stretched along local Z (turned parts) and X (the seat, rails); the lacquer worn paler where hands and backs rub."""
    m, nt, b = _new(name)
    o = _obj(nt)
    ga = _noise(nt, o, 1.0, 5.0, 0.6, mapping=(120.0, 120.0, 4.0))
    gb = _noise(nt, o, 1.0, 5.0, 0.6, mapping=(4.0, 120.0, 120.0))
    g = _math(nt, "ADD", _math(nt, "MULTIPLY", ga, 0.5), _math(nt, "MULTIPLY", gb, 0.5))
    col = _mix(nt, _maprange(nt, g, 0.38, 0.62, 0.0, 1.0), tuple(c * 1.25 for c in rgb), tuple(c * 0.62 for c in rgb))
    patch = _maprange(nt, _noise(nt, o, 9.0, 4.0, 0.6), 0.5, 0.72, 0.0, 0.45)
    col = _mix(nt, patch, col, tuple(min(1.0, c * 1.7) for c in rgb))
    col = _mix(nt, _maprange(nt, _ao(nt, 0.04), 0.35, 1.0, 0.5, 0.0), col, tuple(c * 0.25 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _math(nt, "ADD", _maprange(nt, _noise(nt, o, 16.0, 3.0, 0.6), 0.3, 0.7, rough - 0.07, rough + 0.07), _math(nt, "MULTIPLY", patch, 0.2)),
          b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.42
    _bump(nt, b, g, 0.15, 0.0005)
    return _remember(name, m)


def shade_fabric(name, rgb, strength, z0=0.0, z1=0.2):
    """A lamp's drum shade lit from inside: woven cloth glowing brightest round the bulb's height (local Z), dimmer to
    the rims, darker at the seams of the weave; not a flat white shape."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    o = _obj(nt)
    x, y, z = _xyz(nt, o)
    t = _maprange(nt, z, z0, z1, -1.0, 1.0)
    glow_ = _maprange(nt, _math(nt, "MULTIPLY", t, t), 0.0, 1.0, 1.0, 0.42)
    slub = _maprange(nt, _noise(nt, o, 1.0, 3.0, 0.6, mapping=(30.0, 30.0, 420.0)), 0.3, 0.7, 0.86, 1.08)
    em = _n(nt, "ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    _link(nt, _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", glow_, slub), strength), em.inputs["Strength"])
    _link(nt, em.outputs[0], nt.nodes["Material Output"].inputs[0])
    m.cycles.emission_sampling = "NONE"
    return _remember(name, m)


def phone_back(name, rgb=(0.016, 0.017, 0.019)):
    """The phone's back: dark satin glass over colour, greasy finger marks that show only in a raking light."""
    m, nt, b = _new(name)
    o = _obj(nt)
    b.inputs["Base Color"].default_value = (*rgb, 1)
    smudge = _maprange(nt, _noise(nt, o, 38.0, 4.0, 0.65), 0.42, 0.7, 0.0, 1.0)
    _link(nt, _maprange(nt, smudge, 0.0, 1.0, 0.24, 0.46), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.5
    _bump(nt, b, _noise(nt, o, 900.0, 2.0, 0.5), 0.02, 0.0001)
    return _remember(name, m)


def canvas(name, rgb, rough=0.92, twill=2100.0):
    """Heavy cotton canvas: a diagonal twill, slow mottle, lint, a soft sheen on the folds."""
    m, nt, b = _new(name)
    o = _obj(nt)
    x, y, z = _xyz(nt, o)
    tw = _maprange(nt, _math(nt, "SINE", _math(nt, "MULTIPLY", _math(nt, "ADD", _math(nt, "ADD", x, y), z), twill)), -1.0, 1.0, 0.0, 1.0)
    mott = _noise(nt, o, 5.0, 4.0, 0.6)
    fuzz = _noise(nt, o, 500.0, 2.0, 0.6)
    col = _mix(nt, _maprange(nt, mott, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.8 for c in rgb), tuple(c * 1.15 for c in rgb))
    col = _mix(nt, _maprange(nt, fuzz, 0.55, 0.75, 0.0, 0.3), col, tuple(min(1.0, c * 1.8) for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.15
    b.inputs["Sheen Weight"].default_value = 0.4
    b.inputs["Sheen Roughness"].default_value = 0.5
    _bump(nt, b, _math(nt, "ADD", _math(nt, "MULTIPLY", tw, 0.5), fuzz), 0.3, 0.0006)
    return _remember(name, m)


def lit_face(name, rgb, strength):
    """A flat, even emitter that also lights the room (the monitor's face, the phone's leak): sampled as a light."""
    m = glow(name, rgb, strength)
    m.cycles.emission_sampling = "AUTO"
    return m


def runner(name, field=(0.018, 0.045, 0.17), band=(0.27, 0.020, 0.028), cream=(0.52, 0.41, 0.25), half_w=0.33, rep=0.30):
    """The hall's flat-woven runner (local X across, Y along) in deep blue and red: a row of stepped red diamonds with a cream
    outline and a blue heart, small red lozenges between them, a red border held by two cream lines; ribbed, its colours uneven from
    dye lot to dye lot, worn paler down the middle where people walk."""
    m, nt, b = _new(name)
    o = _obj(nt)
    x, y, _ = _xyz(nt, o)
    step = 0.006                                                  # the pattern moves in steps of the weave
    xs = _math(nt, "MULTIPLY", _math(nt, "FLOOR", _math(nt, "DIVIDE", _math(nt, "ABSOLUTE", x), step)), step)
    ys = _math(nt, "MULTIPLY", _math(nt, "FLOOR", _math(nt, "DIVIDE", y, step)), step)
    v = _math(nt, "MULTIPLY", _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _math(nt, "FRACT", _math(nt, "ADD", _math(nt, "DIVIDE", ys, rep), 40.0)), 0.5)), rep)
    d = _math(nt, "ADD", _math(nt, "DIVIDE", xs, 0.19), _math(nt, "DIVIDE", v, 0.135))            # 0 at a diamond's heart, 1 on its edge
    e = _math(nt, "ADD", _math(nt, "DIVIDE", _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", xs, 0.165)), 0.05), _math(nt, "DIVIDE", _math(nt, "SUBTRACT", rep * 0.5, v), 0.045))
    mott = _noise(nt, o, 4.0, 4.0, 0.6)
    lot = _noise(nt, o, 1.0, 2.0, 0.6, mapping=(1.5, 40.0, 1.0))
    fuzz = _noise(nt, o, 420.0, 2.0, 0.6)
    red = _mix(nt, _maprange(nt, lot, 0.35, 0.65, 0.0, 1.0), tuple(c * 0.72 for c in band), tuple(min(1.0, c * 1.25) for c in band))
    blue = _mix(nt, _maprange(nt, lot, 0.35, 0.65, 0.0, 1.0), tuple(c * 0.75 for c in field), tuple(min(1.0, c * 1.35) for c in field))
    col = blue
    col = _mix(nt, _math(nt, "LESS_THAN", e, 1.0), col, red)
    col = _mix(nt, _math(nt, "LESS_THAN", d, 1.0), col, cream)
    col = _mix(nt, _math(nt, "LESS_THAN", d, 0.88), col, red)
    col = _mix(nt, _math(nt, "LESS_THAN", d, 0.50), col, cream)
    col = _mix(nt, _math(nt, "LESS_THAN", d, 0.40), col, blue)
    ax = _math(nt, "ABSOLUTE", x)
    col = _mix(nt, _math(nt, "GREATER_THAN", ax, half_w - 0.095), col, cream)
    col = _mix(nt, _math(nt, "GREATER_THAN", ax, half_w - 0.085), col, red)
    col = _mix(nt, _math(nt, "GREATER_THAN", ax, half_w - 0.030), col, cream)
    col = _mix(nt, _math(nt, "GREATER_THAN", ax, half_w - 0.020), col, blue)
    walk = _math(nt, "MULTIPLY", _maprange(nt, ax, 0.2, 0.04, 0.0, 1.0), _maprange(nt, mott, 0.35, 0.65, 0.2, 0.9))
    col = _mix(nt, _math(nt, "MULTIPLY", walk, 0.22), col, tuple(c * 0.8 for c in cream))
    col = _mix(nt, _maprange(nt, fuzz, 0.3, 0.7, 0.0, 0.3), col, tuple(c * 0.5 for c in field))
    _link(nt, col, b.inputs["Base Color"])
    rib = _maprange(nt, _math(nt, "SINE", _math(nt, "MULTIPLY", y, 1250.0)), -1.0, 1.0, 0.0, 1.0)
    b.inputs["Roughness"].default_value = 0.95
    b.inputs["Specular IOR Level"].default_value = 0.05
    b.inputs["Sheen Weight"].default_value = 0.35
    b.inputs["Sheen Roughness"].default_value = 0.5
    _bump(nt, b, _math(nt, "ADD", rib, _math(nt, "MULTIPLY", fuzz, 0.7)), 0.35, 0.0012)
    return _remember(name, m)


def striped_cloth(name, ground, stripe, bands, pitch=0.0011, axis="X"):
    """A woven cotton cloth with stripes across one local axis: `bands` = [(centre, half width)] in metres. The dye bleeds a thread
    or two and has faded unevenly."""
    m, nt, b = _new(name)
    o = _obj(nt)
    c = _xyz(nt, o)["XYZ".index(axis)]
    weave = _weave(nt, o, pitch)
    mott = _noise(nt, o, 9.0, 3.0, 0.6)
    k = None
    for ctr, hw in bands:
        q = _band(nt, c, ctr - hw, ctr + hw, 0.0008)
        k = q if k is None else _math(nt, "MAXIMUM", k, q)
    col = _mix(nt, _maprange(nt, mott, 0.3, 0.7, 0.0, 1.0), tuple(v * 0.88 for v in ground), ground)
    dye = _mix(nt, _maprange(nt, mott, 0.3, 0.7, 0.0, 1.0), tuple(v * 0.8 for v in stripe), tuple(min(1.0, v * 1.25) for v in stripe))
    col = _mix(nt, _math(nt, "MULTIPLY", k, 0.94), col, dye)
    col = _mix(nt, _maprange(nt, weave, 0.0, 0.4, 0.25, 0.0), col, tuple(v * 0.5 for v in ground))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    b.inputs["Specular IOR Level"].default_value = 0.2
    b.inputs["Sheen Weight"].default_value = 0.3
    _bump(nt, b, weave, 0.3, 0.0005)
    return _remember(name, m)


def fruit_skin(name, rgb, blush, rough=0.38, pit=0.0, streak=0.0):
    """Fruit: a waxy skin whose colour turns to `blush` in slow patches (or in streaks from stem to calyx), with pores for citrus."""
    m, nt, b = _new(name)
    o = _obj(nt)
    n = _noise(nt, o, 1.0, 3.0, 0.6, mapping=(90.0, 90.0, 9.0) if streak else (16.0, 16.0, 16.0))
    slow = _noise(nt, o, 14.0, 2.0, 0.5)
    k = _math(nt, "ADD", _math(nt, "MULTIPLY", n, 0.55), _math(nt, "MULTIPLY", slow, 0.45))
    _link(nt, _mix(nt, _maprange(nt, k, 0.4, 0.66, 0.0, 1.0), rgb, blush), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.45
    b.inputs["Coat Weight"].default_value = 0.15
    b.inputs["Coat Roughness"].default_value = 0.25
    if pit:
        _bump(nt, b, _noise(nt, o, 420.0, 1.0, 0.5), pit, 0.0008)
    return _remember(name, m)


def night_pane(name, low, high, z0, z1, strength):
    """A window at night seen from a lit room: only its blue, paler toward the sill (local Z), breath and dust on the glass. Pure
    emission, never glossy: a mirror here would show the front of whoever faces it. Nothing outside is drawn."""
    m = glow(name, low, strength)
    m.cycles.emission_sampling = "AUTO"
    nt = m.node_tree
    em = next(n for n in nt.nodes if n.type == "EMISSION")
    o = _obj(nt)
    z = _xyz(nt, o)[2]
    mist = _noise(nt, o, 3.2, 4.0, 0.62)
    t = _math(nt, "ADD", _maprange(nt, z, z0, z1, 0.0, 1.0), _maprange(nt, mist, 0.3, 0.7, -0.22, 0.22), clamp=True)
    _link(nt, _mix(nt, t, low, high), em.inputs["Color"])
    return m


def strip_glow(name, c0, c1, x0, x1, strength):
    """An LED strip whose colour runs from c0 to c1 along local X, its diodes just showing through the diffuser."""
    m = glow(name, c0, strength)
    nt = m.node_tree
    em = next(n for n in nt.nodes if n.type == "EMISSION")
    x = _xyz(nt, _obj(nt))[0]
    _link(nt, _mix(nt, _maprange(nt, x, x0, x1, 0.0, 1.0), c0, c1), em.inputs["Color"])
    dots = _maprange(nt, _math(nt, "SINE", _math(nt, "MULTIPLY", x, 2 * 3.14159 / 0.0166)), -1.0, 1.0, 0.8, 1.15)
    _link(nt, _math(nt, "MULTIPLY", dots, strength), em.inputs["Strength"])
    return m


# the picture on the monitor: (centre x, centre y, radius) in metres on its face, colour, gain
SPOTS = (((-0.225, 0.070, 0.098), (1.00, 0.020, 0.42), 1.00), ((-0.100, -0.095, 0.070), (0.06, 0.16, 1.00), 1.40), ((0.050, 0.065, 0.125), (0.00, 0.42, 1.00), 0.85),
         ((0.200, -0.075, 0.088), (0.00, 1.00, 0.60), 0.62), ((0.268, 0.105, 0.052), (0.42, 0.50, 1.00), 1.00), ((-0.300, -0.120, 0.080), (0.40, 0.030, 1.00), 1.10),
         ((0.045, -0.140, 0.050), (1.00, 0.060, 0.55), 0.75))
PICTURE = ((0.200, 0.014, 0.860), (0.002, 0.400, 0.460))


def soft_picture(name, ends=PICTURE, spots=SPOTS, strength=1.0, w=0.70, h=0.394):
    """What stands on the monitor: nothing one could name. A deep violet to teal gradient, thrown far out of focus, with a few large soft
    discs of coloured light (object space of the face: X across, Y up). It lights the room like the lit face it is."""
    m = lit_face(name, ends[0], strength)
    nt = m.node_tree
    em = next(n for n in nt.nodes if n.type == "EMISSION")
    x, y, _ = _xyz(nt, _obj(nt))
    t = _math(nt, "ADD", _math(nt, "MULTIPLY", x, 0.95 / w), _math(nt, "MULTIPLY", y, -0.28 / h))
    t = _math(nt, "ADD", t, 0.5, clamp=True)
    col = _mix(nt, t, ends[0], ends[1])
    for (cx, cy, r), c, gain in spots:
        dx, dy = _math(nt, "SUBTRACT", x, cx), _math(nt, "SUBTRACT", y, cy)
        d = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", dx, dx), _math(nt, "MULTIPLY", dy, dy)))
        k = _maprange(nt, d, r * 1.55, r * 0.35, 0.0, 1.0)
        k = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", k, k), _math(nt, "SUBTRACT", 3.0, _math(nt, "MULTIPLY", k, 2.0)))
        col = _mix(nt, _math(nt, "MULTIPLY", k, gain), col, c, "ADD")
    _link(nt, col, em.inputs["Color"])
    return m
