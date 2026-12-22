"""Materials for the house exterior (Cycles, Principled BSDF). Patterns run in world space, in metres, so repeated
parts never repeat a stain. Node helpers follow the last film's prison_exterior_mats (copied, not imported).

Lap siding (each board its own tone, chalky paint, grime over the bottom 0.3 m and streaks under the windows),
painted trim with scuffs near the bottom and worn paint round the door knob, three-tab shingles (0.143 m courses,
tab-to-tab value change, keyway slots, a dark drip band at the eave), board-formed concrete (board tones, joints,
form-tie plugs, stains, a hairline crack, chipped arrises), the broom-finished stoop, a coir mat, the hall's board
floor, dry tan-grey ground with fine gravel bump and darker patches, coarse shoulder gravel, a two-track rutted
drive, old asphalt (fine aggregate, lighter wheel tracks, a crumbling edge), weathered pole wood, bunchgrass and
sage (per-blade and per-plant tone, a little translucency), metallic clear-coated vehicle paint, tyres, dusty
basement glass (real transmission under a dust film), the amber phone screen, the cold lamp lens, ribbed metal
for the neighbours and the trash can, the hills (with per-layer haze, hills_haze) and aerial haze by ray length
for everything else (haze_wrap), and the world sky, built at render time for TIME=night|afternoon (camera and
glossy rays see the whole sky; diffuse light gets `fill` of it).
"""
import math

import bpy  # noqa: F401

import house_exterior_sky as sky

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


def halo(name, rgb, strength):
    """The dusty air round a lamp: a card (radius 1 in its own XY, turned to the camera by the stage) that only adds
    light, falling off smoothly to nothing at its rim."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    ln = _n(nt, "ShaderNodeVectorMath", operation="LENGTH")
    _link(nt, _n(nt, "ShaderNodeTexCoord").outputs["Object"], ln.inputs[0])
    f = _math(nt, "MAXIMUM", _math(nt, "SUBTRACT", 1.0, ln.outputs["Value"]), 0.0)
    f = _math(nt, "ADD", _math(nt, "MULTIPLY", _math(nt, "POWER", f, 2.6), 0.30), _math(nt, "MULTIPLY", _math(nt, "POWER", f, 14.0), 0.70))
    em, tr, ad = _n(nt, "ShaderNodeEmission"), _n(nt, "ShaderNodeBsdfTransparent"), _n(nt, "ShaderNodeAddShader")
    em.inputs["Color"].default_value = (*rgb, 1.0)
    _link(nt, _math(nt, "MULTIPLY", f, strength), em.inputs["Strength"])
    _link(nt, em.outputs[0], ad.inputs[0])
    _link(nt, tr.outputs[0], ad.inputs[1])
    _link(nt, ad.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    return m


def _wn(nt, a, b, c=0.0):
    """White noise of up to three numbers (sockets or floats): one random value per integer cell."""
    cc = _n(nt, "ShaderNodeCombineXYZ")
    for i, v in enumerate((a, b, c)):
        if isinstance(v, (int, float)):
            cc.inputs[i].default_value = v
        else:
            _link(nt, v, cc.inputs[i])
    w = _n(nt, "ShaderNodeTexWhiteNoise")
    w.noise_dimensions = "3D"
    _link(nt, cc.outputs[0], w.inputs["Vector"])
    return w.outputs["Value"]


def _band(nt, coord, a, b, soft):
    """1 inside [a, b], easing to 0 over `soft` outside."""
    return _math(nt, "MULTIPLY", _maprange(nt, coord, a - soft, a, 0.0, 1.0, smooth=True),
                 _maprange(nt, coord, b, b + soft, 1.0, 0.0, smooth=True))


def _gt(nt, coord, a, soft=0.02):
    return _maprange(nt, coord, a - soft, a + soft, 0.0, 1.0)


def _warped_edges(nt, o, scale, warp_scale, warp, width):
    """Thin wandering crack lines: voronoi cell edges in warped space."""
    vm = _n(nt, "ShaderNodeVectorMath", operation="ADD")
    _link(nt, o, vm.inputs[0])
    wn = _n(nt, "ShaderNodeTexNoise")
    wn.inputs["Scale"].default_value = warp_scale
    _link(nt, o, wn.inputs["Vector"])
    sc = _n(nt, "ShaderNodeVectorMath", operation="SCALE")
    sc.inputs["Scale"].default_value = warp
    _link(nt, wn.outputs["Color"], sc.inputs[0])
    _link(nt, sc.outputs[0], vm.inputs[1])
    ed = _voronoi(nt, vm.outputs[0], scale, out="Distance", feature="DISTANCE_TO_EDGE")
    return _maprange(nt, ed, 0.0, width, 1.0, 0.0)


# ---------------------------------------------------------------- house
def siding(name="siding", paint=(0.72, 0.52, 0.19), lap=0.2, windows=None):
    """Painted lap siding, pale yellow gone chalky: a sawtooth lap and a dark shadow line every course, board-to-board
    tone (each course is butted every 3.66 m, staggered), sun-bleached cream drifts and deeper ochre where the paint
    held, flakes gone to bare grey-brown wood low down and at the butts, rust weeping from a few nails, a red-brown
    dust band over the bottom 0.3 m, green-grey streaks under each window sill. `windows`: [(axis, a, b, sill_z, side)]
    for the streaks."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    u = _math(nt, "ADD", x, y)
    course = _math(nt, "FLOOR", _math(nt, "DIVIDE", z, lap))
    board = _math(nt, "FLOOR", _math(nt, "ADD", _math(nt, "DIVIDE", u, 3.66), _math(nt, "MULTIPLY", course, 0.37)))
    bv = _maprange(nt, _wn(nt, course, board, 3.0), 0.0, 1.0, 0.86, 1.10)
    saw = _math(nt, "FRACT", _math(nt, "DIVIDE", z, lap))
    groove = _lines(nt, z, lap, 0.006)
    r, g, bl = paint
    deep = (r * 0.86, g * 0.76, bl * 0.58)
    pale = (min(1.0, r * 1.06), min(1.0, g * 1.18), min(1.0, bl * 1.75))
    base = _mix(nt, _maprange(nt, _noise(nt, o, 0.55, 5.0, 0.62), 0.32, 0.68, 0.0, 1.0), deep, paint)
    base = _mix(nt, _maprange(nt, _noise(nt, o, 1.7, 5.0, 0.65), 0.44, 0.70, 0.0, 0.7), base, pale)
    base = _mix(nt, 1.0, base, bv, blend="MULTIPLY")
    warm = _maprange(nt, _wn(nt, course, board, 8.0), 0.55, 1.0, 0.0, 0.35)
    base = _mix(nt, warm, base, (r * 0.95, g * 0.80, bl * 0.75))
    chalk = _maprange(nt, _noise(nt, o, 22.0, 4.0, 0.65), 0.5, 0.78, 0.0, 0.25)
    base = _mix(nt, chalk, base, pale)
    streak = _maprange(nt, _noise(nt, o, 3.0, 3.0, 0.6, mapping=(9.0, 9.0, 0.35)), 0.55, 0.75, 0.0, 0.42)
    col = _mix(nt, streak, base, (r * 0.62, g * 0.58, bl * 0.62))
    if windows:
        acc = None
        drip = _maprange(nt, _noise(nt, o, 4.0, 3.0, 0.6, mapping=(16.0, 16.0, 0.5)), 0.35, 0.7, 0.45, 1.0)
        for axis, a, bb, sill, side in windows:
            along = x if axis == "x" else y
            lat = _band(nt, along, a + 0.02, bb - 0.02, 0.1)
            fall = _math(nt, "MULTIPLY", _maprange(nt, z, sill - 0.75, sill - 0.04, 0.0, 1.0, smooth=True),
                         _maprange(nt, z, sill - 0.04, sill, 1.0, 0.0))
            face = (_maprange(nt, y, 12.25, 12.2, 0.0, 1.0) if side == "front" else
                    _maprange(nt, x, -5.75, -5.8, 0.0, 1.0) if side == "left" else _maprange(nt, x, 5.75, 5.8, 0.0, 1.0))
            mk = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", lat, fall), face)
            acc = mk if acc is None else _math(nt, "MAXIMUM", acc, mk)
        col = _mix(nt, _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", acc, drip), 0.6), col, (0.22, 0.20, 0.10))
    # nails: a rust weep under a few of them, every 0.41 m along the course
    nu = _math(nt, "FRACT", _math(nt, "DIVIDE", u, 0.41))
    ncell = _math(nt, "FLOOR", _math(nt, "DIVIDE", u, 0.41))
    weep = _math(nt, "MULTIPLY", _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", nu, 0.5)), 0.0, 0.02, 1.0, 0.0),
                 _maprange(nt, saw, 0.05, 0.42, 0.35, 1.0))
    weep = _math(nt, "MULTIPLY", weep, _maprange(nt, saw, 0.42, 0.45, 1.0, 0.0))
    weep = _math(nt, "MULTIPLY", weep, _maprange(nt, _wn(nt, ncell, course, 6.0), 0.72, 0.95, 0.0, 0.8))
    col = _mix(nt, weep, col, (0.26, 0.085, 0.028))
    # flaked paint: bare weathered wood low on the wall and along the butt edges
    flake_n = _noise(nt, o, 7.0, 7.0, 0.72, mapping=(0.7, 0.7, 2.6))
    low = _maprange(nt, z, 1.0, 2.4, 0.06, 0.0, smooth=True)
    edge = _maprange(nt, saw, 0.0, 0.18, 0.035, 0.0)
    flake = _maprange(nt, _math(nt, "ADD", flake_n, _math(nt, "ADD", low, edge)), 0.655, 0.675, 0.0, 1.0)
    wood = _mix(nt, _maprange(nt, _noise(nt, o, 14.0, 5.0, 0.7, mapping=(0.12, 0.12, 5.0)), 0.35, 0.65, 0.0, 1.0),
                (0.17, 0.115, 0.075), (0.36, 0.27, 0.19))
    col = _mix(nt, flake, col, wood)
    foot = _maprange(nt, _math(nt, "ADD", z, _math(nt, "MULTIPLY", _noise(nt, o, 6.0, 3.0, 0.6), 0.10)),
                     0.88, 1.30, 0.62, 0.0, smooth=True)
    col = _mix(nt, foot, col, (0.27, 0.155, 0.085))
    col = _mix(nt, _math(nt, "MULTIPLY", groove, 0.8), col, (0.07, 0.042, 0.025))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _math(nt, "ADD", _noise(nt, o, 6.0, 3.0, 0.6), _math(nt, "MULTIPLY", chalk, 0.8)),
                        0.3, 0.9, 0.62, 0.9), b.inputs["Roughness"])
    h = _math(nt, "ADD", saw, _math(nt, "MULTIPLY", _noise(nt, o, 140.0, 3.0, 0.6), 0.05))
    h = _math(nt, "SUBTRACT", h, _math(nt, "MULTIPLY", flake, 0.10))
    _bump(nt, b, h, 0.6, 0.012)
    return m


