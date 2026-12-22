"""Materials for this film's evidence table (Cycles, Principled BSDF): worn dark wood, matt paper, folder board,
plastics, satin metal, the lamp's glow and the room's plaster.

Copied from the last film's evidence_table_mats.py (prize-that-became-a-prison) and cut down to what this table
uses: that film's passport, boarding-card, thermal-receipt, photo-print, glaze and leather materials are gone. Every
material works in object space (metres), so a part keeps its pattern wherever it is put. Paper props are built flat
in their own XY plane, so x and y in object space are positions on the sheet.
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
    outs = [o for o in n.outputs if o.enabled and (name is None or name in (o.name, o.identifier) or alias.get(name) in (o.name, o.identifier))]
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
    """Thin wandering lines along a direction `angle` (radians about Z), only where a sparse mask lets them
    through: a 0..1 mask."""
    # a Mapping node scales before it rotates, which would leave the lines along X: turn the coordinates first
    turn = _n(nt, "ShaderNodeMapping")
    turn.inputs["Rotation"].default_value = (0.0, 0.0, angle)
    _link(nt, o, turn.inputs["Vector"])
    line = _noise(nt, turn.outputs["Vector"], 1.0, 2.0, 0.4, mapping=scale)
    thin = _math(nt, "MULTIPLY", _maprange(nt, line, 0.493, 0.5, 0.0, 1.0), _maprange(nt, line, 0.507, 0.5, 0.0, 1.0))
    mask = _maprange(nt, _noise(nt, o, 6.0, 2.0, 0.5, offset=(angle * 3.0, 1.7, 0.0)), 0.5 + 0.12 * (1 - density), 0.62, 0.0, 1.0)
    return _math(nt, "MULTIPLY", thin, mask)


def worn_wood(name, plank_w, y0, light=(0.085, 0.052, 0.03), dark=(0.032, 0.019, 0.011), rough=0.46, rings=(),
              front_y=None, scratches=1.0, ring_contrast=0.55, pore_contrast=0.35, streaks=1.0, stretch=1.0,
              board_tint=0.0, rough_drift=0.0, fine=0.0, ring_freq=190.0, pore_len=18.0, ring_wobble=0.0):
    """A dark, much-used table top of flat-sawn boards along X (board i covers y0 + i*plank_w .. +plank_w in object
    space): growth rings round a pith below each board (the cathedral figure), pores, each board its own tone and
    figure, a worn finish where arms rest along the front edge, scratches in two directions, dents, sanded-pale
    arrises and grime in the joints, and old mug rings. rings = [(x, y, radius)] in object space.
    stretch lengthens the figure along the boards (cathedral arches instead of short ellipses); board_tint gives each
    board its own value and hue (+-board_tint of value, a fifth of it in hue); rough_drift adds a slow +- drift to the
    roughness; fine adds a chained micro bump of pores and hairline scratches (a grazing view then shows texture, not
    a smear). ring_freq is rings per metre of radius; ring_wobble varies the ring widths (fast and slow growth
    years) so the figure is not a regular pinstripe; pore_len sets how long the pores run along the grain (per metre:
    18 gives 5 cm streaks, ~110 gives short dashes)."""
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
    warp = _noise(nt, cx.outputs[0], 1.0, 3.0, 0.55, mapping=(1.1 / stretch, 6.0, 6.0))
    warp2 = _noise(nt, cx.outputs[0], 1.0, 2.0, 0.5, mapping=(9.0 / stretch, 40.0, 40.0))
    r = _math(nt, "ADD", r, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", warp, 0.5), 0.05))
    r = _math(nt, "ADD", r, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", warp2, 0.5), 0.004))
    if ring_wobble:
        # uneven growth: the ring index drifts with radius (a 1D-ish noise on r, keyed per board)
        rw = _n(nt, "ShaderNodeCombineXYZ")
        _link(nt, _math(nt, "MULTIPLY", r, 22.0), rw.inputs["X"])
        _link(nt, _math(nt, "MULTIPLY", rnd, 13.0), rw.inputs["Y"])
        grow = _noise(nt, rw.outputs[0], 1.0, 2.0, 0.5)
        r = _math(nt, "ADD", r, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", grow, 0.5), ring_wobble))
    t = _math(nt, "FRACT", _math(nt, "MULTIPLY", r, ring_freq))
    late = _math(nt, "MULTIPLY", _maprange(nt, t, 0.55, 0.85, 0.0, 1.0), _maprange(nt, t, 1.0, 0.9, 0.0, 1.0))
    late = _math(nt, "POWER", late, 0.7)
    pores = _noise(nt, cx.outputs[0], 1.0, 2.0, 0.6, mapping=(pore_len, 900.0, 900.0))
    pore_m = _maprange(nt, pores, 0.62, 0.72, 0.0, 1.0)
    tone = _maprange(nt, rnd, 0.0, 1.0, 0.8, 1.15)
    col = _mix(nt, _math(nt, "ADD", _math(nt, "MULTIPLY", late, ring_contrast), _math(nt, "MULTIPLY", pore_m, pore_contrast), clamp=True), light, dark)
    col = _mix(nt, 1.0, col, _combine(nt, tone), "MULTIPLY")
    if board_tint:
        # each board its own value (+-board_tint) and a slight hue of its own (+-board_tint / 3 between red and blue),
        # from two more draws keyed off the board index
        draws = []
        for k, off in ((3.17, 0.71), (5.53, 0.29)):
            wn2 = _n(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="1D")
            _link(nt, _math(nt, "ADD", _math(nt, "MULTIPLY", idx, k), off), wn2.inputs["W"])
            draws.append(_math(nt, "SUBTRACT", _out(wn2, "Value"), 0.5))
        v = _math(nt, "ADD", 1.0, _math(nt, "MULTIPLY", draws[0], 2.0 * board_tint))
        hue = _math(nt, "MULTIPLY", draws[1], 2.0 * board_tint / 3.0)
        cc = _n(nt, "ShaderNodeCombineColor")
        _link(nt, _math(nt, "MULTIPLY", v, _math(nt, "ADD", 1.0, hue)), cc.inputs["Red"])
        _link(nt, v, cc.inputs["Green"])
        _link(nt, _math(nt, "MULTIPLY", v, _math(nt, "SUBTRACT", 1.0, hue)), cc.inputs["Blue"])
        col = _mix(nt, 1.0, col, cc.outputs[0], "MULTIPLY")
    blot = _noise(nt, o, 2.5, 4.0, 0.6)
    col = _mix(nt, _maprange(nt, blot, 0.35, 0.7, 0.25, 0.0), col, (0.012, 0.008, 0.005))
    # worn finish: duller, paler patches along the front edge and in a few places across the top
    wear_n = _noise(nt, o, 3.5, 4.0, 0.6)
    wear = _maprange(nt, wear_n, 0.52, 0.68, 0.0, 1.0)
    if front_y is not None:
        wear = _math(nt, "MAXIMUM", _math(nt, "MULTIPLY", wear, 0.35),
                     _math(nt, "MULTIPLY", _maprange(nt, y, front_y, front_y + 0.22, 1.0, 0.0), _maprange(nt, wear_n, 0.38, 0.6, 0.0, 1.0)))
    col = _mix(nt, _math(nt, "MULTIPLY", wear, 0.45), col, _mix(nt, 1.0, col, (1.45, 1.35, 1.3), "MULTIPLY"))
    # scratches through the finish into paler wood, two families of directions, and a few deep gouges
    s1 = _scratches(nt, o, 0.35, 0.6)
    s2 = _scratches(nt, o, -0.9, 0.45, scale=(1.0, 320.0, 1.0))
    s3 = _scratches(nt, o, 1.45, 0.25, scale=(2.0, 180.0, 1.0))
    scr = _math(nt, "MAXIMUM", _math(nt, "MAXIMUM", s1, s2), s3)
    scr = _math(nt, "MULTIPLY", scr, scratches)
    col = _mix(nt, _math(nt, "MULTIPLY", scr, 0.55), col, (0.15, 0.11, 0.075))
    # pale sanded arrises (convex edges) and grime in the joints (concave)
    edge = _maprange(nt, _ao(nt, 0.004, inside=True), 0.6, 1.0, 1.0, 0.0)
    col = _mix(nt, _math(nt, "MULTIPLY", edge, 0.6), col, (0.13, 0.09, 0.06))
    grime = _maprange(nt, _ao(nt, 0.012), 0.3, 1.0, 0.85, 0.0)
    col = _mix(nt, grime, col, (0.006, 0.004, 0.003))
    rough_s = _math(nt, "ADD", rough, _maprange(nt, _noise(nt, o, 14.0, 3.0, 0.6), 0.3, 0.7, -0.05, 0.05))
    rough_s = _math(nt, "ADD", rough_s, _math(nt, "MULTIPLY", wear, 0.2))
    rough_s = _math(nt, "ADD", rough_s, _math(nt, "MULTIPLY", scr, 0.18))
    rough_s = _math(nt, "ADD", rough_s, _math(nt, "MULTIPLY", pore_m, 0.06))
    if rough_drift:
        rough_s = _math(nt, "ADD", rough_s, _maprange(nt, _noise(nt, o, 1.6, 2.0, 0.5, offset=(4.2, 1.1, 0.0)), 0.3, 0.7,
                                                      -rough_drift, rough_drift))
    # old mug rings: a partial dark ring with a glossier rim
    ring_m = None
    for (rx, ry, rr) in rings:
        ddx = _math(nt, "SUBTRACT", x, rx)
        ddy = _math(nt, "SUBTRACT", y, ry)
        d = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", ddx, ddx), _math(nt, "MULTIPLY", ddy, ddy)))
        band = _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", d, rr)), 0.0008, 0.0032, 1.0, 0.0)
        part = _maprange(nt, _noise(nt, o, 22.0, 3.0, 0.6, offset=(rx * 5.0, ry * 5.0, 0.0)), 0.35, 0.55, 0.15, 1.0)
        inner = _math(nt, "MULTIPLY", _maprange(nt, d, rr - 0.004, rr, 0.0, 0.25), _maprange(nt, d, rr, rr + 0.001, 1.0, 0.0))
        one = _math(nt, "MAXIMUM", _math(nt, "MULTIPLY", band, part), inner)
        ring_m = one if ring_m is None else _math(nt, "MAXIMUM", ring_m, one)
    if ring_m is not None:
        col = _mix(nt, _math(nt, "MULTIPLY", ring_m, 0.6), col, (0.012, 0.007, 0.004))
        rough_s = _math(nt, "SUBTRACT", rough_s, _math(nt, "MULTIPLY", ring_m, 0.16))
    # fine streaks of use along the boards (things slid across the top): stretched noise, mostly in the roughness
    streak = _noise(nt, o, 1.0, 3.0, 0.6, mapping=(4.0, 400.0, 400.0), offset=(0.0, 0.3, 0.0))
    rough_s = _math(nt, "ADD", rough_s, _maprange(nt, streak, 0.3, 0.7, -0.08 * streaks, 0.08 * streaks))
    col = _mix(nt, _math(nt, "MULTIPLY", _maprange(nt, streak, 0.6, 0.72, 0.0, 1.0), 0.18 * streaks), col, (0.11, 0.08, 0.055))
    if front_y is not None:
        # the band where forearms rest, 2-3 cm in from the front edge: finish rubbed off, darker with grime and rougher
        band = _math(nt, "MULTIPLY", _maprange(nt, y, front_y + 0.005, front_y + 0.012, 0.0, 1.0),
                     _maprange(nt, y, front_y + 0.03, front_y + 0.042, 1.0, 0.0))
        band = _math(nt, "MULTIPLY", band, _maprange(nt, _noise(nt, o, 9.0, 3.0, 0.6, offset=(1.3, 0.0, 0.0)), 0.3, 0.6, 0.45, 1.0))
        col = _mix(nt, _math(nt, "MULTIPLY", band, 0.55), col, (0.02, 0.013, 0.008))
        rough_s = _math(nt, "ADD", rough_s, _math(nt, "MULTIPLY", band, 0.14))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _math(nt, "ADD", rough_s, 0.0, clamp=True), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.42
    dents = _noise(nt, o, 55.0, 2.0, 0.5)
    dent_m = _maprange(nt, dents, 0.68, 0.78, 0.0, 1.0)
    if front_y is not None:
        # more knocks and dents in the first 12 cm from the front edge (where things are put down and pulled across)
        near = _maprange(nt, y, front_y, front_y + 0.12, 1.0, 0.0)
        dents2 = _maprange(nt, _noise(nt, o, 120.0, 2.0, 0.5, offset=(0.4, 2.2, 0.0)), 0.66, 0.74, 0.0, 1.0)
        dent_m = _math(nt, "MAXIMUM", dent_m, _math(nt, "MULTIPLY", dents2, near))
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", pores, -0.6), _math(nt, "MULTIPLY", late, 0.25))
    h = _math(nt, "SUBTRACT", h, _math(nt, "MULTIPLY", scr, 1.2))
    h = _math(nt, "SUBTRACT", h, _math(nt, "MULTIPLY", dent_m, 0.8))
    bmp = _bump(nt, b, h, 0.22, 0.0006)
    if fine:
        # micro texture: short pores along the grain and hairline scratches at an angle to it (about 1 mm features)
        fp = _noise(nt, cx.outputs[0], 1.0, 2.0, 0.6, mapping=(260.0, 1300.0, 1300.0))
        fs = _math(nt, "MAXIMUM", _scratches(nt, o, 0.9, 0.7, scale=(1.0, 900.0, 1.0)),
                   _scratches(nt, o, -0.6, 0.6, scale=(1.0, 1100.0, 1.0)))
        fh = _math(nt, "SUBTRACT", _maprange(nt, fp, 0.55, 0.7, 0.0, 1.0), _math(nt, "MULTIPLY", fs, 0.8))
        _bump(nt, b, fh, fine, 0.0002, normal=bmp.outputs["Normal"])
    return m


def _translucent(nt, b, fac, rgb):
    """Thin paper lets light through: mix a Translucent BSDF (the paper's own tint) under the Principled one, so a
    lamp-side curl or a lifted corner glows from behind."""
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


def paper(name, rgb=(0.74, 0.71, 0.64), rough=0.86, fibre=0.05, smudge=0.05, sss=0.05, edge_tone=None, size=None,
          translucency=0.08, tooth=0.0, drift=0.03, creases=()):
    """Matt uncoated paper or card, slightly warm: felted fibre tooth and a finer fibre grain (bump), a slow +-3 %
    tone drift across the sheet and faint mottling, light coming through (translucency), grey handling smudges.
    edge_tone = (w, h) darkens the last few millimetres round the edge of a w x h sheet (old, handled paper).
    tooth > 0 adds a coarser felted tooth (about 2-3 mm features, that strength), which still reads at 1280 px.
    drift is the slow albedo variation (+-, over 5-15 cm). creases = [(y, sign)] draws folds across the sheet at
    object y: a fine bump line (+1 a mountain ridge, -1 a valley) and broken fibres a shade greyer."""
    m, nt, b = _new(name)
    o = _obj(nt)
    drift_amt = drift
    mott = _noise(nt, o, 30.0, 4.0, 0.6)
    fib = _noise(nt, o, 1.0, 3.0, 0.6, mapping=(220.0, 700.0, 220.0))
    drift = _noise(nt, o, 6.0, 2.0, 0.5, offset=(len(name) * 0.37, 0.0, 0.0))
    big = _noise(nt, o, 9.0, 3.0, 0.55, offset=(len(name) * 0.11, 2.3, 0.0))
    col = _mix(nt, _maprange(nt, drift, 0.3, 0.7, 0.0, 1.0), tuple(c * (1 + 0.5 * drift_amt) for c in rgb),
               tuple(c * (1 - 0.5 * drift_amt) for c in rgb))
    col = _mix(nt, _maprange(nt, big, 0.25, 0.75, 0.0, 1.0), _mix(nt, 1.0, col, (1 + 0.5 * drift_amt,) * 3, "MULTIPLY"),
               _mix(nt, 1.0, col, (1 - 0.5 * drift_amt,) * 3, "MULTIPLY"))
    col = _mix(nt, _maprange(nt, mott, 0.3, 0.7, 0.0, 0.08), col, tuple(c * 0.86 for c in rgb))
    col = _mix(nt, _maprange(nt, fib, 0.35, 0.75, 0.0, 0.06), col, tuple(c * 0.9 for c in rgb))
    if smudge:
        sm = _noise(nt, o, 9.0, 5.0, 0.65, offset=(3.1, 0.4, 0.0))
        col = _mix(nt, _maprange(nt, sm, 0.6, 0.78, 0.0, smudge * 2.0), col, (0.32, 0.31, 0.3))
    if edge_tone:
        w, h = edge_tone
        x, y, _ = _xyz(nt, o)
        ex = _math(nt, "SUBTRACT", w / 2, _math(nt, "ABSOLUTE", x))
        ey = _math(nt, "SUBTRACT", h / 2, _math(nt, "ABSOLUTE", y))
        e = _math(nt, "MINIMUM", ex, ey)
        jag = _maprange(nt, _noise(nt, o, 80.0, 3.0, 0.6), 0.3, 0.7, 0.0, 0.004)
        col = _mix(nt, _maprange(nt, _math(nt, "SUBTRACT", e, jag), 0.0, 0.006, 0.35, 0.0), col, tuple(c * 0.7 for c in (0.9, 0.8, 0.62)))
    crease_h = None
    if creases:
        _, yy, _ = _xyz(nt, o)
        wob = _maprange(nt, _noise(nt, o, 40.0, 2.0, 0.5), 0.3, 0.7, -0.0004, 0.0004)
        for cy, sign in creases:
            d = _math(nt, "ABSOLUTE", _math(nt, "ADD", _math(nt, "SUBTRACT", yy, cy), wob))
            line = _maprange(nt, d, 0.0, 0.0016, 1.0, 0.0)          # the fold itself, about 3 mm across
            line = _math(nt, "POWER", line, 1.4)
            col = _mix(nt, _math(nt, "MULTIPLY", line, 0.09), col, tuple(c * 0.8 for c in rgb))
            one = _math(nt, "MULTIPLY", line, float(sign))
            crease_h = one if crease_h is None else _math(nt, "ADD", crease_h, one)
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _math(nt, "ADD", rough, _maprange(nt, mott, 0.3, 0.7, -0.04, 0.04), clamp=True), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.32
    b.inputs["Sheen Weight"].default_value = 0.12
    b.inputs["Sheen Roughness"].default_value = 0.6
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.0015, 0.0012, 0.0009)
        b.inputs["Subsurface Scale"].default_value = 1.0
    tooth_n = _noise(nt, o, 1400.0, 3.0, 0.65)
    b1 = _bump(nt, b, _math(nt, "ADD", _math(nt, "MULTIPLY", fib, 0.5), tooth_n), fibre, 0.00015)
    # the finer felted fibre grain on top (about 1 mm features), chained on the tooth
    grain = _noise(nt, o, 900.0, 8.0, 0.6)
    last = _bump(nt, b, grain, 0.03, 0.0002, normal=b1.outputs["Normal"])
    if tooth:
        coarse = _noise(nt, o, 420.0, 4.0, 0.6)
        last = _bump(nt, b, coarse, tooth, 0.0003, normal=last.outputs["Normal"])
    if crease_h is not None:
        last = _bump(nt, b, crease_h, 0.45, 0.0004, normal=last.outputs["Normal"])
    if translucency:
        _translucent(nt, b, translucency, tuple(min(1.0, c * 1.05) for c in rgb))
    return m


def manila(name, rgb=(0.5, 0.38, 0.21), rough=0.84):
    """Manila folder board: fibre streaks and blotches, darker handled edges, felted tooth."""
    m, nt, b = _new(name)
    o = _obj(nt)
    fib = _noise(nt, o, 1.0, 4.0, 0.6, mapping=(90.0, 900.0, 90.0))
    blot = _noise(nt, o, 40.0, 3.0, 0.6)
    big = _noise(nt, o, 5.0, 3.0, 0.6)
    col = _mix(nt, _maprange(nt, fib, 0.3, 0.7, 0.0, 0.16), rgb, tuple(c * 0.82 for c in rgb))
    col = _mix(nt, _maprange(nt, blot, 0.6, 0.75, 0.0, 0.14), col, tuple(c * 0.68 for c in rgb))
    col = _mix(nt, _maprange(nt, big, 0.4, 0.7, 0.0, 0.2), col, tuple(c * 0.8 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.3
    b.inputs["Subsurface Weight"].default_value = 0.05
    b.inputs["Subsurface Radius"].default_value = (0.002, 0.0015, 0.001)
    tooth = _noise(nt, o, 500.0, 4.0, 0.65)
    _bump(nt, b, _math(nt, "ADD", _math(nt, "MULTIPLY", fib, 0.4), tooth), 0.07, 0.0002)
    return m


def board(name, rgb=(0.25, 0.255, 0.26), rough=0.86, size=None, spine=None):
    """Grey pressboard: fibre blotches, a felted tooth, a slow tone drift. size = (w, h) of a board built flat in its
    own XY (centred): its edges are scuffed paler over the last few millimetres; spine = 'x-' etc. names the folded
    edge, worn paler over a wider band (the board rubbed where it bends)."""
    m, nt, b = _new(name)
    o = _obj(nt)
    fib = _noise(nt, o, 1.0, 4.0, 0.6, mapping=(120.0, 600.0, 120.0))
    blot = _noise(nt, o, 35.0, 3.0, 0.6)
    big = _noise(nt, o, 4.0, 3.0, 0.6)
    col = _mix(nt, _maprange(nt, fib, 0.3, 0.7, 0.0, 0.12), rgb, tuple(c * 0.85 for c in rgb))
    col = _mix(nt, _maprange(nt, blot, 0.6, 0.75, 0.0, 0.12), col, tuple(c * 0.75 for c in rgb))
    col = _mix(nt, _maprange(nt, big, 0.35, 0.7, 0.0, 0.25), col, tuple(c * 1.12 for c in rgb))
    wear = None
    if size:
        w, h = size
        x, y, _ = _xyz(nt, o)
        ex = _math(nt, "SUBTRACT", w / 2, _math(nt, "ABSOLUTE", x))
        ey = _math(nt, "SUBTRACT", h / 2, _math(nt, "ABSOLUTE", y))
        jag = _maprange(nt, _noise(nt, o, 60.0, 3.0, 0.6), 0.3, 0.7, 0.0, 0.003)
        wear = _maprange(nt, _math(nt, "SUBTRACT", _math(nt, "MINIMUM", ex, ey), jag), 0.0, 0.005, 0.55, 0.0)
        if spine:
            t = {"x-": x, "x+": _math(nt, "MULTIPLY", x, -1.0), "y-": y, "y+": _math(nt, "MULTIPLY", y, -1.0)}[spine]
            half = w / 2 if spine[0] == "x" else h / 2
            band = _maprange(nt, _math(nt, "ADD", t, half), 0.0, 0.016, 0.8, 0.0)
            band = _math(nt, "MULTIPLY", band, _maprange(nt, _noise(nt, o, 25.0, 3.0, 0.6, offset=(0.3, 0.9, 0.0)), 0.3, 0.7, 0.55, 1.0))
            wear = _math(nt, "MAXIMUM", wear, band)
        col = _mix(nt, wear, col, tuple(min(1.0, c * 1.55 + 0.02) for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    r = _maprange(nt, blot, 0.3, 0.7, rough - 0.04, rough + 0.03)
    if wear is not None:
        r = _math(nt, "SUBTRACT", r, _math(nt, "MULTIPLY", wear, 0.12))
    _link(nt, _math(nt, "ADD", r, 0.0, clamp=True), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.3
    tooth = _noise(nt, o, 420.0, 4.0, 0.65)
    _bump(nt, b, _math(nt, "ADD", _math(nt, "MULTIPLY", fib, 0.4), tooth), 0.05, 0.0002)
    return m


def satin_metal(name, rgb, rough=0.35):
    m, nt, b = _new(name)
    b.inputs["Metallic"].default_value = 1.0
    o = _obj(nt)
    n = _noise(nt, o, 180.0, 3.0, 0.6)
    _link(nt, _math(nt, "ADD", _maprange(nt, n, 0.3, 0.7, -0.06, 0.06), rough, clamp=True), b.inputs["Roughness"])
    b.inputs["Base Color"].default_value = (*rgb, 1)
    return m


def plastic(name, rgb, rough=0.45, spec=0.5, scuff=0.15):
    m, nt, b = _new(name)
    o = _obj(nt)
    n = _noise(nt, o, 90.0, 4.0, 0.6)
    sc = _maprange(nt, _noise(nt, o, 300.0, 3.0, 0.7, mapping=(1.0, 6.0, 1.0)), 0.6, 0.72, 0.0, 1.0)
    r = _math(nt, "ADD", _maprange(nt, n, 0.3, 0.7, -0.06, 0.06), _math(nt, "MULTIPLY", sc, scuff))
    _link(nt, _math(nt, "ADD", r, rough, clamp=True), b.inputs["Roughness"])
    _link(nt, _mix(nt, _math(nt, "MULTIPLY", sc, 0.5), rgb, tuple(min(1.0, c * 1.3 + 0.01) for c in rgb)), b.inputs["Base Color"])
    b.inputs["Specular IOR Level"].default_value = spec
    _bump(nt, b, _noise(nt, o, 2000.0, 1.0, 0.5), 0.02, 0.0001)
    return m


def glow(name, rgb, strength, falloff=None):
    """An emitter. falloff = (w, h, k): the face (w x h in object XY) dims toward its edges by k (backlight
    falloff of a screen)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = _n(nt, "ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    if falloff:
        w, h, k = falloff
        o = _obj(nt)
        x, y, _ = _xyz(nt, o)
        u = _math(nt, "DIVIDE", _math(nt, "ABSOLUTE", x), w / 2)
        v = _math(nt, "DIVIDE", _math(nt, "ABSOLUTE", y), h / 2)
        d = _math(nt, "MAXIMUM", _math(nt, "POWER", u, 3.0), _math(nt, "POWER", v, 3.0))
        _link(nt, _math(nt, "MULTIPLY", _maprange(nt, d, 0.0, 1.0, 1.0, 1.0 - k), strength), em.inputs["Strength"])
    else:
        em.inputs["Strength"].default_value = strength
    _link(nt, em.outputs[0], nt.nodes["Material Output"].inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m


def plaster(name, rgb=(0.05, 0.046, 0.042)):
    """Old painted plaster for the room's walls: matt emulsion with a slow, uneven tone (patched, dirtier toward the
    floor) and a fine trowelled tooth; it only ever shows as deep shadow."""
    m, nt, b = _new(name)
    o = _obj(nt)
    _, _, z = _xyz(nt, o)
    slow = _noise(nt, o, 1.2, 4.0, 0.6)
    col = _mix(nt, _maprange(nt, slow, 0.3, 0.7, 0.0, 1.0), tuple(c * 1.15 for c in rgb), tuple(c * 0.8 for c in rgb))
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


def blotter(name):
    """Bottle-green blotting paper: soft and quite matt, faded toward the light in clouds, darker where hands lay, a felted
    tooth, a few pale rubs and one old damp ring."""
    m, nt, b = _new(name)
    o = _obj(nt)
    x, y, _ = _xyz(nt, o)
    slow = _noise(nt, o, 7.0, 4.0, 0.6)
    col = _ramp(nt, slow, ((0.28, (0.010, 0.082, 0.036)), (0.50, (0.018, 0.135, 0.058)), (0.72, (0.046, 0.205, 0.082))))
    fib = _noise(nt, o, 1.0, 3.0, 0.65, mapping=(260.0, 520.0, 260.0))
    col = _mix(nt, 1.0, col, _combine(nt, _maprange(nt, fib, 0.3, 0.7, 0.80, 1.20)), "MULTIPLY")
    rub = _math(nt, "MULTIPLY", _maprange(nt, _noise(nt, o, 1.0, 4.0, 0.7, mapping=(14.0, 90.0, 14.0), rot=(0.0, 0.0, 0.6)), 0.60, 0.74, 0.0, 1.0),
                _maprange(nt, _noise(nt, o, 5.0, 2.0, 0.5, offset=(3.0, 1.0, 0.0)), 0.48, 0.62, 0.0, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", rub, 0.38), col, (0.115, 0.260, 0.115))
    d = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "POWER", _math(nt, "SUBTRACT", x, 0.172), 2.0), _math(nt, "POWER", _math(nt, "SUBTRACT", y, 0.112), 2.0)))
    ring = _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", d, 0.031)), 0.0006, 0.0030, 0.5, 0.0)
    ring = _math(nt, "MULTIPLY", ring, _maprange(nt, _noise(nt, o, 26.0, 3.0, 0.6), 0.36, 0.58, 0.1, 1.0))
    col = _mix(nt, ring, col, (0.006, 0.042, 0.020))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    b.inputs["Specular IOR Level"].default_value = 0.2
    b.inputs["Sheen Weight"].default_value = 0.25
    b.inputs["Sheen Tint"].default_value = (0.25, 0.60, 0.32, 1.0)
    _bump(nt, b, _math(nt, "ADD", fib, _noise(nt, o, 900.0, 4.0, 0.65)), 0.22, 0.0002)
    return m


def leather(name, rgb=(0.135, 0.018, 0.016)):
    """Oxblood hide: a pebbled grain, dry and paler where it has been rubbed, dark in the creases, a waxed sheen."""
    m, nt, b = _new(name)
    o = _obj(nt)
    v = _n(nt, "ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
    v.inputs["Scale"].default_value = 620.0
    _link(nt, o, v.inputs["Vector"])
    cell = _maprange(nt, _out(v, "Distance"), 0.0, 0.16, 0.0, 1.0)
    slow = _noise(nt, o, 16.0, 4.0, 0.6)
    col = _ramp(nt, slow, ((0.30, tuple(c * 0.55 for c in rgb)), (0.52, rgb), (0.72, (rgb[0] * 1.9, rgb[1] * 2.8, rgb[2] * 2.0))))
    col = _mix(nt, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", 1.0, cell), 0.6), col, (0.026, 0.005, 0.005))
    edge = _maprange(nt, _ao(nt, 0.002, inside=True), 0.6, 1.0, 0.7, 0.0)
    col = _mix(nt, edge, col, (0.30, 0.105, 0.055))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, slow, 0.3, 0.7, 0.36, 0.60), b.inputs["Roughness"])
    _bump(nt, b, cell, 0.35, 0.00025)
    return m


def brass(name, rgb=(0.86, 0.58, 0.20), rough=0.24):
    """Old turned brass: bright where hands polish it, brown and duller between, specks of tarnish."""
    m, nt, b = _new(name)
    o = _obj(nt)
    tarnish = _maprange(nt, _noise(nt, o, 45.0, 5.0, 0.65), 0.42, 0.70, 0.0, 1.0)
    col = _mix(nt, _math(nt, "MULTIPLY", tarnish, 0.65), rgb, (0.40, 0.215, 0.060))
    speck = _maprange(nt, _noise(nt, o, 420.0, 3.0, 0.6), 0.62, 0.74, 0.0, 0.55)
    col = _mix(nt, speck, col, (0.18, 0.085, 0.025))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.92
    _link(nt, _maprange(nt, tarnish, 0.0, 1.0, rough - 0.05, rough + 0.20), b.inputs["Roughness"])
    _bump(nt, b, _noise(nt, o, 700.0, 3.0, 0.5), 0.05, 0.0001)
    return m


def lamp_glass(name, length):
    """Green cased glass with a bulb behind it: a glossy skin, and light coming through that is brightest and yellowest
    over the bulb, deep green toward the ends, uneven where the glass is thicker."""
    m, nt, b = _new(name)
    o = _obj(nt)
    x, y, z = _xyz(nt, o)
    thick = _noise(nt, o, 24.0, 3.0, 0.55)
    b.inputs["Base Color"].default_value = (0.006, 0.105, 0.042, 1.0)
    b.inputs["Roughness"].default_value = 0.12
    b.inputs["Coat Weight"].default_value = 0.6
    b.inputs["Coat Roughness"].default_value = 0.05
    u = _math(nt, "DIVIDE", _math(nt, "ABSOLUTE", x), length / 2)
    t = _math(nt, "ADD", u, _maprange(nt, thick, 0.3, 0.7, -0.10, 0.10))
    _link(nt, _ramp(nt, t, ((0.0, (0.34, 0.78, 0.16)), (0.30, (0.085, 0.60, 0.13)), (0.75, (0.012, 0.36, 0.105)), (1.0, (0.006, 0.20, 0.075)))),
          b.inputs["Emission Color"])
    _link(nt, _maprange(nt, t, 0.0, 1.0, 1.35, 0.34), b.inputs["Emission Strength"])
    m.cycles.emission_sampling = "NONE"
    return m
