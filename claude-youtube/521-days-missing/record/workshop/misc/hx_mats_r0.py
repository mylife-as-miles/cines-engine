"""Materials for the house exterior (Cycles, Principled BSDF). Patterns run in world space, in metres, so repeated
parts never repeat a stain. Node helpers follow the last film's prison_exterior_mats (copied, not imported).

Painted lap siding (grooves and laps as bump, dirt at the foot), trim paint, three-tab asphalt shingles, cast
concrete foundation, dry desert ground, gravel, old asphalt with worn edge lines, weathered pole wood, dry grass
and sage (per-blade tone), vehicle paint, tyres, glass (dark panes; the dusty basement glass passes light), the
amber basement glow, cold lamp lenses, light-bar emitters, the far hills (with distance haze), and the world sky,
built at render time for TIME=night|afternoon.
"""
import bpy  # noqa: F401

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


def _mix(nt, fac, a, b, blend="MIX"):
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


def pbr(name, rgb, rough=(0.4, 0.55), metal=0.0, nscale=4.0, cvar=0.1, bump=0.0, bscale=90.0, spec=0.5, coat=0.0):
    """A principled surface whose tone and roughness vary (world space)."""
    m, nt, b = _new(name)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.08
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
    return m


# ---------------------------------------------------------------- house
def siding(name="siding", paint=(0.30, 0.315, 0.31), lap=0.2):
    """Painted horizontal lap siding: a sawtooth lap and a dark shadow line every course, chalky paint whose tone
    drifts, dirt and splash at the foot, a few vertical weather streaks."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    saw = _math(nt, "FRACT", _math(nt, "DIVIDE", z, lap))
    groove = _lines(nt, z, lap, 0.006)
    base = _mix(nt, _maprange(nt, _noise(nt, o, 0.9, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0),
                tuple(c * 0.86 for c in paint), tuple(c * 1.1 for c in paint))
    streak = _maprange(nt, _noise(nt, o, 3.0, 3.0, 0.6, mapping=(9.0, 9.0, 0.35)), 0.55, 0.75, 0.0, 0.35)
    col = _mix(nt, streak, base, tuple(c * 0.72 for c in paint))
    foot = _maprange(nt, z, 0.75, 1.35, 0.55, 0.0, smooth=True)
    col = _mix(nt, foot, col, (0.12, 0.115, 0.105))
    col = _mix(nt, _math(nt, "MULTIPLY", groove, 0.8), col, (0.04, 0.042, 0.045))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 6.0, 3.0, 0.6), 0.3, 0.7, 0.62, 0.85), b.inputs["Roughness"])
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", saw, 1.0), _math(nt, "MULTIPLY", _noise(nt, o, 140.0, 3.0, 0.6), 0.04))
    _bump(nt, b, h, 0.55, 0.012)
    return m


def shingles(name="shingles", pitch_sin=0.309):
    """Three-tab asphalt shingles: courses follow the slope (world Z divided by the pitch), tabs offset by half a tab,
    tone shifting tab to tab, granule grain, lichen-dark patches and a lighter weathered drift."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    cc = _n(nt, "ShaderNodeCombineXYZ")
    _link(nt, x, cc.inputs[0])
    _link(nt, _math(nt, "DIVIDE", z, pitch_sin), cc.inputs[1])
    br = _n(nt, "ShaderNodeTexBrick")
    br.offset, br.squash = 0.5, 1.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.006
    br.inputs["Brick Width"].default_value = 0.333
    br.inputs["Row Height"].default_value = 0.143
    br.inputs["Bias"].default_value = 0.0
    br.inputs["Color1"].default_value = (0.085, 0.087, 0.09, 1)
    br.inputs["Color2"].default_value = (0.115, 0.115, 0.118, 1)
    br.inputs["Mortar"].default_value = (0.018, 0.018, 0.02, 1)
    _link(nt, cc.outputs[0], br.inputs["Vector"])
    patch = _maprange(nt, _noise(nt, o, 0.7, 4.0, 0.6), 0.45, 0.7, 0.0, 0.5)
    col = _mix(nt, patch, br.outputs["Color"], (0.05, 0.052, 0.05))
    worn = _maprange(nt, _noise(nt, o, 1.6, 3.0, 0.6), 0.55, 0.75, 0.0, 0.4)
    col = _mix(nt, worn, col, (0.17, 0.17, 0.165))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 30.0, 2.0, 0.6), 0.3, 0.7, 0.78, 0.95), b.inputs["Roughness"])
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", br.outputs["Fac"], 0.6), _math(nt, "MULTIPLY", _noise(nt, o, 260.0, 2.0, 0.6), 0.3))
    _bump(nt, b, h, 0.45, 0.004)
    return m