def shingles(name="shingles", pitch_sin=0.309, eave_z=3.0):
    """Three-tab asphalt shingles: 0.143 m courses along the slope, each course a sawtooth so its butt edge throws a
    shadow line, 0.333 m tabs offset by half a tab with a keyway slot, 5-10 % value change tab to tab, granule
    grain, lichen-dark patches, a lighter weathered drift and a dark drip band at the eave."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    along = _math(nt, "DIVIDE", z, pitch_sin)
    row = _math(nt, "FLOOR", _math(nt, "DIVIDE", along, 0.143))
    rf = _math(nt, "FRACT", _math(nt, "DIVIDE", along, 0.143))
    shift = _math(nt, "MULTIPLY", _math(nt, "MODULO", row, 2.0), 0.5)
    tu = _math(nt, "ADD", _math(nt, "DIVIDE", x, 0.333), shift)
    tab = _math(nt, "FLOOR", tu)
    tf = _math(nt, "FRACT", tu)
    tv = _maprange(nt, _wn(nt, tab, row, 5.0), 0.0, 1.0, 0.88, 1.1)
    slot = _math(nt, "MULTIPLY", _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", tf, 0.5)), 0.47, 0.485, 0.0, 1.0),
                 _maprange(nt, rf, 0.62, 0.58, 0.0, 1.0))
    # weathered red-brown shingles: each tab its own bake, from umber to brick to a plum grey
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.7, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), (0.15, 0.072, 0.050), (0.25, 0.125, 0.082))
    col = _mix(nt, _maprange(nt, _wn(nt, tab, row, 11.0), 0.62, 0.70, 0.0, 0.7), col, (0.135, 0.095, 0.105))
    col = _mix(nt, _maprange(nt, _wn(nt, tab, row, 17.0), 0.80, 0.86, 0.0, 0.6), col, (0.33, 0.19, 0.12))
    col = _mix(nt, 1.0, col, tv, blend="MULTIPLY")
    patch = _maprange(nt, _noise(nt, o, 0.7, 4.0, 0.6), 0.48, 0.7, 0.0, 0.5)
    col = _mix(nt, patch, col, (0.085, 0.080, 0.038))
    worn = _maprange(nt, _noise(nt, o, 1.6, 3.0, 0.6), 0.55, 0.75, 0.0, 0.4)
    col = _mix(nt, worn, col, (0.36, 0.24, 0.16))
    butt = _maprange(nt, rf, 0.0, 0.07, 1.0, 0.0)
    col = _mix(nt, _math(nt, "MAXIMUM", _math(nt, "MULTIPLY", butt, 0.55), slot), col, (0.035, 0.020, 0.018))
    drip = _math(nt, "MULTIPLY", _maprange(nt, z, eave_z + 0.32, eave_z + 0.02, 0.0, 1.0, smooth=True),
                 _maprange(nt, _noise(nt, o, 5.0, 3.0, 0.6, mapping=(14.0, 14.0, 1.0)), 0.3, 0.6, 0.5, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", drip, 0.7), col, (0.055, 0.045, 0.026))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 30.0, 2.0, 0.6), 0.3, 0.7, 0.8, 0.95), b.inputs["Roughness"])
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", rf, 0.8), _math(nt, "MULTIPLY", _noise(nt, o, 260.0, 2.0, 0.6), 0.25))
    h = _math(nt, "SUBTRACT", h, _math(nt, "MULTIPLY", slot, 0.5))
    _bump(nt, b, h, 0.7, 0.01)
    return m


def concrete(name="concrete", base=(0.34, 0.265, 0.175), board=0.2, top=0.75, ties=True, coat=None):
    """Board-formed cast concrete: horizontal board impressions (each board its own tone, a thin joint between,
    grain pressed in along it), form-tie plugs on a 0.6 x 0.4 m grid, water stains running down from the top,
    a sparse hairline crack, a dark splash band at the ground, fine pitting. Ochre-grey with green-grey blooms;
    `coat`: an old coat of paint over it, thinned to the grain and flaked off in maps."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    u = _math(nt, "ADD", x, y)
    brd = _math(nt, "FLOOR", _math(nt, "DIVIDE", z, board))
    bt = _maprange(nt, _wn(nt, brd, 3.7, 1.0), 0.0, 1.0, 0.88, 1.08)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 2.2, 5.0, 0.62), 0.3, 0.7, 0.0, 1.0),
               tuple(c * 0.74 for c in base), tuple(c * 1.15 for c in base))
    col = _mix(nt, _maprange(nt, _noise(nt, o, 1.3, 4.0, 0.6), 0.46, 0.68, 0.0, 0.55), col, (0.20, 0.215, 0.145))
    flake = None
    if coat is not None:
        cr, cg, cb = coat
        cc = _mix(nt, _maprange(nt, _noise(nt, o, 1.9, 5.0, 0.65), 0.32, 0.68, 0.0, 1.0), (cr * 0.72, cg * 0.76, cb * 0.80),
                  (cr * 1.35, cg * 1.22, cb * 1.15))
        fn = _math(nt, "ADD", _math(nt, "MULTIPLY", _noise(nt, o, 2.6, 7.0, 0.68), 0.75),
                   _math(nt, "MULTIPLY", _noise(nt, o, 17.0, 5.0, 0.7), 0.25))
        fn = _math(nt, "ADD", fn, _maprange(nt, z, 0.05, 0.5, 0.085, 0.0, smooth=True))
        flake = _maprange(nt, fn, 0.525, 0.540, 1.0, 0.0)                       # 1 where the paint still holds
        halo = _math(nt, "MULTIPLY", _maprange(nt, fn, 0.49, 0.525, 0.0, 1.0), flake)
        cc = _mix(nt, _math(nt, "MULTIPLY", halo, 0.45), cc, (0.44, 0.42, 0.32))
        col = _mix(nt, _math(nt, "MULTIPLY", flake, 0.94), col, cc)
    col = _mix(nt, 1.0, col, bt, blend="MULTIPLY")
    joint = _lines(nt, z, board, 0.003)
    col = _mix(nt, _math(nt, "MULTIPLY", joint, 0.55), col, tuple(c * 0.5 for c in base))
    grain = _noise(nt, o, 18.0, 5.0, 0.7, mapping=(0.12, 0.12, 4.0))
    col = _mix(nt, _maprange(nt, grain, 0.55, 0.7, 0.0, 0.18), col, tuple(c * 0.75 for c in base))
    tie = None
    if ties:
        du = _math(nt, "MULTIPLY", _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _math(nt, "FRACT", _math(nt, "DIVIDE", u, 0.6)), 0.5)), 0.6)
        dz = _math(nt, "MULTIPLY", _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _math(nt, "FRACT", _math(nt, "DIVIDE", _math(nt, "SUBTRACT", z, 0.12), 0.4)), 0.5)), 0.4)
        d = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", du, du), _math(nt, "MULTIPLY", dz, dz)))
        tie = _math(nt, "MULTIPLY", _maprange(nt, d, 0.008, 0.012, 1.0, 0.0), _maprange(nt, z, -0.05, 0.0, 0.0, 1.0))
        col = _mix(nt, _math(nt, "MULTIPLY", tie, 0.8), col, (0.095, 0.045, 0.025))
        ring = _math(nt, "MULTIPLY", _maprange(nt, d, 0.012, 0.03, 1.0, 0.0), 0.25)
        col = _mix(nt, ring, col, tuple(c * 0.7 for c in base))
    stain = _math(nt, "MULTIPLY", _maprange(nt, _noise(nt, o, 3.0, 4.0, 0.6, mapping=(12.0, 12.0, 0.45)), 0.5, 0.72, 0.0, 0.6),
                  _maprange(nt, z, top - 0.55, top - 0.03, 0.0, 1.0, smooth=True))
    col = _mix(nt, stain, col, (0.135, 0.095, 0.052))
    crack = _math(nt, "MULTIPLY", _warped_edges(nt, o, 1.1, 1.6, 0.35, 0.0035),
                  _maprange(nt, _noise(nt, o, 0.9, 3.0, 0.6), 0.55, 0.62, 0.0, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", crack, 0.9), col, (0.042, 0.028, 0.020))
    splash = _maprange(nt, _math(nt, "ADD", z, _math(nt, "MULTIPLY", _noise(nt, o, 5.0, 3.0, 0.6), 0.12)),
                       0.02, 0.3, 0.7, 0.0, smooth=True)
    col = _mix(nt, splash, col, (0.22, 0.118, 0.062))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 8.0, 3.0, 0.6), 0.3, 0.7, 0.74, 0.93), b.inputs["Roughness"])
    pits = _maprange(nt, _voronoi(nt, o, 90.0), 0.0, 0.12, -1.0, 0.0)
    h = _math(nt, "ADD", pits, _math(nt, "MULTIPLY", _noise(nt, o, 60.0, 3.0, 0.6), 0.5))
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", grain, 0.8))
    h = _math(nt, "SUBTRACT", h, _math(nt, "ADD", _math(nt, "MULTIPLY", joint, 0.8), _math(nt, "MULTIPLY", crack, 1.5)))
    if tie is not None:
        h = _math(nt, "SUBTRACT", h, _math(nt, "MULTIPLY", tie, 1.2))
    if flake is not None:
        h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", flake, 0.7))
    _bump(nt, b, h, 0.4, 0.0025)
    return m


