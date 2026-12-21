"""Materials for Logan Canyon at the end of dusk (Cycles, Principled BSDF).

Limestone and scree (world space: bedding bands, cracks, a wet dark line along the river, moss and needle litter where
the ground lies flatter), the river (clear water over a black bed: a flowing ripple drawn out along the current in the
mesh's UVs, and the rings that spread from one point in the slack water by the bank, set per camera), asphalt (fine
aggregate, crack sealant, a worn double centre line and edge lines, polished wheel tracks), gravel, galvanised W-beam,
steel posts, conifers, the vehicle's paint, glass and lamps, the phone's amber glow. Every solid surface far from the
camera fades into a shared aerial-perspective group (`canyon fog`): the canyon's air, cold blue-grey, so the walls
step back in depth instead of turning into one black.
"""
import bpy  # noqa: F401

M = {}
FOG = {}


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


def _noise(nt, vec, scale, detail=2.0, rough=0.5, mapping=None, kind="FBM"):
    n = _n(nt, "ShaderNodeTexNoise")
    try:
        n.noise_type = kind
    except (AttributeError, TypeError):
        pass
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


def _voronoi(nt, vec, scale, feature="DISTANCE_TO_EDGE"):
    n = _n(nt, "ShaderNodeTexVoronoi")
    n.feature = feature
    n.inputs["Scale"].default_value = scale
    _link(nt, vec, n.inputs["Vector"])
    return n.outputs["Distance"]


def _world(nt):
    return _n(nt, "ShaderNodeNewGeometry").outputs["Position"]


def _xyz(nt, vec):
    s = _n(nt, "ShaderNodeSeparateXYZ")
    _link(nt, vec, s.inputs["Vector"])
    return s.outputs["X"], s.outputs["Y"], s.outputs["Z"]


def _bump(nt, b, height, strength, distance, normal=None):
    n = _n(nt, "ShaderNodeBump")
    n.inputs["Strength"].default_value = strength
    n.inputs["Distance"].default_value = distance
    _link(nt, height, n.inputs["Height"])
    if normal is not None:
        _link(nt, normal, n.inputs["Normal"])
    _link(nt, n.outputs["Normal"], b.inputs["Normal"])
    return n


def _uv(nt):
    return _n(nt, "ShaderNodeTexCoord").outputs["UV"]


