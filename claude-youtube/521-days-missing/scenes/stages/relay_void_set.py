"""relay_void's parts: node helpers, the black stage floor, the top spots with their soft hotspot cones, haze round each
cone, light linking, and the materials the four objects share. The floor, spot, hotspot, haze and node helpers are
copied (and trimmed) from the last film's void stage (../prize-that-became-a-prison/scenes/stages/void_stage_set.py),
so the two voids read as one grammar.

Light units: a spot of P watts gives E = P / (4 pi d^2) W/m2 at d metres; a diffuse surface of albedo a reads a * E / pi
before the exposure.
"""
import math

import bpy  # noqa: F401  (first: bmesh and mathutils only exist once bpy is loaded)
import bmesh
from mathutils import Matrix, Vector

M = {}          # materials by short name
LIGHTS = {}     # lights by name

# every light and every glowing face is built white; its colour is in relay_void_mix (22 Dec). The signal's too: in the render its lights only carry strength,
# the orange itself is laid on afterwards (light_layers.AMBER_RAMP)
WHITE = SIGNAL = (1.0, 1.0, 1.0)
# the objects' pigments (22 Dec, design/COLOR_V2.md): each its own colour on a floor that runs from midnight blue to violet.
# None is orange: that is the line's and the lit displays'
CORAL = (0.74, 0.185, 0.165)     # the first phone's case
COBALT = (0.030, 0.105, 0.560)   # the second phone's
SEA_GREEN = (0.045, 0.400, 0.290)
DEEP_RED = (0.440, 0.020, 0.030)
VIOLET_SILVER = (0.430, 0.360, 0.640)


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


def _in(n, name):
    for s in n.inputs:
        if s.name == name and s.enabled:
            return s
    return n.inputs[name]


def _out(n, name=None):
    alias = {"Fac": "Factor", "Factor": "Fac"}
    outs = [o for o in n.outputs if o.enabled and (name is None or name in (o.name, o.identifier)
                                                   or alias.get(name) in (o.name, o.identifier))]
    return outs[0]


def _set(nt, sock, v):
    if isinstance(v, (int, float)):
        sock.default_value = v
    elif isinstance(v, tuple):
        sock.default_value = (*v[:3], 1.0) if len(sock.default_value) == 4 else v
    else:
        nt.links.new(v, sock)


def _math(nt, op, a, b=0.0, clamp=False):
    n = _n(nt, "ShaderNodeMath", operation=op)
    n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        _set(nt, n.inputs[i], v)
    return n.outputs[0]


def _maprange(nt, src, a, b, c, d):
    n = _n(nt, "ShaderNodeMapRange")
    n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = a, b
    n.inputs["To Min"].default_value, n.inputs["To Max"].default_value = c, d
    nt.links.new(src, n.inputs["Value"])
    return _out(n, "Result")


def _mix(nt, fac, a, b, blend="MIX"):
    n = _n(nt, "ShaderNodeMix", data_type="RGBA", blend_type=blend)
    _set(nt, _in(n, "Factor"), fac)
    _set(nt, _in(n, "A"), a)
    _set(nt, _in(n, "B"), b)
    return _out(n, "Result")