def concrete(name="concrete", base=(0.26, 0.26, 0.255), lift=0.3):
    """Cast foundation concrete: form-board lines, blotchy cure, dark splash band at the ground, fine pitting."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 2.2, 5.0, 0.62), 0.3, 0.7, 0.0, 1.0),
               tuple(c * 0.8 for c in base), tuple(c * 1.12 for c in base))
    lines = _lines(nt, z, lift, 0.004)
    col = _mix(nt, _math(nt, "MULTIPLY", lines, 0.5), col, tuple(c * 0.55 for c in base))
    splash = _maprange(nt, _math(nt, "ADD", z, _math(nt, "MULTIPLY", _noise(nt, o, 5.0, 3.0, 0.6), 0.12)),
                       0.02, 0.28, 0.7, 0.0, smooth=True)
    col = _mix(nt, splash, col, (0.1, 0.095, 0.085))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 8.0, 3.0, 0.6), 0.3, 0.7, 0.72, 0.92), b.inputs["Roughness"])
    pits = _maprange(nt, _voronoi(nt, o, 90.0), 0.0, 0.12, -1.0, 0.0)
    _bump(nt, b, _math(nt, "ADD", pits, _math(nt, "MULTIPLY", _noise(nt, o, 60.0, 3.0, 0.6), 0.5)), 0.35, 0.002)
    return m


def stoop(name="stoop concrete", base=(0.27, 0.268, 0.258)):
    """Poured stoop and steps: a broom finish across the tread, blotchy cure, a few hairline cracks, darker grime
    where feet go and against the wall, lighter worn arrises are left to the bevels."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 1.6, 5.0, 0.62), 0.3, 0.7, 0.0, 1.0),
               tuple(c * 0.74 for c in base), tuple(c * 1.1 for c in base))
    grime = _maprange(nt, _noise(nt, o, 0.6, 3.0, 0.6), 0.45, 0.68, 0.0, 0.55)
    col = _mix(nt, grime, col, (0.12, 0.118, 0.11))
    wall = _maprange(nt, y, 11.55, 11.98, 0.0, 0.5, smooth=True)
    col = _mix(nt, wall, col, (0.1, 0.1, 0.095))
    warp = _n(nt, "ShaderNodeVectorMath", operation="ADD")
    _link(nt, o, warp.inputs[0])
    wn = _n(nt, "ShaderNodeTexNoise")
    wn.inputs["Scale"].default_value = 2.0
    _link(nt, o, wn.inputs["Vector"])
    sc = _n(nt, "ShaderNodeVectorMath", operation="SCALE")
    sc.inputs["Scale"].default_value = 0.25
    _link(nt, wn.outputs["Color"], sc.inputs[0])
    _link(nt, sc.outputs[0], warp.inputs[1])
    edge_d = _voronoi(nt, warp.outputs[0], 0.9, out="Distance", feature="DISTANCE_TO_EDGE")
    mask = _maprange(nt, _noise(nt, o, 0.8, 3.0, 0.6), 0.5, 0.6, 0.0, 1.0)
    crack = _math(nt, "MULTIPLY", _maprange(nt, edge_d, 0.0, 0.004, 1.0, 0.0), mask)
    col = _mix(nt, _math(nt, "MULTIPLY", crack, 0.85), col, (0.04, 0.04, 0.038))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 9.0, 3.0, 0.6), 0.3, 0.7, 0.74, 0.92), b.inputs["Roughness"])
    broom = _noise(nt, o, 40.0, 3.0, 0.6, mapping=(0.25, 6.0, 6.0))
    pits = _maprange(nt, _voronoi(nt, o, 120.0), 0.0, 0.12, -1.0, 0.0)
    h = _math(nt, "ADD", _math(nt, "ADD", broom, _math(nt, "MULTIPLY", pits, 0.5)), _math(nt, "MULTIPLY", crack, -1.5))
    _bump(nt, b, h, 0.4, 0.0015)
    return m