def stoop(name="stoop concrete", base=(0.36, 0.285, 0.195), top=0.73):
    """Poured stoop and steps: a broom finish across the tread, blotchy cure, hairline cracks, grime where feet go
    and against the wall, a dark weathered band and lighter chipped arris where the deck meets the step."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 1.6, 5.0, 0.62), 0.3, 0.7, 0.0, 1.0),
               tuple(c * 0.7 for c in base), tuple(c * 1.1 for c in base))
    grime = _maprange(nt, _noise(nt, o, 0.6, 3.0, 0.6), 0.42, 0.68, 0.0, 0.6)
    col = _mix(nt, grime, col, (0.17, 0.150, 0.095))
    path = _math(nt, "MULTIPLY", _band(nt, x, -2.3, -1.7, 0.35), _maprange(nt, z, top - 0.03, top, 0.0, 0.35))
    col = _mix(nt, path, col, (0.22, 0.13, 0.075))
    wall = _maprange(nt, y, 11.55, 11.98, 0.0, 0.55, smooth=True)
    col = _mix(nt, wall, col, (0.13, 0.092, 0.055))
    crack = _math(nt, "MULTIPLY", _warped_edges(nt, o, 0.9, 2.0, 0.25, 0.004),
                  _maprange(nt, _noise(nt, o, 0.8, 3.0, 0.6), 0.48, 0.58, 0.0, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", crack, 0.9), col, (0.045, 0.030, 0.022))
    # the nosing: the last few cm of every tread and riser top are chipped lighter, with a dark weathered line
    # just behind it (dirt in the joint where the deck meets the step)
    nose = _math(nt, "MAXIMUM", _band(nt, y, 10.69, 10.78, 0.02), _math(nt, "MAXIMUM", _band(nt, y, 10.39, 10.47, 0.02), _band(nt, y, 10.09, 10.17, 0.02)))
    zedge = _math(nt, "MAXIMUM", _band(nt, z, 0.69, top + 0.01, 0.01),
                  _math(nt, "MAXIMUM", _band(nt, z, 0.44, 0.49, 0.01), _band(nt, z, 0.19, 0.24, 0.01)))
    nose = _math(nt, "MULTIPLY", nose, zedge)
    chip = _math(nt, "MULTIPLY", nose, _maprange(nt, _noise(nt, o, 14.0, 4.0, 0.7), 0.55, 0.7, 0.0, 0.7))
    col = _mix(nt, chip, col, (0.50, 0.42, 0.31))
    seam = _math(nt, "MULTIPLY", _band(nt, y, 10.78, 10.83, 0.015), 0.6)
    col = _mix(nt, seam, col, (0.075, 0.048, 0.030))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 9.0, 3.0, 0.6), 0.3, 0.7, 0.74, 0.93), b.inputs["Roughness"])
    broom = _noise(nt, o, 40.0, 3.0, 0.6, mapping=(0.25, 6.0, 6.0))
    pits = _maprange(nt, _voronoi(nt, o, 120.0), 0.0, 0.12, -1.0, 0.0)
    h = _math(nt, "ADD", _math(nt, "ADD", _math(nt, "MULTIPLY", broom, 1.4), _math(nt, "MULTIPLY", pits, 0.5)),
              _math(nt, "MULTIPLY", crack, -1.5))
    h = _math(nt, "SUBTRACT", h, _math(nt, "MULTIPLY", chip, 1.2))
    _bump(nt, b, h, 0.55, 0.002)
    return m


def painted_wood(name, rgb, rough=(0.55, 0.75), grain=True, scuff_z=None, wear_at=None):
    """Painted trim and door wood: grain shows through the paint as bump, the tone chalks unevenly. scuff_z: a band
    of dark scuffs and grime up to that height (porch posts); wear_at (ox, oz, r): a rubbed patch round a point in
    object space (the door round its knob), paint worn grey-light and grimy at the rim."""
    m, nt, b = _new(name)
    o = _world(nt)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 3.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0),
               tuple(c * k for c, k in zip(rgb, (0.82, 0.76, 0.70))), tuple(min(1, c * 1.1) for c in rgb))
    chalk = _maprange(nt, _noise(nt, o, 30.0, 4.0, 0.65), 0.55, 0.8, 0.0, 0.2)
    col = _mix(nt, chalk, col, tuple(min(1, c * 1.25 + 0.02) for c in rgb))
    dirt = _maprange(nt, _noise(nt, o, 5.0, 6.0, 0.7, mapping=(3.0, 3.0, 0.6)), 0.54, 0.74, 0.0, 0.45)
    col = _mix(nt, dirt, col, tuple(c * k for c, k in zip(rgb, (0.60, 0.50, 0.42))))
    rough_s = _maprange(nt, _noise(nt, o, 7.0, 3.0, 0.6), 0.3, 0.7, *rough)
    if scuff_z is not None:
        x, y, z = _xyz(nt, o)
        band = _maprange(nt, z, scuff_z, scuff_z - 0.3, 0.0, 1.0, smooth=True)
        sc = _math(nt, "MULTIPLY", band, _maprange(nt, _noise(nt, o, 9.0, 5.0, 0.7), 0.45, 0.65, 0.15, 0.85))
        col = _mix(nt, sc, col, tuple(c * 0.45 for c in rgb))
    if wear_at is not None:
        tc = _n(nt, "ShaderNodeTexCoord")
        ox, oy, oz = _xyz(nt, tc.outputs["Object"])
        dx = _math(nt, "SUBTRACT", ox, wear_at[0])
        dz = _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", oz, wear_at[1]), 0.7)
        d = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", dx, dx), _math(nt, "MULTIPLY", dz, dz)))
        nz = _noise(nt, tc.outputs["Object"], 18.0, 4.0, 0.7)
        rub = _math(nt, "MULTIPLY", _maprange(nt, d, wear_at[2], wear_at[2] * 0.35, 0.0, 1.0, smooth=True),
                    _maprange(nt, nz, 0.35, 0.6, 0.2, 1.0))
        col = _mix(nt, _math(nt, "MULTIPLY", rub, 0.75), col, (0.40, 0.235, 0.15))
        rim = _math(nt, "MULTIPLY", _band(nt, d, wear_at[2] * 0.7, wear_at[2] * 1.3, wear_at[2] * 0.3), 0.35)
        col = _mix(nt, rim, col, tuple(c * 0.6 for c in rgb))
        rough_s = _math(nt, "ADD", rough_s, _math(nt, "MULTIPLY", rub, 0.2))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, rough_s, b.inputs["Roughness"])
    if grain:
        _bump(nt, b, _noise(nt, o, 30.0, 6.0, 0.6, mapping=(1.0, 1.0, 0.08)), 0.22, 0.002)
    return m


def pole_wood(name="pole wood"):
    """Old creosoted pole: dark grey-brown, long checks (cracks) running up the pole."""
    m, nt, b = _new(name)
    o = _world(nt)
    cracks = _maprange(nt, _noise(nt, o, 18.0, 6.0, 0.65, mapping=(1.0, 1.0, 0.05)), 0.62, 0.7, 0.0, 1.0)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 2.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), (0.10, 0.060, 0.038), (0.25, 0.170, 0.110))
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.8, 3.0, 0.6), 0.5, 0.7, 0.0, 0.6), col, (0.23, 0.205, 0.180))
    col = _mix(nt, cracks, col, (0.030, 0.018, 0.013))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.88
    _bump(nt, b, _math(nt, "SUBTRACT", 1.0, cracks), 0.6, 0.004)
    return m


def hall_floor(name="hall floor"):
    """Worn wood strip floor: 0.08 m boards along the hall (Y), staggered butt joints, grain, a duller worn path."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    strip = _math(nt, "FLOOR", _math(nt, "DIVIDE", x, 0.08))
    sf = _math(nt, "FRACT", _math(nt, "DIVIDE", x, 0.08))
    piece = _math(nt, "FLOOR", _math(nt, "ADD", _math(nt, "DIVIDE", y, 1.2), _wn(nt, strip, 9.0, 2.0)))
    tone = _maprange(nt, _wn(nt, strip, piece, 4.0), 0.0, 1.0, 0.8, 1.15)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 9.0, 5.0, 0.6, mapping=(6.0, 0.25, 1.0)), 0.3, 0.7, 0.0, 1.0),
               (0.22, 0.105, 0.042), (0.42, 0.225, 0.095))
    col = _mix(nt, 1.0, col, tone, blend="MULTIPLY")
    gap = _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", sf, 0.5)), 0.46, 0.49, 0.0, 1.0)
    col = _mix(nt, _math(nt, "MULTIPLY", gap, 0.85), col, (0.030, 0.015, 0.008))
    worn = _math(nt, "MULTIPLY", _band(nt, x, -2.2, -1.8, 0.2), 0.3)
    col = _mix(nt, worn, col, (0.36, 0.25, 0.15))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 3.0, 3.0, 0.6), 0.3, 0.7, 0.45, 0.7), b.inputs["Roughness"])
    _bump(nt, b, _math(nt, "SUBTRACT", 1.0, gap), 0.4, 0.002)
    return m


