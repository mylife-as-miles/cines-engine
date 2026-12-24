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
    col = _mix(nt, _maprange(nt, _noise(nt, o, 2.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), (0.06, 0.056, 0.05), (0.11, 0.104, 0.092))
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


def curtain(name="sheer curtain", rgb=(0.82, 0.84, 0.86), lit=True):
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


def halo(name="halo", rgb=COLD, strength=1.0, power=3.0):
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


def window_glass(name="window glass", tint=(0.9, 0.92, 0.93), rough=0.015):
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
    fr = _n(nt, "ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.52
    k = _math(nt, "ADD", _math(nt, "MULTIPLY", fr.outputs[0], 0.9), 0.04)
    mx = _n(nt, "ShaderNodeMixShader")
    _link(nt, k, mx.inputs[0])
    _link(nt, tr.outputs[0], mx.inputs[1])
    _link(nt, gl.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def siding(name="lap siding", paint=(0.30, 0.31, 0.31), lap=0.15, axis="z"):
    """Painted lap siding: a sawtooth lap and a dark shadow line every course, chalky paint whose tone drifts, dirt
    at the foot, a few vertical weather streaks. axis "v" gives board-and-batten (vertical battens every 0.4 m)."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    base = _mix(nt, _maprange(nt, _noise(nt, o, 0.7, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0),
                tuple(c * 0.86 for c in paint), tuple(c * 1.08 for c in paint))
    streak = _maprange(nt, _noise(nt, o, 3.0, 3.0, 0.6, mapping=(9.0, 9.0, 0.35)), 0.55, 0.75, 0.0, 0.3)
    col = _mix(nt, streak, base, tuple(c * 0.74 for c in paint))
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