def painted_wood(name, rgb, rough=(0.55, 0.75), grain=True):
    """Painted trim and door wood: grain shows through the paint as bump, the tone chalks unevenly."""
    m, nt, b = _new(name)
    o = _world(nt)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 3.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0),
               tuple(c * 0.85 for c in rgb), tuple(min(1, c * 1.1) for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 7.0, 3.0, 0.6), 0.3, 0.7, *rough), b.inputs["Roughness"])
    if grain:
        _bump(nt, b, _noise(nt, o, 30.0, 6.0, 0.6, mapping=(1.0, 1.0, 0.08)), 0.18, 0.002)
    return m


def pole_wood(name="pole wood"):
    """Old creosoted pole: dark grey-brown, long checks (cracks) running up the pole."""
    m, nt, b = _new(name)
    o = _world(nt)
    cracks = _maprange(nt, _noise(nt, o, 18.0, 6.0, 0.65, mapping=(1.0, 1.0, 0.05)), 0.62, 0.7, 0.0, 1.0)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 2.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), (0.07, 0.065, 0.058), (0.13, 0.12, 0.105))
    col = _mix(nt, cracks, col, (0.02, 0.02, 0.02))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.88
    _bump(nt, b, _math(nt, "SUBTRACT", 1.0, cracks), 0.6, 0.004)
    return m


# ---------------------------------------------------------------- ground
def ground(name="ground"):
    """Dry high-desert lot: pale dusty dirt, darker patches of dead grass carpet, pebbles, tyre-packed paths."""
    m, nt, b = _new(name)
    o = _world(nt)
    big = _maprange(nt, _noise(nt, o, 0.12, 5.0, 0.6), 0.35, 0.65, 0.0, 1.0)
    mid = _maprange(nt, _noise(nt, o, 0.9, 5.0, 0.6), 0.4, 0.62, 0.0, 1.0)
    col = _mix(nt, big, (0.105, 0.1, 0.09), (0.19, 0.182, 0.162))
    col = _mix(nt, _math(nt, "MULTIPLY", mid, 0.75), col, (0.07, 0.07, 0.064))
    crust = _maprange(nt, _noise(nt, o, 4.0, 4.0, 0.6), 0.35, 0.65, 0.0, 1.0)
    col = _mix(nt, _math(nt, "MULTIPLY", crust, 0.35), col, (0.21, 0.205, 0.19))
    peb = _voronoi(nt, o, 28.0)
    pebm = _maprange(nt, peb, 0.0, 0.18, 1.0, 0.0)
    col = _mix(nt, _math(nt, "MULTIPLY", pebm, 0.35), col, (0.23, 0.225, 0.21))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 3.0, 2.0, 0.6), 0.3, 0.7, 0.86, 0.97), b.inputs["Roughness"])
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", pebm, 0.6), _math(nt, "MULTIPLY", _noise(nt, o, 9.0, 6.0, 0.65), 1.0))
    _bump(nt, b, h, 0.5, 0.01)
    return m