def coir(name="door mat"):
    """A coir door mat: dense ribs across it, a darker bound border, fibre fuzz."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    rib = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _math(nt, "FRACT", _math(nt, "DIVIDE", x, 0.012)), 0.5))
    fib = _noise(nt, o, 160.0, 6.0, 0.75, mapping=(1.0, 0.2, 1.0))
    col = _mix(nt, _maprange(nt, fib, 0.3, 0.7, 0.0, 1.0), (0.12, 0.062, 0.025), (0.27, 0.155, 0.062))
    tc = _n(nt, "ShaderNodeTexCoord")
    gx, gy, gz = _xyz(nt, tc.outputs["Generated"])
    edge = _math(nt, "MAXIMUM", _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", gx, 0.5)), 0.43, 0.46, 0.0, 1.0),
                 _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", gy, 0.5)), 0.38, 0.42, 0.0, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", edge, 0.7), col, (0.045, 0.030, 0.024))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    _bump(nt, b, _math(nt, "ADD", _math(nt, "MULTIPLY", rib, 1.0), _math(nt, "MULTIPLY", fib, 0.6)), 0.7, 0.003)
    return m


# ---------------------------------------------------------------- ground
def ground(name="ground", tint=(0.40, 0.235, 0.125)):
    """Dry high-desert lot: red-brown and ochre dirt, darker patches (dead grass mats, old damp), lighter crust, a
    scatter of pebbles of mixed tone, fine gravel grain (voronoi ~200 per metre) as bump."""
    m, nt, b = _new(name)
    o = _world(nt)
    big = _maprange(nt, _noise(nt, o, 0.06, 4.0, 0.6), 0.35, 0.65, 0.0, 1.0)
    mid = _maprange(nt, _noise(nt, o, 0.45, 5.0, 0.6), 0.42, 0.66, 0.0, 1.0)
    col = _mix(nt, big, (0.27, 0.135, 0.072), tint)
    col = _mix(nt, _math(nt, "MULTIPLY", mid, 0.75), col, (0.155, 0.085, 0.050))
    crust = _maprange(nt, _noise(nt, o, 3.5, 4.0, 0.6), 0.42, 0.68, 0.0, 1.0)
    col = _mix(nt, _math(nt, "MULTIPLY", crust, 0.4), col, (0.50, 0.335, 0.190))
    cell = _voronoi(nt, o, 45.0, out="Color")
    cs = _n(nt, "ShaderNodeSeparateColor")
    _link(nt, cell, cs.inputs[0])
    peb = _math(nt, "MULTIPLY", _maprange(nt, _voronoi(nt, o, 45.0), 0.0, 0.3, 1.0, 0.0),
                _maprange(nt, cs.outputs[0], 0.55, 0.6, 0.0, 1.0))
    pc = _mix(nt, cs.outputs[1], (0.155, 0.095, 0.075), (0.52, 0.40, 0.28))
    pc = _mix(nt, _maprange(nt, cs.outputs[2], 0.70, 0.75, 0.0, 0.8), pc, (0.20, 0.215, 0.235))
    col = _mix(nt, _math(nt, "MULTIPLY", peb, 0.85), col, pc)
    fine = _maprange(nt, _voronoi(nt, o, 200.0), 0.0, 0.5, 1.0, 0.0)
    col = _mix(nt, _maprange(nt, fine, 0.6, 1.0, 0.0, 0.12), col, (0.085, 0.048, 0.030))
    mats = _maprange(nt, _noise(nt, o, 0.9, 6.0, 0.68), 0.45, 0.62, 0.0, 0.75)
    straw = _maprange(nt, _noise(nt, o, 7.0, 4.0, 0.7, mapping=(1.0, 3.0, 1.0)), 0.4, 0.7, 0.0, 1.0)
    col = _mix(nt, mats, col, _mix(nt, straw, (0.20, 0.135, 0.050), (0.50, 0.345, 0.135)))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _noise(nt, o, 3.0, 2.0, 0.6), 0.3, 0.7, 0.9, 1.0), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.3
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", peb, 0.9), _math(nt, "MULTIPLY", fine, 0.3))
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", _noise(nt, o, 9.0, 6.0, 0.65), 0.6))
    _bump(nt, b, h, 0.5, 0.01)
    return m


def gravel(name="gravel", base=(0.32, 0.185, 0.115), scale=28.0):
    """Crushed gravel shoulder: coarse stones of mixed tone (voronoi cells) with dark gaps, finer grit between,
    the edge nearest the road darker with road grime; matt."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    cell = _voronoi(nt, o, scale, out="Color")
    cs = _n(nt, "ShaderNodeSeparateColor")
    _link(nt, cell, cs.inputs[0])
    # red-brown cinder: brick, tan and a few slate-blue stones
    col = _mix(nt, cs.outputs[0], tuple(c * 0.55 for c in base), tuple(c * 1.45 for c in base))
    col = _mix(nt, _maprange(nt, cs.outputs[1], 0.66, 0.70, 0.0, 0.85), col, (0.50, 0.355, 0.215))
    col = _mix(nt, _maprange(nt, cs.outputs[2], 0.80, 0.84, 0.0, 0.85), col, (0.170, 0.190, 0.225))
    gap = _maprange(nt, _voronoi(nt, o, scale, out="Distance", feature="DISTANCE_TO_EDGE"), 0.0, 0.07, 1.0, 0.0)
    col = _mix(nt, _math(nt, "MULTIPLY", gap, 0.85), col, (0.055, 0.030, 0.022))
    grit = _voronoi(nt, o, scale * 3.2, out="Color")
    gs = _n(nt, "ShaderNodeSeparateColor")
    _link(nt, grit, gs.inputs[0])
    col = _mix(nt, _maprange(nt, gs.outputs[0], 0.0, 1.0, 0.0, 0.3), col, (0.42, 0.29, 0.19))
    dirt = _maprange(nt, _noise(nt, o, 0.5, 3.0, 0.6), 0.5, 0.72, 0.0, 0.5)
    col = _mix(nt, dirt, col, (0.34, 0.190, 0.105))
    road = _maprange(nt, _math(nt, "ABSOLUTE", y), 3.4, 4.1, 0.45, 0.0, smooth=True)
    col = _mix(nt, road, col, (0.080, 0.068, 0.070))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    _bump(nt, b, _math(nt, "ADD", _math(nt, "SUBTRACT", 1.0, gap), _math(nt, "MULTIPLY", gs.outputs[0], 0.3)), 0.8, 0.014)
    return m