# ---------------------------------------------------------------- aerial perspective
def fog_group():
    if "canyon fog" in bpy.data.node_groups:
        return bpy.data.node_groups["canyon fog"]
    g = bpy.data.node_groups.new("canyon fog", "ShaderNodeTree")
    g.interface.new_socket(name="Shader", in_out="INPUT", socket_type="NodeSocketShader")
    g.interface.new_socket(name="Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    gi = g.nodes.new("NodeGroupInput")
    go = g.nodes.new("NodeGroupOutput")
    cam = g.nodes.new("ShaderNodeCameraData")
    d = cam.outputs["View Distance"]
    k = g.nodes.new("ShaderNodeMath")
    k.operation = "DIVIDE"
    k.name = "fog_D"
    g.links.new(d, k.inputs[0])
    k.inputs[1].default_value = 420.0
    e = g.nodes.new("ShaderNodeMath")
    e.operation = "MULTIPLY"
    g.links.new(k.outputs[0], e.inputs[0])
    e.inputs[1].default_value = -1.0
    x = g.nodes.new("ShaderNodeMath")
    x.operation = "EXPONENT"
    g.links.new(e.outputs[0], x.inputs[0])
    f = g.nodes.new("ShaderNodeMath")
    f.operation = "SUBTRACT"
    f.inputs[0].default_value = 1.0
    g.links.new(x.outputs[0], f.inputs[1])
    mx = g.nodes.new("ShaderNodeMath")
    mx.operation = "MULTIPLY"
    mx.name = "fog_max"
    g.links.new(f.outputs[0], mx.inputs[0])
    mx.inputs[1].default_value = 0.85
    # the air is thinner higher up: the cliff tops keep a little more of their own tone
    geo = g.nodes.new("ShaderNodeNewGeometry")
    sep = g.nodes.new("ShaderNodeSeparateXYZ")
    g.links.new(geo.outputs["Position"], sep.inputs[0])
    hz = g.nodes.new("ShaderNodeMapRange")
    hz.inputs["From Min"].default_value, hz.inputs["From Max"].default_value = 0.0, 260.0
    hz.inputs["To Min"].default_value, hz.inputs["To Max"].default_value = 1.0, 0.72
    g.links.new(sep.outputs["Z"], hz.inputs["Value"])
    fm = g.nodes.new("ShaderNodeMath")
    fm.operation = "MULTIPLY"
    g.links.new(mx.outputs[0], fm.inputs[0])
    g.links.new(hz.outputs["Result"], fm.inputs[1])
    em = g.nodes.new("ShaderNodeEmission")
    em.name = "fog_col"
    em.inputs["Color"].default_value = (0.075, 0.10, 0.15, 1)
    em.inputs["Strength"].default_value = 1.0
    ms = g.nodes.new("ShaderNodeMixShader")
    g.links.new(fm.outputs[0], ms.inputs[0])
    g.links.new(gi.outputs[0], ms.inputs[1])
    g.links.new(em.outputs[0], ms.inputs[2])
    g.links.new(ms.outputs[0], go.inputs[0])
    FOG["group"] = g
    return g


def set_fog(distance=520.0, maximum=0.62, colour=(0.27, 0.36, 0.53), strength=1.0):
    g = fog_group()
    g.nodes["fog_D"].inputs[1].default_value = distance
    g.nodes["fog_max"].inputs[1].default_value = maximum
    g.nodes["fog_col"].inputs["Color"].default_value = (*colour, 1)
    g.nodes["fog_col"].inputs["Strength"].default_value = strength


def fogged(m):
    """Route a material's surface through the shared aerial-perspective group."""
    nt = m.node_tree
    out = nt.nodes["Material Output"]
    src = out.inputs["Surface"].links[0].from_socket
    gn = nt.nodes.new("ShaderNodeGroup")
    gn.node_tree = fog_group()
    nt.links.new(src, gn.inputs[0])
    nt.links.new(gn.outputs[0], out.inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    return m


# ---------------------------------------------------------------- the canyon's rock and ground
def rock(name="limestone"):
    """Bedded grey limestone on the steep faces: horizontal beds as ledges (a wavering saw-profile Wave texture, so each
    bed has a lit lip and a shadowed undercut), blocky jointing from Voronoi cells 1-2 m across whose edges are cracks,
    albedo varied block by block between about 0.07 and 0.15, rough (0.85-0.95). Scree, needle litter and moss where
    the ground lies flatter; dark and wet along the water; black and slick below it."""
    m, nt, b = _new(name)
    o = _world(nt)
    x, y, z = _xyz(nt, o)
    geo = _n(nt, "ShaderNodeNewGeometry")
    nz = _xyz(nt, geo.outputs["Normal"])[2]

    def wave(scale, dist, detail, dscale, profile="SAW"):
        n = _n(nt, "ShaderNodeTexWave")
        n.wave_type = "BANDS"
        n.bands_direction = "Z"
        n.wave_profile = profile
        n.inputs["Scale"].default_value = scale
        n.inputs["Distortion"].default_value = dist
        n.inputs["Detail"].default_value = detail
        n.inputs["Detail Scale"].default_value = dscale
        _link(nt, o, n.inputs["Vector"])
        return n.outputs["Fac"]
    # beds about 2.4 m and 0.7 m thick (Wave bands along z: period 2 pi / (20 scale))
    bed = wave(0.13, 6.0, 3.0, 0.5)
    thin = wave(0.45, 3.0, 2.0, 0.8, profile="SIN")
    # blocky jointing: cells flattened along the bedding
    jm = _n(nt, "ShaderNodeMapping")
    jm.inputs["Scale"].default_value = (1.0, 1.0, 2.2)
    _link(nt, o, jm.inputs["Vector"])
    vo = _n(nt, "ShaderNodeTexVoronoi")
    vo.feature = "F1"
    vo.inputs["Scale"].default_value = 0.65
    _link(nt, jm.outputs["Vector"], vo.inputs["Vector"])
    cell = vo.outputs["Distance"]
    cell_rnd = _xyz(nt, vo.outputs["Color"])[0]
    ve = _n(nt, "ShaderNodeTexVoronoi")
    ve.feature = "DISTANCE_TO_EDGE"
    ve.inputs["Scale"].default_value = 0.65
    _link(nt, jm.outputs["Vector"], ve.inputs["Vector"])
    joint = _maprange(nt, ve.outputs["Distance"], 0.0, 0.035, 1.0, 0.0)
    jmask = _maprange(nt, _noise(nt, o, 0.12, 2.0, 0.5), 0.38, 0.6, 0.0, 1.0)
    # (fix round 1, preview 2) joints, blocks and ledges belong to the steep faces only: on a smooth middling slope
    # they read as cracked mud or tiles, so they fade out from about 70 to 45 degrees of slope
    soft = _maprange(nt, nz, 0.35, 0.70, 0.0, 1.0, smooth=True)
    keep = _math(nt, "SUBTRACT", 1.0, soft)
    joint = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", joint, jmask), keep)
    # albedo: block by block 0.07-0.15, the beds alternating a little, mottled
    col = _mix(nt, _math(nt, "MULTIPLY", cell_rnd, keep), (0.070, 0.068, 0.066), (0.150, 0.146, 0.140))
    col = _mix(nt, _math(nt, "MULTIPLY", _maprange(nt, thin, 0.2, 0.8, 0.0, 1.0), 0.35), col, (0.085, 0.083, 0.080))
    mott = _maprange(nt, _noise(nt, o, 0.9, 5.0, 0.6), 0.35, 0.65, 0.0, 1.0)
    col = _mix(nt, _math(nt, "MULTIPLY", mott, 0.35), col, (0.075, 0.073, 0.070))
    # streaks of dark water stain running down the faces
    st = _maprange(nt, _noise(nt, o, 1.0, 3.0, 0.6, mapping=(0.6, 0.6, 0.04)), 0.55, 0.72, 0.0, 0.7, smooth=True)
    col = _mix(nt, st, col, (0.055, 0.054, 0.052))
    # the underside of each bed (the saw's drop) and the joints read darker
    under = _maprange(nt, bed, 0.0, 0.12, 1.0, 0.0)
    col = _mix(nt, _math(nt, "MULTIPLY", under, 0.45), col, (0.045, 0.044, 0.043))
    col = _mix(nt, _math(nt, "MULTIPLY", joint, 0.55), col, (0.035, 0.034, 0.033))
    # flatter ground: litter and moss, desaturated
    flat = _maprange(nt, nz, 0.55, 0.80, 0.0, 1.0, smooth=True)
    floor = _mix(nt, _maprange(nt, _noise(nt, o, 0.7, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0),
                 (0.030, 0.031, 0.026), (0.058, 0.057, 0.047))
    col = _mix(nt, flat, col, floor)
    # under the conifers (UV x = t, metres across the canyon): needle litter in their shade, darker still
    ut = _xyz(nt, _uv(nt))[0]
    shade = _math(nt, "MULTIPLY", _maprange(nt, ut, -14.0, -10.8, 0.5, 1.0),
                  _maprange(nt, ut, 25.0, 31.0, 1.0, 0.7))
    col = _mix(nt, _math(nt, "SUBTRACT", 1.0, shade), col, (0.0, 0.0, 0.0))
    # the wet line along the river and the black bed below the water
    wz = _math(nt, "ADD", z, _math(nt, "MULTIPLY", _noise(nt, o, 1.6, 3.0, 0.6), 0.35))
    wet = _maprange(nt, wz, 0.15, 0.9, 1.0, 0.0, smooth=True)
    col = _mix(nt, _math(nt, "MULTIPLY", wet, 0.75), col, (0.030, 0.034, 0.030))
    _link(nt, col, b.inputs["Base Color"])
    rough = _maprange(nt, _noise(nt, o, 3.0, 3.0, 0.6), 0.3, 0.7, 0.85, 0.95)
    rough = _math(nt, "SUBTRACT", rough, _math(nt, "MULTIPLY", wet, 0.5))
    _link(nt, rough, b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.4
    # relief: ledges from the beds, domed blocks, a broad and a fine noise (0.5-2 m and finer), joints cut in
    h = _math(nt, "MULTIPLY", bed, 0.55)
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", thin, 0.12))
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", cell, -0.35))
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", joint, -0.25))
    h = _math(nt, "MULTIPLY", h, _maprange(nt, soft, 0.0, 1.0, 1.0, 0.15))
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", _noise(nt, o, 1.2, 4.0, 0.55), 0.35))
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", _noise(nt, o, 6.0, 4.0, 0.6), 0.08))
    # flatter ground keeps a gentler relief (litter, not ledges); the bed under the water is smoother still
    h = _math(nt, "MULTIPLY", h, _maprange(nt, flat, 0.0, 1.0, 1.0, 0.35))
    h = _math(nt, "MULTIPLY", h, _maprange(nt, wet, 0.0, 1.0, 1.0, 0.4))
    _bump(nt, b, h, 0.85, 0.30)
    M[name] = fogged(m)
    return m


def boulder(name="boulder"):
    """Rip-rap and river boulders: grey limestone, wetter and darker toward the water."""
    m, nt, b = _new(name)
    o = _world(nt)
    z = _xyz(nt, o)[2]
    info = _n(nt, "ShaderNodeObjectInfo")
    base = _mix(nt, info.outputs["Random"], (0.070, 0.069, 0.066), (0.135, 0.130, 0.124))
    mott = _maprange(nt, _noise(nt, o, 3.0, 5.0, 0.6), 0.3, 0.7, 0.0, 1.0)
    col = _mix(nt, _math(nt, "MULTIPLY", mott, 0.55), base, (0.06, 0.06, 0.058))
    lich = _maprange(nt, _noise(nt, o, 9.0, 3.0, 0.5), 0.62, 0.72, 0.0, 0.5)
    col = _mix(nt, lich, col, (0.26, 0.26, 0.24))
    wet = _maprange(nt, z, 0.1, 1.2, 1.0, 0.0, smooth=True)
    col = _mix(nt, _math(nt, "MULTIPLY", wet, 0.8), col, (0.028, 0.03, 0.028))
    _link(nt, col, b.inputs["Base Color"])
    rough = _maprange(nt, _noise(nt, o, 7.0, 3.0, 0.6), 0.3, 0.7, 0.55, 0.85)
    _link(nt, _math(nt, "SUBTRACT", rough, _math(nt, "MULTIPLY", wet, 0.4)), b.inputs["Roughness"])
    h = _math(nt, "ADD", _noise(nt, o, 14.0, 5.0, 0.62), _math(nt, "MULTIPLY", _noise(nt, o, 3.0, 3.0, 0.5), 1.4))
    _bump(nt, b, h, 0.65, 0.035)
    M[name] = fogged(m)
    return m


# ---------------------------------------------------------------- the river
def water(eddy_uv, name="river"):
    """Clear fast water over a black bed. UV = (t, s) in metres. A current ripple drawn out along s; rings round
    `eddy_uv` whose front radius, wavelength and height are set per camera through the nodes `ring_r0`, `ring_r1`,
    `ring_amp`; the current is calmer in the eddy."""
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = (0.75, 0.82, 0.84, 1)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = 1.333
    b.inputs["Roughness"].default_value = 0.08
    b.inputs["Specular IOR Level"].default_value = 0.85
    # the river is a closed slab: what goes in is absorbed within a metre, so the water reads black and only its
    # surface (the sky it reflects, the rings) and what lies just under it show
    ab = _n(nt, "ShaderNodeVolumeAbsorption")
    ab.name = "absorb"
    ab.inputs["Color"].default_value = (0.32, 0.40, 0.46, 1)
    ab.inputs["Density"].default_value = 3.2
    # a faint cold scatter in the water (only the close shot turns it on): depth falls off into blue-grey, not black
    sc = _n(nt, "ShaderNodeVolumeScatter")
    sc.name = "scatter"
    sc.inputs["Color"].default_value = (0.55, 0.64, 0.72, 1)
    sc.inputs["Density"].default_value = 0.0
    sc.inputs["Anisotropy"].default_value = 0.45
    vadd = _n(nt, "ShaderNodeAddShader")
    _link(nt, ab.outputs[0], vadd.inputs[0])
    _link(nt, sc.outputs[0], vadd.inputs[1])
    _link(nt, vadd.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    uv = _uv(nt)
    u, v, _ = _xyz(nt, uv)
    # distance from the ring centre (set per camera: where the phone went in)
    cu = _n(nt, "ShaderNodeValue")
    cu.name = "ring_cu"
    cu.outputs[0].default_value = eddy_uv[1]
    cv = _n(nt, "ShaderNodeValue")
    cv.name = "ring_cv"
    cv.outputs[0].default_value = eddy_uv[0]
    du = _math(nt, "SUBTRACT", u, cu.outputs[0])
    dv = _math(nt, "SUBTRACT", v, cv.outputs[0])
    r = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", du, du), _math(nt, "MULTIPLY", dv, dv)))
    # the current: long ripples across the flow, short chop, both moving down +s; calmer in the eddy and near banks
    # (fix round 1) low frequency only: the high octaves of the old ripple tore the mirrored rim into streaks
    mp = _n(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 0.4, 1.0)
    _link(nt, uv, mp.inputs["Vector"])
    flow = _noise(nt, mp.outputs["Vector"], 2.5, 1.5, 0.5)
    chop = _noise(nt, uv, 5.0, 1.0, 0.5, mapping=(1.0, 0.5, 1.0))
    au = _math(nt, "ABSOLUTE", u)
    bank = _maprange(nt, au, 6.0, 8.6, 1.0, 0.45)
    calm = _maprange(nt, r, 1.2, 4.8, 0.12, 1.0, smooth=True)
    ca = _n(nt, "ShaderNodeValue")
    ca.name = "chop_amp"
    ca.outputs[0].default_value = 0.35
    cur = _math(nt, "MULTIPLY", _math(nt, "ADD", flow, _math(nt, "MULTIPLY", chop, ca.outputs[0])),
                _math(nt, "MULTIPLY", calm, bank))
    fa = _n(nt, "ShaderNodeValue")
    fa.name = "flow_amp"
    fa.outputs[0].default_value = 1.0
    cur = _math(nt, "MULTIPLY", cur, fa.outputs[0])
    # rings: a decaying wave train between the inner and the outer front
    r0 = _n(nt, "ShaderNodeValue")
    r0.name = "ring_r0"
    r0.outputs[0].default_value = 0.1
    r1 = _n(nt, "ShaderNodeValue")
    r1.name = "ring_r1"
    r1.outputs[0].default_value = 1.4
    amp = _n(nt, "ShaderNodeValue")
    amp.name = "ring_amp"
    amp.outputs[0].default_value = 1.0
    lam = _n(nt, "ShaderNodeValue")
    lam.name = "ring_lambda"
    lam.outputs[0].default_value = 0.16
    phase = _math(nt, "MULTIPLY", _math(nt, "DIVIDE", r, lam.outputs[0]), 6.2832)
    wave = _math(nt, "SINE", phase)
    inner = _math(nt, "SUBTRACT", r, r0.outputs[0])
    outer = _math(nt, "SUBTRACT", r1.outputs[0], r)
    e1 = _maprange(nt, inner, 0.0, 0.25, 0.0, 1.0, smooth=True)
    e2 = _maprange(nt, outer, 0.0, 0.18, 0.0, 1.0, smooth=True)
    # the leading rings are the tallest; behind them the train dies away toward the centre
    lf = _n(nt, "ShaderNodeValue")
    lf.name = "ring_lead_f"
    lf.outputs[0].default_value = 1.0
    lb = _n(nt, "ShaderNodeValue")
    lb.name = "ring_lead_b"
    lb.outputs[0].default_value = 0.35
    lead_n = _n(nt, "ShaderNodeMapRange")
    lead_n.inputs["From Min"].default_value, lead_n.inputs["From Max"].default_value = 0.0, 1.2
    _link(nt, outer, lead_n.inputs["Value"])
    _link(nt, lf.outputs[0], lead_n.inputs["To Min"])
    _link(nt, lb.outputs[0], lead_n.inputs["To Max"])
    lead = lead_n.outputs["Result"]
    env = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", e1, e2), lead)
    # the wave flattens as it spreads: 1/sqrt(r)
    spread = _math(nt, "DIVIDE", 0.55, _math(nt, "SQRT", _math(nt, "ADD", r, 0.3)))
    ring = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", wave, env), _math(nt, "MULTIPLY", spread, amp.outputs[0]))
    # rings are fine-scale, the current is broad: different bump distances
    bn = _n(nt, "ShaderNodeBump")
    bn.name = "flow_bump"
    bn.inputs["Strength"].default_value = 0.1
    bn.inputs["Distance"].default_value = 0.5
    _link(nt, cur, bn.inputs["Height"])
    rb = _bump(nt, b, ring, 1.0, 0.006, normal=bn.outputs["Normal"])
    rb.name = "ring_bump"
    M[name] = m
    M["water_nodes"] = nt
    return m


def sky_card(name="sky_card"):
    """What the slack water mirrors when the camera looks straight down: the strip of open sky between the canyon
    rims, its two edges broken by the tree line, dark (the walls) outside it, a slow unevenness inside. Seen only by
    glossy and transmission rays (a mirror image, never by the camera or as diffuse light). Object coordinates: `par`
    runs 0 at the near rim to 1 at the far rim along (card_dx, card_dy) from (card_ax, card_ay); (card_px, card_py)
    runs along the rims (for the tree-line noise). All set per camera."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    o = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    x, y, _ = _xyz(nt, o)
    vals = {}
    for k, v in (("card_ax", 0.0), ("card_ay", -10.0), ("card_dx", 0.0), ("card_dy", 0.05), ("card_px", 0.25),
                 ("card_py", 0.0), ("card_strength", 6.0), ("card_jag", 0.12), ("card_soft", 0.06),
                 ("card_lin", 0.0), ("card_floor", 0.2)):
        n = _n(nt, "ShaderNodeValue")
        n.name = k
        n.outputs[0].default_value = v
        vals[k] = n.outputs[0]
    rx, ry = _math(nt, "SUBTRACT", x, vals["card_ax"]), _math(nt, "SUBTRACT", y, vals["card_ay"])
    par = _math(nt, "ADD", _math(nt, "MULTIPLY", rx, vals["card_dx"]), _math(nt, "MULTIPLY", ry, vals["card_dy"]))
    perp = _math(nt, "ADD", _math(nt, "MULTIPLY", rx, vals["card_px"]), _math(nt, "MULTIPLY", ry, vals["card_py"]))

    def treeline(seed):
        cb = _n(nt, "ShaderNodeCombineXYZ")
        _link(nt, perp, cb.inputs[0])
        cb.inputs[1].default_value = seed
        n = _noise(nt, cb.outputs[0], 1.0, 5.0, 0.55)
        return _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", n, 0.5), vals["card_jag"])

    def edge(v, at, rising):
        mr = _n(nt, "ShaderNodeMapRange")
        mr.interpolation_type = "SMOOTHSTEP"
        _link(nt, v, mr.inputs["Value"])
        _link(nt, _math(nt, "SUBTRACT", at, vals["card_soft"]), mr.inputs["From Min"])
        _link(nt, _math(nt, "ADD", at, vals["card_soft"]), mr.inputs["From Max"])
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = (0.0, 1.0) if rising else (1.0, 0.0)
        return mr.outputs["Result"]
    near = edge(_math(nt, "ADD", par, treeline(3.0)), 0.0, True)
    far = edge(_math(nt, "ADD", par, treeline(41.0)), 1.0, False)
    band = _math(nt, "MULTIPLY", near, far)
    ramp = _maprange(nt, par, 0.0, 1.0, 0.55, 1.0)
    cloud = _maprange(nt, _noise(nt, o, 0.09, 3.0, 0.55), 0.3, 0.7, 0.75, 1.12)
    # a finer unevenness (thin cloud, haze) for the ripples to break up
    fine = _maprange(nt, _noise(nt, o, 0.55, 4.0, 0.6), 0.3, 0.7, 0.84, 1.14)
    k = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", band, ramp), _math(nt, "MULTIPLY", cloud, fine))
    # the walls are not quite black in the mirror: a faint gradient toward the near rim, so rings still read there
    wall = _maprange(nt, par, -0.9, 0.0, 0.0, 1.0)
    wall = _math(nt, "ADD", 0.025, _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", wall, wall), 0.07))
    k = _math(nt, "ADD", _math(nt, "MULTIPLY", k, 0.93), _math(nt, "MULTIPLY", wall, cloud))
    # (fix round 1) the water stills' mode, card_lin = 1: no rim and no tree line, one soft gradient from card_floor at
    # par 0 to 1 at par 1, so the mirror is smooth and every ring crest catches some sky all round the glow
    g = _maprange(nt, par, 0.0, 1.0, 0.0, 1.0, smooth=True)
    g = _math(nt, "ADD", vals["card_floor"], _math(nt, "MULTIPLY", g, _math(nt, "SUBTRACT", 1.0, vals["card_floor"])))
    g = _math(nt, "MULTIPLY", g, cloud)
    k = _math(nt, "ADD", _math(nt, "MULTIPLY", k, _math(nt, "SUBTRACT", 1.0, vals["card_lin"])),
              _math(nt, "MULTIPLY", g, vals["card_lin"]))
    em = _n(nt, "ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.34, 0.45, 0.62, 1)
    _link(nt, _math(nt, "MULTIPLY", k, vals["card_strength"]), em.inputs["Strength"])
    _link(nt, em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    M[name] = m
    return m


def phone_glass(name="phone_screen"):
    """The phone's face: black glass over the display. `screen_strength` lights the display amber (0 = dark glass,
    which still mirrors the cold sky)."""
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = (0.004, 0.004, 0.005, 1)
    b.inputs["Roughness"].default_value = 0.06
    b.inputs["Specular IOR Level"].default_value = 0.3
    b.inputs["Coat Weight"].default_value = 0.35
    b.inputs["Coat Roughness"].default_value = 0.03
    b.inputs["Emission Color"].default_value = (1.0, 0.50, 0.14, 1)
    st = _n(nt, "ShaderNodeValue")
    st.name = "screen_strength"
    st.outputs[0].default_value = 0.0
    # a display is brighter in its middle than at its edge, and never perfectly even
    gen = _xyz(nt, _n(nt, "ShaderNodeTexCoord").outputs["Generated"])
    cx = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", gen[0], 0.5))
    cy = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", gen[1], 0.5))
    fall = _maprange(nt, _math(nt, "MAXIMUM", cx, cy), 0.25, 0.5, 1.0, 0.7, smooth=True)
    _link(nt, _math(nt, "MULTIPLY", st.outputs[0], fall), b.inputs["Emission Strength"])
    m.cycles.emission_sampling = "FRONT"
    M[name] = m
    return m


def underwater_glow(name="glow_water"):
    """Volume round the sinking phone that scatters its amber light into a halo: dense at the phone, gone by
    `halo_r` metres (object coordinates, the box is centred on the phone), and nothing above the water line, so it
    has no edges. Only the phone's light shows in it."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    o = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    ln = _n(nt, "ShaderNodeVectorMath", operation="LENGTH")
    _link(nt, o, ln.inputs[0])
    fall = _maprange(nt, ln.outputs["Value"], 0.0, 0.45, 1.0, 0.0)
    fall = _math(nt, "POWER", fall, 2.2)
    wz = _xyz(nt, _world(nt))[2]
    below = _maprange(nt, wz, -0.04, -0.005, 1.0, 0.0, smooth=True)
    dens = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", fall, below), 2.4)
    pv = _n(nt, "ShaderNodeVolumePrincipled")
    _link(nt, dens, pv.inputs["Density"])
    pv.inputs["Color"].default_value = (0.80, 0.80, 0.78, 1)
    pv.inputs["Absorption Color"].default_value = (0.25, 0.32, 0.3, 1)
    pv.inputs["Anisotropy"].default_value = 0.35
    _link(nt, pv.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    M[name] = m
    return m


# ---------------------------------------------------------------- road
def asphalt(name="asphalt"):
    """UV = (t, s) metres. Old chip-seal asphalt: aggregate (a fine stone bump), crack sealant, edge cracking, a worn
    double centre line and edge lines, wheel tracks darker and smoother where tyres have polished and oiled them.
    Damp at dusk; a wetter streak in the up-canyon lane (`wet_s0`..`wet_s1` along s, `wet_amt`, set per camera) where
    the tail lamps lie on the road."""
    m, nt, b = _new(name)
    uv = _uv(nt)
    o = _world(nt)
    u, v, _ = _xyz(nt, uv)
    agg = _noise(nt, o, 120.0, 4.0, 0.7)
    stones = _n(nt, "ShaderNodeTexVoronoi")
    stones.feature = "F1"
    stones.inputs["Scale"].default_value = 520.0
    _link(nt, o, stones.inputs["Vector"])
    base = _mix(nt, _maprange(nt, _noise(nt, o, 1.2, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), (0.050, 0.050, 0.052),
                (0.085, 0.084, 0.086))
    col = _mix(nt, _maprange(nt, agg, 0.55, 0.75, 0.0, 0.6), base, (0.16, 0.158, 0.155))
    col = _mix(nt, _maprange(nt, _xyz(nt, stones.outputs["Color"])[0], 0.7, 1.0, 0.0, 0.45), col, (0.14, 0.138, 0.135))
    # wheel tracks: worn smooth, darker with oil and rubber, two per lane
    def track(c):
        return _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", u, c)), 0.22, 0.55, 1.0, 0.0, smooth=True)
    tr = _math(nt, "MAXIMUM", _math(nt, "MAXIMUM", track(14.15), track(15.95)),
               _math(nt, "MAXIMUM", track(17.95), track(19.75)))
    col = _mix(nt, _math(nt, "MULTIPLY", tr, 0.45), col, (0.036, 0.036, 0.037))
    # crack sealant: black wandering lines, longitudinal and transverse
    crk = _voronoi(nt, uv, 0.45)
    seal = _maprange(nt, crk, 0.0, 0.03, 1.0, 0.0)
    sealmask = _maprange(nt, _noise(nt, uv, 0.25, 2.0, 0.5), 0.45, 0.6, 0.0, 1.0)
    seal = _math(nt, "MULTIPLY", seal, sealmask)
    col = _mix(nt, seal, col, (0.022, 0.022, 0.023))
    # edge cracking: open cracks in the outer half metre of each lane, long along the road
    em = _n(nt, "ShaderNodeMapping")
    em.inputs["Scale"].default_value = (2.2, 0.35, 1.0)
    _link(nt, uv, em.inputs["Vector"])
    ec = _voronoi(nt, em.outputs["Vector"], 1.0)
    edge_zone = _math(nt, "MAXIMUM", _maprange(nt, u, 13.3, 14.0, 1.0, 0.0), _maprange(nt, u, 19.9, 20.6, 0.0, 1.0))
    crack = _math(nt, "MULTIPLY", _maprange(nt, ec, 0.0, 0.02, 1.0, 0.0), edge_zone)
    crack = _math(nt, "MULTIPLY", crack, _maprange(nt, _noise(nt, uv, 0.6, 2.0, 0.5), 0.42, 0.55, 0.0, 1.0))
    col = _mix(nt, crack, col, (0.012, 0.012, 0.013))
    # paint: double centre line (desaturated yellow, worn) and the white edge lines
    def line(c, w):
        return _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", u, c)), w * 0.5, w * 0.5 + 0.012, 1.0, 0.0)
    wear = _maprange(nt, _noise(nt, uv, 3.0, 5.0, 0.7, mapping=(4.0, 0.5, 1.0)), 0.35, 0.6, 0.25, 1.0)
    wear = _math(nt, "MULTIPLY", wear, _maprange(nt, agg, 0.4, 0.7, 1.0, 0.7))
    yel = _math(nt, "MULTIPLY", _math(nt, "MAXIMUM", line(16.85, 0.10), line(17.05, 0.10)), wear)
    wht = _math(nt, "MULTIPLY", _math(nt, "MAXIMUM", line(13.45, 0.11), line(20.45, 0.11)), wear)
    col = _mix(nt, yel, col, (0.36, 0.30, 0.13))
    col = _mix(nt, wht, col, (0.46, 0.46, 0.45))
    _link(nt, col, b.inputs["Base Color"])
    # damp at dusk beside the river: a little sheen, most in the polished wheel tracks
    rough = _maprange(nt, _noise(nt, o, 2.0, 3.0, 0.6), 0.3, 0.7, 0.38, 0.58)
    rough = _math(nt, "SUBTRACT", rough, _math(nt, "MULTIPLY", tr, 0.12))
    rough = _math(nt, "SUBTRACT", rough, _math(nt, "MULTIPLY", seal, 0.2))
    # the wet streak behind the vehicle (per camera)
    vals = {}
    for k, val in (("wet_s0", 0.0), ("wet_s1", 0.0), ("wet_amt", 0.0)):
        n = _n(nt, "ShaderNodeValue")
        n.name = k
        n.outputs[0].default_value = val
        vals[k] = n.outputs[0]
    lane = _math(nt, "MULTIPLY", _maprange(nt, u, 16.9, 17.6, 0.0, 1.0, smooth=True),
                 _maprange(nt, u, 20.0, 20.6, 1.0, 0.0, smooth=True))
    ramp_in = _n(nt, "ShaderNodeMapRange")
    ramp_in.interpolation_type = "SMOOTHSTEP"
    _link(nt, v, ramp_in.inputs["Value"])
    _link(nt, vals["wet_s0"], ramp_in.inputs["From Min"])
    _link(nt, _math(nt, "ADD", vals["wet_s0"], 12.0), ramp_in.inputs["From Max"])
    ramp_out = _n(nt, "ShaderNodeMapRange")
    ramp_out.interpolation_type = "SMOOTHSTEP"
    _link(nt, v, ramp_out.inputs["Value"])
    _link(nt, _math(nt, "SUBTRACT", vals["wet_s1"], 1.5), ramp_out.inputs["From Min"])
    _link(nt, vals["wet_s1"], ramp_out.inputs["From Max"])
    ramp_out.inputs["To Min"].default_value, ramp_out.inputs["To Max"].default_value = 1.0, 0.0
    patch = _maprange(nt, _noise(nt, uv, 0.8, 2.0, 0.5), 0.35, 0.6, 0.55, 1.0)
    wet = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", lane, _math(nt, "MULTIPLY", ramp_in.outputs["Result"],
                                                                  ramp_out.outputs["Result"])), patch)
    wet = _math(nt, "MULTIPLY", wet, vals["wet_amt"])
    rough = _math(nt, "ADD", _math(nt, "MULTIPLY", rough, _math(nt, "SUBTRACT", 1.0, wet)), _math(nt, "MULTIPLY", wet, 0.25))
    _link(nt, rough, b.inputs["Roughness"])
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", agg, 0.5), _math(nt, "MULTIPLY", stones.outputs["Distance"], -0.9))
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", seal, -0.6))
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", crack, -1.5))
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", _math(nt, "ADD", yel, wht), 0.4))
    h = _math(nt, "MULTIPLY", h, _maprange(nt, wet, 0.0, 1.0, 1.0, 0.4))
    _bump(nt, b, h, 0.4, 0.004)
    M[name] = fogged(m)
    return m


def gravel(name="gravel"):
    m, nt, b = _new(name)
    o = _world(nt)
    vo = _voronoi(nt, o, 38.0, "F1")
    col = _mix(nt, _maprange(nt, _noise(nt, o, 30.0, 3.0, 0.6), 0.3, 0.7, 0.0, 1.0), (0.055, 0.053, 0.05),
               (0.15, 0.145, 0.135))
    col = _mix(nt, _maprange(nt, _noise(nt, o, 0.8, 3.0, 0.6), 0.35, 0.65, 0.0, 0.6), col, (0.05, 0.05, 0.045))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    _bump(nt, b, _math(nt, "MULTIPLY", vo, -1.0), 0.7, 0.012)
    M[name] = fogged(m)
    return m


def galvanised(name="galvanised"):
    """Weathered galvanised steel: spangle, dull patches, road grime low down, and streaks running down the face from
    the splice bolts and the top lip: dirt and a few rust runs (desaturated brown-grey, never red). Roughness about
    0.4-0.5, so the top crest of the W catches a soft sheen rather than a hard line."""
    m, nt, b = _new(name)
    o = _world(nt)
    z = _xyz(nt, o)[2]
    b.inputs["Metallic"].default_value = 0.85
    spang = _maprange(nt, _voronoi(nt, o, 55.0, "F1"), 0.0, 1.0, 0.92, 1.05)
    dull = _maprange(nt, _noise(nt, o, 0.9, 4.0, 0.6), 0.35, 0.7, 0.0, 1.0)
    col = _mix(nt, dull, (0.50, 0.51, 0.52), (0.33, 0.335, 0.34))
    grime = _maprange(nt, _noise(nt, o, 4.0, 4.0, 0.6, mapping=(1.0, 1.0, 6.0)), 0.4, 0.75, 0.0, 0.8)
    low = _maprange(nt, z, 4.6, 5.15, 1.0, 0.25)
    col = _mix(nt, _math(nt, "MULTIPLY", grime, low), col, (0.11, 0.105, 0.10))
    # streaks: fine along the rail, long in z (they run down the face)
    streak = _noise(nt, o, 7.0, 3.0, 0.6, mapping=(1.0, 1.0, 0.05))
    dirt = _maprange(nt, streak, 0.52, 0.68, 0.0, 0.7, smooth=True)
    col = _mix(nt, dirt, col, (0.16, 0.155, 0.15))
    rust = _math(nt, "MULTIPLY", _maprange(nt, _noise(nt, o, 2.3, 2.0, 0.5, mapping=(1.0, 1.0, 0.04)), 0.64, 0.74,
                                           0.0, 0.8, smooth=True),
                 _maprange(nt, _noise(nt, o, 0.15, 2.0, 0.5), 0.45, 0.6, 0.0, 1.0))
    col = _mix(nt, rust, col, (0.17, 0.13, 0.10))
    _link(nt, col, b.inputs["Base Color"])
    rough = _math(nt, "MULTIPLY", _maprange(nt, dull, 0.0, 1.0, 0.40, 0.50), spang)
    rough = _math(nt, "ADD", rough, _math(nt, "MULTIPLY", _math(nt, "MAXIMUM", grime, dirt), 0.2))
    _link(nt, _math(nt, "ADD", rough, _math(nt, "MULTIPLY", rust, 0.25)), b.inputs["Roughness"])
    b.inputs["Metallic"].default_value = 0.85
    _bump(nt, b, _noise(nt, o, 160.0, 2.0, 0.5), 0.08, 0.002)
    M[name] = fogged(m)
    return m


def pbr(name, rgb, rough=(0.4, 0.6), metal=0.0, nscale=4.0, cvar=0.12, bump=0.0, bscale=90.0, fog=True, coat=0.0):
    m, nt, b = _new(name)
    b.inputs["Metallic"].default_value = metal
    o = _world(nt)
    _link(nt, _maprange(nt, _noise(nt, o, nscale, 4.0, 0.6), 0.32, 0.68, rough[0], rough[1]), b.inputs["Roughness"])
    dark = tuple(c * (1 - cvar) for c in rgb)
    lite = tuple(min(1.0, c * (1 + cvar)) for c in rgb)
    _link(nt, _mix(nt, _maprange(nt, _noise(nt, o, nscale * 0.37, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), dark, lite),
          b.inputs["Base Color"])
    if bump:
        _bump(nt, b, _noise(nt, o, bscale, 3.0, 0.6), bump, 0.0008)
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.08
    M[name] = fogged(m) if fog else m
    return m


def foliage(name="conifer"):
    """Spruce and fir: near-black green, per tree tone through Object Info, a little translucency for the rim."""
    m, nt, b = _new(name)
    info = _n(nt, "ShaderNodeObjectInfo")
    o = _world(nt)
    col = _mix(nt, info.outputs["Random"], (0.020, 0.028, 0.022), (0.040, 0.050, 0.036))
    col = _mix(nt, _maprange(nt, _noise(nt, o, 2.5, 3.0, 0.6), 0.3, 0.7, 0.0, 0.5), col, (0.012, 0.016, 0.013))
    _link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8
    b.inputs["Specular IOR Level"].default_value = 0.3
    _bump(nt, b, _noise(nt, o, 18.0, 4.0, 0.7), 0.8, 0.05)
    # needles let a little of the low light through: crowns against the bright end of the canyon take a thin rim
    tl = _n(nt, "ShaderNodeBsdfTranslucent")
    tl.inputs["Color"].default_value = (0.045, 0.060, 0.055, 1)
    mx = _n(nt, "ShaderNodeMixShader")
    mx.inputs[0].default_value = 0.3
    _link(nt, b.outputs[0], mx.inputs[1])
    _link(nt, tl.outputs[0], mx.inputs[2])
    _link(nt, mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    M[name] = fogged(m)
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
    M[name] = m
    return m


def lamp_lens(name, rgb, strength):
    """A lit lamp behind a ribbed lens: emission through a slightly glossy cover, brightest at its middle."""
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = (*[c * 0.3 for c in rgb], 1)
    b.inputs["Roughness"].default_value = 0.2
    b.inputs["Emission Color"].default_value = (*rgb, 1)
    gen = _n(nt, "ShaderNodeTexCoord").outputs["Generated"]
    gx = _xyz(nt, gen)[0]
    mid = _maprange(nt, _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", gx, 0.5)), 0.1, 0.5, 1.0, 0.55, smooth=True)
    rib = _maprange(nt, _math(nt, "SINE", _math(nt, "MULTIPLY", gx, 90.0)), -1.0, 1.0, 0.85, 1.0)
    _link(nt, _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", mid, rib), strength), b.inputs["Emission Strength"])
    m.cycles.emission_sampling = "FRONT"
    M[name] = m
    return m


def build_all():
    M.clear()
    fog_group()
    set_fog()
    rock()
    boulder()
    asphalt()
    gravel()
    galvanised()
    pbr("post_steel", (0.20, 0.20, 0.205), (0.45, 0.7), metal=0.7, nscale=6.0, cvar=0.25)
    pbr("blockout", (0.075, 0.068, 0.06), (0.75, 0.9), nscale=8.0, cvar=0.2, bump=0.3, bscale=40.0)
    pbr("bark", (0.045, 0.036, 0.03), (0.8, 0.95), nscale=5.0, cvar=0.2, bump=0.4, bscale=30.0)
    pbr("snag", (0.105, 0.100, 0.094), (0.75, 0.92), nscale=5.0, cvar=0.25, bump=0.5, bscale=30.0)
    pbr("delineator", (0.42, 0.43, 0.42), (0.45, 0.6), nscale=5.0, cvar=0.1)
    pbr("reflector", (0.65, 0.66, 0.68), (0.18, 0.25), metal=0.6, cvar=0.02)
    foliage()
    # the vehicle: dark paint with a clear coat for wet highlights, near-black glass, tyres
    pbr("paint", (0.020, 0.022, 0.026), (0.28, 0.38), metal=0.55, cvar=0.05, coat=1.0, fog=False)
    pbr("trim", (0.012, 0.012, 0.013), (0.5, 0.7), cvar=0.05, fog=False)
    pbr("glass_dark", (0.014, 0.016, 0.019), (0.03, 0.06), cvar=0.02, coat=1.0, fog=False)
    pbr("tyre", (0.018, 0.018, 0.018), (0.75, 0.9), cvar=0.05, fog=False)
    pbr("plate", (0.16, 0.16, 0.16), (0.5, 0.6), cvar=0.03, fog=False)
    # tail lamps: dull, desaturated, not a red accent (the brief)
    lamp_lens("tail_lamp", (0.35, 0.24, 0.22), 3.0)
    lamp_lens("head_lamp", (0.86, 0.90, 1.0), 40.0)
    # the phone: a generic slab, a dark satin frame; its face is black glass, amber only while it still has a signal
    pbr("phone_body", (0.060, 0.062, 0.066), (0.30, 0.42), metal=0.8, cvar=0.04, fog=False)
    pbr("phone_button", (0.045, 0.046, 0.05), (0.35, 0.45), metal=0.8, cvar=0.02, fog=False)
    # the close shot: motes in the water (matte, lit only by the light that reaches them) and a black floor far
    # below, so rays through the water end in darkness rather than in the sky (no river bed is modelled)
    pbr("mote", (0.42, 0.45, 0.47), (0.9, 1.0), cvar=0.15, fog=False)
    pbr("deep_black", (0.004, 0.005, 0.006), (0.95, 1.0), cvar=0.0, fog=False)
    phone_glass()
    underwater_glow()
    sky_card()
    return M