def gravel(name="gravel", base=(0.2, 0.195, 0.182)):
    """Crushed gravel: stones of mixed tone (voronoi cells), dark gaps between, matt."""
    m, nt, b = _new(name)
    o = _world(nt)
    cell = _voronoi(nt, o, 38.0, out="Color")
    cs = _n(nt, "ShaderNodeSeparateColor")
    _link(nt, cell, cs.inputs[0])
    tone = _maprange(nt, cs.outputs[0], 0.0, 1.0, 0.0, 1.0)
    col = _mix(nt, tone, tuple(c * 0.6 for c in base), tuple(c * 1.35 for c in base))
    gap = _maprange(nt, _voronoi(nt, o, 38.0, out="Distance", feature="DISTANCE_TO_EDGE"), 0.0, 0.06, 1.0, 0.0)
    col = _mix(nt, _math(nt, "MULTIPLY", gap, 0.8), col, (0.04, 0.04, 0.038))
    rut = _maprange(nt, _noise(nt, o, 0.5, 3.0, 0.6), 0.5, 0.7, 0.0, 0.4)
    col = _mix(nt, rut, col, (0.14, 0.135, 0.125))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    _bump(nt, b, _math(nt, "SUBTRACT", 1.0, gap), 0.7, 0.012)
    return m