def drive(name="drive", cx=9.2, track=0.82):
    """The dirt drive: compacted dirt with gravel worked in, two darker smooth tyre ruts (centre +-0.82 m) and a
    lighter crown with sparse grit between them."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    d = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", x, cx)), track))
    dn = _math(nt, "ADD", d, _math(nt, "MULTIPLY", _noise(nt, o, 2.5, 3.0, 0.6), 0.08))
    rut = _maprange(nt, dn, 0.13, 0.32, 1.0, 0.0, smooth=True)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.8, 4.0, 0.6), 0.35, 0.65, 0.0, 1.0), (0.29, 0.155, 0.088), (0.43, 0.265, 0.155))
    cell = _voronoi(nt, o, 40.0, out="Color")
    cs = _n(nt, "ShaderNodeSeparateColor")
    _link(nt, cell, cs.inputs[0])
    peb = _math(nt, "MULTIPLY", _maprange(nt, _voronoi(nt, o, 40.0), 0.0, 0.32, 1.0, 0.0),
                _maprange(nt, cs.outputs[0], 0.4, 0.45, 0.0, 1.0))
    peb = _math(nt, "MULTIPLY", peb, _maprange(nt, rut, 0.0, 1.0, 1.0, 0.25))
    col = _mix(nt, _math(nt, "MULTIPLY", peb, 0.8), col, _mix(nt, cs.outputs[1], (0.17, 0.095, 0.070), (0.50, 0.375, 0.255)))
    col = _mix(nt, _math(nt, "MULTIPLY", rut, 0.65), col, (0.165, 0.088, 0.052))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, rut, 0.0, 1.0, 0.93, 0.78), b.inputs["Roughness"])
    h = _math(nt, "SUBTRACT", _math(nt, "MULTIPLY", peb, 0.8), _math(nt, "MULTIPLY", rut, 1.0))
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", _noise(nt, o, 12.0, 5.0, 0.6), 0.35))
    _bump(nt, b, h, 0.6, 0.012)
    return m


def asphalt(name="asphalt"):
    """Old county road: dark grey chip seal, fine aggregate with a few lighter chips, roughness 0.75-0.9, a lighter
    polished band in each wheel track, wandering hairline cracks, a worn white fog line, and a crumbled edge where
    the seal breaks up into the gravel (no centre line, nothing warm)."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    ay = _math(nt, "ABSOLUTE", y)
    agg = _voronoi(nt, o, 300.0, out="Color")
    cs = _n(nt, "ShaderNodeSeparateColor")
    _link(nt, agg, cs.inputs[0])
    col = _mix(nt, cs.outputs[0], (0.030, 0.037, 0.050), (0.078, 0.090, 0.112))
    chips = _voronoi(nt, o, 90.0, out="Color")
    cs2 = _n(nt, "ShaderNodeSeparateColor")
    _link(nt, chips, cs2.inputs[0])
    chip = _math(nt, "MULTIPLY", _maprange(nt, cs2.outputs[0], 0.86, 0.9, 0.0, 1.0),
                 _maprange(nt, _voronoi(nt, o, 90.0), 0.0, 0.25, 1.0, 0.0))
    col = _mix(nt, _math(nt, "MULTIPLY", chip, 0.7), col, (0.26, 0.205, 0.150))
    patch = _maprange(nt, _noise(nt, o, 0.25, 4.0, 0.6), 0.4, 0.65, 0.0, 0.5)
    col = _mix(nt, patch, col, (0.026, 0.032, 0.046))
    tracks = _math(nt, "MAXIMUM", _band(nt, ay, 0.68, 1.02, 0.25), _band(nt, ay, 2.38, 2.72, 0.25))
    tracks = _math(nt, "MULTIPLY", tracks, _maprange(nt, _noise(nt, o, 1.2, 3.0, 0.6, mapping=(0.3, 3.0, 3.0)), 0.3, 0.7, 0.25, 0.55))
    col = _mix(nt, tracks, col, (0.120, 0.128, 0.145))
    crack = _math(nt, "MULTIPLY", _warped_edges(nt, o, 0.45, 1.3, 0.6, 0.007),
                  _maprange(nt, _noise(nt, o, 0.35, 3.0, 0.6), 0.52, 0.62, 0.0, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", crack, 0.8), col, (0.02, 0.02, 0.02))
    line = _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", ay, 3.0)), 0.05, 0.062, 1.0, 0.0)
    wear = _maprange(nt, _noise(nt, o, 2.5, 4.0, 0.65, mapping=(0.4, 4.0, 4.0)), 0.42, 0.62, 0.0, 1.0)
    col = _mix(nt, _math(nt, "MULTIPLY", line, _math(nt, "MULTIPLY", wear, 0.7)), col, (0.66, 0.62, 0.50))
    # dirt off the drive, carried out and run along the road in both lanes round its mouth and under the lamp
    far = _math(nt, "ADD", _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", x, 16.0)), _math(nt, "MULTIPLY", _noise(nt, o, 0.6, 4.0, 0.65, mapping=(0.35, 1.6, 1.0)), 14.0))
    col = _mix(nt, _maprange(nt, far, 9.0, 23.0, 0.62, 0.0), col, (0.215, 0.150, 0.098))
    crum = _maprange(nt, _math(nt, "ADD", ay, _math(nt, "MULTIPLY", _noise(nt, o, 3.0, 4.0, 0.7), 0.35)), 3.22, 3.42, 0.0, 1.0)
    crum = _math(nt, "MULTIPLY", crum, _maprange(nt, _noise(nt, o, 9.0, 3.0, 0.6), 0.3, 0.55, 0.3, 1.0))
    col = _mix(nt, crum, col, (0.29, 0.165, 0.100))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, _math(nt, "ADD", _noise(nt, o, 5.0, 2.0, 0.6), _math(nt, "MULTIPLY", tracks, -0.4)),
                        0.1, 0.7, 0.75, 0.9), b.inputs["Roughness"])
    h = _math(nt, "ADD", cs.outputs[0], _math(nt, "MULTIPLY", crack, -1.5))
    h = _math(nt, "SUBTRACT", h, _math(nt, "MULTIPLY", crum, 1.5))
    _bump(nt, b, h, 0.4, 0.004)
    return m


def grass(name, root, mid, tip, translucent=0.3, rust=(0.44, 0.185, 0.075), bleach=(0.80, 0.66, 0.40), head=None):
    """Dry grass blades: per-blade tone (attribute "tone") from a rust-brown through the plant's own gold to bleached
    straw, dark at the root, paler toward the tip (attribute "h"), translucent, so the blades glow against a low
    light. `head` (rgb, from h): the flower or seed heads at the tips (rabbitbrush's old gold)."""
    m, nt, b = _new(name)
    at = _n(nt, "ShaderNodeAttribute")
    at.attribute_name = "tone"
    ht = _n(nt, "ShaderNodeAttribute")
    ht.attribute_name = "h"
    t, h = at.outputs["Fac"], ht.outputs["Fac"]
    col = _mix(nt, t, tuple(c * 0.75 for c in mid), tuple(min(1, c * 1.2) for c in mid))
    if rust is not None:
        col = _mix(nt, _maprange(nt, t, 0.22, 0.04, 0.0, 0.85), col, rust)
    if bleach is not None:
        col = _mix(nt, _maprange(nt, t, 0.78, 0.96, 0.0, 0.85), col, bleach)
    col = _mix(nt, _maprange(nt, h, 0.5, 1.0, 0.0, 0.65), col, tip)
    if head is not None:
        col = _mix(nt, _maprange(nt, h, head[1], head[1] + 0.14, 0.0, 0.95), col, head[0])
    col = _mix(nt, _maprange(nt, h, 0.0, 0.32, 0.9, 0.0), col, root)
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.72
    b.inputs["Specular IOR Level"].default_value = 0.3
    tl = _n(nt, "ShaderNodeBsdfTranslucent")
    _link(nt, col, tl.inputs["Color"])
    mx = _n(nt, "ShaderNodeMixShader")
    mx.inputs[0].default_value = translucent
    out = nt.nodes["Material Output"]
    _link(nt, b.outputs[0], mx.inputs[1])
    _link(nt, tl.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], out.inputs["Surface"])
    return m


def shrub(name, dark, light, translucent=0.08, leaf=60.0):
    """Sagebrush / juniper foliage: per-plant tone, darker and browner toward the woody base (attribute "hh"),
    leafy bump so a lump never reads as a smooth ball."""
    m, nt, b = _new(name)
    o = _world(nt)
    at = _n(nt, "ShaderNodeAttribute")
    at.attribute_name = "tone"
    hh = _n(nt, "ShaderNodeAttribute")
    hh.attribute_name = "hh"
    col = _mix(nt, at.outputs["Fac"], dark, light)
    leafn = _noise(nt, o, leaf, 5.0, 0.75)
    col = _mix(nt, _maprange(nt, leafn, 0.4, 0.7, 0.0, 0.6), col, tuple(c * 0.45 for c in dark))
    col = _mix(nt, _maprange(nt, hh.outputs["Fac"], 0.0, 0.45, 0.75, 0.0), col, (0.085, 0.052, 0.030))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    b.inputs["Specular IOR Level"].default_value = 0.25
    _bump(nt, b, leafn, 0.8, 0.02)
    if translucent:
        tl = _n(nt, "ShaderNodeBsdfTranslucent")
        _link(nt, col, tl.inputs["Color"])
        mx = _n(nt, "ShaderNodeMixShader")
        mx.inputs[0].default_value = translucent
        out = nt.nodes["Material Output"]
        _link(nt, b.outputs[0], mx.inputs[1])
        _link(nt, tl.outputs[0], mx.inputs[2])
        _link(nt, mx.outputs[0], out.inputs["Surface"])
    return m


