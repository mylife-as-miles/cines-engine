"""Materials for the basement room (Cycles, Principled BSDF): cast concrete walls in green-blue and ochre-grey, one of them
under old mint-green paint that flakes off, a worn trowelled slab, the frosted window pane, old grey-brown pine, rusted iron, a
felted ochre wool blanket with a dull red stripe and its loose fibres, the slab phone (design/COLOR_V2.md, basement row).

Node helpers are copied from this film's house_exterior_mats.py (read, not imported, so that stage can change).
Concrete works in world space (metres), so the walls and the slab keep their marks whatever the camera."""
import math

import bpy  # noqa: F401  (first: bmesh and mathutils only exist once bpy is loaded)

PANEL, PANEL_U0, JOINT_Z = 1.83, 1.14, 1.22           # form panels: width, where a joint falls along x + y, the joint across
M = {}


def _new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    M[name] = m
    return m, m.node_tree, m.node_tree.nodes["Principled BSDF"]


def _n(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def _link(nt, a, b):
    nt.links.new(a, b)


def _maprange(nt, src, a, b, c, d, smooth=False):
    n = _n(nt, "ShaderNodeMapRange")
    n.clamp = True
    if smooth:
        n.interpolation_type = "SMOOTHSTEP"
    for k, v in (("From Min", a), ("From Max", b), ("To Min", c), ("To Max", d)):
        n.inputs[k].default_value = v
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


def _mul(nt, *v):
    r = v[0]
    for x in v[1:]:
        r = _math(nt, "MULTIPLY", r, x)
    return r


def _add(nt, *v):
    r = v[0]
    for x in v[1:]:
        r = _math(nt, "ADD", r, x)
    return r


def _inv(nt, a):
    return _math(nt, "SUBTRACT", 1.0, a)


def _mix(nt, fac, a, b, blend="MIX"):
    n = _n(nt, "ShaderNodeMix", data_type="RGBA", blend_type=blend)
    for sock, v in (("Factor", fac), ("A", a), ("B", b)):
        kind = "VALUE" if sock == "Factor" else "RGBA"
        s = [i for i in n.inputs if i.name == sock and i.type == kind][0]
        if isinstance(v, (int, float)):
            s.default_value = v if kind == "VALUE" else (v, v, v, 1.0)
        elif isinstance(v, tuple):
            s.default_value = (*v[:3], 1.0)
        else:
            _link(nt, v, s)
    return [o for o in n.outputs if o.type == "RGBA"][0]


def _noise(nt, vec, scale, detail=2.0, rough=0.5, mapping=None, offset=None, out="Fac"):
    n = _n(nt, "ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    if mapping or offset:
        mp = _n(nt, "ShaderNodeMapping")
        mp.inputs["Scale"].default_value = mapping or (1.0, 1.0, 1.0)
        mp.inputs["Location"].default_value = offset or (0.0, 0.0, 0.0)
        _link(nt, vec, mp.inputs["Vector"])
        vec = mp.outputs["Vector"]
    _link(nt, vec, n.inputs["Vector"])
    return n.outputs[out]


def _vor(nt, vec, scale, feature="F1"):
    n = _n(nt, "ShaderNodeTexVoronoi")
    n.feature = feature
    n.inputs["Scale"].default_value = scale
    _link(nt, vec, n.inputs["Vector"])
    return n


def _bump(nt, b, height, strength, distance, normal=None):
    n = _n(nt, "ShaderNodeBump")
    n.inputs["Strength"].default_value = strength
    n.inputs["Distance"].default_value = distance
    _link(nt, height, n.inputs["Height"])
    if normal is not None:
        _link(nt, normal, n.inputs["Normal"])
    if b is not None:
        _link(nt, n.outputs["Normal"], b.inputs["Normal"])
    return n.outputs["Normal"]


def _mix_f(nt, fac, a, b):
    """a to b by fac, for plain numbers."""
    return _add(nt, _math(nt, "MULTIPLY", a, _inv(nt, fac)), _math(nt, "MULTIPLY", b, fac))


def _world(nt):
    return _n(nt, "ShaderNodeNewGeometry").outputs["Position"]


def _obj(nt):
    return _n(nt, "ShaderNodeTexCoord").outputs["Object"]


def _xyz(nt, vec):
    s = _n(nt, "ShaderNodeSeparateXYZ")
    _link(nt, vec, s.inputs["Vector"])
    return s.outputs["X"], s.outputs["Y"], s.outputs["Z"]


def _comb(nt, x, y, z):
    c = _n(nt, "ShaderNodeCombineXYZ")
    for i, v in enumerate((x, y, z)):
        if isinstance(v, (int, float)):
            c.inputs[i].default_value = v
        else:
            _link(nt, v, c.inputs[i])
    return c.outputs[0]


def _wn(nt, a, b=0.0, c=0.0):
    w = _n(nt, "ShaderNodeTexWhiteNoise")
    w.noise_dimensions = "3D"
    _link(nt, _comb(nt, a, b, c), w.inputs["Vector"])
    return w.outputs["Value"]


def _pits(nt, o, scale, rmax, power=2.0):
    """Round air holes: one per voronoi cell, each its own size, most of them tiny. 1 inside a hole."""
    v = _vor(nt, o, scale)
    rnd = _xyz(nt, v.outputs["Color"])[0]
    r = _add(nt, 0.02, _math(nt, "MULTIPLY", _math(nt, "POWER", rnd, power), rmax))
    d = _math(nt, "SUBTRACT", v.outputs["Distance"], r)
    return _maprange(nt, d, -0.06, 0.03, 1.0, 0.0, smooth=True)


def _cracks(nt, o, scale, warp_scale, warp, width):
    """Hairlines: voronoi cell edges in warped space."""
    vm = _n(nt, "ShaderNodeVectorMath", operation="ADD")
    _link(nt, o, vm.inputs[0])
    sc = _n(nt, "ShaderNodeVectorMath", operation="SCALE")
    sc.inputs["Scale"].default_value = warp
    _link(nt, _noise(nt, o, warp_scale, 4.0, 0.6, out="Color"), sc.inputs[0])
    _link(nt, sc.outputs[0], vm.inputs[1])
    ed = _vor(nt, vm.outputs[0], scale, feature="DISTANCE_TO_EDGE").outputs["Distance"]
    return _maprange(nt, ed, 0.0, width, 1.0, 0.0)


def cheap_bounce(m, rgb):
    """Only the camera needs a surface's detail: every other ray meets a plain diffuse of its average tone (the noise
    trees cost most of the render otherwise)."""
    nt = m.node_tree
    out = nt.nodes["Material Output"]
    surf = out.inputs["Surface"].links[0].from_socket
    lp, mx, df = _n(nt, "ShaderNodeLightPath"), _n(nt, "ShaderNodeMixShader"), _n(nt, "ShaderNodeBsdfDiffuse")
    df.inputs["Color"].default_value = (*rgb, 1.0)
    _link(nt, lp.outputs["Is Camera Ray"], mx.inputs[0])
    _link(nt, df.outputs[0], mx.inputs[1])
    _link(nt, surf, mx.inputs[2])
    _link(nt, mx.outputs[0], out.inputs["Surface"])
    return m


def _spec(b, level):
    b.inputs["Specular IOR Level"].default_value = level


# ---------------------------------------------------------------- concrete

def wall_concrete(name="wall concrete", base=(0.150, 0.212, 0.203), win=(-1.95, -1.15, 1.80), wall_y=-2.1, paint=False):
    """Poured against big smooth form panels: a joint every PANEL metres and one across at JOINT_Z, each panel its own
    tone, grout leaked and sandy beside the joints, two tie holes a panel; over that what forty damp years do: clouds,
    runs from the top and under the window sill, tide marks, lime bloom, a damp foot with a broken line of salts. The
    concrete is green-blue where the damp sits in it and ochre-grey where it has dried out. paint: the same wall under an
    old coat of mint-green, most of it still on, flaking off to a cream undercoat and the bare concrete."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    u = _add(nt, x, y)
    s = _math(nt, "DIVIDE", _math(nt, "SUBTRACT", u, PANEL_U0), PANEL)
    seg, f = _math(nt, "FLOOR", s), _math(nt, "FRACT", s)
    row = _math(nt, "GREATER_THAN", z, JOINT_Z)
    e = _math(nt, "MINIMUM", _math(nt, "MULTIPLY", _math(nt, "MINIMUM", f, _inv(nt, f)), PANEL),      # metres to a joint
              _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", z, JOINT_Z)))
    tone = _wn(nt, row, seg, 1.7)
    shift = _wn(nt, row, seg, 9.1)
    p = _comb(nt, u, _math(nt, "MULTIPLY", shift, 40.0), z)          # the wall's own plane, different on every panel
    dark = lambda k: tuple(c * k for c in base)                                                          # noqa: E731
    # broad clouds, then hand-sized blotches
    cloud = _noise(nt, o, 0.9, 5.0, 0.6)
    blot = _noise(nt, o, 5.5, 6.0, 0.66, offset=(3.1, 0.7, 1.9))
    col = _mix(nt, _maprange(nt, cloud, 0.32, 0.68, 0.0, 1.0), dark(0.74), dark(1.18))
    col = _mix(nt, _maprange(nt, blot, 0.30, 0.72, 0.0, 0.62), col, dark(0.62))
    # dried-out ground: ochre-grey, in wide ragged fields
    dry = _maprange(nt, _noise(nt, o, 0.80, 7.0, 0.62, offset=(5.2, 1.4, 8.8)), 0.45, 0.60, 0.0, 0.88, smooth=True)
    col = _mix(nt, dry, col, _mix(nt, _maprange(nt, blot, 0.30, 0.72, 0.0, 1.0), (0.322, 0.245, 0.136), (0.194, 0.142, 0.080)))
    lime = _maprange(nt, _noise(nt, o, 2.3, 6.0, 0.7, offset=(9.0, 4.0, 2.0)), 0.56, 0.74, 0.0, 0.40)
    col = _mix(nt, lime, col, (0.36, 0.385, 0.325))
    # the pour: soft leaning bands a hand or two high, sand and paste
    pour = _noise(nt, p, 1.0, 4.0, 0.55, mapping=(0.55, 1.0, 3.2))
    col = _mix(nt, _maprange(nt, pour, 0.38, 0.66, 0.0, 0.34), col, dark(0.70))
    grain = _noise(nt, o, 34.0, 6.0, 0.62)
    fine = _noise(nt, o, 170.0, 3.0, 0.6)
    col = _mix(nt, _maprange(nt, grain, 0.45, 0.75, 0.0, 0.26), col, dark(0.62))
    col = _mix(nt, 1.0, col, _mix(nt, tone, (0.80, 0.89, 0.93), (1.15, 1.07, 0.98)), blend="MULTIPLY")
    # tide marks: the edges of old wet patches
    tide = _noise(nt, o, 0.75, 6.0, 0.60, offset=(2.0, 6.0, 1.0))
    ring = _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", tide, 0.55)), 0.000, 0.030, 1.0, 0.0, smooth=True)
    stain = (0.058, 0.098, 0.088)
    col = _mix(nt, _maprange(nt, tide, 0.55, 0.62, 0.0, 0.46, smooth=True), col, stain)
    col = _mix(nt, _math(nt, "MULTIPLY", ring, 0.26), col, (0.115, 0.080, 0.042))
    # joints: a thin broken line, and the leaked, sandier strip beside it
    ragged = _maprange(nt, _noise(nt, o, 7.0, 4.0, 0.7), 0.40, 0.60, 0.15, 1.0)
    fin = _math(nt, "MULTIPLY", _maprange(nt, e, 0.0010, 0.0030, 1.0, 0.0), ragged)
    seam = _mul(nt, _maprange(nt, e, 0.0015, 0.006, 1.0, 0.0, smooth=True), ragged)
    leak = _mul(nt, _maprange(nt, e, 0.004, 0.075, 1.0, 0.0, smooth=True), _maprange(nt, _noise(nt, o, 9.0, 5.0, 0.7, offset=(4, 4, 4)), 0.40, 0.66, 0.0, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", leak, 0.46), col, (0.165, 0.112, 0.055))
    col = _mix(nt, _math(nt, "MULTIPLY", seam, 0.50), col, dark(0.34))
    # tie holes: two a panel, in each lift, patched with a slightly paler, smoother grout
    du = _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", _math(nt, "FRACT", _math(nt, "MULTIPLY", s, 2.0)), 0.5), PANEL / 2)
    dz = _math(nt, "MINIMUM", _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", z, 0.58)), _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", z, 1.60)))
    d = _math(nt, "SQRT", _add(nt, _math(nt, "MULTIPLY", du, du), _math(nt, "MULTIPLY", dz, dz)))
    tie = _maprange(nt, d, 0.013, 0.016, 1.0, 0.0)
    rim = _mul(nt, _maprange(nt, d, 0.0145, 0.018, 1.0, 0.0), _maprange(nt, d, 0.0115, 0.0145, 0.0, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", tie, 0.8), col, dark(0.80))
    col = _mix(nt, _math(nt, "MULTIPLY", rim, 0.8), col, dark(0.28))
    # the ties' stubs have rusted: a brown weep below some of the holes
    weep = None
    for zt in (0.58, 1.60):
        under = _math(nt, "SUBTRACT", zt, z)
        k = _mul(nt, _maprange(nt, under, -0.004, 0.006, 0.0, 1.0), _maprange(nt, under, 0.02, 0.46, 1.0, 0.0, smooth=True))
        weep = k if weep is None else _math(nt, "MAXIMUM", weep, k)
    sway = _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", _noise(nt, o, 6.0, 3.0, 0.6), 0.5), 0.030)
    weep = _mul(nt, weep, _maprange(nt, _math(nt, "ABSOLUTE", _add(nt, du, sway)), 0.003, 0.028, 1.0, 0.0, smooth=True),
                _maprange(nt, _wn(nt, _math(nt, "FLOOR", _math(nt, "MULTIPLY", s, 2.0)), row, 4.4), 0.35, 0.55, 0.0, 1.0),
                _maprange(nt, _noise(nt, p, 1.0, 5.0, 0.65, mapping=(60.0, 0.02, 2.2)), 0.36, 0.60, 0.25, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", weep, 0.50), col, (0.150, 0.062, 0.026))
    # air holes
    big = _mul(nt, _pits(nt, o, 46.0, 0.30, 5.0), _maprange(nt, _noise(nt, o, 3.4, 3.0, 0.6, offset=(1, 8, 3)), 0.44, 0.58, 0.0, 1.0))
    small = _pits(nt, o, 190.0, 0.26, 4.0)
    col = _mix(nt, _math(nt, "MULTIPLY", big, 0.85), col, dark(0.20))
    col = _mix(nt, _math(nt, "MULTIPLY", small, 0.5), col, dark(0.35))
    # damp: a wandering line 10 to 45 cm up, dark below it, a crust of pale salts along it
    line = _add(nt, 0.06, _math(nt, "MULTIPLY", _noise(nt, p, 1.0, 5.0, 0.62, mapping=(1.1, 0.0, 0.0)), 0.40),
                _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", _noise(nt, o, 7.0, 6.0, 0.68, offset=(6.0, 0.0, 3.0)), 0.5), 0.34))
    over = _math(nt, "SUBTRACT", z, line)
    wet = _maprange(nt, over, -0.16, 0.06, 1.0, 0.0, smooth=True)
    salt = _mul(nt, _maprange(nt, over, -0.05, 0.01, 0.0, 1.0), _maprange(nt, over, 0.01, 0.10, 1.0, 0.0),
                _maprange(nt, _noise(nt, o, 26.0, 6.0, 0.72), 0.46, 0.62, 0.0, 1.0),
                _maprange(nt, _noise(nt, o, 1.3, 3.0, 0.6, offset=(7, 1, 2)), 0.48, 0.66, 0.0, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", wet, 0.62), col, (0.054, 0.088, 0.072))
    alga = _mul(nt, wet, _maprange(nt, _noise(nt, o, 4.2, 7.0, 0.70, offset=(3.0, 9.0, 5.0)), 0.48, 0.66, 0.0, 0.50))
    col = _mix(nt, alga, col, (0.072, 0.112, 0.056))
    col = _mix(nt, _math(nt, "MULTIPLY", salt, 0.45), col, (0.42, 0.42, 0.35))
    # water marks: runs from the top of the wall everywhere (faint) and from the window's sill (strong)
    run = _maprange(nt, _noise(nt, p, 1.0, 4.0, 0.62, mapping=(17.0, 0.02, 0.35)), 0.50, 0.70, 0.0, 1.0)
    top = _mul(nt, run, _maprange(nt, z, 0.5, 2.3, 0.0, 0.62, smooth=True))
    at_win = _mul(nt, _maprange(nt, x, win[0] - 0.16, win[0] + 0.22, 0.0, 1.0, smooth=True), _maprange(nt, x, win[1] - 0.22, win[1] + 0.16, 1.0, 0.0, smooth=True),
                  _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", y, wall_y)), 0.02, 0.05, 1.0, 0.0),
                  _maprange(nt, z, win[2] - 1.25, win[2] - 0.05, 0.0, 1.0, smooth=True), _maprange(nt, z, win[2], win[2] + 0.01, 1.0, 0.0))
    drip = _mul(nt, _maprange(nt, _noise(nt, p, 1.0, 4.0, 0.6, mapping=(30.0, 0.02, 0.5)), 0.42, 0.62, 0.0, 1.0), at_win)
    col = _mix(nt, top, col, (0.062, 0.100, 0.092))
    col = _mix(nt, _math(nt, "MULTIPLY", drip, 0.55), col, _mix(nt, _maprange(nt, _noise(nt, p, 1.0, 2.0, 0.5, mapping=(11.0, 0.02, 0.1)), 0.50, 0.60, 0.0, 1.0),
                                                              (0.050, 0.078, 0.070), (0.115, 0.054, 0.025)))
    # grit
    grit = _noise(nt, o, 420.0, 3.0, 0.7)
    col = _mix(nt, _maprange(nt, grit, 0.35, 0.65, 0.0, 0.22), col, dark(0.62))
    rough = _add(nt, _maprange(nt, blot, 0.3, 0.7, 0.78, 0.94), _math(nt, "MULTIPLY", wet, -0.26))
    _spec(b, 0.35)
    h = _math(nt, "MULTIPLY", grain, 0.42)
    h = _add(nt, h, _math(nt, "MULTIPLY", fine, 0.24), _math(nt, "MULTIPLY", blot, 1.0), _math(nt, "MULTIPLY", pour, 0.9), _math(nt, "MULTIPLY", fin, 0.9),
             _math(nt, "MULTIPLY", leak, -0.35),
             _math(nt, "MULTIPLY", big, -1.9), _math(nt, "MULTIPLY", small, -0.55), _math(nt, "MULTIPLY", tie, -0.5),
             _math(nt, "MULTIPLY", rim, -1.2), _math(nt, "MULTIPLY", salt, 0.5))
    if paint:
        # the loss: ragged fields, worse at the damp foot, under the joists and along the joints; small chips around them
        loss = _add(nt, _noise(nt, o, 1.55, 10.0, 0.60, offset=(4.0, 2.5, 7.0)), _maprange(nt, z, 0.0, 0.62, 0.150, 0.0), _maprange(nt, z, 1.95, 2.34, 0.0, 0.055),
                    _math(nt, "MULTIPLY", leak, 0.035))
        # paint lets go in plates: small cracked cells give the coast its corners
        for size, amount in ((9.0, 0.040), (24.0, 0.030)):
            cell = _vor(nt, o, size)
            loss = _add(nt, loss, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", _xyz(nt, cell.outputs["Color"])[0], 0.5), amount))
        chip = _add(nt, _noise(nt, o, 9.5, 7.0, 0.62, offset=(1.0, 5.0, 2.0)), _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", loss, 0.5), 0.55))
        off = _math(nt, "MAXIMUM", _maprange(nt, loss, 0.5480, 0.5520, 0.0, 1.0), _maprange(nt, chip, 0.672, 0.682, 0.0, 1.0))
        bare = _math(nt, "MAXIMUM", _maprange(nt, loss, 0.5600, 0.5640, 0.0, 1.0), _maprange(nt, chip, 0.694, 0.704, 0.0, 1.0))
        age = _noise(nt, o, 1.1, 5.0, 0.6, offset=(8.0, 3.0, 1.0))
        mint = _mix(nt, _maprange(nt, age, 0.34, 0.66, 0.0, 1.0), (0.205, 0.420, 0.310), (0.330, 0.540, 0.410))
        mint = _mix(nt, _maprange(nt, _noise(nt, o, 2.0, 6.0, 0.66, offset=(2.0, 2.0, 6.0)), 0.52, 0.72, 0.0, 0.50), mint, (0.390, 0.440, 0.230))   # yellowed
        roll = _noise(nt, p, 1.0, 4.0, 0.6, mapping=(150.0, 0.02, 9.0))
        mint = _mix(nt, _maprange(nt, roll, 0.36, 0.66, 0.0, 0.16), mint, (0.150, 0.300, 0.225))
        mint = _mix(nt, _maprange(nt, blot, 0.44, 0.74, 0.0, 0.42), mint, (0.120, 0.215, 0.150))                                                    # grime
        mint = _mix(nt, _math(nt, "MULTIPLY", top, 0.95), mint, (0.085, 0.150, 0.110))
        mint = _mix(nt, _math(nt, "MULTIPLY", weep, 0.55), mint, (0.190, 0.090, 0.040))
        mint = _mix(nt, _math(nt, "MULTIPLY", wet, 0.55), mint, (0.075, 0.150, 0.105))
        mint = _mix(nt, _math(nt, "MULTIPLY", seam, 0.35), mint, (0.070, 0.130, 0.095))
        lip = _maprange(nt, loss, 0.5360, 0.5480, 0.0, 0.45)                                                                                    # lifting edge, paler
        mint = _mix(nt, lip, mint, (0.420, 0.600, 0.480))
        coat = _mix(nt, off, mint, _mix(nt, _maprange(nt, grain, 0.35, 0.7, 0.0, 1.0), (0.430, 0.385, 0.270), (0.300, 0.255, 0.165)))
        shade = _maprange(nt, loss, 0.5640, 0.5760, 0.42, 0.0)                                                                                  # the step's own shadow
        col = _mix(nt, bare, coat, _mix(nt, shade, col, (0.045, 0.060, 0.050)))
        rough = _mix_f(nt, bare, _maprange(nt, blot, 0.3, 0.7, 0.42, 0.66), rough)
        h = _add(nt, _math(nt, "MULTIPLY", h, _maprange(nt, bare, 0.0, 1.0, 0.45, 1.0)), _math(nt, "MULTIPLY", _inv(nt, off), 0.75), _math(nt, "MULTIPLY", _inv(nt, bare), 0.35),
                 _math(nt, "MULTIPLY", _mul(nt, roll, _inv(nt, off)), 0.14), _math(nt, "MULTIPLY", _mul(nt, lip, _inv(nt, off)), 0.9))
        grit = _math(nt, "MULTIPLY", grit, _maprange(nt, bare, 0.0, 1.0, 0.25, 1.0))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, rough, b.inputs["Roughness"])
    n1 = _bump(nt, None, h, 0.75, 0.0024)
    _bump(nt, b, grit, 0.32, 0.0007, normal=n1)
    return m


def floor_concrete(name="floor concrete", base=(0.198, 0.168, 0.112), joints=((1.55, "y"), (-1.02, "x"))):
    """An old slab: steel-trowelled in overlapping sweeps, ground dull by use, the sand showing where the skin has worn
    off, damp darker and smoother patches that hold the window's light, old spills, dust, saw cuts. Ochre-grey where it is dry
    and walked on, green-blue where the ground's water comes up."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    dark = lambda k: tuple(c * k for c in base)                                                          # noqa: E731
    cloud = _noise(nt, o, 0.75, 6.0, 0.62, offset=(2.0, 6.0, 0.0))
    mid = _noise(nt, o, 6.0, 6.0, 0.66)
    col = _mix(nt, _maprange(nt, cloud, 0.33, 0.67, 0.0, 1.0), dark(0.70), dark(1.20))
    cool = _maprange(nt, _noise(nt, o, 0.62, 7.0, 0.60, offset=(9.18, 11.42, 0.0)), 0.38, 0.64, 0.0, 0.86, smooth=True)
    col = _mix(nt, cool, col, _mix(nt, mid, (0.082, 0.128, 0.122), (0.150, 0.208, 0.196)))
    col = _mix(nt, _maprange(nt, mid, 0.34, 0.70, 0.0, 0.42), col, (0.095, 0.092, 0.066))
    # trowel sweeps: each voronoi cell carries fine arcs in its own direction
    cell = _vor(nt, _comb(nt, _add(nt, x, _math(nt, "MULTIPLY", mid, 0.35)), _add(nt, y, _math(nt, "MULTIPLY", cloud, 0.5)), 0.0), 1.6)
    ang = _math(nt, "MULTIPLY", _xyz(nt, cell.outputs["Color"])[0], math.pi)
    rot = _n(nt, "ShaderNodeVectorRotate", rotation_type="Z_AXIS")
    _link(nt, o, rot.inputs["Vector"])
    _link(nt, ang, rot.inputs["Angle"])
    rx, ry, _ = _xyz(nt, rot.outputs["Vector"])
    arc = _comb(nt, rx, _add(nt, ry, _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", rx, rx), 0.35)), 0.0)
    sweep = _noise(nt, arc, 1.0, 5.0, 0.62, mapping=(2.2, 55.0, 1.0))
    col = _mix(nt, _maprange(nt, sweep, 0.46, 0.72, 0.0, 0.26), col, (0.255, 0.232, 0.168))
    # worn skin: sand and small stones show
    wear = _maprange(nt, _noise(nt, o, 1.9, 6.0, 0.68, offset=(7.0, 1.0, 0.0)), 0.50, 0.66, 0.0, 1.0)
    sand = _vor(nt, o, 330.0)
    stones = _vor(nt, o, 105.0)
    gr = _xyz(nt, sand.outputs["Color"])[0]
    sr = _xyz(nt, stones.outputs["Color"])[1]
    is_stone = _mul(nt, _maprange(nt, sr, 0.80, 0.84, 0.0, 1.0), _maprange(nt, stones.outputs["Distance"], 0.30, 0.42, 1.0, 0.0), wear)
    col = _mix(nt, _math(nt, "MULTIPLY", wear, 0.75), col, _mix(nt, gr, dark(0.70), dark(1.34)))
    col = _mix(nt, _math(nt, "MULTIPLY", is_stone, 0.85), col, _mix(nt, _xyz(nt, stones.outputs["Color"])[2], (0.066, 0.076, 0.070), (0.310, 0.272, 0.198)))
    # damp: low places, and all along the outside wall
    seep = _maprange(nt, y, -2.1, -1.35, 0.16, 0.0)
    damp = _maprange(nt, _add(nt, _noise(nt, o, 0.95, 5.0, 0.58, offset=(0.4, 3.3, 0.0)), seep), 0.49, 0.66, 0.0, 1.0, smooth=True)
    col = _mix(nt, _math(nt, "MULTIPLY", damp, 0.70), col, (0.046, 0.074, 0.066))
    spill = _maprange(nt, _noise(nt, o, 2.7, 3.0, 0.5, offset=(11.0, 2.0, 0.0)), 0.66, 0.70, 0.0, 0.5, smooth=True)
    col = _mix(nt, spill, col, (0.096, 0.058, 0.030))
    dust = _mul(nt, _maprange(nt, _noise(nt, o, 11.0, 6.0, 0.7), 0.46, 0.70, 0.0, 0.34), _inv(nt, damp))
    col = _mix(nt, dust, col, (0.350, 0.302, 0.212))
    holes = _pits(nt, o, 120.0, 0.30, 6.0)
    col = _mix(nt, _math(nt, "MULTIPLY", holes, 0.7), col, dark(0.25))
    line = 0.0
    for at, axis in joints:
        c = y if axis == "y" else x
        wob = _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", _noise(nt, o, 30.0, 3.0, 0.6), 0.5), 0.0035)
        k = _maprange(nt, _math(nt, "ABSOLUTE", _add(nt, c, -at, wob)), 0.0018, 0.0034, 1.0, 0.0)
        line = _math(nt, "MAXIMUM", line, k)
    col = _mix(nt, _math(nt, "MULTIPLY", line, 0.92), col, (0.014, 0.013, 0.010))
    _link(nt, col, b.inputs["Base Color"])
    rough = _add(nt, _maprange(nt, mid, 0.3, 0.7, 0.52, 0.70), _math(nt, "MULTIPLY", wear, 0.12), _math(nt, "MULTIPLY", dust, 0.45),
                 _math(nt, "MULTIPLY", damp, -0.27), _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", sweep, 0.5), 0.22))
    _link(nt, _math(nt, "MINIMUM", _math(nt, "MAXIMUM", rough, 0.22), 0.95), b.inputs["Roughness"])
    _spec(b, 0.45)
    h = _add(nt, _math(nt, "MULTIPLY", sweep, 0.38), _math(nt, "MULTIPLY", mid, 0.60), _math(nt, "MULTIPLY", cloud, 2.0),
             _math(nt, "MULTIPLY", _mul(nt, gr, wear), 0.30), _math(nt, "MULTIPLY", is_stone, 0.35), _math(nt, "MULTIPLY", holes, -1.0),
             _math(nt, "MULTIPLY", line, -2.4))
    n1 = _bump(nt, None, h, 0.6, 0.0013)
    _bump(nt, b, _noise(nt, o, 520.0, 3.0, 0.7), 0.20, 0.0005, normal=n1)
    return m


def grit(name="grit"):
    m, nt, b = _new(name)
    r = _n(nt, "ShaderNodeObjectInfo").outputs["Random"]
    n = _noise(nt, _obj(nt), 60.0, 3.0, 0.6)
    _link(nt, _mix(nt, _maprange(nt, n, 0.3, 0.7, 0.0, 1.0), (0.105, 0.092, 0.066), (0.300, 0.258, 0.182)), b.inputs["Base Color"])
    _ = r
    b.inputs["Roughness"].default_value = 0.9
    return m


# ---------------------------------------------------------------- the window

def frosted_glass(name="window glass", x0=-1.92, x1=-1.18, z0=1.83, z1=2.13, rgb=(0.50, 0.85, 0.94), low=(0.30, 0.66, 0.50), strength=1.0):
    """The pane as the camera sees it from inside at night: rimed glass holding the cold light behind it. Brighter toward
    the top where the sky is, thick rime creeping in from the frame and up from the sill, the soft dark of grass
    outside along the bottom. An emission, so its brightness is a number (node "glow"); lit things are lit by the
    light just inside it, not by this mesh."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    M[name] = m
    nt = m.node_tree
    for n in [n for n in nt.nodes if n.type != "OUTPUT_MATERIAL"]:
        nt.nodes.remove(n)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    gz = _maprange(nt, z, z0, z1, 0.0, 1.0)
    sky = _maprange(nt, gz, 0.0, 1.0, 0.50, 1.0)
    # rime: distance to the frame, broken by a ferny noise
    xm = (x0 + x1) / 2
    dx = _math(nt, "MINIMUM", _math(nt, "SUBTRACT", x, x0), _math(nt, "SUBTRACT", x1, x))
    dx = _math(nt, "MINIMUM", dx, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", x, xm)))
    dz = _math(nt, "MINIMUM", _math(nt, "SUBTRACT", z, z0), _math(nt, "SUBTRACT", z1, z))
    de = _math(nt, "MINIMUM", dx, dz)
    fern = _noise(nt, o, 34.0, 8.0, 0.74)
    rime = _maprange(nt, _add(nt, de, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", fern, 0.5), -0.13)), 0.0, 0.085, 1.0, 0.0, smooth=True)
    needle = _maprange(nt, _noise(nt, o, 260.0, 5.0, 0.75), 0.35, 0.7, 0.72, 1.18)
    # grass: tall soft blades against the light, only low in the pane
    lean = _math(nt, "MULTIPLY", _noise(nt, o, 3.0, 2.0, 0.5), 0.10)
    bl = _noise(nt, _comb(nt, _add(nt, x, lean, _math(nt, "MULTIPLY", z, 0.18)), 0.0, 0.0), 42.0, 2.0, 0.5)
    tall = _maprange(nt, _noise(nt, _comb(nt, x, 0.0, 3.0), 17.0, 2.0, 0.5), 0.3, 0.7, 0.20, 0.85)
    grass = _mul(nt, _maprange(nt, bl, 0.50, 0.62, 0.0, 1.0, smooth=True), _maprange(nt, _math(nt, "SUBTRACT", tall, gz), 0.0, 0.35, 0.0, 1.0, smooth=True))
    lum = _mul(nt, sky, _maprange(nt, rime, 0.0, 1.0, 0.86, 1.12), needle, _maprange(nt, grass, 0.0, 1.0, 1.0, 0.42),
               _maprange(nt, _noise(nt, o, 7.0, 4.0, 0.6), 0.3, 0.7, 0.78, 1.12))
    g = _n(nt, "ShaderNodeValue")
    g.name = "glow"
    g.outputs[0].default_value = strength
    em = _n(nt, "ShaderNodeEmission")
    _link(nt, _mix(nt, _maprange(nt, gz, 0.0, 0.62, 0.0, 1.0, smooth=True), low, rgb), em.inputs["Color"])       # greener low down, off the grass
    _link(nt, _math(nt, "MULTIPLY", lum, g.outputs[0]), em.inputs["Strength"])
    _link(nt, em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.cycles.emission_sampling = "FRONT"
    return m


def frame_steel(name="window steel"):
    m, nt, b = _new(name)
    o = _world(nt)
    n = _noise(nt, o, 40.0, 5.0, 0.7)
    rust = _maprange(nt, _noise(nt, o, 14.0, 5.0, 0.7), 0.47, 0.58, 0.0, 1.0)
    col = _mix(nt, _maprange(nt, n, 0.3, 0.7, 0.0, 1.0), (0.070, 0.105, 0.090), (0.130, 0.180, 0.150))                    # what is left of its green paint
    _link(nt, _mix(nt, _math(nt, "MULTIPLY", rust, 0.9), col, _mix(nt, n, (0.070, 0.030, 0.015), (0.185, 0.080, 0.034))), b.inputs["Base Color"])
    _link(nt, _maprange(nt, n, 0.3, 0.7, 0.45, 0.72), b.inputs["Roughness"])
    _bump(nt, b, _add(nt, n, _math(nt, "MULTIPLY", rust, 0.6)), 0.25, 0.0006)
    return m


# ---------------------------------------------------------------- timber, iron

def pine(name, light, darkc, rough=(0.66, 0.86), dirt=0.45, saw=False):
    """Old softwood, the grain along the piece's own X, every piece cut from a different place: growth rings as long
    figure, a few knots, dirt in the pores, edges handled paler."""
    m, nt, b = _new(name)
    o = _obj(nt)
    r = _n(nt, "ShaderNodeObjectInfo").outputs["Random"]
    sh = _n(nt, "ShaderNodeVectorMath", operation="ADD")
    _link(nt, o, sh.inputs[0])
    _link(nt, _comb(nt, _math(nt, "MULTIPLY", r, 37.0), _math(nt, "MULTIPLY", r, 11.0), _math(nt, "MULTIPLY", r, 23.0)), sh.inputs[1])
    v = sh.outputs[0]
    warp = _noise(nt, v, 2.2, 3.0, 0.5, mapping=(0.7, 3.0, 3.0))
    wx, wy, wz = _xyz(nt, v)
    rings = _math(nt, "SINE", _math(nt, "MULTIPLY", _add(nt, wy, wz, _math(nt, "MULTIPLY", warp, 0.10)), 640.0))
    late = _maprange(nt, rings, 0.1, 1.0, 0.0, 1.0, smooth=True)
    fibre = _noise(nt, v, 1.0, 5.0, 0.66, mapping=(5.0, 260.0, 260.0))
    knot = _vor(nt, _n_scale(nt, v, (3.0, 9.0, 9.0)), 1.0)
    kd = knot.outputs["Distance"]
    kn = _mul(nt, _maprange(nt, kd, 0.05, 0.17, 1.0, 0.0, smooth=True), _maprange(nt, _xyz(nt, knot.outputs["Color"])[0], 0.62, 0.66, 0.0, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", late, 0.55), light, darkc)
    col = _mix(nt, _maprange(nt, fibre, 0.45, 0.72, 0.0, 0.55), col, tuple(c * 0.55 for c in darkc))
    col = _mix(nt, _math(nt, "MULTIPLY", kn, 0.8), col, tuple(c * 0.45 for c in darkc))
    grime = _maprange(nt, _noise(nt, v, 7.0, 6.0, 0.68), 0.42, 0.66, 0.0, dirt)
    col = _mix(nt, grime, col, tuple(c * 0.4 for c in darkc))
    col = _mix(nt, 1.0, col, _mix(nt, r, (0.78, 0.78, 0.79), (1.14, 1.13, 1.12)), blend="MULTIPLY")
    edge = _maprange(nt, _n(nt, "ShaderNodeNewGeometry").outputs["Pointiness"], 0.53, 0.60, 0.0, 0.45)
    col = _mix(nt, edge, col, tuple(min(1.0, c * 1.35) for c in light))
    _link(nt, col, b.inputs["Base Color"])
    _link(nt, _maprange(nt, fibre, 0.3, 0.7, rough[0], rough[1]), b.inputs["Roughness"])
    _spec(b, 0.3)
    h = _add(nt, _math(nt, "MULTIPLY", late, 0.45), _math(nt, "MULTIPLY", fibre, -0.9), _math(nt, "MULTIPLY", kn, 0.5))
    if saw:
        h = _add(nt, h, _math(nt, "MULTIPLY", _math(nt, "SINE", _math(nt, "MULTIPLY", _add(nt, wx, _math(nt, "MULTIPLY", wy, 0.3)), 900.0)), 0.16))
    _bump(nt, b, h, 0.42, 0.0010)
    return m


def _n_scale(nt, v, s):
    mp = _n(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = s
    _link(nt, v, mp.inputs["Vector"])
    return mp.outputs["Vector"]


def iron(name="cast iron", rgb=(0.052, 0.062, 0.057)):
    """Rust-brown all over in several ages of rust, some of the black varnish still on."""
    m, nt, b = _new(name)
    o = _world(nt)
    n = _noise(nt, o, 9.0, 6.0, 0.68)
    scale = _maprange(nt, _noise(nt, o, 11.0, 8.0, 0.70, offset=(3.0, 1.0, 2.0)), 0.40, 0.54, 0.0, 1.0)
    fresh = _maprange(nt, _noise(nt, o, 34.0, 6.0, 0.70), 0.42, 0.66, 0.0, 1.0)
    col = _mix(nt, _maprange(nt, n, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.7 for c in rgb), tuple(c * 1.45 for c in rgb))
    _link(nt, _mix(nt, _math(nt, "MULTIPLY", scale, 0.95), col, _mix(nt, fresh, (0.092, 0.038, 0.018), (0.215, 0.092, 0.038))), b.inputs["Base Color"])
    _link(nt, _add(nt, _maprange(nt, n, 0.3, 0.7, 0.40, 0.60), _math(nt, "MULTIPLY", scale, 0.22)), b.inputs["Roughness"])
    _spec(b, 0.5)
    _bump(nt, b, _add(nt, _math(nt, "MULTIPLY", scale, 0.7), _noise(nt, o, 160.0, 3.0, 0.7)), 0.35, 0.0008)
    return m


def nail(name="nail"):
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = (0.085, 0.040, 0.022, 1)
    b.inputs["Roughness"].default_value = 0.6
    b.inputs["Metallic"].default_value = 0.6
    return m


# ---------------------------------------------------------------- the blanket

# the stripe woven across the blanket near both ends: (metres from the end, half width)
STRIPES, RED = ((0.103, 0.0235), (0.1405, 0.0032), (0.0655, 0.0032)), (0.330, 0.046, 0.034)


def wool(name="wool", rgb=(0.500, 0.262, 0.058), pitch=0.0021):
    """Felted ochre wool with a dull red stripe: a soft two-and-two twill (in the cloth's own UV metres, so it follows the
    folds), yarns of slightly different dye, a nap that blurs the weave, a darker hem band with its stitches at the cloth's edges."""
    m, nt, b = _new(name)
    tc = _n(nt, "ShaderNodeUVMap")
    tc.uv_map = "UVMap"
    uv = tc.outputs["UV"]
    u, v, _ = _xyz(nt, uv)
    o = _world(nt)
    wob = _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", _noise(nt, uv, 90.0, 3.0, 0.6), 0.5), 0.0016)
    uu, vv = _add(nt, u, wob), _add(nt, v, wob)
    k = 2.0 * math.pi / pitch
    # yarns: the warp shows for two, the weft for two, one step along each row
    warp = _maprange(nt, _math(nt, "COSINE", _math(nt, "MULTIPLY", uu, k)), -1.0, 1.0, 0.0, 1.0)
    weft = _maprange(nt, _math(nt, "COSINE", _math(nt, "MULTIPLY", vv, k)), -1.0, 1.0, 0.0, 1.0)
    diag = _maprange(nt, _math(nt, "SINE", _math(nt, "MULTIPLY", _add(nt, uu, vv), k / 4.0)), -0.35, 0.35, 0.0, 1.0, smooth=True)
    weave = _add(nt, _math(nt, "MULTIPLY", warp, diag), _math(nt, "MULTIPLY", weft, _inv(nt, diag)))
    yu = _wn(nt, _math(nt, "FLOOR", _math(nt, "DIVIDE", uu, pitch)), 3.0)
    yv = _wn(nt, _math(nt, "FLOOR", _math(nt, "DIVIDE", vv, pitch)), 7.0)
    yarn = _add(nt, _math(nt, "MULTIPLY", yu, diag), _math(nt, "MULTIPLY", yv, _inv(nt, diag)))
    nap = _noise(nt, uv, 900.0, 5.0, 0.75)
    fleck = _noise(nt, uv, 1500.0, 2.0, 0.6, mapping=(1.0, 0.22, 1.0))
    c = lambda s: tuple(x * s for x in rgb)                                                             # noqa: E731
    col = _mix(nt, yarn, c(0.72), c(1.22))
    col = _mix(nt, _maprange(nt, weave, 0.15, 0.75, 0.55, 0.0), col, c(0.42))
    col = _mix(nt, _maprange(nt, nap, 0.35, 0.68, 0.0, 0.45), col, c(1.42))
    col = _mix(nt, _maprange(nt, fleck, 0.62, 0.72, 0.0, 0.55), col, c(0.34))
    col = _mix(nt, _maprange(nt, _noise(nt, uv, 5.0, 5.0, 0.6), 0.35, 0.7, 0.0, 0.32), col, c(0.62))
    # faded where it has been handled and lain on; then the stripe: red weft over the ochre warp, its edge on whole yarns
    col = _mix(nt, _maprange(nt, _noise(nt, uv, 2.6, 5.0, 0.6, offset=(3.0, 1.0, 0.0)), 0.48, 0.70, 0.0, 0.40), col, (0.560, 0.370, 0.140))
    vy = _math(nt, "MULTIPLY", _math(nt, "FLOOR", _math(nt, "DIVIDE", vv, pitch)), pitch)
    end = _math(nt, "MINIMUM", vy, _math(nt, "SUBTRACT", 2.0, vy))
    red = None
    for at, half in STRIPES:
        k_ = _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", end, at)), half - 0.0004, half + 0.0004, 1.0, 0.0)
        red = k_ if red is None else _math(nt, "MAXIMUM", red, k_)
    red = _math(nt, "MULTIPLY", red, _maprange(nt, diag, 0.0, 1.0, 0.97, 0.66))
    col = _mix(nt, red, col, _mix(nt, 1.0, col, tuple(q / w for q, w in zip(RED, rgb)), blend="MULTIPLY"))
    # hem: 14 mm turned edge, a line of stitches along it
    eu = _math(nt, "MINIMUM", u, _math(nt, "SUBTRACT", 1.40, u))
    ev = _math(nt, "MINIMUM", v, _math(nt, "SUBTRACT", 2.00, v))
    ed = _math(nt, "MINIMUM", eu, ev)
    hem = _maprange(nt, ed, 0.0135, 0.0150, 1.0, 0.0)
    st_line = _mul(nt, _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", ed, 0.0115)), 0.0005, 0.0011, 1.0, 0.0),
                   _maprange(nt, _math(nt, "SINE", _math(nt, "MULTIPLY", _add(nt, u, v), 2 * math.pi / 0.0062)), -0.2, 0.1, 0.0, 1.0))
    col = _mix(nt, _math(nt, "MULTIPLY", hem, 0.42), col, c(0.45))
    col = _mix(nt, _math(nt, "MULTIPLY", st_line, 0.8), col, c(1.7))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    _spec(b, 0.15)
    b.inputs["Sheen Weight"].default_value = 0.30
    b.inputs["Sheen Roughness"].default_value = 0.55
    _link(nt, _mix(nt, red, (0.95, 0.74, 0.40), (0.85, 0.36, 0.28)), b.inputs["Sheen Tint"])
    n0 = _bump(nt, None, _noise(nt, uv, 26.0, 5.0, 0.62), 0.55, 0.0045)                  # the cloth's own unevenness
    n1 = _bump(nt, None, _add(nt, weave, _math(nt, "MULTIPLY", hem, 0.8), _math(nt, "MULTIPLY", st_line, 0.7)), 0.85, 0.00085, normal=n0)
    _bump(nt, b, nap, 0.55, 0.0006, normal=n1)
    _ = o
    return m


def wool_fibre(name="wool fibre", rgb=(0.560, 0.320, 0.092), red=(0.360, 0.070, 0.050)):
    m, nt, b = _new(name)
    r = _n(nt, "ShaderNodeHairInfo").outputs["Random"]
    on = _n(nt, "ShaderNodeAttribute", attribute_name="red").outputs["Fac"]                  # 1 on fibres rooted in the stripe
    _link(nt, _mix(nt, on, _mix(nt, r, tuple(c * 0.45 for c in rgb), tuple(c * 1.25 for c in rgb)), _mix(nt, r, tuple(c * 0.5 for c in red), tuple(c * 1.2 for c in red))),
          b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8
    _spec(b, 0.2)
    return m


# ---------------------------------------------------------------- the phone

def phone_body(name="phone body"):
    m, nt, b = _new(name)
    o = _obj(nt)
    n = _noise(nt, o, 900.0, 2.0, 0.6)
    _link(nt, _mix(nt, n, (0.085, 0.092, 0.094), (0.130, 0.139, 0.142)), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.75
    _link(nt, _maprange(nt, n, 0.3, 0.7, 0.30, 0.42), b.inputs["Roughness"])
    return m


def phone_face(name, disp=None):
    """Black glass. With `disp` (display half sizes and corner radius) it carries a panel behind it: the node
    `screen_strength` lights it an even neutral white inside rounded corners (0 leaves black glass), and `corner_cut` = 1
    takes away the sheet's square corners, which from low down stand out over the phone's round ones."""
    m, nt, b = _new(name)
    o = _obj(nt)
    b.inputs["Base Color"].default_value = (0.0045, 0.0048, 0.0055, 1)
    smear = _maprange(nt, _noise(nt, o, 38.0, 5.0, 0.62, mapping=(1.0, 0.45, 1.0)), 0.40, 0.72, 0.045, 0.12)
    _link(nt, smear, b.inputs["Roughness"])                      # a little finger grease, so the glass is not a mirror
    _spec(b, 0.45)
    if disp:
        hw, hl, r = disp
        x, y, _ = _xyz(nt, o)
        qx = _math(nt, "MAXIMUM", _math(nt, "SUBTRACT", _math(nt, "ABSOLUTE", x), hw - r), 0.0)
        qy = _math(nt, "MAXIMUM", _math(nt, "SUBTRACT", _math(nt, "ABSOLUTE", y), hl - r), 0.0)
        d = _math(nt, "SQRT", _add(nt, _math(nt, "MULTIPLY", qx, qx), _math(nt, "MULTIPLY", qy, qy)))
        inside = _maprange(nt, d, r - 0.0002, r + 0.0001, 1.0, 0.0)
        s = _n(nt, "ShaderNodeValue")
        s.name = "screen_strength"
        s.outputs[0].default_value = 0.0
        b.inputs["Emission Color"].default_value = (1.0, 1.0, 1.0, 1.0)
        _link(nt, _math(nt, "MULTIPLY", inside, s.outputs[0]), b.inputs["Emission Strength"])
        cut = _n(nt, "ShaderNodeValue")
        cut.name = "corner_cut"
        cut.outputs[0].default_value = 0.0
        _link(nt, _inv(nt, _math(nt, "MULTIPLY", _inv(nt, inside), cut.outputs[0])), b.inputs["Alpha"])
        m.cycles.emission_sampling = "NONE"                      # the light above the glass does the lighting
    return m


def build():
    wall_concrete()
    wall_concrete("wall mint", paint=True)
    floor_concrete()
    grit()
    frosted_glass()
    frame_steel()
    pine("crate pine", (0.238, 0.208, 0.166), (0.116, 0.096, 0.073))
    pine("joist pine", (0.265, 0.190, 0.108), (0.130, 0.084, 0.043), dirt=0.6, saw=True)
    iron()
    nail()
    wool()
    wool_fibre()
    phone_body()
    phone_face("phone bezel")
    phone_face("phone screen", disp=(0.0345, 0.0745, 0.0068))
    # what each surface throws back into the room: its own colour, a little purer than its average
    for k, rgb in (("wall concrete", (0.150, 0.186, 0.162)), ("wall mint", (0.215, 0.352, 0.262)), ("floor concrete", (0.142, 0.138, 0.104)),
                   ("crate pine", (0.150, 0.128, 0.098)), ("joist pine", (0.135, 0.093, 0.050)), ("cast iron", (0.115, 0.052, 0.025)),
                   ("wool", (0.380, 0.192, 0.045)), ("grit", (0.190, 0.165, 0.118))):
        cheap_bounce(M[k], rgb)
    return M


def reflection_card(name="glass card", rgb=(0.52, 0.87, 0.95), pane=17.0, base=1.6, at=(0.045, -0.085), turn=-17.0, half=(0.095, 0.105)):
    """What the black glass of the phone mirrors (metres, from the card's middle; +x is the frame's left, -y its top): the
    window's two soft panes across the upper left of the display, over a faint slope of light. at, turn, half: where the
    window's middle lies on the card, how it is turned (degrees), its half sizes."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    M[name] = m
    nt = m.node_tree
    for n in [n for n in nt.nodes if n.type != "OUTPUT_MATERIAL"]:
        nt.nodes.remove(n)
    mp = _n(nt, "ShaderNodeMapping")
    mp.vector_type = "TEXTURE"
    mp.inputs["Location"].default_value = (*at, 0.0)
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(turn))
    tc = _n(nt, "ShaderNodeTexCoord")
    _link(nt, tc.outputs["Object"], mp.inputs["Vector"])
    x, y, _ = _xyz(nt, mp.outputs["Vector"])
    ax, ay = _math(nt, "ABSOLUTE", x, 0.0), _math(nt, "ABSOLUTE", y, 0.0)
    soft = 0.016
    k = _maprange(nt, ax, half[0], half[0] + soft, 1.0, 0.0, smooth=True)
    k = _math(nt, "MULTIPLY", k, _maprange(nt, ay, half[1], half[1] + soft, 1.0, 0.0, smooth=True))
    k = _math(nt, "MULTIPLY", k, _maprange(nt, ax, 0.004, 0.004 + soft * 0.7, 0.0, 1.0, smooth=True))
    ox, oy, _ = _xyz(nt, tc.outputs["Object"])
    slope = _maprange(nt, _math(nt, "SUBTRACT", ox, _math(nt, "MULTIPLY", oy, 0.7)), -0.22, 0.26, 0.15, 1.0, smooth=True)
    em = _n(nt, "ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1.0)
    _link(nt, _add(nt, _math(nt, "MULTIPLY", k, pane), _math(nt, "MULTIPLY", slope, base)), em.inputs["Strength"])
    _link(nt, em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    return m
