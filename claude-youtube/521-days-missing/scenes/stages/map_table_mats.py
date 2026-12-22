"""Materials for the map table (Cycles, Principled BSDF): the worn dark walnut table, the matt map paper printed with a
relief map (map_table_print.py) and its fold creases and pin holes, the cork board under it, steel, the brass pins, the
red-and-white cotton string (or, on the dial, its span glowing the film's signal orange), the lamp's enamel and glows,
the room's painted plaster and the blinds.

Every material works in object space (metres), so a part keeps its pattern wherever it is put. The node helpers and
the wood and paper recipes are adapted from the last film's evidence_table_mats.py (copied, not imported, so this
stage stands alone).
"""
import bpy  # noqa: F401  (first: bmesh and mathutils only exist once bpy is loaded)

AMBER = (1.0, 0.30, 0.03)          # the film's reserved deep orange: the signal, nothing else
LAMP = (1.0, 0.83, 0.60)           # the lamp: pale gold, not so yellow that it eats the map's blues
NIGHT = (0.24, 0.44, 1.0)          # the window: blue night outside, and every shade in the room


def _ramp(nt, src, stops, ease=False):
    """A pigment ramp: stops = ((position, linear rgb), ...)."""
    n = _n(nt, "ShaderNodeValToRGB")
    n.color_ramp.interpolation = "EASE" if ease else "LINEAR"
    e = n.color_ramp.elements
    stops = sorted(stops)
    for el, (pos, rgb) in ((e[0], stops[0]), (e[1], stops[-1])):
        el.position, el.color = pos, (*rgb, 1.0)
    for pos, rgb in stops[1:-1]:
        e.new(pos).color = (*rgb, 1.0)
    _link(nt, src, n.inputs["Fac"])
    return n.outputs["Color"]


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


def _maprange(nt, src, a, b, c, d, smooth=False):
    n = _n(nt, "ShaderNodeMapRange")
    if smooth:
        n.interpolation_type = "SMOOTHSTEP"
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


def _combine(nt, v):
    n = _n(nt, "ShaderNodeCombineColor")
    for k in ("Red", "Green", "Blue"):
        _link(nt, v, n.inputs[k])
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


def _bump(nt, b, height, strength, distance, normal=None):
    n = _n(nt, "ShaderNodeBump")
    n.inputs["Strength"].default_value = strength
    n.inputs["Distance"].default_value = distance
    _link(nt, height, n.inputs["Height"])
    if normal is not None:
        _link(nt, normal, n.inputs["Normal"])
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


def _ao(nt, distance=0.35, inside=False):
    n = _n(nt, "ShaderNodeAmbientOcclusion", samples=4)
    n.inside = inside
    n.inputs["Distance"].default_value = distance
    return n.outputs["AO"]


def _scratches(nt, o, angle, density, scale=(1.0, 260.0, 1.0)):
    """Thin wandering lines along a direction `angle` (radians about Z) where a sparse mask lets them through."""
    turn = _n(nt, "ShaderNodeMapping")
    turn.inputs["Rotation"].default_value = (0.0, 0.0, angle)
    _link(nt, o, turn.inputs["Vector"])
    line = _noise(nt, turn.outputs["Vector"], 1.0, 2.0, 0.4, mapping=scale)
    thin = _math(nt, "MULTIPLY", _maprange(nt, line, 0.493, 0.5, 0.0, 1.0), _maprange(nt, line, 0.507, 0.5, 0.0, 1.0))
    mask = _maprange(nt, _noise(nt, o, 6.0, 2.0, 0.5, offset=(angle * 3.0, 1.7, 0.0)), 0.5 + 0.12 * (1 - density), 0.62,
                     0.0, 1.0)
    return _math(nt, "MULTIPLY", thin, mask)


def _dist2d(nt, x, y, cx, cy):
    dx = _math(nt, "SUBTRACT", x, cx)
    dy = _math(nt, "SUBTRACT", y, cy)
    return _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", dx, dx), _math(nt, "MULTIPLY", dy, dy)))


# ---------------------------------------------------------------- wood