def stone(name="stones"):
    m, nt, b = _new(name)
    o = _world(nt)
    at = _n(nt, "ShaderNodeAttribute")
    at.attribute_name = "tone"
    col = _mix(nt, at.outputs["Fac"], (0.20, 0.095, 0.062), (0.52, 0.39, 0.27))
    col = _mix(nt, _maprange(nt, _wn(nt, at.outputs["Fac"], 2.0, 5.0), 0.62, 0.66, 0.0, 0.8), col, (0.20, 0.215, 0.24))
    col = _mix(nt, _maprange(nt, _noise(nt, o, 40.0, 4.0, 0.6), 0.4, 0.7, 0.0, 0.4), col, (0.075, 0.048, 0.036))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8
    _bump(nt, b, _noise(nt, o, 80.0, 4.0, 0.6), 0.5, 0.003)
    return m


def blades(name, a, c, translucent=0.15):
    """Legacy per-face dry blades (kept for anything still built with st.tufts)."""
    return grass(name, (0.06, 0.045, 0.02), tuple((x + y) / 2 for x, y in zip(a, c)), c, translucent)


# ---------------------------------------------------------------- glass, lamps
def dusty_glass(name="basement glass"):
    """The basement window: real glass (transmission, roughness 0.05, IOR 1.5) that carries a faint cold sky
    reflection, under a mottled dust film that is heavier in the corners and along the bottom; the film is
    diffuse-translucent, so a light behind lights it unevenly (brightest nearest the source)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    pb = nt.nodes["Principled BSDF"]
    pb.inputs["Base Color"].default_value = (0.86, 0.94, 0.92, 1)
    pb.inputs["Roughness"].default_value = 0.05
    pb.inputs["IOR"].default_value = 1.5
    pb.inputs["Transmission Weight"].default_value = 1.0
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    tc = _n(nt, "ShaderNodeTexCoord")
    gx, gy, gz = _xyz(nt, tc.outputs["Generated"])
    film = _maprange(nt, _noise(nt, o, 38.0, 8.0, 0.72), 0.3, 0.72, 0.05, 0.42)
    blot = _maprange(nt, _noise(nt, o, 7.0, 4.0, 0.6), 0.45, 0.72, 0.0, 0.25)
    drips = _maprange(nt, _noise(nt, o, 9.0, 4.0, 0.6, mapping=(14.0, 14.0, 0.6)), 0.55, 0.72, 0.0, -0.15)
    cx = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", gx, 0.5))
    cz = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", gz, 0.5))
    corner = _math(nt, "MULTIPLY", _maprange(nt, cx, 0.2, 0.5, 0.0, 1.0), _maprange(nt, cz, 0.15, 0.5, 0.0, 1.0))
    bottom = _maprange(nt, gz, 0.0, 0.3, 0.35, 0.0)
    dust = _math(nt, "ADD", _math(nt, "ADD", film, blot), _math(nt, "ADD", drips, _math(nt, "ADD", _math(nt, "MULTIPLY", corner, 0.6), bottom)))
    dust = _math(nt, "MINIMUM", _math(nt, "MAXIMUM", dust, 0.0), 0.9)
    df = _n(nt, "ShaderNodeBsdfDiffuse")
    df.inputs["Color"].default_value = (0.36, 0.30, 0.215, 1)
    tl = _n(nt, "ShaderNodeBsdfTranslucent")
    tl.inputs["Color"].default_value = (0.58, 0.52, 0.42, 1)
    dmix = _n(nt, "ShaderNodeMixShader")
    dmix.inputs[0].default_value = 0.7
    _link(nt, df.outputs[0], dmix.inputs[1])
    _link(nt, tl.outputs[0], dmix.inputs[2])
    mx = _n(nt, "ShaderNodeMixShader")
    _link(nt, dust, mx.inputs[0])
    _link(nt, pb.outputs[0], mx.inputs[1])
    _link(nt, dmix.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def blinds(name="blinds"):
    """Closed horizontal blinds behind a dark window: pale slats with dark gaps."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    g = _lines(nt, z, 0.025, 0.002)
    col = _mix(nt, g, (0.60, 0.51, 0.35), (0.10, 0.065, 0.040))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.7
    return m


def light_bar(name, rgb, strength):
    return emit(name, rgb, strength, sampling="FRONT")


def ribbed_metal(name, rgb, pitch=0.1, axis="z", rough=(0.4, 0.6), metal=0.6, streaks=True, rust=0.35):
    """Ribbed sheet metal (mobile-home skin, a corrugated shed): a rib every `pitch` m across `axis`, tone drift,
    vertical weather streaks."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    coord = z if axis == "z" else _math(nt, "ADD", x, y)
    rib = _math(nt, "SINE", _math(nt, "MULTIPLY", coord, 2 * 3.14159 / pitch))
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.8, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0),
               tuple(c * 0.85 for c in rgb), tuple(min(1, c * 1.1) for c in rgb))
    if streaks:
        st = _maprange(nt, _noise(nt, o, 2.0, 3.0, 0.6, mapping=(12.0, 12.0, 0.4)), 0.5, 0.75, 0.0, 0.5)
        col = _mix(nt, st, col, tuple(c * k for c, k in zip(rgb, (0.75, 0.58, 0.50))))
        rn = _math(nt, "MULTIPLY", _maprange(nt, _noise(nt, o, 1.1, 6.0, 0.7, mapping=(1.0, 1.0, 0.45)), 0.54, 0.66, 0.0, 0.9), rust)
        col = _mix(nt, rn, col, (0.28, 0.095, 0.035))
    col = _mix(nt, _maprange(nt, z, 0.3, -0.6, 0.0, 0.6), col, (0.18, 0.100, 0.058))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = metal
    _link(nt, _maprange(nt, _noise(nt, o, 6.0, 3.0, 0.6), 0.3, 0.7, *rough), b.inputs["Roughness"])
    _bump(nt, b, rib, 0.5, 0.01)
    return m


def tank_paint(name="tank paint"):
    """A propane tank's pale semi-gloss paint, grimy toward the bottom, a few streaks."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 2.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), (0.58, 0.55, 0.44), (0.74, 0.71, 0.58))
    st = _maprange(nt, _noise(nt, o, 4.0, 3.0, 0.6, mapping=(10.0, 10.0, 0.5)), 0.5, 0.75, 0.0, 0.5)
    col = _mix(nt, st, col, (0.36, 0.17, 0.07))
    col = _mix(nt, _maprange(nt, z, 0.45, 0.2, 0.0, 0.6), col, (0.26, 0.145, 0.080))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.4
    b.inputs["Coat Weight"].default_value = 0.3
    return m


def car_paint(name, rgb, metal=0.45, rough=0.32, coat=0.5):
    """Dark metallic paint under a clear coat (coat 0.5, roughness 0.04): the coat carries the sky's sheen."""
    m, nt, b = _new(name)
    o = _world(nt)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 2.0, 3.0, 0.6), 0.3, 0.7, 0.0, 1.0),
               tuple(c * 0.92 for c in rgb), tuple(c * 1.08 for c in rgb))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.04
    _bump(nt, b, _noise(nt, o, 400.0, 2.0, 0.5), 0.05, 0.0005)
    return m


# ---------------------------------------------------------------- the far hills
def hills(name, rgb):
    """Distant hills: red-brown earth and rock in drifts, ochre grass on the shoulders, plum-dark draws (the aerial haze
    is added by hills_haze per layer)."""
    m, nt, b = _new(name)
    o = _world(nt)
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.01, 6.0, 0.65), 0.35, 0.65, 0.0, 1.0),
               tuple(c * 0.62 for c in rgb), tuple(c * 1.25 for c in rgb))
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.0045, 5.0, 0.62), 0.48, 0.62, 0.0, 0.75), col, (0.46, 0.31, 0.13))
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.03, 6.0, 0.65), 0.52, 0.68, 0.0, 0.7), col, (0.115, 0.072, 0.085))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    _bump(nt, b, _noise(nt, o, 0.02, 6.0, 0.62), 0.7, 9.0)
    return m