def asphalt(name="asphalt"):
    """Old county road: sun-greyed chip seal with aggregate, a darker worn track in each lane, patched cracks,
    worn white edge lines (no centre line, nothing warm)."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    agg = _voronoi(nt, o, 160.0, out="Color")
    cs = _n(nt, "ShaderNodeSeparateColor")
    _link(nt, agg, cs.inputs[0])
    col = _mix(nt, cs.outputs[0], (0.07, 0.07, 0.07), (0.15, 0.148, 0.142))
    ay = _math(nt, "ABSOLUTE", y)
    track = _math(nt, "MULTIPLY", _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", ay, 1.7)), 0.0, 0.6, 1.0, 0.0, smooth=True), 0.35)
    col = _mix(nt, track, col, (0.05, 0.05, 0.05))
    # sparse hairline cracks: cell edges only where a noise mask lets them through, warped so they wander
    warp = _n(nt, "ShaderNodeVectorMath", operation="ADD")
    _link(nt, o, warp.inputs[0])
    wn = _n(nt, "ShaderNodeTexNoise")
    wn.inputs["Scale"].default_value = 1.3
    _link(nt, o, wn.inputs["Vector"])
    sc = _n(nt, "ShaderNodeVectorMath", operation="SCALE")
    sc.inputs["Scale"].default_value = 0.6
    _link(nt, wn.outputs["Color"], sc.inputs[0])
    _link(nt, sc.outputs[0], warp.inputs[1])
    edge_d = _voronoi(nt, warp.outputs[0], 0.45, out="Distance", feature="DISTANCE_TO_EDGE")
    mask = _maprange(nt, _noise(nt, o, 0.35, 3.0, 0.6), 0.52, 0.62, 0.0, 1.0)
    crack = _math(nt, "MULTIPLY", _maprange(nt, edge_d, 0.0, 0.007, 1.0, 0.0), mask)
    col = _mix(nt, _math(nt, "MULTIPLY", crack, 0.8), col, (0.025, 0.025, 0.025))
    edge = _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", ay, 3.15)), 0.05, 0.065, 1.0, 0.0)
    wear = _maprange(nt, _noise(nt, o, 2.5, 4.0, 0.65, mapping=(0.4, 4.0, 4.0)), 0.4, 0.62, 0.0, 1.0)
    paint = _math(nt, "MULTIPLY", edge, _math(nt, "MULTIPLY", wear, 0.75))
    col = _mix(nt, paint, col, (0.42, 0.43, 0.43))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 5.0, 2.0, 0.6), 0.3, 0.7, 0.72, 0.9), b.inputs["Roughness"])
    _bump(nt, b, _math(nt, "ADD", cs.outputs[0], _math(nt, "SUBTRACT", 0.0, crack)), 0.35, 0.004)
    return m


def blades(name, a, c, translucent=0.15):
    """Dry grass/sage: per-blade tone from the 'tone' attribute, darker at the root, a little translucency."""
    m, nt, b = _new(name)
    at = _n(nt, "ShaderNodeAttribute")
    at.attribute_name = "tone"
    rt = _n(nt, "ShaderNodeAttribute")
    rt.attribute_name = "root"
    col = _mix(nt, at.outputs["Fac"], a, c)
    col = _mix(nt, _maprange(nt, rt.outputs["Fac"], 0.0, 1.0, 0.0, 0.7), col, (0.03, 0.03, 0.028))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.75
    b.inputs["Specular IOR Level"].default_value = 0.3
    b.inputs["Subsurface Weight"].default_value = 0.0
    try:
        b.inputs["Transmission Weight"].default_value = 0.0
    except KeyError:
        pass
    return m


# ---------------------------------------------------------------- glass, lamps
def dusty_glass(name="basement glass"):
    """The basement window: a thin dusty film on old glass. Transparent where clean, a matt dust layer (which the
    glow behind lights up) in blotches and toward the bottom corners, a faint gloss for the night sky."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    film = _maprange(nt, _noise(nt, o, 55.0, 8.0, 0.7), 0.3, 0.7, 0.22, 0.42)
    drips = _maprange(nt, _noise(nt, o, 9.0, 4.0, 0.6, mapping=(14.0, 14.0, 0.6)), 0.55, 0.72, 0.0, -0.18)
    blot = _maprange(nt, _noise(nt, o, 6.0, 4.0, 0.6), 0.45, 0.7, 0.0, 0.12)
    dust = _math(nt, "ADD", _math(nt, "ADD", film, drips), _math(nt, "ADD", blot, _maprange(nt, z, 0.14, 0.26, 0.3, 0.0)))
    dust = _math(nt, "MINIMUM", dust, 0.8)
    tr = _n(nt, "ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.78, 0.8, 0.8, 1)
    df = _n(nt, "ShaderNodeBsdfDiffuse")
    df.inputs["Color"].default_value = (0.42, 0.41, 0.38, 1)
    tl = _n(nt, "ShaderNodeBsdfTranslucent")
    tl.inputs["Color"].default_value = (0.5, 0.48, 0.45, 1)
    dmix = _n(nt, "ShaderNodeMixShader")
    dmix.inputs[0].default_value = 0.8
    _link(nt, df.outputs[0], dmix.inputs[1])
    _link(nt, tl.outputs[0], dmix.inputs[2])
    mx = _n(nt, "ShaderNodeMixShader")
    _link(nt, dust, mx.inputs[0])
    _link(nt, tr.outputs[0], mx.inputs[1])
    _link(nt, dmix.outputs[0], mx.inputs[2])
    gl = _n(nt, "ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.12
    gl.inputs["Color"].default_value = (1, 1, 1, 1)
    fr = _n(nt, "ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.5
    top = _n(nt, "ShaderNodeMixShader")
    _link(nt, fr.outputs[0], top.inputs[0])
    _link(nt, mx.outputs[0], top.inputs[1])
    _link(nt, gl.outputs[0], top.inputs[2])
    _link(nt, top.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def blinds(name="blinds"):
    """Closed horizontal blinds behind a dark window: pale slats with dark gaps."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    g = _lines(nt, z, 0.025, 0.002)
    col = _mix(nt, g, (0.32, 0.32, 0.31), (0.05, 0.05, 0.05))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.7
    return m


def light_bar(name, rgb, strength):
    return emit(name, rgb, strength, sampling="FRONT")


# ---------------------------------------------------------------- the far hills
def hills(name, rgb):
    """Distant hills: matt dark scrub in drifts (the aerial haze is added later by haze_all, like everything else)."""
    m, nt, b = _new(name)
    o = _world(nt)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.01, 6.0, 0.65), 0.35, 0.65, 0.0, 1.0),
               tuple(c * 0.7 for c in rgb), tuple(c * 1.25 for c in rgb))
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.08, 4.0, 0.6), 0.5, 0.7, 0.0, 0.5), col, tuple(c * 0.55 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    return m


def haze_wrap(m, fog_rgb, k, d0=900.0, dd=1600.0):
    """Aerial perspective without a volume: camera rays fade toward the fog colour with distance,
    f = k (1 - exp(-(d - d0) / dd)). Nothing nearer than d0 (the road_far lens to the house) changes, so the house
    stands darker than the hazed foot of the hills behind it; the three ridge layers step 0.37 / 0.61 / 0.82 toward
    the fog from that lens. Light bounces are untouched."""
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    if not out.inputs["Surface"].links:
        return m
    src = out.inputs["Surface"].links[0].from_socket
    lp = _n(nt, "ShaderNodeLightPath")
    d = _math(nt, "MAXIMUM", _math(nt, "SUBTRACT", lp.outputs["Ray Length"], d0), 0.0)
    e = _math(nt, "EXPONENT", _math(nt, "DIVIDE", d, -dd))
    f = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", 1.0, e), k), lp.outputs["Is Camera Ray"])
    em = _n(nt, "ShaderNodeEmission")
    em.inputs["Color"].default_value = (*fog_rgb, 1)
    em.inputs["Strength"].default_value = 1.0
    mx = _n(nt, "ShaderNodeMixShader")
    _link(nt, f, mx.inputs[0])
    _link(nt, src, mx.inputs[1])
    _link(nt, em.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], out.inputs["Surface"])
    return m


FOG = {"night": ((0.066, 0.08, 0.105), 0.95), "afternoon": ((1.42, 1.47, 1.54), 0.86)}
NO_HAZE = ("street lens", "far window", "far lamp", "bar white", "bar blue", "basement glass")


def haze_all(time, mats=None):
    rgb, k = FOG[time]
    for m in (mats if mats is not None else list(M.values())):
        if m.name.split(".")[0] in NO_HAZE or m.get("hazed"):
            continue
        haze_wrap(m, rgb, k)
        m["hazed"] = True


# ---------------------------------------------------------------- sky (the world, rebuilt at render time)
SKY = {
    # clear, cold high-desert night: near black overhead, a faint grey-blue band over the hills, faint stars
    "night": dict(zenith=(0.016, 0.021, 0.038), horizon=(0.075, 0.09, 0.118), glow=(0.105, 0.12, 0.15),
                  stars=1.5),
    # 1 November afternoon: flat bright overcast, a touch lighter low in the sky
    "afternoon": dict(zenith=(1.2, 1.27, 1.36), horizon=(1.7, 1.75, 1.82), glow=(1.75, 1.8, 1.86), stars=0.0),
}


def build_world(world, time):
    s = SKY[time]
    world.use_nodes = True
    nt = world.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_WORLD":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    tc = _n(nt, "ShaderNodeTexCoord")
    nrm = _n(nt, "ShaderNodeVectorMath", operation="NORMALIZE")
    _link(nt, tc.outputs["Generated"], nrm.inputs[0])
    dx, dy, dz = _xyz(nt, nrm.outputs[0])
    hz = _maprange(nt, dz, -0.02, 0.5, 1.0, 0.0, smooth=True)
    col = _mix(nt, hz, s["zenith"], s["horizon"])
    # a faint brighter sky to the north-east (a town far off), low only
    ne = _math(nt, "MULTIPLY", _maprange(nt, _math(nt, "ADD", dx, dy), 0.2, 1.4, 0.0, 1.0, smooth=True),
               _maprange(nt, dz, 0.0, 0.18, 1.0, 0.0, smooth=True))
    col = _mix(nt, _math(nt, "MULTIPLY", ne, 0.8), col, s["glow"])
    cl = _noise(nt, nrm.outputs[0], 3.0, 5.0, 0.6, mapping=(1.0, 1.0, 4.0))
    bg = _n(nt, "ShaderNodeBackground")
    _link(nt, col, bg.inputs["Color"])
    _link(nt, _maprange(nt, cl, 0.3, 0.7, 0.85, 1.15), bg.inputs["Strength"])
    shader = bg.outputs[0]
    if s["stars"]:
        vo = _n(nt, "ShaderNodeTexVoronoi")
        vo.inputs["Scale"].default_value = 260.0
        vo.inputs["Randomness"].default_value = 1.0
        _link(nt, nrm.outputs[0], vo.inputs["Vector"])
        pt = _maprange(nt, vo.outputs["Distance"], 0.0, 0.035, 1.0, 0.0)
        cs = _n(nt, "ShaderNodeSeparateColor")
        _link(nt, vo.outputs["Color"], cs.inputs[0])
        bright = _math(nt, "POWER", cs.outputs[0], 6.0)
        st = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", pt, bright), s["stars"])
        st = _math(nt, "MULTIPLY", st, _maprange(nt, dz, 0.05, 0.3, 0.0, 1.0))
        em = _n(nt, "ShaderNodeBackground")
        em.inputs["Color"].default_value = (0.8, 0.88, 1.0, 1)
        _link(nt, st, em.inputs["Strength"])
        lp = _n(nt, "ShaderNodeLightPath")
        cam_only = _n(nt, "ShaderNodeMixShader")
        _link(nt, lp.outputs["Is Camera Ray"], cam_only.inputs[0])
        blk = _n(nt, "ShaderNodeBackground")
        blk.inputs["Strength"].default_value = 0.0
        _link(nt, blk.outputs[0], cam_only.inputs[1])
        _link(nt, em.outputs[0], cam_only.inputs[2])
        add = _n(nt, "ShaderNodeAddShader")
        _link(nt, shader, add.inputs[0])
        _link(nt, cam_only.outputs[0], add.inputs[1])
        shader = add.outputs[0]
    _link(nt, shader, out.inputs["Surface"])


# ---------------------------------------------------------------- all of them
AMBER = (1.0, 0.42, 0.07)
COLD = (0.78, 0.88, 1.0)


def materials(time):
    M.clear()
    M["siding"] = siding()
    M["siding_far"] = siding("siding far", paint=(0.2, 0.205, 0.205))
    M["trim"] = painted_wood("trim paint", (0.44, 0.45, 0.44))
    M["door"] = painted_wood("door paint", (0.085, 0.092, 0.1), rough=(0.4, 0.6))
    M["roof"] = shingles()
    M["concrete"] = concrete()
    M["step"] = concrete("step concrete", base=(0.3, 0.3, 0.295), lift=10.0)
    M["ground"] = ground()
    M["gravel"] = gravel()
    M["asphalt"] = asphalt()
    M["pole"] = pole_wood()
    M["post_wood"] = pole_wood("post wood")
    M["tpost"] = pbr("t-post steel", (0.06, 0.07, 0.065), rough=(0.45, 0.7), metal=0.7, nscale=20.0, cvar=0.3)
    M["wire"] = pbr("fence wire", (0.32, 0.33, 0.34), rough=(0.35, 0.5), metal=1.0, nscale=30.0)
    M["line"] = pbr("power line", (0.05, 0.05, 0.052), rough=(0.4, 0.5), metal=0.5, nscale=30.0)
    M["insulator"] = pbr("insulator", (0.22, 0.24, 0.25), rough=(0.2, 0.3), nscale=30.0)
    M["galv"] = pbr("galvanised", (0.36, 0.37, 0.38), rough=(0.38, 0.55), metal=1.0, nscale=12.0, cvar=0.15)
    M["dark_metal"] = pbr("dark metal", (0.03, 0.032, 0.035), rough=(0.4, 0.55), metal=0.6, nscale=12.0)
    M["grass"] = blades("dry grass", (0.2, 0.19, 0.16), (0.36, 0.345, 0.3))
    M["sage"] = blades("sage", (0.12, 0.13, 0.115), (0.24, 0.255, 0.23))
    M["pane"] = pbr("dark pane", (0.008, 0.009, 0.011), rough=(0.04, 0.1), nscale=1.5, cvar=0.2, spec=0.9)
    M["blinds"] = blinds()
    M["bglass"] = dusty_glass()
    M["base_dark"] = pbr("basement walls", (0.16, 0.155, 0.145), rough=(0.8, 0.95), nscale=5.0, cvar=0.25, bump=0.3)
    M["joist"] = painted_wood("joist wood", (0.2, 0.18, 0.15), rough=(0.8, 0.9))
    M["interior"] = pbr("interior wall", (0.2, 0.2, 0.195), rough=(0.8, 0.95), nscale=3.0, cvar=0.15)
    M["floor_in"] = painted_wood("interior floor", (0.17, 0.155, 0.135), rough=(0.45, 0.65))
    # vehicles
    M["car_dark"] = pbr("car paint dark", (0.018, 0.02, 0.024), rough=(0.18, 0.26), nscale=2.0, cvar=0.05, coat=1.0)
    M["car_white"] = pbr("car paint white", (0.56, 0.57, 0.58), rough=(0.2, 0.3), nscale=2.0, cvar=0.03, coat=1.0)
    M["car_glass"] = pbr("car glass", (0.006, 0.007, 0.009), rough=(0.02, 0.06), nscale=2.0, spec=1.0)
    M["tyre"] = pbr("tyre", (0.02, 0.02, 0.02), rough=(0.7, 0.85), nscale=20.0, bump=0.2, bscale=200.0)
    M["rim"] = pbr("rim", (0.25, 0.26, 0.27), rough=(0.3, 0.45), metal=1.0, nscale=20.0)
    M["plastic"] = pbr("black trim", (0.015, 0.015, 0.016), rough=(0.5, 0.7), nscale=10.0)
    M["lens_off"] = pbr("lamp lens off", (0.05, 0.05, 0.055), rough=(0.05, 0.1), nscale=5.0, spec=0.9)
    M["plate"] = pbr("blank plate", (0.36, 0.36, 0.35), rough=(0.4, 0.5), nscale=20.0)
    M["bar_white"] = light_bar("bar white", (0.86, 0.92, 1.0), 28.0)
    M["bar_blue"] = light_bar("bar blue", (0.08, 0.28, 1.0), 70.0)
    M["bar_housing"] = pbr("bar housing", (0.02, 0.02, 0.022), rough=(0.3, 0.4), nscale=10.0)
    # lamps
    M["streetlens"] = emit("street lens", COLD, 70.0, sampling="FRONT")
    M["porch_globe"] = pbr("porch globe off", (0.2, 0.21, 0.22), rough=(0.15, 0.25), nscale=10.0, spec=0.7)
    M["far_window"] = emit("far window", (0.62, 0.74, 0.95), 1.2, sampling="NONE")
    M["far_lamp"] = emit("far lamp", COLD, 30.0, sampling="NONE")
    # far
    M["hills"] = hills("hills", (0.035, 0.035, 0.034) if time == "night" else (0.16, 0.155, 0.145))
    M["grass_dark"] = blades("dry grass shade", (0.09, 0.086, 0.074), (0.16, 0.152, 0.13))
    M["mat"] = pbr("door mat", (0.05, 0.047, 0.043), rough=(0.85, 0.95), nscale=30.0, cvar=0.3, bump=0.6, bscale=300.0)
    M["stoop"] = stoop()
    return M