def _noise(nt, vec, scale, detail=2.0, rough=0.5, stretch=None):
    n = _n(nt, "ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    if stretch:
        mp = _n(nt, "ShaderNodeMapping")
        mp.inputs["Scale"].default_value = stretch
        nt.links.new(vec, mp.inputs["Vector"])
        vec = mp.outputs["Vector"]
    nt.links.new(vec, n.inputs["Vector"])
    return n.outputs["Fac"]


def _bump(nt, b, height, strength, distance, normal=None):
    n = _n(nt, "ShaderNodeBump")
    n.inputs["Strength"].default_value = strength
    n.inputs["Distance"].default_value = distance
    nt.links.new(height, n.inputs["Height"])
    if normal is not None:
        nt.links.new(normal, n.inputs["Normal"])
    nt.links.new(n.outputs["Normal"], b.inputs["Normal"])
    return n


def _obj(nt):
    return _n(nt, "ShaderNodeTexCoord").outputs["Object"]


def _xyz(nt, vec):
    s = _n(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(vec, s.inputs["Vector"])
    return s.outputs["X"], s.outputs["Y"], s.outputs["Z"]


def _vmath(nt, op, a, b=None):
    n = _n(nt, "ShaderNodeVectorMath", operation=op)
    _set(nt, n.inputs[0], a)
    if b is not None:
        _set(nt, n.inputs[1], b)
    return n.outputs["Value"] if op in ("DISTANCE", "LENGTH", "DOT_PRODUCT") else n.outputs["Vector"]


def _brick(nt, vec, w, h, mortar, offset=0.5, c1=(1, 1, 1), c2=(0.95, 0.95, 0.95), cm=(0.75, 0.75, 0.75)):
    br = _n(nt, "ShaderNodeTexBrick", offset=offset, offset_frequency=2, squash=1.0, squash_frequency=2)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = mortar
    br.inputs["Mortar Smooth"].default_value = 0.25
    br.inputs["Brick Width"].default_value = w
    br.inputs["Row Height"].default_value = h
    br.inputs["Bias"].default_value = 0.0
    br.inputs["Color1"].default_value = (*c1, 1)
    br.inputs["Color2"].default_value = (*c2, 1)
    br.inputs["Mortar"].default_value = (*cm, 1)
    nt.links.new(vec, br.inputs["Vector"])
    return br


def _ridge(nt, vec, scale, stretch, lo, hi, detail=3.0):
    """Thin wandering lines: the crest of a stretched noise (1 - |2n - 1|), kept only near its top."""
    n = _noise(nt, vec, scale, detail, 0.55, stretch=stretch)
    r = _math(nt, "SUBTRACT", 1.0, _math(nt, "MULTIPLY", _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", n, 0.5)), 2.0))
    return _maprange(nt, r, lo, hi, 0.0, 1.0)


# ---------------------------------------------------------------- materials

def stage_floor():
    """A black-box stage floor (the last film's void floor): 1.22 x 2.44 m hardboard sheets painted matt black, each a
    few per cent off its neighbours, the butt joints a 2 mm dark groove; heel marks and fine pale scratches along the
    traffic directions, ghosts of old spike tape, a film of dust; satin to matt (roughness 0.55-0.75). Albedo about
    0.09: a lit pool reads grey and the dark objects read on it."""
    m, nt, b = _new("stage floor")
    o = _obj(nt)
    sheet_coordinates = _vmath(nt, "ADD", o, (-0.37, 0.53, 0.0))
    br = _brick(nt, sheet_coordinates, 2.44, 1.22, 0.0022, offset=0.5, c1=(1.04, 1.04, 1.04), c2=(0.955, 0.955, 0.96),
                cm=(0.3, 0.3, 0.3))
    br.inputs["Mortar Smooth"].default_value = 0.1
    board = _out(br, "Color")
    seam = _out(br, "Fac")
    base = _mix(nt, 1.0, (0.086, 0.086, 0.09), board, "MULTIPLY")
    mott = _noise(nt, o, 0.7, 4.0, 0.6)
    base = _mix(nt, _maprange(nt, mott, 0.3, 0.7, 0.0, 0.25), base, (0.072, 0.072, 0.076))
    # heel and case-wheel marks: thin dark streaks along X and Y, only in patches
    patch = _maprange(nt, _noise(nt, o, 1.3, 2.0, 0.5), 0.56, 0.68, 0.0, 1.0)
    dk = _math(nt, "MAXIMUM", _ridge(nt, o, 2.6, (1.0, 7.0, 1.0), 0.955, 0.99),
               _ridge(nt, _vmath(nt, "ADD", o, (3.1, 1.7, 0.0)), 2.6, (7.0, 1.0, 1.0), 0.955, 0.99))
    dk = _math(nt, "MULTIPLY", dk, patch)
    base = _mix(nt, _math(nt, "MULTIPLY", dk, 0.22), base, (0.05, 0.05, 0.052))   # 0.55 read as scribbles up close
    # fine pale scratches (the paint scraped toward the board), sparse
    sp = _maprange(nt, _noise(nt, _vmath(nt, "ADD", o, (7.3, 2.2, 0.0)), 0.9, 2.0, 0.5), 0.52, 0.66, 0.0, 1.0)
    sc = _math(nt, "MAXIMUM", _ridge(nt, o, 11.0, (1.0, 18.0, 1.0), 0.975, 0.996, 2.0),
               _ridge(nt, _vmath(nt, "ADD", o, (1.9, 5.3, 0.0)), 11.0, (18.0, 1.0, 1.0), 0.975, 0.996, 2.0))
    sc = _math(nt, "MULTIPLY", sc, sp)
    base = _mix(nt, _math(nt, "MULTIPLY", sc, 0.5), base, (0.16, 0.158, 0.155))
    # old spike tape: per Voronoi cell, maybe a strip (or a cross) 32 x 4.8 cm, ragged, partly peeled
    vor = _n(nt, "ShaderNodeTexVoronoi", feature="F1", distance="EUCLIDEAN")
    vor.inputs["Scale"].default_value = 0.55
    nt.links.new(o, vor.inputs["Vector"])
    loc = _vmath(nt, "SUBTRACT", o, vor.outputs["Position"])
    lx, ly, _ = _xyz(nt, loc)
    cr, cg, cb = _xyz(nt, vor.outputs["Color"])
    sw = _math(nt, "GREATER_THAN", cr, 0.5)
    ax = _mix(nt, sw, lx, ly)
    ay = _mix(nt, sw, ly, lx)
    rag = _math(nt, "MULTIPLY", _noise(nt, o, 90.0, 2.0, 0.6), 0.008)
    ax = _math(nt, "ABSOLUTE", _xyz(nt, ax)[0])
    ay = _math(nt, "ABSOLUTE", _xyz(nt, ay)[0])

    def strip(u, v):
        return _math(nt, "MULTIPLY", _math(nt, "LESS_THAN", _math(nt, "ADD", u, rag), 0.16),
                     _math(nt, "LESS_THAN", _math(nt, "ADD", v, rag), 0.024))
    tape = _math(nt, "MAXIMUM", strip(ax, ay), _math(nt, "MULTIPLY", strip(ay, ax), _math(nt, "GREATER_THAN", cb, 0.6)))
    tape = _math(nt, "MULTIPLY", tape, _math(nt, "LESS_THAN", cg, 0.35))
    tape = _math(nt, "MULTIPLY", tape, _maprange(nt, _noise(nt, o, 14.0, 3.0, 0.6), 0.35, 0.55, 0.0, 1.0))
    base = _mix(nt, _math(nt, "MULTIPLY", tape, 0.7), base, (0.105, 0.104, 0.104))
    dust = _noise(nt, o, 2.2, 3.0, 0.5)
    base = _mix(nt, _maprange(nt, dust, 0.5, 0.78, 0.0, 0.14), base, (0.14, 0.137, 0.133))
    # far from the stage the floor goes to the void's black (12-30 m), so no floor edge ever draws a horizon
    # (round 1: a faint line where the floor ended crossed every wide)
    pos0 = _n(nt, "ShaderNodeNewGeometry").outputs["Position"]
    far0 = _vmath(nt, "DISTANCE", _vmath(nt, "MULTIPLY", pos0, (1.0, 1.0, 0.0)), (1.8, 0.0, 0.0))
    base = _mix(nt, _maprange(nt, far0, 12.0, 30.0, 0.0, 1.0), base, (0.0, 0.0, 0.0))
    nt.links.new(base, b.inputs["Base Color"])
    rough = _maprange(nt, mott, 0.3, 0.7, 0.58, 0.68)
    rough = _math(nt, "ADD", rough, _math(nt, "MULTIPLY", dk, -0.08))
    rough = _math(nt, "ADD", rough, _math(nt, "MULTIPLY", sc, 0.08))
    rough = _math(nt, "ADD", rough, _math(nt, "MULTIPLY", tape, _math(nt, "SUBTRACT", 0.5, rough)))
    rough = _math(nt, "ADD", rough, _math(nt, "MULTIPLY", seam, 0.2), clamp=True)
    nt.links.new(rough, b.inputs["Roughness"])
    # the sheen dies away with distance from the stage (no light reaches the far floor): without this the far
    # light's reflection drew a hard horizon across the wide (preview 2)
    pos = _n(nt, "ShaderNodeNewGeometry").outputs["Position"]
    far = _vmath(nt, "DISTANCE", _vmath(nt, "MULTIPLY", pos, (1.0, 1.0, 0.0)), (1.8, 0.0, 0.0))
    nt.links.new(_maprange(nt, far, 7.0, 16.0, 0.4, 0.0), b.inputs["Specular IOR Level"])
    grain = _noise(nt, o, 260.0, 2.0, 0.6)
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", seam, -1.0), _math(nt, "MULTIPLY", grain, 0.1))
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", sc, -0.12))
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", tape, 0.05))
    _bump(nt, b, h, 0.35, 0.0015)
    M["floor"] = m
    return m


def satin_floor():
    """The V2 floor: the same painted stage boards, midnight blue that drifts into violet (22 Dec: they were black), buffed to a
    satin that mirrors what stands on it: slow clouds of wear (roughness 0.2 to 0.42) with old boot scuffs, and dust: a faint film and single bright specks that a low back
    light picks out. Nothing finer: hairline scratches and a sub-millimetre bump were turned into worm-like squiggles by
    the denoiser (final_phones, 22 Dec: cleaned in 2D, see relay_void_clean.py)."""
    m, nt, b = _new("satin floor")
    o = _obj(nt)
    br = _brick(nt, _vmath(nt, "ADD", o, (-0.83, 0.47, 0.0)), 2.44, 1.22, 0.0016, offset=0.5, c1=(1.03, 1.03, 1.03),
                c2=(0.94, 0.94, 0.95), cm=(0.25, 0.25, 0.25))
    br.inputs["Mortar Smooth"].default_value = 0.1
    seam = _out(br, "Fac")
    hue = _maprange(nt, _noise(nt, _vmath(nt, "ADD", o, (7.3, 2.1, 0.0)), 0.8, 2.0, 0.5), 0.36, 0.64, 0.0, 1.0)
    base = _mix(nt, 1.0, _mix(nt, hue, (0.018, 0.036, 0.150), (0.070, 0.030, 0.160)), _out(br, "Color"), "MULTIPLY")
    cloud = _noise(nt, o, 1.9, 5.0, 0.62)
    fine = _noise(nt, o, 14.0, 1.5, 0.5)
    base = _mix(nt, _maprange(nt, cloud, 0.35, 0.7, 0.0, 0.55), base, (0.014, 0.015, 0.075))
    # damp: here and there the boards are still wet from the mop, a film of water with a soft rim: darker, deeper in colour and
    # nearly a mirror, so the glow of what is lit runs on in the floor. Round the phones it is wet all over (their place is the
    # floor's origin): the rim of a patch ran along their feet, and from the low lens it read as the edge of a step
    flat = _vmath(nt, "MULTIPLY", _n(nt, "ShaderNodeNewGeometry").outputs["Position"], (1.0, 1.0, 0.0))
    wet = _noise(nt, _vmath(nt, "ADD", o, (5.9, 8.3, 0.0)), 1.7, 3.0, 0.55)
    wet = _math(nt, "ADD", wet, _maprange(nt, _vmath(nt, "DISTANCE", flat, (0.0, -0.10, 0.0)), 0.16, 0.66, 0.17, 0.0))
    damp = _maprange(nt, wet, 0.50, 0.60, 0.0, 0.85)
    base = _mix(nt, _math(nt, "MULTIPLY", damp, 0.5), base, (0.016, 0.016, 0.085))
    # scuffs: short pale rubs along two directions, only in patches
    patch = _maprange(nt, _noise(nt, _vmath(nt, "ADD", o, (4.1, 0.7, 0.0)), 2.3, 2.0, 0.5), 0.48, 0.64, 0.0, 1.0)
    sc = _math(nt, "MAXIMUM", _ridge(nt, o, 9.0, (1.0, 13.0, 1.0), 0.955, 0.995, 3.0),
               _ridge(nt, _vmath(nt, "ADD", o, (2.7, 5.3, 0.0)), 9.0, (13.0, 1.3, 1.0), 0.955, 0.995, 3.0))
    sc = _math(nt, "MULTIPLY", sc, patch)
    base = _mix(nt, _math(nt, "MULTIPLY", sc, 0.22), base, (0.100, 0.110, 0.260))
    # dust: a film where nobody has walked, and single specks (0.3 to 1 mm), denser where the film is
    film = _maprange(nt, _noise(nt, o, 3.1, 4.0, 0.6), 0.45, 0.75, 0.0, 1.0)
    base = _mix(nt, _math(nt, "MULTIPLY", film, 0.22), base, (0.105, 0.110, 0.250))
    vor = _n(nt, "ShaderNodeTexVoronoi", feature="F1")
    vor.inputs["Scale"].default_value = 210.0
    nt.links.new(o, vor.inputs["Vector"])
    cr, cg, _ = _xyz(nt, vor.outputs["Color"])
    size = _math(nt, "MULTIPLY", _maprange(nt, cg, 0.0, 1.0, 0.05, 0.16), _maprange(nt, film, 0.0, 1.0, 0.7, 1.1))
    speck = _math(nt, "MULTIPLY", _math(nt, "LESS_THAN", _out(vor, "Distance"), size), _math(nt, "LESS_THAN", cr, 0.16))
    speck = _math(nt, "MULTIPLY", speck, _math(nt, "LESS_THAN", damp, 0.3))             # no dust stands on water
    base = _mix(nt, _math(nt, "MULTIPLY", speck, 0.85), base, (0.33, 0.35, 0.56))
    far = _vmath(nt, "DISTANCE", flat, (1.8, 0.0, 0.0))
    base = _mix(nt, _maprange(nt, far, 12.0, 30.0, 0.0, 1.0), base, (0.0, 0.0, 0.0))
    nt.links.new(base, b.inputs["Base Color"])
    r = _maprange(nt, cloud, 0.3, 0.7, 0.22, 0.38)
    r = _math(nt, "ADD", r, _maprange(nt, fine, 0.3, 0.7, -0.035, 0.035))
    r = _math(nt, "ADD", r, _math(nt, "MULTIPLY", film, 0.10))
    r = _math(nt, "ADD", r, _math(nt, "MULTIPLY", sc, 0.06))
    r = _math(nt, "ADD", r, _math(nt, "MULTIPLY", _math(nt, "MAXIMUM", speck, seam), 0.4), clamp=True)
    r = _math(nt, "ADD", _math(nt, "MULTIPLY", r, _math(nt, "SUBTRACT", 1.0, damp)), _math(nt, "MULTIPLY", damp, 0.11))
    nt.links.new(r, b.inputs["Roughness"])
    nt.links.new(_maprange(nt, far, 8.0, 18.0, 0.5, 0.0), b.inputs["Specular IOR Level"])
    h = _math(nt, "MULTIPLY", seam, -1.0)
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", cloud, 0.6))
    _bump(nt, b, h, 0.30, 0.0012)
    M["satin floor"] = m
    return m


def plastic(name, rgb, rough=0.45, spec=0.5, scuff=0.15, dust=0.0):
    """Moulded plastic: a fine roughness variation, sparse pale scuffs along one direction, an optional film of dust
    settling on what faces up (a slightly paler, rougher top)."""
    m, nt, b = _new(name)
    o = _obj(nt)
    n = _noise(nt, o, 90.0, 4.0, 0.6)
    sc = _maprange(nt, _noise(nt, o, 300.0, 3.0, 0.7, stretch=(1.0, 6.0, 1.0)), 0.6, 0.72, 0.0, 1.0)
    r = _math(nt, "ADD", _maprange(nt, n, 0.3, 0.7, -0.06, 0.06), _math(nt, "MULTIPLY", sc, scuff))
    col = _mix(nt, _math(nt, "MULTIPLY", sc, 0.5), rgb, tuple(min(1.0, c * 1.25 + 0.012) for c in rgb))
    if dust:
        geo = _n(nt, "ShaderNodeNewGeometry")
        up = _xyz(nt, geo.outputs["Normal"])[2]
        film = _math(nt, "MULTIPLY", _maprange(nt, up, 0.4, 0.95, 0.0, 1.0),
                     _maprange(nt, _noise(nt, o, 40.0, 4.0, 0.6), 0.35, 0.7, 0.3, 1.0))
        film = _math(nt, "MULTIPLY", film, dust)
        col = _mix(nt, film, col, tuple(0.55 * c + 0.45 * d for c, d in zip(rgb, (0.17, 0.17, 0.24))))
        r = _math(nt, "ADD", r, _math(nt, "MULTIPLY", film, 0.35))
    nt.links.new(_math(nt, "ADD", r, rough, clamp=True), b.inputs["Roughness"])
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Specular IOR Level"].default_value = spec
    _bump(nt, b, _noise(nt, o, 2000.0, 1.0, 0.5), 0.02, 0.0001)
    M[name] = m
    return m


def leatherette(name, rgb=(0.016, 0.016, 0.017), rough=0.5):
    """Protein-leather ear cushions and headband pad: a fine pebble grain, soft creases, a low satin sheen that wears
    paler where it rubs."""
    m, nt, b = _new(name)
    o = _obj(nt)
    vor = _n(nt, "ShaderNodeTexVoronoi", feature="F1")
    vor.inputs["Scale"].default_value = 900.0
    nt.links.new(o, vor.inputs["Vector"])
    crease = _ridge(nt, o, 60.0, (1.0, 1.0, 3.0), 0.9, 0.99)
    rub = _maprange(nt, _noise(nt, o, 25.0, 3.0, 0.6), 0.55, 0.75, 0.0, 1.0)
    col = _mix(nt, _math(nt, "MULTIPLY", rub, 0.6), rgb, tuple(c * 1.9 for c in rgb))
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(_math(nt, "ADD", rough, _math(nt, "MULTIPLY", rub, 0.12)), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.45
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", _out(vor, "Distance"), 0.6), _math(nt, "MULTIPLY", crease, -0.8))
    _bump(nt, b, h, 0.3, 0.0006)
    M[name] = m
    return m


def mesh_fabric(name, rgb=(0.02, 0.021, 0.022)):
    """The speaker cloth inside an ear cup: a tight square weave, matt."""
    m, nt, b = _new(name)
    o = _obj(nt)
    x, y, z = _xyz(nt, o)
    wv = _math(nt, "MULTIPLY", _math(nt, "SINE", _math(nt, "MULTIPLY", _math(nt, "ADD", y, z), 2200.0)),
               _math(nt, "SINE", _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", y, z), 2200.0)))
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = 0.85
    b.inputs["Specular IOR Level"].default_value = 0.2
    _bump(nt, b, wv, 0.4, 0.0003)
    M[name] = m
    return m


def satin_metal(name, rgb, rough=0.35, brush=None):
    """Satin or brushed metal; `brush` stretches the grain along one local axis."""
    m, nt, b = _new(name)
    b.inputs["Metallic"].default_value = 1.0
    o = _obj(nt)
    n = _noise(nt, o, 180.0, 3.0, 0.6, stretch=brush)
    smudge = _noise(nt, o, 9.0, 4.0, 0.6)
    r = _math(nt, "ADD", _maprange(nt, n, 0.3, 0.7, -0.06, 0.06), _maprange(nt, smudge, 0.5, 0.8, 0.0, 0.15))
    nt.links.new(_math(nt, "ADD", r, rough, clamp=True), b.inputs["Roughness"])
    nt.links.new(_mix(nt, _maprange(nt, smudge, 0.4, 0.8, 0.0, 0.3), rgb, tuple(c * 0.72 for c in rgb)),
                 b.inputs["Base Color"])
    M[name] = m
    return m


def matte(name, rgb, rough=0.8):
    m, nt, b = _new(name)
    o = _obj(nt)
    n = _noise(nt, o, 3.0, 3.0, 0.6)
    nt.links.new(_mix(nt, _maprange(nt, n, 0.3, 0.7, 0.0, 0.3), rgb, tuple(c * 0.7 for c in rgb)), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    M[name] = m
    return m


def phone_cover_glass(name="phone glass"):
    """The phone's face outside the display: black cover glass, a slow unevenness in its polish (fine
    wipe marks came out of the denoiser as short dashes). Round 1 gave
    the whole face the display's emissive material and no UVs, so the slab glowed edge to edge like a tan card."""
    m, nt, b = _new(name)
    o = _obj(nt)
    slow = _maprange(nt, _noise(nt, o, 14.0, 1.0, 0.5), 0.3, 0.7, 0.08, 0.12)
    nt.links.new(slow, b.inputs["Roughness"])
    b.inputs["Base Color"].default_value = (0.0025, 0.0028, 0.0060, 1)
    b.inputs["Specular IOR Level"].default_value = 0.55
    M[name] = m
    return m


def silicone(name, rgb):
    """A phone's soft case: matt silicone in one strong colour, the hand's slow polish on it, a little pocket grime and a
    faint bleaching where it rubs. All of its texture is broad: finer marks come out of the denoiser as dashes."""
    m, nt, b = _new(name)
    o = _obj(nt)
    slow = _noise(nt, o, 16.0, 2.0, 0.5)
    grime = _noise(nt, _vmath(nt, "ADD", o, (1.7, 0.4, 0.9)), 34.0, 2.5, 0.6)
    col = _mix(nt, _maprange(nt, slow, 0.35, 0.65, 0.0, 1.0), tuple(c * 0.90 for c in rgb), tuple(min(1.0, c * 1.08 + 0.006) for c in rgb))
    col = _mix(nt, _maprange(nt, grime, 0.55, 0.75, 0.0, 0.30), col, tuple(c * 0.55 for c in rgb))
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(_maprange(nt, slow, 0.3, 0.7, 0.46, 0.62), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.42
    b.inputs["Sheen Weight"].default_value = 0.20
    b.inputs["Sheen Roughness"].default_value = 0.35
    M[name] = m
    return m


def lacquer(name="word lacquer"):
    """The standing letters' paint: a pale satin lacquer, the hand's slow unevenness in its colour and its gloss, a little dust
    toward the floor. World space, so the letters are one job; broad only (finer marks come out of the denoiser as dashes)."""
    m, nt, b = _new(name)
    pos = _n(nt, "ShaderNodeNewGeometry").outputs["Position"]
    slow = _noise(nt, pos, 17.0, 2.0, 0.5)
    drift = _noise(nt, _vmath(nt, "ADD", pos, (3.3, 1.2, 0.4)), 41.0, 2.0, 0.55)
    col = _mix(nt, _maprange(nt, slow, 0.35, 0.65, 0.0, 1.0), (0.72, 0.69, 0.74), (0.60, 0.57, 0.66))
    col = _mix(nt, _maprange(nt, drift, 0.52, 0.72, 0.0, 0.35), col, (0.50, 0.46, 0.60))
    foot = _maprange(nt, _xyz(nt, pos)[2], 0.0, 0.012, 0.12, 0.0)
    nt.links.new(_mix(nt, foot, col, (0.42, 0.40, 0.56)), b.inputs["Base Color"])
    nt.links.new(_math(nt, "ADD", _maprange(nt, slow, 0.3, 0.7, 0.30, 0.46), _math(nt, "MULTIPLY", foot, 0.5)), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.45
    M[name] = m
    return m


def phone_rim(name="phone rim"):
    """The slab's thin metal band: satin aluminium, a violet-blue anodise (metallic 0.8, roughness 0.35)."""
    m = satin_metal(name, (0.20, 0.19, 0.34), rough=0.35, brush=(1.0, 1.0, 20.0))
    m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.8
    return m


def phone_glass(name="phone_screen"):
    """The phone's display: black glass over an amber panel, lit with no picture on it: brightest a little above its
    middle, falling to 30 % in the corners, as a plain glowing page does. The emission is a light layer of its own
    (strength 1 here; relay_void's develop sets how bright it is, or 0 for a dark phone)."""
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = (0.0025, 0.0028, 0.0060, 1)
    b.inputs["Roughness"].default_value = 0.09
    b.inputs["Specular IOR Level"].default_value = 0.5
    b.inputs["Emission Color"].default_value = (1.0, 1.0, 1.0, 1)      # read as intensity (light_layers.lay_signal)
    u, v, _ = _xyz(nt, _n(nt, "ShaderNodeTexCoord").outputs["UV"])
    dx = _math(nt, "DIVIDE", _math(nt, "SUBTRACT", u, 0.5), 0.62)
    dy = _math(nt, "DIVIDE", _math(nt, "SUBTRACT", v, 0.56), 0.66)
    d = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", dx, dx), _math(nt, "MULTIPLY", dy, dy)))
    mr = _n(nt, "ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, 1.0
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 1.0, 0.30
    nt.links.new(d, mr.inputs["Value"])
    nt.links.new(_out(mr, "Result"), b.inputs["Emission Strength"])
    m.cycles.emission_sampling = "FRONT"
    M[name] = m
    return m


def screen(name, rgb, strength, w, h):
    """A switched-on LCD showing a blank page: emission with backlight falloff under a thin glossy face. The node
    `screen_strength` scales it (0 = switched off: a dark glossy panel)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.004, 0.0045, 0.005, 1)
    b.inputs["Roughness"].default_value = 0.14
    b.inputs["Specular IOR Level"].default_value = 0.35
    o = _obj(nt)
    x, y, _ = _xyz(nt, o)
    u = _math(nt, "DIVIDE", _math(nt, "ABSOLUTE", x), w / 2)
    v = _math(nt, "DIVIDE", _math(nt, "ABSOLUTE", y), h / 2)
    d = _math(nt, "MAXIMUM", _math(nt, "POWER", u, 2.0), _math(nt, "POWER", v, 2.0))
    b.inputs["Emission Color"].default_value = (*rgb, 1)
    edge = _maprange(nt, d, 0.0, 1.0, 1.0, 0.68)     # a backlight dims gradually toward its edges (0.9 at the very
                                                     # border read as a paper lightbox)
    falloff = _maprange(nt, y, -h / 2, h / 2, 0.92, 1.03)
    st = _n(nt, "ShaderNodeValue")
    st.name = "screen_strength"
    st.outputs[0].default_value = strength
    nt.links.new(_math(nt, "MULTIPLY", _math(nt, "MULTIPLY", edge, falloff), st.outputs[0]),
                 b.inputs["Emission Strength"])
    m.cycles.emission_sampling = "NONE"
    M[name] = m
    return m


def bead(name="line"):
    """The line: a slim silicone LED-neon strip lying on the floor, its diffuser smoky and dark when it is off. Its
    emission (strength 1, hotter along the crown and at the two rounded tips, the `tip` attribute) is a light layer of
    its own per segment, so relay_void's develop lights or darkens each link."""
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = (0.012, 0.0115, 0.011, 1)
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Specular IOR Level"].default_value = 0.35
    b.inputs["Emission Color"].default_value = (1.0, 1.0, 1.0, 1)
    up = _xyz(nt, _n(nt, "ShaderNodeNewGeometry").outputs["Normal"])[2]
    tip = _n(nt, "ShaderNodeAttribute", attribute_name="tip")
    boost = _math(nt, "ADD", 1.0, _math(nt, "MULTIPLY", _out(tip, "Fac"), 0.35))
    nt.links.new(_math(nt, "MULTIPLY", _maprange(nt, up, 0.0, 1.0, 0.55, 1.0), boost), b.inputs["Emission Strength"])
    m.cycles.emission_sampling = "NONE"        # what it throws on the floor is its own spill light
    M[name] = m
    return m


def materials():
    M.clear()
    satin_floor()
    phone_glass()
    phone_cover_glass()
    bead()
    plastic("phone frame", (0.030, 0.032, 0.070), rough=0.32, spec=0.5, scuff=0.08)
    phone_rim()
    silicone("case coral", CORAL)
    silicone("case cobalt", COBALT)
    plastic("headset shell", SEA_GREEN, rough=0.40, spec=0.45, scuff=0.12, dust=0.30)
    plastic("headset band", (0.028, 0.285, 0.215), rough=0.48, spec=0.4, scuff=0.15, dust=0.25)
    plastic("boom rubber", (0.016, 0.022, 0.070), rough=0.7, spec=0.25, scuff=0.04)
    leatherette("cushion leatherette", (0.040, 0.044, 0.130))
    mesh_fabric("speaker cloth", (0.020, 0.090, 0.085))
    satin_metal("slider steel", (0.62, 0.66, 0.86), rough=0.3, brush=(1.0, 1.0, 30.0))
    plastic("handset grille", (0.010, 0.008, 0.018), rough=0.6, spec=0.3, scuff=0.0)
    satin_metal("contact nickel", (0.86, 0.70, 0.44), rough=0.28)
    plastic("base shell", tuple(c * 0.72 for c in DEEP_RED), rough=0.42, spec=0.42, scuff=0.12, dust=0.35)
    return M


# ---------------------------------------------------------------- geometry

def _link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def floor():
    """The stage: one wide floor running off into the dark on every side."""
    me = bpy.data.meshes.new("stage_floor")
    bm = bmesh.new()
    # far past anything a camera sees (its colour fades to black from 12 to 30 m, so its edge never shows)
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1.0, matrix=Matrix.Diagonal((150.0, 150.0, 1.0, 1.0)))
    bm.to_mesh(me)
    bm.free()
    ob = _link(bpy.data.objects.new("stage_floor", me))
    me.materials.append(M["satin floor"])
    return ob


def spot(name, loc, aim, energy, size_deg, blend, radius=0.035, colour=WHITE):
    """A hard top spotlight: a small source (crisp shadows), a defined pool edge."""
    li = bpy.data.lights.new(name, "SPOT")
    li.energy, li.color = energy, colour
    li.spot_size, li.spot_blend = math.radians(size_deg), blend
    li.shadow_soft_size = radius
    ob = _link(bpy.data.objects.new(name, li))
    ob.location = loc
    d = Vector(aim) - Vector(loc)
    if abs(d.normalized().z) > 0.9999:
        ob.rotation_euler = (0.0, 0.0, 0.0) if d.z < 0 else (math.pi, 0.0, 0.0)
    else:
        ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    ob.visible_camera = False
    LIGHTS[name] = ob
    return ob


def hotspot(base, frac=0.62, gain=0.35):
    """A second, fully soft cone inside a spot from the same point (one shadow): the pool brighter at its centre than at
    its edge, as a real profile spot throws, instead of an even disc."""
    li = base.data
    h = bpy.data.lights.new(base.name + "_hot", "SPOT")
    h.energy, h.color = li.energy * gain, li.color
    h.spot_size = 2 * math.atan(math.tan(li.spot_size / 2) * frac)
    h.spot_blend = 1.0
    h.shadow_soft_size = li.shadow_soft_size
    ob = _link(bpy.data.objects.new(h.name, h))
    ob.location, ob.rotation_euler, ob.scale = base.location.copy(), base.rotation_euler.copy(), base.scale.copy()
    ob.visible_camera = False
    LIGHTS[h.name] = ob
    return ob


def link_lights(lights, receivers=None, exclude=None, tag="link"):
    """Light linking: each light lights only `receivers`, or everything but `exclude`."""
    coll = bpy.data.collections.new(f"{tag}_recv")
    objs = receivers if receivers is not None else exclude
    for o in objs:
        coll.objects.link(o)
    if exclude is not None:
        for co in coll.collection_objects:
            co.light_linking.link_state = "EXCLUDE"
    for li in lights:
        li.light_linking.receiver_collection = coll
    return coll


def area(name, loc, aim, size, energy, colour, spread_deg=180.0):
    li = bpy.data.lights.new(name, "AREA")
    li.shape, li.size, li.size_y = "RECTANGLE", size[0], size[1]
    li.energy, li.color, li.spread = energy, colour, math.radians(spread_deg)
    ob = _link(bpy.data.objects.new(name, li))
    ob.location = loc
    d = Vector(aim) - Vector(loc)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    ob.visible_camera = False
    ob.visible_glossy = False
    LIGHTS[name] = ob
    return ob


def soften_light(ob, fall=2.0, top=None, feather=1.0):
    """Give an area light the falloff of a real soft box: full in its middle, fading to nothing at its edges (so its
    mirror image in glass or a satin floor has no hard border). `top`: the height of its brightest line, 0..1 (default
    the middle). `feather` over 1.5: the light also ends without a slope, for one that is mirrored in the wet floor."""
    li = ob.data
    li.use_nodes = True
    nt = li.node_tree
    em = next(n for n in nt.nodes if n.type == "EMISSION")
    u, v, _ = _xyz(nt, _n(nt, "ShaderNodeNewGeometry").outputs["Parametric"])
    c = 0.5 if top is None else top
    du = _math(nt, "MULTIPLY", _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", u, 0.5)), 2.0)
    dv = _math(nt, "DIVIDE", _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", v, c)), max(c, 1.0 - c))
    fu = _math(nt, "SUBTRACT", 1.0, _math(nt, "POWER", du, fall), clamp=True)
    fv = _math(nt, "SUBTRACT", 1.0, _math(nt, "POWER", dv, fall), clamp=True)
    if feather != 1.0:
        fu, fv = _math(nt, "POWER", fu, feather), _math(nt, "POWER", fv, feather)
    nt.links.new(_math(nt, "MULTIPLY", _math(nt, "MULTIPLY", fu, fv), 2.0), em.inputs["Strength"])
    return ob


def point(name, loc, energy, colour, radius=0.01):
    li = bpy.data.lights.new(name, "POINT")
    li.energy, li.color, li.shadow_soft_size = energy, colour, radius
    ob = _link(bpy.data.objects.new(name, li))
    ob.location = loc
    ob.visible_camera = False
    ob.visible_glossy = False
    LIGHTS[name] = ob
    return ob


def haze_material(name, density, colour=(0.92, 0.90, 1.0), drift=0.0, aniso=0.0, shape=None, vary=0.45):
    """Stage haze. `drift` > 0 lets the density wander (0.55-1.45 x) in slow soft clouds, as real haze hangs. `shape`
    = (L, r_floor, r_top[, t_floor, t_clear]) for a frustum built along its local Z (centred, -L/2 at the floor end):
    the density thins with height (1.0 at the floor to 0.3 at the lamp) and feathers out over the outer 45 % of the
    radius, so the column has no edge (round 1's hard-walled frustums read as hanging curtains). With t_floor/t_clear
    (fractions of L) it is also half as dense in the first few decimetres over the floor, so the low cameras do not look
    at the objects through a lit veil (preview 2: the phone's display and the line greyed by it)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (*colour, 1)
    pv.inputs["Anisotropy"].default_value = aniso
    dens = density
    o = _obj(nt) if (drift or shape) else None
    if drift:
        n = _noise(nt, o, drift, 3.0, 0.55, stretch=(1.0, 1.0, 0.45))
        dens = _math(nt, "MULTIPLY", _maprange(nt, n, 0.3, 0.7, 1.0 - vary, 1.0 + vary), density)
    if shape:
        L, r0, r1 = shape[:3]
        x, y, z = _xyz(nt, o)
        t = _maprange(nt, z, -L / 2, L / 2, 0.0, 1.0)
        rad = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", x, x), _math(nt, "MULTIPLY", y, y)))
        R = _math(nt, "ADD", r0, _math(nt, "MULTIPLY", t, r1 - r0))
        rel = _math(nt, "DIVIDE", rad, R)
        mr = _n(nt, "ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.55, 1.0
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 1.0, 0.0
        nt.links.new(rel, mr.inputs["Value"])
        fall = _math(nt, "MULTIPLY", _out(mr, "Result"), _maprange(nt, t, 0.0, 1.0, 1.0, 0.3))
        if len(shape) > 3:
            fall = _math(nt, "MULTIPLY", fall, _maprange(nt, t, shape[3], shape[4], 0.5, 1.0))
        dens = _math(nt, "MULTIPLY", dens, fall) if not isinstance(dens, float) else _math(nt, "MULTIPLY", fall, dens)
    _set(nt, pv.inputs["Density"], dens)
    nt.links.new(pv.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    return m


def haze_cone(name, lamp, aim, r_floor, r_top, density, drift=0.7, floor_z=-0.25, aniso=0.0, clear=0.35, vary=0.45):
    """Haze only around a spot's cone: a frustum from below the floor up to just under the lamp, `r_floor` wide at the
    floor and `r_top` under the lamp, thinning upward and feathered at its rim, so the dark round the pools stays
    black and the column has no wall."""
    lamp, aim = Vector(lamp), Vector(aim)
    ax = (lamp - aim).normalized()
    t0 = (floor_z - aim.z) / ax.z
    bot = aim + ax * t0
    top = lamp - ax * 0.3
    L = (top - bot).length
    rot = ax.to_track_quat("Z", "Y").to_matrix().to_4x4()
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=r_floor, radius2=r_top, depth=L,
                          matrix=Matrix.Identity(4))
    bm.to_mesh(me)
    bm.free()
    ob = _link(bpy.data.objects.new(name, me))
    ob.matrix_world = Matrix.Translation((bot + top) / 2) @ rot
    t_floor = (0.0 - floor_z) / ax.z / L          # where the stage floor cuts the column, as a fraction of L
    t_clear = t_floor + clear / ax.z / L
    me.materials.append(haze_material(name, density, drift=drift, aniso=aniso,
                                      shape=(L, r_floor, r_top, t_floor, t_clear), vary=vary))
    ob.visible_shadow = False
    return ob


def haze_room(name, centre, size, density):
    """A very thin even haze through the whole space round the stage, so the air between the pools is not dead flat and
    the lamps' cones show faintly all the way up."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(centre) @ Matrix.Diagonal((*size, 1.0)))
    bm.to_mesh(me)
    bm.free()
    ob = _link(bpy.data.objects.new(name, me))
    me.materials.append(haze_material(name, density))
    ob.visible_shadow = False
    return ob


def mesh_obj(name, bm, m, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = _link(bpy.data.objects.new(name, me))
    if isinstance(m, (list, tuple)):
        for mm in m:
            me.materials.append(mm)
    else:
        me.materials.append(m)
    return ob


def bevelled(ob, width, segs=3, angle=40):
    bv = ob.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method = width, segs, "ANGLE"
    bv.angle_limit = math.radians(angle)
    ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    return ob


def subsurf(ob, levels=2):
    sd = ob.modifiers.new("subd", "SUBSURF")
    sd.levels = sd.render_levels = levels
    return ob


def add_box(bm, size, loc):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(loc) @ Matrix.Diagonal((*size, 1)))