def hills_haze(m, fog_rgb, k_top, k_foot, z_foot, z_top):
    """One ridge layer's aerial perspective, camera rays only: the crest mixes k_top toward the fog colour, the foot
    of the ridge k_foot (a mist lying in the valley), so each crest stands dark against the paler foot of the ridge
    behind it."""
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_socket
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    f = _maprange(nt, z, z_foot, z_top, k_foot, k_top, smooth=True)
    lp = _n(nt, "ShaderNodeLightPath")
    f = _math(nt, "MULTIPLY", f, lp.outputs["Is Camera Ray"])
    em = _n(nt, "ShaderNodeEmission", name="haze_rgb")
    em.inputs["Color"].default_value = (*fog_rgb, 1)
    mx = _n(nt, "ShaderNodeMixShader")
    _link(nt, f, mx.inputs[0])
    _link(nt, src, mx.inputs[1])
    _link(nt, em.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], out.inputs["Surface"])
    m["hazed"] = True
    return m


def haze_group():
    """Aerial perspective without a volume, one node group for every surface: camera rays fade toward the air's colour
    with distance, f = k (1 - exp(-(d - d0) / dd)). Nothing nearer than d0 (for road_far, the lens to the house) changes,
    so the house stands clear of the hazed valley behind it. Light bounces are untouched. set_time() sets the air."""
    g = bpy.data.node_groups.get("house air")
    if g is not None:
        return g
    g = bpy.data.node_groups.new("house air", "ShaderNodeTree")
    g.interface.new_socket(name="Surface", in_out="INPUT", socket_type="NodeSocketShader")
    g.interface.new_socket(name="Surface", in_out="OUTPUT", socket_type="NodeSocketShader")
    gi, go = g.nodes.new("NodeGroupInput"), g.nodes.new("NodeGroupOutput")
    lp = _n(g, "ShaderNodeLightPath")
    d0 = _n(g, "ShaderNodeValue", name="air_d0")
    d0.outputs[0].default_value = 900.0
    d = _math(g, "MAXIMUM", _math(g, "SUBTRACT", lp.outputs["Ray Length"], d0.outputs[0]), 0.0)
    e = _math(g, "EXPONENT", _math(g, "DIVIDE", d, -1600.0))
    k = _n(g, "ShaderNodeValue", name="air_k")
    k.outputs[0].default_value = 0.9
    f = _math(g, "MULTIPLY", _math(g, "MULTIPLY", _math(g, "SUBTRACT", 1.0, e), k.outputs[0]), lp.outputs["Is Camera Ray"])
    em = _n(g, "ShaderNodeEmission", name="air_rgb")
    mx = _n(g, "ShaderNodeMixShader")
    _link(g, f, mx.inputs[0])
    _link(g, gi.outputs[0], mx.inputs[1])
    _link(g, em.outputs[0], mx.inputs[2])
    _link(g, mx.outputs[0], go.inputs[0])
    return g


NO_HAZE = ("street lens", "lamp halo", "far window", "far lamp", "bar white", "bar blue", "basement glass", "phone screen")


def haze_all():
    for m in list(M.values()):
        nt = m.node_tree
        if m.name.split(".")[0] in NO_HAZE or m.get("hazed"):
            continue
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        if not out.inputs["Surface"].links:
            continue
        src = out.inputs["Surface"].links[0].from_socket
        gn = _n(nt, "ShaderNodeGroup")
        gn.node_tree = haze_group()
        _link(nt, src, gn.inputs[0])
        _link(nt, gn.outputs[0], out.inputs["Surface"])
        m["hazed"] = True


# the air: (valley colour, its share far off), then each ridge layer's own colour, near to far
AIR = {
    "night": (((0.0305, 0.0705, 0.1329), 0.90), ((0.0367, 0.0393, 0.106),
                                                           (0.0407, 0.082, 0.186),
                                                           (0.0475, 0.1379, 0.2278))),
    "afternoon": (((0.3874, 0.5254, 0.8803), 0.80), ((0.2601, 0.1939, 0.3191),
                                                               (0.2608, 0.2772, 0.6405),
                                                               (0.2923, 0.5325, 1.1698))),
}


def set_time(time, air_from=900.0):
    (rgb, k), layers = AIR[time]
    g = haze_group()
    g.nodes["air_d0"].outputs[0].default_value = air_from
    g.nodes["air_rgb"].inputs["Color"].default_value = (*rgb, 1)
    g.nodes["air_k"].outputs[0].default_value = k
    for i, c in enumerate(layers):
        m = M.get(f"hills{i}")
        if m is not None:
            m.node_tree.nodes["haze_rgb"].inputs["Color"].default_value = (*c, 1)


# ---------------------------------------------------------------- sky (house_exterior_sky, built at render time)
def _toward(x, y, elev):
    n, e = math.hypot(x, y), math.radians(elev)
    return (x / n * math.cos(e), y / n * math.cos(e), math.sin(e))


# one direction for the low sun and the low moon (west-south-west, behind the wide camera's left shoulder), so the
# door's night and afternoon frames carry the same porch shadow
SUN_DIR = _toward(-0.80, -0.60, 17.0)
MOON_DIR = _toward(-0.80, -0.60, 18.0)
SKY = {
    # 1 November, late: a deep blue sky, white heaped cloud lit from the left, a warm pale rim on the plain
    "afternoon": dict(
        ramp=[(0, (1.0892, 1.1251, 0.9271)), (0.03, (0.301, 0.6962, 1.1114)), (0.1, (0.0801, 0.2794, 0.7064)), (0.22, (0.0476, 0.1319, 0.4011)), (0.45, (0.0282, 0.0774, 0.2479)), (0.85, (0.0191, 0.049, 0.1616))],
        sun=SUN_DIR,
        low=((2.8398, 1.7479, 0.5097), 0.045, 0.3, 0.35),
        glow=None,
        streaks=dict(k=0.5, scale=1.1, lo=0.49, hi=0.76, rgb=(2.6752, 4.5141, 9.7999), rgb_sun=(6.6082, 3.9844, 1.6275), seed=(3.1, 1.7, 0), turn=20, stretch=0.4),
        heaps=dict(k=0.96, scale=3.0, flat=2.4, lo=0.515, hi=0.6, lit=(8.0019, 6.1689, 6.1699), shade=(0.1684, 0.2439, 0.5582), z0=(0.02, 0.1), z1=(0.3, 0.58), seed=(2.9, 6.2, 1.4)),
        dome=((0.115, 0.235, 0.52), (0.2, 0.29, 0.42), (0.16, 0.13, 0.1))),
    # a clear teal-blue night with a low moon behind the camera: thin moonlit cloud, stars, a paler band on the hills
    "night": dict(
        ramp=[(0, (0.078, 0.222, 0.326)), (0.03, (0.057, 0.163, 0.280)), (0.1, (0.036, 0.103, 0.196)), (0.24, (0.0185, 0.054, 0.113)), (0.48, (0.0095, 0.0275, 0.064)), (0.85, (0.0057, 0.0137, 0.0336))],
        sun=MOON_DIR,
        low=((0.140, 0.360, 0.445), 0.040, 0.25, 0.30),
        glow=None,
        milk=((0.0452, 0.1071, 0.2287), (0.45, -0.55, 0.7), 0.22, 0.16),
        streaks=dict(k=0.50, scale=1.0, lo=0.47, hi=0.76, rgb=(0.200, 0.470, 0.760), seed=(8.2, 4.9, 0), turn=-15, stretch=0.3),
        heaps=dict(k=0.92, scale=3.4, flat=3.2, lo=0.535, hi=0.66, lit=(0.440, 0.900, 1.280), shade=(0.0258, 0.0615, 0.1154), z0=(0.02, 0.08), z1=(0.16, 0.34), seed=(5.5, 2.2, 2.9)),
        stars=1.2,
        dome=((0.014, 0.052, 0.122), (0.022, 0.070, 0.124), (0.014, 0.014, 0.015))),
    # the same night down the 135 mm lens, which sees only the lowest eight degrees of it: the same colours, closed up
    "road_far": dict(
        ramp=[(0, (0.074, 0.215, 0.318)), (0.012, (0.055, 0.153, 0.256)), (0.04, (0.034, 0.096, 0.186)), (0.09, (0.0152, 0.0462, 0.1076)), (0.15, (0.0093, 0.0263, 0.0688)), (0.5, (0.0057, 0.0137, 0.0336))],
        sun=MOON_DIR,
        low=((0.0991, 0.2935, 0.4045), 0.01, 0.25, 0.2),
        glow=None,
        milk=((0.0452, 0.1071, 0.2287), (0.45, -0.55, 0.7), 0.22, 0.16),
        streaks=dict(k=0.0, scale=1.0, lo=0.48, hi=0.78, rgb=(0.1323, 0.3367, 0.5647), seed=(8.2, 4.9, 0), turn=-15, stretch=0.3),
        heaps=dict(k=0.9, scale=13, flat=3.6, lo=0.535, hi=0.655, lit=(0.440, 0.900, 1.280), shade=(0.0258, 0.0615, 0.1154), z0=(0.012, 0.035), z1=(0.085, 0.14), seed=(1.5, 2.2, 2.9)),
        stars=1.2,
        dome=((0.014, 0.052, 0.122), (0.022, 0.070, 0.124), (0.014, 0.014, 0.015)),
        stars_from=(0.02, 0.09)),
}