def worn_wood(name, plank_w, y0, light=(0.085, 0.052, 0.03), dark=(0.032, 0.019, 0.011), rough=0.5, rings=(),
              front_y=None, scratches=1.0, ring_contrast=0.55, pore_contrast=0.35):
    """A dark, much-used table top of flat-sawn boards along X (board i covers y0 + i*plank_w .. +plank_w): growth
    rings round a pith below each board, pores, each board its own tone, a worn finish along the front edge,
    scratches in three directions, dents, pale arrises, grime in the joints, old mug rings [(x, y, r)]."""
    m, nt, b = _new(name)
    o = _obj(nt)
    x, y, z = _xyz(nt, o)
    idx = _math(nt, "FLOOR", _math(nt, "DIVIDE", _math(nt, "SUBTRACT", y, y0), plank_w))
    wn = _n(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="1D")
    _link(nt, _math(nt, "MULTIPLY", idx, 7.31), wn.inputs["W"])
    rnd = _out(wn, "Value")
    yc = _math(nt, "ADD", _math(nt, "ADD", y0, _math(nt, "MULTIPLY", _math(nt, "ADD", idx, 0.5), plank_w)),
               _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", rnd, 0.5), plank_w * 0.7))
    zc = _math(nt, "SUBTRACT", -0.16, _math(nt, "MULTIPLY", rnd, 0.22))
    dy = _math(nt, "SUBTRACT", y, yc)
    dz = _math(nt, "SUBTRACT", z, zc)
    r = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", dy, dy), _math(nt, "MULTIPLY", dz, dz)))
    xs = _math(nt, "ADD", x, _math(nt, "MULTIPLY", rnd, 9.0))
    cx = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, xs, cx.inputs["X"])
    _link(nt, y, cx.inputs["Y"])
    _link(nt, z, cx.inputs["Z"])
    warp = _noise(nt, cx.outputs[0], 1.0, 3.0, 0.55, mapping=(1.1, 6.0, 6.0))
    warp2 = _noise(nt, cx.outputs[0], 1.0, 2.0, 0.5, mapping=(9.0, 40.0, 40.0))
    r = _math(nt, "ADD", r, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", warp, 0.5), 0.05))
    r = _math(nt, "ADD", r, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", warp2, 0.5), 0.004))
    t = _math(nt, "FRACT", _math(nt, "MULTIPLY", r, 190.0))
    late = _math(nt, "MULTIPLY", _maprange(nt, t, 0.55, 0.85, 0.0, 1.0), _maprange(nt, t, 1.0, 0.9, 0.0, 1.0))
    late = _math(nt, "POWER", late, 0.7)
    pores = _noise(nt, cx.outputs[0], 1.0, 2.0, 0.6, mapping=(18.0, 900.0, 900.0))
    pore_m = _maprange(nt, pores, 0.62, 0.72, 0.0, 1.0)
    tone = _maprange(nt, rnd, 0.0, 1.0, 0.8, 1.15)
    col = _mix(nt, _math(nt, "ADD", _math(nt, "MULTIPLY", late, ring_contrast), _math(nt, "MULTIPLY", pore_m, pore_contrast),
                         clamp=True), light, dark)
    col = _mix(nt, 1.0, col, _combine(nt, tone), "MULTIPLY")
    blot = _noise(nt, o, 2.5, 4.0, 0.6)
    col = _mix(nt, _maprange(nt, blot, 0.35, 0.7, 0.25, 0.0), col, (0.012, 0.008, 0.005))
    wear_n = _noise(nt, o, 3.5, 4.0, 0.6)
    wear = _maprange(nt, wear_n, 0.52, 0.68, 0.0, 1.0)
    if front_y is not None:
        wear = _math(nt, "MAXIMUM", _math(nt, "MULTIPLY", wear, 0.35),
                     _math(nt, "MULTIPLY", _maprange(nt, y, front_y, front_y + 0.22, 1.0, 0.0),
                           _maprange(nt, wear_n, 0.38, 0.6, 0.0, 1.0)))
    col = _mix(nt, _math(nt, "MULTIPLY", wear, 0.45), col, _mix(nt, 1.0, col, (1.60, 1.38, 1.15), "MULTIPLY"))
    s1 = _scratches(nt, o, 0.35, 0.6)
    s2 = _scratches(nt, o, -0.9, 0.45, scale=(1.0, 320.0, 1.0))
    s3 = _scratches(nt, o, 1.45, 0.25, scale=(2.0, 180.0, 1.0))
    scr = _math(nt, "MAXIMUM", _math(nt, "MAXIMUM", s1, s2), s3)
    scr = _math(nt, "MULTIPLY", scr, scratches)
    col = _mix(nt, _math(nt, "MULTIPLY", scr, 0.55), col, (0.24, 0.145, 0.080))
    edge = _maprange(nt, _ao(nt, 0.004, inside=True), 0.6, 1.0, 1.0, 0.0)
    col = _mix(nt, _math(nt, "MULTIPLY", edge, 0.6), col, (0.13, 0.09, 0.06))
    grime = _maprange(nt, _ao(nt, 0.012), 0.3, 1.0, 0.85, 0.0)
    col = _mix(nt, grime, col, (0.006, 0.004, 0.003))
    rough_s = _math(nt, "ADD", rough, _maprange(nt, _noise(nt, o, 14.0, 3.0, 0.6), 0.3, 0.7, -0.05, 0.05))
    rough_s = _math(nt, "ADD", rough_s, _math(nt, "MULTIPLY", wear, 0.2))
    rough_s = _math(nt, "ADD", rough_s, _math(nt, "MULTIPLY", scr, 0.18))
    rough_s = _math(nt, "ADD", rough_s, _math(nt, "MULTIPLY", pore_m, 0.06))
    ring_m = None
    for (rx, ry, rr) in rings:
        d = _dist2d(nt, x, y, rx, ry)
        band = _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", d, rr)), 0.0008, 0.0032, 1.0, 0.0)
        part = _maprange(nt, _noise(nt, o, 22.0, 3.0, 0.6, offset=(rx * 5.0, ry * 5.0, 0.0)), 0.35, 0.55, 0.15, 1.0)
        inner = _math(nt, "MULTIPLY", _maprange(nt, d, rr - 0.004, rr, 0.0, 0.25), _maprange(nt, d, rr, rr + 0.001, 1.0, 0.0))
        one = _math(nt, "MAXIMUM", _math(nt, "MULTIPLY", band, part), inner)
        ring_m = one if ring_m is None else _math(nt, "MAXIMUM", ring_m, one)
    if ring_m is not None:
        col = _mix(nt, _math(nt, "MULTIPLY", ring_m, 0.6), col, (0.012, 0.007, 0.004))
        rough_s = _math(nt, "SUBTRACT", rough_s, _math(nt, "MULTIPLY", ring_m, 0.16))
    streak = _noise(nt, o, 1.0, 3.0, 0.6, mapping=(4.0, 400.0, 400.0), offset=(0.0, 0.3, 0.0))
    rough_s = _math(nt, "ADD", rough_s, _maprange(nt, streak, 0.3, 0.7, -0.08, 0.08))
    col = _mix(nt, _math(nt, "MULTIPLY", _maprange(nt, streak, 0.6, 0.72, 0.0, 1.0), 0.18), col, (0.11, 0.08, 0.055))
    if front_y is not None:
        band = _math(nt, "MULTIPLY", _maprange(nt, y, front_y + 0.005, front_y + 0.012, 0.0, 1.0),
                     _maprange(nt, y, front_y + 0.03, front_y + 0.042, 1.0, 0.0))
        band = _math(nt, "MULTIPLY", band, _maprange(nt, _noise(nt, o, 9.0, 3.0, 0.6, offset=(1.3, 0.0, 0.0)), 0.3, 0.6, 0.45, 1.0))
        col = _mix(nt, _math(nt, "MULTIPLY", band, 0.55), col, (0.02, 0.013, 0.008))
        rough_s = _math(nt, "ADD", rough_s, _math(nt, "MULTIPLY", band, 0.14))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _math(nt, "ADD", rough_s, 0.0, clamp=True), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.42
    dents = _noise(nt, o, 55.0, 2.0, 0.5)
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", pores, -0.6), _math(nt, "MULTIPLY", late, 0.25))
    h = _math(nt, "SUBTRACT", h, _math(nt, "MULTIPLY", scr, 1.2))
    h = _math(nt, "SUBTRACT", h, _math(nt, "MULTIPLY", _maprange(nt, dents, 0.68, 0.78, 0.0, 1.0), 0.8))
    _bump(nt, b, h, 0.22, 0.0006)
    return m


def pale_wood(name, rgb=(0.34, 0.26, 0.17), rough=0.55):
    """A small turned part in pale hardwood (the spool's flanges): fine grain along local Z, end grain rings."""
    m, nt, b = _new(name)
    o = _obj(nt)
    x, y, z = _xyz(nt, o)
    r = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", x, x), _math(nt, "MULTIPLY", y, y)))
    ring = _math(nt, "FRACT", _math(nt, "MULTIPLY", _math(nt, "ADD", r, _math(nt, "MULTIPLY", _noise(nt, o, 60.0, 2.0), 0.002)), 900.0))
    col = _mix(nt, _maprange(nt, ring, 0.6, 0.95, 0.0, 0.35), rgb, tuple(c * 0.62 for c in rgb))
    col = _mix(nt, _maprange(nt, _noise(nt, o, 90.0, 3.0, 0.6), 0.3, 0.7, 0.0, 0.25), col, tuple(c * 0.8 for c in rgb))
    grime = _maprange(nt, _ao(nt, 0.006), 0.3, 1.0, 0.8, 0.0)
    col = _mix(nt, grime, col, tuple(c * 0.35 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.4
    _bump(nt, b, _noise(nt, o, 400.0, 3.0, 0.6), 0.08, 0.0002)
    return m


# ---------------------------------------------------------------- papers and board

def _translucent(nt, b, fac, rgb):
    """Thin paper lets light through: a Translucent BSDF (the paper's tint) under the Principled one."""
    out = nt.nodes["Material Output"]
    tl = _n(nt, "ShaderNodeBsdfTranslucent")
    tl.inputs["Color"].default_value = (*rgb, 1)
    if b.inputs["Normal"].is_linked:
        _link(nt, b.inputs["Normal"].links[0].from_socket, tl.inputs["Normal"])
    mx = _n(nt, "ShaderNodeMixShader")
    mx.inputs["Fac"].default_value = fac
    _link(nt, b.outputs[0], mx.inputs[1])
    _link(nt, tl.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], out.inputs["Surface"])
    return mx


INK_SHADE = ((0.0, (0.20, 0.15, 0.27)), (0.30, (0.56, 0.49, 0.56)), (0.50, (1.0, 1.0, 1.0)), (0.75, (1.24, 1.21, 1.10)),
             (1.0, (1.42, 1.36, 1.18)))        # printed hillshade: violet-brown shadow, warm light


def _printed(nt, x, y, w, h, prints, paper, edge_mm):
    """The relief map in ink: height tints, hillshade, woodland, contours, state lines, rivers, lakes; a paper margin with
    a double neat line. prints = the two float pictures of map_table_print.fields. No words."""
    import map_table_print as mp
    uv = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, _math(nt, "ADD", _math(nt, "DIVIDE", x, w), 0.5), uv.inputs["X"])
    _link(nt, _math(nt, "ADD", _math(nt, "DIVIDE", y, h), 0.5), uv.inputs["Y"])
    chan = []
    for im in prints:
        t = _n(nt, "ShaderNodeTexImage", interpolation="Cubic", extension="EXTEND")
        t.image = im
        _link(nt, uv.outputs[0], t.inputs["Vector"])
        s = _n(nt, "ShaderNodeSeparateColor")
        _link(nt, t.outputs["Color"], s.inputs["Color"])
        chan.append((s.outputs[0], s.outputs[1], s.outputs[2], t.outputs["Alpha"]))
    (el, hs, river, lake), (border, steep, wood, _) = chan
    o = _obj(nt)
    # the plates drift a little and the ink lies unevenly
    dens = _noise(nt, o, 1.0, 4.0, 0.6, mapping=(9.0, 9.0, 9.0), offset=(4.0, 1.0, 0.0))
    grain = _noise(nt, o, 3800.0, 2.0, 0.6)
    col = _ramp(nt, el, mp.RAMP)
    trees = _math(nt, "MULTIPLY", _maprange(nt, wood, 0.50, 0.66, 0.0, 1.0, smooth=True), _maprange(nt, el, 0.42, 0.62, 1.0, 0.15))
    stipple = _maprange(nt, _noise(nt, o, 1500.0, 3.0, 0.7), 0.40, 0.60, 0.35, 1.0)
    col = _mix(nt, _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", trees, stipple), 0.62), col, (0.050, 0.170, 0.070))
    col = _mix(nt, 1.0, col, _ramp(nt, hs, INK_SHADE), "MULTIPLY")
    # contours: |distance to the next level| in mm from the height and its steepness, every fifth one heavier
    for step, wid, dark in ((40.0, 0.085, 0.42), (8.0, 0.13, 0.50)):
        f = _math(nt, "FRACT", _math(nt, "MULTIPLY", el, step))
        f = _math(nt, "MINIMUM", f, _math(nt, "SUBTRACT", 1.0, f))
        d = _math(nt, "DIVIDE", f, _math(nt, "MAXIMUM", _math(nt, "MULTIPLY", steep, step), 0.02))
        col = _mix(nt, _maprange(nt, d, wid * 0.35, wid, dark, 0.0), col, _mix(nt, 1.0, col, (0.42, 0.24, 0.16), "MULTIPLY"))
    # state lines: a rose band and a thin broken line
    col = _mix(nt, _maprange(nt, border, 0.5, 1.7, 0.42, 0.0, smooth=True), col, _mix(nt, 1.0, col, (1.10, 0.42, 0.72), "MULTIPLY"))
    dash = _maprange(nt, _noise(nt, o, 210.0, 0.0, 0.5), 0.46, 0.49, 0.0, 1.0)
    col = _mix(nt, _math(nt, "MULTIPLY", _maprange(nt, border, 0.09, 0.15, 0.85, 0.0), dash), col, (0.115, 0.030, 0.095))
    # water: blue lines that swell downstream, lakes from pale shallows to deep, a dark shore and faint water lines
    col = _mix(nt, _maprange(nt, river, 0.0, 0.10, 0.96, 0.0), col, (0.022, 0.175, 0.560))
    deep = _math(nt, "MULTIPLY", lake, -1.0)
    wcol = _ramp(nt, _maprange(nt, deep, 0.0, 9.0, 0.0, 1.0),
                 ((0.0, (0.150, 0.480, 0.780)), (0.18, (0.075, 0.340, 0.740)), (0.55, (0.030, 0.200, 0.620)), (1.0, (0.018, 0.120, 0.480))))
    lines = _math(nt, "ABSOLUTE", _math(nt, "SINE", _math(nt, "DIVIDE", 4.2, _math(nt, "ADD", _math(nt, "MULTIPLY", deep, 0.32), 0.30))))
    wcol = _mix(nt, _maprange(nt, lines, 0.0, 0.22, 0.30, 0.0), wcol, (0.020, 0.110, 0.420))
    col = _mix(nt, _maprange(nt, deep, -0.03, 0.05, 0.0, 1.0), col, wcol)
    col = _mix(nt, _maprange(nt, _math(nt, "ABSOLUTE", deep), 0.09, 0.17, 0.85, 0.0), col, (0.012, 0.070, 0.300))
    # ink on this paper: grain, uneven density, a sun-faded side; then the unprinted margin and its neat lines
    col = _mix(nt, 1.0, col, _combine(nt, _maprange(nt, grain, 0.3, 0.7, 0.88, 1.12)), "MULTIPLY")
    col = _mix(nt, _maprange(nt, dens, 0.35, 0.72, 0.02, 0.20), col, tuple(c * 0.92 for c in paper))
    neat = _math(nt, "MAXIMUM", _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", edge_mm, 15.0)), 0.18, 0.26, 1.0, 0.0),
                 _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", edge_mm, 12.6)), 0.45, 0.55, 1.0, 0.0))
    col = _mix(nt, _maprange(nt, edge_mm, 14.95, 15.05, 1.0, 0.0), col, paper)
    return _mix(nt, _math(nt, "MULTIPLY", neat, 0.88), col, (0.075, 0.045, 0.035))


def map_paper(name, w, h, folds_x=(), folds_y=(), holes=(), rgb=(0.80, 0.78, 0.73), rough=0.9, prints=None):
    """The map sheet: matt uncoated paper, slightly warm (the grade cools it to neutral). Felted fibre tooth and a
    finer grain (bump), a slow +-3 % tone drift and faint mottling, handling smudges, the last few millimetres of
    the edge a little darker, the relief map printed on it (prints), fold creases as fine sharp lines (a hairline ridge in the bump and a faint pale line
    where the ink has cracked off and the fibres have opened), and a small pucker round each pin hole. Object space is the sheet's own plane
    (x across, y up the map, origin at the centre), so `folds_x` / `folds_y` / `holes` are sheet coordinates."""
    m, nt, b = _new(name)
    o = _obj(nt)
    x, y, _ = _xyz(nt, o)
    mott = _noise(nt, o, 30.0, 4.0, 0.6)
    fib = _noise(nt, o, 1.0, 3.0, 0.6, mapping=(220.0, 700.0, 220.0))
    drift = _noise(nt, o, 4.0, 2.0, 0.5, offset=(0.37, 0.0, 0.0))
    col = _mix(nt, _maprange(nt, drift, 0.3, 0.7, 0.0, 1.0), tuple(c * 1.025 for c in rgb), tuple(c * 0.975 for c in rgb))
    col = _mix(nt, _maprange(nt, mott, 0.3, 0.7, 0.0, 0.07), col, tuple(c * 0.86 for c in rgb))
    col = _mix(nt, _maprange(nt, fib, 0.35, 0.75, 0.0, 0.05), col, tuple(c * 0.9 for c in rgb))
    sm = _noise(nt, o, 7.0, 5.0, 0.65, offset=(3.1, 0.4, 0.0))
    col = _mix(nt, _maprange(nt, sm, 0.62, 0.8, 0.0, 0.07), col, (0.34, 0.33, 0.32))
    ex = _math(nt, "SUBTRACT", w / 2, _math(nt, "ABSOLUTE", x))
    ey = _math(nt, "SUBTRACT", h / 2, _math(nt, "ABSOLUTE", y))
    e = _math(nt, "MINIMUM", ex, ey)
    if prints:
        ink = _printed(nt, x, y, w, h, prints, rgb, _math(nt, "MULTIPLY", e, 1000.0))
        col = _mix(nt, 1.0, ink, _mix(nt, 1.0, col, tuple(1.0 / c for c in rgb), "MULTIPLY"), "MULTIPLY")   # the paper shows through
    jag = _maprange(nt, _noise(nt, o, 80.0, 3.0, 0.6), 0.3, 0.7, 0.0, 0.003)
    col = _mix(nt, _maprange(nt, _math(nt, "SUBTRACT", e, jag), 0.0, 0.007, 0.28, 0.0), col, tuple(c * 0.78 for c in rgb))
    # fold creases: |distance to the fold line| -> a hairline (0.35 mm) and a softer 3 mm shoulder
    crease = None
    for coord, values in ((x, folds_x), (y, folds_y)):
        for f in values:
            d = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", coord, f))
            wob = _maprange(nt, _noise(nt, o, 40.0, 2.0, 0.5, offset=(f * 3.0, f * 5.0, 0.0)), 0.3, 0.7, -0.0004, 0.0004)
            d = _math(nt, "ABSOLUTE", _math(nt, "ADD", d, wob))
            one = _maprange(nt, d, 0.0, 0.00035, 1.0, 0.0, smooth=True)
            sh = _maprange(nt, d, 0.0, 0.003, 0.35, 0.0, smooth=True)
            one = _math(nt, "MAXIMUM", one, sh)
            crease = one if crease is None else _math(nt, "MAXIMUM", crease, one)
    if crease is not None:
        wear = _maprange(nt, _noise(nt, o, 25.0, 3.0, 0.6, offset=(1.1, 2.2, 0.0)), 0.3, 0.7, 0.4, 1.0)
        col = _mix(nt, _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", crease, wear), 0.62 if prints else 0.12), col,
                   tuple(min(1.0, c * 1.12) for c in rgb))
    # pin holes: a 0.5 mm dark hole edge and a 4 mm pucker (bump only)
    pucker = None
    for (hx, hy) in holes:
        d = _dist2d(nt, x, y, hx, hy)
        col = _mix(nt, _maprange(nt, d, 0.0004, 0.0009, 0.6, 0.0), col, (0.25, 0.24, 0.22))
        one = _maprange(nt, d, 0.0005, 0.005, 1.0, 0.0, smooth=True)
        pucker = one if pucker is None else _math(nt, "MAXIMUM", pucker, one)
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _math(nt, "ADD", rough, _maprange(nt, mott, 0.3, 0.7, -0.04, 0.04), clamp=True), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.3
    b.inputs["Sheen Weight"].default_value = 0.06 if prints else 0.14
    b.inputs["Sheen Roughness"].default_value = 0.6
    b.inputs["Subsurface Weight"].default_value = 0.05
    b.inputs["Subsurface Radius"].default_value = (0.0015, 0.0012, 0.0009)
    b.inputs["Subsurface Scale"].default_value = 1.0
    tooth = _noise(nt, o, 1400.0, 3.0, 0.65)
    tooth2 = _noise(nt, o, 600.0, 4.0, 0.6, offset=(0.7, 0.2, 0.0))    # the felted tooth a raking light picks out
    hgt = _math(nt, "ADD", _math(nt, "ADD", _math(nt, "MULTIPLY", fib, 0.5), tooth), _math(nt, "MULTIPLY", tooth2, 1.2))
    if crease is not None:
        hgt = _math(nt, "ADD", hgt, _math(nt, "MULTIPLY", crease, 2.2))
    if pucker is not None:
        hgt = _math(nt, "SUBTRACT", hgt, _math(nt, "MULTIPLY", pucker, 3.0))
    b1 = _bump(nt, b, hgt, 0.08, 0.00015)
    grain = _noise(nt, o, 900.0, 8.0, 0.6)
    _bump(nt, b, grain, 0.03, 0.0002, normal=b1.outputs["Normal"])
    _translucent(nt, b, 0.08, tuple(min(1.0, c * 1.05) for c in rgb))
    return m


def pinboard(name, rgb=(0.085, 0.058, 0.036)):
    """The cork board under the map (pins go into it): pressed cork granules of a few millimetres, each its own
    tone, a fibrous tooth, old pin holes, a slightly crumbled, darker edge. Shows only as a 1-2 cm margin."""
    m, nt, b = _new(name)
    o = _obj(nt)
    gr = _n(nt, "ShaderNodeTexVoronoi")
    gr.inputs["Scale"].default_value = 330.0
    _link(nt, o, gr.inputs["Vector"])
    gcol = _out(gr, "Color")
    gsep = _n(nt, "ShaderNodeSeparateColor")
    _link(nt, gcol, gsep.inputs["Color"])
    gv = gsep.outputs[0]
    col = _mix(nt, _maprange(nt, gv, 0.0, 1.0, 0.0, 1.0), tuple(c * 0.62 for c in rgb), tuple(c * 1.35 for c in rgb))
    gap = _maprange(nt, _out(gr, "Distance"), 0.0, 0.18, 1.0, 0.0)
    gr2 = _n(nt, "ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
    gr2.inputs["Scale"].default_value = 330.0
    _link(nt, o, gr2.inputs["Vector"])
    crack = _maprange(nt, _out(gr2, "Distance"), 0.0, 0.06, 1.0, 0.0)
    col = _mix(nt, _math(nt, "MULTIPLY", crack, 0.55), col, tuple(c * 0.35 for c in rgb))
    slow = _noise(nt, o, 7.0, 4.0, 0.6)
    col = _mix(nt, _maprange(nt, slow, 0.3, 0.7, 0.0, 0.35), col, tuple(c * 0.7 for c in rgb))
    holes = _n(nt, "ShaderNodeTexVoronoi")
    holes.inputs["Scale"].default_value = 40.0
    _link(nt, o, holes.inputs["Vector"])
    hole = _maprange(nt, _out(holes, "Distance"), 0.0, 0.035, 1.0, 0.0)
    hole = _math(nt, "MULTIPLY", hole, _maprange(nt, _noise(nt, o, 9.0, 2.0), 0.55, 0.62, 0.0, 1.0))
    col = _mix(nt, hole, col, (0.008, 0.006, 0.005))
    edge = _maprange(nt, _ao(nt, 0.003, inside=True), 0.6, 1.0, 0.6, 0.0)
    col = _mix(nt, _math(nt, "MULTIPLY", edge, _maprange(nt, _noise(nt, o, 60.0, 3.0), 0.3, 0.7, 0.4, 1.0)), col,
               tuple(c * 0.55 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, gv, 0.0, 1.0, 0.78, 0.95), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.25
    _bump(nt, b, _math(nt, "SUBTRACT", _math(nt, "ADD", _math(nt, "MULTIPLY", gv, 0.4), _math(nt, "MULTIPLY", gap, -0.6)),
                       _math(nt, "ADD", _math(nt, "MULTIPLY", crack, 0.8), _math(nt, "MULTIPLY", hole, 2.0))), 0.35, 0.0006)
    return m


# ---------------------------------------------------------------- pins

def steel(name, rgb=(0.62, 0.63, 0.65), rough=0.2):
    """Polished steel wire: metallic, a little roughness drift along the shaft and a faint grime."""
    m, nt, b = _new(name)
    o = _obj(nt)
    _link(nt, _maprange(nt, _noise(nt, o, 1.0, 3.0, 0.6, mapping=(900.0, 900.0, 60.0)), 0.3, 0.7, rough - 0.06, rough + 0.08),
          b.inputs["Roughness"])
    _link(nt, _mix(nt, _maprange(nt, _noise(nt, o, 400.0, 3.0), 0.55, 0.75, 0.0, 0.4), rgb, tuple(c * 0.55 for c in rgb)),
          b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 1.0
    return m


def brass(name, rgb=(0.86, 0.58, 0.20), rough=0.24):
    """Turned brass, handled for years: bright where fingers polish it, browner and duller in between, fine lathe rings."""
    m, nt, b = _new(name)
    o = _obj(nt)
    _, _, z = _xyz(nt, o)
    tarnish = _maprange(nt, _noise(nt, o, 260.0, 4.0, 0.65), 0.42, 0.68, 0.0, 1.0)
    col = _mix(nt, _math(nt, "MULTIPLY", tarnish, 0.62), rgb, (0.40, 0.215, 0.060))
    speck = _maprange(nt, _noise(nt, o, 1500.0, 3.0, 0.6), 0.62, 0.74, 0.0, 0.5)
    col = _mix(nt, speck, col, (0.20, 0.10, 0.03))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.92
    _link(nt, _math(nt, "ADD", _maprange(nt, tarnish, 0.0, 1.0, rough - 0.05, rough + 0.20), 0.0), b.inputs["Roughness"])
    lathe = _math(nt, "SINE", _math(nt, "MULTIPLY", z, 26000.0))
    _bump(nt, b, _math(nt, "ADD", _math(nt, "MULTIPLY", lathe, 0.3), _noise(nt, o, 2500.0, 2.0, 0.5)), 0.05, 0.00004)
    return m


def pin_head(name, rgb=(0.84, 0.86, 0.88)):
    """The round cold-white head: moulded plastic, glossy with a faint orange-peel, a little light through it."""
    m, nt, b = _new(name)
    o = _obj(nt)
    b.inputs["Base Color"].default_value = (*rgb, 1)
    _link(nt, _maprange(nt, _noise(nt, o, 900.0, 2.0, 0.5), 0.3, 0.7, 0.14, 0.26), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.55
    b.inputs["Coat Weight"].default_value = 0.35
    b.inputs["Coat Roughness"].default_value = 0.08
    b.inputs["Subsurface Weight"].default_value = 0.25
    b.inputs["Subsurface Radius"].default_value = (0.0012, 0.0012, 0.0014)
    b.inputs["Subsurface Scale"].default_value = 1.0
    _bump(nt, b, _noise(nt, o, 3000.0, 2.0, 0.5), 0.04, 0.00005)
    return m


# ---------------------------------------------------------------- string

def cotton(name, rgb=(0.74, 0.73, 0.70), glow=0.0, glow_rgb=AMBER, span=None, fade=0.004):
    """Cotton string: matt, soft sheen, fibres running round each ply (bump from the ply's own UV: u is metres
    along the ply, v goes round it), a little light through it. glow > 0 adds the signal: an emissive core whose
    colour is AMBER itself (never mixed with the base colour), strongest where the thread faces the lens and fading
    to its edges, so the fibres stay cotton. span=(u0, u1) limits the glow to that stretch of the thread (metres
    along it: the taut span between the shafts), fading in over `fade` at each end; the cotton there also takes a
    little of its own warmth. Without span the glow is uniform (for loose fibres, which carry no UV)."""
    m, nt, b = _new(name)
    uv = _uv(nt)
    u, v, _ = _xyz(nt, uv)
    # fibres: stripes at an angle round the ply (v * N + u / pitch), broken up by noise
    s = _math(nt, "ADD", _math(nt, "MULTIPLY", v, 9.0), _math(nt, "MULTIPLY", u, 800.0))
    cxyz = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, s, cxyz.inputs["X"])
    _link(nt, _math(nt, "MULTIPLY", u, 4000.0), cxyz.inputs["Y"])
    fib = _noise(nt, cxyz.outputs[0], 1.0, 4.0, 0.6, mapping=(3.0, 0.05, 1.0))
    fine = _noise(nt, cxyz.outputs[0], 1.0, 3.0, 0.7, mapping=(14.0, 0.3, 1.0))
    slub = _noise(nt, cxyz.outputs[0], 1.0, 2.0, 0.5, mapping=(0.0, 0.0004, 1.0), offset=(0.0, 0.0, 0.3))
    col = _mix(nt, _maprange(nt, fib, 0.3, 0.7, 0.0, 0.35), tuple(c * 1.04 for c in rgb), tuple(c * 0.72 for c in rgb))
    col = _mix(nt, _maprange(nt, slub, 0.3, 0.7, 0.0, 0.25), col, tuple(c * 0.85 for c in rgb))
    b.inputs["Roughness"].default_value = 0.92
    b.inputs["Specular IOR Level"].default_value = 0.25
    b.inputs["Sheen Weight"].default_value = 0.55
    b.inputs["Sheen Roughness"].default_value = 0.45
    b.inputs["Subsurface Weight"].default_value = 0.2
    b.inputs["Subsurface Radius"].default_value = (0.0006, 0.0005, 0.0004)
    b.inputs["Subsurface Scale"].default_value = 1.0
    _bump(nt, b, _math(nt, "ADD", fib, _math(nt, "MULTIPLY", fine, 0.5)), 0.45, 0.00008)
    if glow > 0.0:
        lw = _n(nt, "ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.35
        core = _maprange(nt, _out(lw, "Facing"), 0.15, 0.85, 1.0, 0.35, smooth=True)
        core = _math(nt, "MULTIPLY", core, _maprange(nt, fib, 0.25, 0.75, 0.8, 1.1))
        if span is not None:
            u0, u1 = span
            mask = _math(nt, "MULTIPLY", _maprange(nt, u, u0, u0 + fade, 0.0, 1.0, smooth=True),
                         _maprange(nt, u, u1, u1 - fade, 0.0, 1.0, smooth=True))
        else:
            mask = 1.0
        b.inputs["Emission Color"].default_value = (*glow_rgb, 1)
        _link(nt, _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", core, mask), glow), b.inputs["Emission Strength"])
        # where it glows, the cotton itself takes a little of its own colour and lets less of the cold key back
        warm = _mix(nt, 1.0, col, (0.85, 0.34, 0.07), "MULTIPLY")
        col = _mix(nt, mask, col, warm)
        b.inputs["Subsurface Weight"].default_value = 0.35
    _link(nt, col, b.inputs["Base Color"])
    m.cycles.emission_sampling = "NONE"      # its light on the paper is the line light under it (see map_table_set)
    return m


# ---------------------------------------------------------------- lamp, room, small props

def enamel(name, rgb, rough=0.38, metal=0.05):
    """Painted metal: satin enamel with a slow sheen variation and fine wear."""
    m, nt, b = _new(name)
    o = _obj(nt)
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Metallic"].default_value = metal
    _link(nt, _maprange(nt, _noise(nt, o, 30.0, 3.0, 0.6), 0.3, 0.7, rough - 0.07, rough + 0.07), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.5
    _bump(nt, b, _noise(nt, o, 700.0, 2.0, 0.5), 0.05, 0.0002)
    return m


def glow(name, rgb, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m


def plaster(name, rgb=(0.045, 0.150, 0.185)):
    """Old painted plaster, deep teal: matt emulsion, patched and faded in slow clouds, dirtier toward the floor, a
    trowelled tooth."""
    m, nt, b = _new(name)
    o = _obj(nt)
    _, _, z = _xyz(nt, o)
    slow = _noise(nt, o, 1.2, 4.0, 0.6)
    col = _ramp(nt, slow, ((0.30, tuple(c * 0.62 for c in rgb)), (0.52, rgb), (0.72, (rgb[0] * 2.3, rgb[1] * 1.35, rgb[2] * 1.05))), True)
    col = _mix(nt, _maprange(nt, z, 0.0, 0.9, 0.5, 0.0), col, tuple(c * 0.6 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    b.inputs["Specular IOR Level"].default_value = 0.25
    _bump(nt, b, _noise(nt, o, 40.0, 5.0, 0.65), 0.15, 0.002)
    return m


def matte(name, rgb, rough=0.8):
    m, nt, b = _new(name)
    o = _obj(nt)
    n = _noise(nt, o, 3.0, 3.0, 0.6)
    _link(nt, _mix(nt, _maprange(nt, n, 0.3, 0.7, 0.0, 0.3), rgb, tuple(c * 0.7 for c in rgb)), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    return m


def lacquer(name, rgb, rough=0.35):
    """A pencil's painted body: lacquer with fine handling scuffs."""
    m, nt, b = _new(name)
    o = _obj(nt)
    _link(nt, _mix(nt, _maprange(nt, _noise(nt, o, 300.0, 3.0), 0.55, 0.75, 0.0, 0.5), rgb, tuple(min(1.0, c * 2.2) for c in rgb)),
          b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 120.0, 3.0), 0.3, 0.7, rough - 0.08, rough + 0.15), b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = 0.2
    return m


def wound(name, rgb=(0.74, 0.73, 0.70)):
    """Thread wound on a spool (object Z is the spool's axis): a ridge every 0.95 mm round the barrel, the turns
    drifting a little, fibre fuzz and sheen as the string's."""
    m, nt, b = _new(name)
    o = _obj(nt)
    x, y, z = _xyz(nt, o)
    wob = _math(nt, "MULTIPLY", _noise(nt, o, 120.0, 2.0, 0.5), 0.0006)
    turns = _math(nt, "SINE", _math(nt, "MULTIPLY", _math(nt, "ADD", z, wob), 2 * 3.14159265 / 0.00095))
    fib = _noise(nt, o, 1.0, 4.0, 0.6, mapping=(900.0, 900.0, 40.0))
    col = _mix(nt, _maprange(nt, turns, -1.0, 1.0, 0.3, 0.0), rgb, tuple(c * 0.6 for c in rgb))
    col = _mix(nt, _maprange(nt, fib, 0.3, 0.7, 0.0, 0.25), col, tuple(c * 0.8 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.92
    b.inputs["Sheen Weight"].default_value = 0.55
    b.inputs["Sheen Roughness"].default_value = 0.45
    _bump(nt, b, _math(nt, "ADD", turns, _math(nt, "MULTIPLY", fib, 0.6)), 0.5, 0.0003)
    return m