def build_world(world, time, camera=None, star_r=0.0007):
    sky.build_world(world, SKY["road_far"] if (time == "night" and camera == "road_far") else SKY[time], star_r)


# ---------------------------------------------------------------- all of them
AMBER = (1.0, 0.30, 0.03)            # the signal: the film's one deep orange, only in the AMBER=1 frames
LAMP = (1.0, 0.79, 0.52)             # the streetlamps: an old lamp's pale gold, never the signal's orange
FRONT_WINDOWS = [("x", 0.4, 1.6, 1.6, "front"), ("x", 3.7, 4.9, 1.6, "front"),
                 ("y", 15.0, 16.2, 1.6, "left"), ("y", 16.4, 17.6, 1.6, "right")]


def materials():
    M.clear()
    M["siding"] = siding(windows=FRONT_WINDOWS)
    M["siding_far"] = siding("siding far", paint=(0.42, 0.20, 0.15))
    M["siding_far2"] = siding("siding far 2", paint=(0.62, 0.36, 0.27), lap=0.25)       # the hip house: a dusty rose
    M["trim"] = painted_wood("trim paint", (0.80, 0.71, 0.52))
    M["post_paint"] = painted_wood("post paint", (0.80, 0.71, 0.52), scuff_z=1.05)
    M["door"] = painted_wood("door paint", (0.37, 0.058, 0.026), rough=(0.38, 0.6), wear_at=(0.365, -0.09, 0.13))
    M["door_panel"] = painted_wood("door panel paint", (0.34, 0.050, 0.023), rough=(0.38, 0.6))
    M["door_far"] = painted_wood("door far", (0.10, 0.23, 0.25))
    M["roof"] = shingles()
    M["concrete"] = concrete(coat=(0.175, 0.275, 0.235))                 # an old sage-green coat, flaking to ochre
    M["concrete_far"] = concrete("concrete far", ties=False)
    M["ground"] = ground()
    M["gravel"] = gravel()
    M["drive"] = drive()
    M["asphalt"] = asphalt()
    M["pole"] = pole_wood()
    M["post_wood"] = pole_wood("post wood")
    M["tpost"] = pbr("t-post steel", (0.075, 0.120, 0.075), rough=(0.45, 0.7), metal=0.4, nscale=20.0, cvar=0.35)
    M["wire"] = pbr("fence wire", (0.46, 0.38, 0.30), rough=(0.18, 0.3), metal=1.0, nscale=30.0)
    M["line"] = pbr("power line", (0.030, 0.034, 0.046), rough=(0.4, 0.5), metal=0.5, nscale=30.0)
    M["line_moon"] = pbr("power line in the moon", (0.42, 0.50, 0.62), rough=(0.35, 0.45), metal=0.25, nscale=30.0)
    M["ridge"] = pbr("ridge flashing", (0.47, 0.52, 0.56), rough=(0.38, 0.52), nscale=3.0, cvar=0.18)
    M["insulator"] = pbr("insulator", (0.13, 0.30, 0.31), rough=(0.1, 0.2), nscale=30.0)
    M["galv"] = pbr("galvanised", (0.40, 0.42, 0.43), rough=(0.38, 0.55), metal=1.0, nscale=12.0, cvar=0.2)
    M["dark_metal"] = pbr("dark metal", (0.062, 0.040, 0.030), rough=(0.4, 0.6), metal=0.5, nscale=12.0, cvar=0.35)
    M["grass"] = grass("dry grass", (0.085, 0.055, 0.022), (0.55, 0.36, 0.115), (0.82, 0.61, 0.27))
    M["grass_dark"] = grass("dry grass shade", (0.045, 0.050, 0.020), (0.37, 0.30, 0.095), (0.66, 0.51, 0.215))
    M["cheat"] = grass("cheatgrass", (0.13, 0.070, 0.030), (0.52, 0.275, 0.105), (0.74, 0.50, 0.225), rust=(0.42, 0.13, 0.055))
    M["rabbit"] = grass("rabbitbrush", (0.075, 0.075, 0.028), (0.235, 0.265, 0.085), (0.42, 0.36, 0.10), rust=None, bleach=None,
                        head=((0.80, 0.49, 0.045), 0.70))
    M["sprig"] = grass("sage sprigs", (0.10, 0.075, 0.045), (0.285, 0.340, 0.235), (0.52, 0.575, 0.435), rust=None, bleach=None)
    # sagebrush is silver green: lighter than the dirt's dark patches, so it never reads as holes in the ground
    M["sage"] = shrub("sage", (0.150, 0.195, 0.125), (0.375, 0.430, 0.315), translucent=0.12)
    M["sage_far"] = shrub("sage far", (0.150, 0.180, 0.110), (0.345, 0.375, 0.250), translucent=0.1, leaf=25.0)
    M["rabbit_far"] = shrub("rabbitbrush far", (0.25, 0.200, 0.080), (0.47, 0.350, 0.130), translucent=0.1, leaf=25.0)
    M["juniper"] = shrub("juniper", (0.028, 0.055, 0.026), (0.075, 0.125, 0.055), translucent=0.0, leaf=8.0)
    M["stone"] = stone()
    M["pane"] = pbr("dark pane", (0.008, 0.013, 0.020), rough=(0.04, 0.1), nscale=1.5, cvar=0.2, spec=0.9)
    M["blinds"] = blinds()
    M["bglass"] = dusty_glass()
    M["base_dark"] = pbr("basement walls", (0.090, 0.150, 0.140), rough=(0.85, 0.97), nscale=5.0, cvar=0.3, bump=0.3)
    M["joist"] = painted_wood("joist wood", (0.30, 0.185, 0.095), rough=(0.85, 0.95))
    M["interior"] = pbr("interior wall", (0.52, 0.47, 0.29), rough=(0.8, 0.95), nscale=3.0, cvar=0.14)
    M["floor_in"] = hall_floor()
    M["phone_body"] = pbr("phone body", (0.012, 0.012, 0.015), rough=(0.35, 0.45), nscale=40.0)
    M["phone_screen"] = emit("phone screen", AMBER, 6.0, sampling="NONE")
    # vehicles
    M["car_dark"] = car_paint("car paint dark", (0.020, 0.062, 0.050))      # bottle green, the road stage's vehicle
    M["car_white"] = pbr("car paint white", (0.74, 0.70, 0.60), rough=(0.2, 0.3), nscale=2.0, cvar=0.03, coat=1.0)
    M["car_glass"] = pbr("car glass", (0.004, 0.006, 0.009), rough=(0.02, 0.05), nscale=2.0, spec=1.0)
    M["tyre"] = pbr("tyre", (0.020, 0.018, 0.018), rough=(0.75, 0.9), nscale=20.0, bump=0.2, bscale=200.0)
    M["rim"] = pbr("rim", (0.30, 0.30, 0.30), rough=(0.3, 0.45), metal=1.0, nscale=20.0)
    M["plastic"] = pbr("black trim", (0.015, 0.016, 0.019), rough=(0.5, 0.7), nscale=10.0)
    M["lens_off"] = pbr("lamp lens off", (0.09, 0.08, 0.06), rough=(0.05, 0.1), nscale=5.0, spec=0.9)
    M["plate"] = pbr("blank plate", (0.42, 0.40, 0.33), rough=(0.4, 0.5), nscale=20.0)
    M["bar_white"] = light_bar("bar white", (0.86, 0.92, 1.0), 28.0)
    M["bar_blue"] = light_bar("bar blue", (0.08, 0.28, 1.0), 70.0)
    M["bar_housing"] = pbr("bar housing", (0.02, 0.02, 0.022), rough=(0.3, 0.4), nscale=10.0)
    # lamps
    M["streetlens"] = emit("street lens", LAMP, 5.0, sampling="NONE")                       # the light itself is a lamp object
    M["halo"] = halo("lamp halo", LAMP, 1.1)
    M["porch_globe"] = pbr("porch globe off", (0.52, 0.47, 0.36), rough=(0.15, 0.25), nscale=10.0, spec=0.7)
    # neighbours, lot dressing
    M["mobile"] = ribbed_metal("mobile home skin", (0.30, 0.52, 0.50), pitch=0.1, axis="z", rough=(0.45, 0.6), metal=0.2)
    M["skirting"] = ribbed_metal("mobile skirting", (0.44, 0.37, 0.25), pitch=0.08, axis="u", rough=(0.6, 0.75), metal=0.0)
    M["corrugated"] = ribbed_metal("corrugated", (0.36, 0.115, 0.060), pitch=0.076, axis="u", rough=(0.4, 0.6), metal=0.25, rust=0.8)
    M["tank"] = tank_paint()
    M["can"] = ribbed_metal("trash can", (0.40, 0.42, 0.43), pitch=0.09, axis="z", rough=(0.4, 0.6), metal=0.85, rust=0.5)
    # far
    M["hills"] = hills("hills", HILL)
    M["mat"] = coir()
    M["stoop"] = stoop()
    return M


HILL = (0.255, 0.125, 0.080)
