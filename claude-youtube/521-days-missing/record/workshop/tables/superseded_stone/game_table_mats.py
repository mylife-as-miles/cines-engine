"""Surfaces of the game table: old carved stone, each figure's with a faint dull colour of its own, the dark slab, the light in
its gap, the air and her thread. Everything is computed; no picture files. Lengths in metres.

Every lamp and every light here is white: its colour is given afterwards, when the light layers are mixed (game_table.py).
"""
import bpy


# ---------------------------------------------------------------- small node helpers

def _new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    return m, nt, nt.nodes.new("ShaderNodeOutputMaterial")


def _set(nt, sock, v):
    if hasattr(v, "is_output"):
        nt.links.new(v, sock)
    elif isinstance(v, (tuple, list)) and sock.type == "RGBA":
        sock.default_value = (*v[:3], 1.0)
    else:
        sock.default_value = v


def _math(nt, op, a, b=0.0, c=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation, n.use_clamp = op, clamp
    _set(nt, n.inputs[0], a)
    _set(nt, n.inputs[1], b)
    if c is not None:
        _set(nt, n.inputs[2], c)
    return n.outputs[0]


def _mix(nt, f, a, b, mode="MIX"):
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type, n.blend_type = "RGBA", mode
    _set(nt, n.inputs["Factor"], f)
    ab = [s for s in n.inputs if s.type == "RGBA"]
    _set(nt, ab[0], a)
    _set(nt, ab[1], b)
    return next(s for s in n.outputs if s.type == "RGBA")


def _range(nt, v, a, b, c=0.0, d=1.0, smooth=True):
    n = nt.nodes.new("ShaderNodeMapRange")
    n.interpolation_type = "SMOOTHSTEP" if smooth else "LINEAR"
    n.clamp = True
    for i, x in enumerate((v, a, b, c, d)):
        _set(nt, n.inputs[i], x)
    return n.outputs[0]


def _noise(nt, vec, scale, detail=4.0, rough=0.55, dist=0.0):
    n = nt.nodes.new("ShaderNodeTexNoise")
    _set(nt, n.inputs["Vector"], vec)
    for k, v in (("Scale", scale), ("Detail", detail), ("Roughness", rough), ("Distortion", dist)):
        n.inputs[k].default_value = v
    return n.outputs[0]


def _voronoi(nt, vec, scale, feature="F1", rand=1.0):
    n = nt.nodes.new("ShaderNodeTexVoronoi")
    n.feature = feature
    _set(nt, n.inputs["Vector"], vec)
    n.inputs["Scale"].default_value = scale
    n.inputs["Randomness"].default_value = rand
    return n.outputs["Distance"]


def _attr(nt, name):
    n = nt.nodes.new("ShaderNodeAttribute")
    n.attribute_name = name
    return n.outputs["Fac"]


def _coord(nt, shift=(0, 0, 0), scale=(1, 1, 1), turn=(0, 0, 0)):
    n = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(nt.nodes.new("ShaderNodeTexCoord").outputs["Object"], n.inputs["Vector"])
    n.inputs["Location"].default_value, n.inputs["Scale"].default_value, n.inputs["Rotation"].default_value = shift, scale, turn
    return n.outputs[0]


def _up(nt):
    n = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(nt.nodes.new("ShaderNodeNewGeometry").outputs["Normal"], n.inputs[0])
    return n.outputs[2]


def _bump(nt, height, strength, distance, normal=None):
    n = nt.nodes.new("ShaderNodeBump")
    n.inputs["Strength"].default_value, n.inputs["Distance"].default_value = strength, distance
    _set(nt, n.inputs["Height"], height)
    if normal is not None:
        nt.links.new(normal, n.inputs["Normal"])
    return n.outputs[0]


def _scratches(nt, seed):
    """Fine pale lines in two directions, where something hard ran over the stone."""
    out = None
    for k, (sc, turn) in enumerate((((330, 11, 11), (0.3, 0.9, 0.5)), ((13, 360, 13), (0.7, 0.2, 1.1)))):
        v = _noise(nt, _coord(nt, (seed * 3.7 + k, seed, 0), sc, turn), 1.0, 1.0, 0.4)
        line = _range(nt, v, 0.735, 0.775)
        out = line if out is None else _math(nt, "MAXIMUM", out, line)
    return _math(nt, "MULTIPLY", out, _range(nt, _noise(nt, _coord(nt, (seed, 9, 2)), 9.0, 2.0), 0.50, 0.62))


def _surface(nt, out, color, rough, normal, spec=0.35):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    _set(nt, b.inputs["Base Color"], color)
    _set(nt, b.inputs["Roughness"], rough)
    b.inputs["Specular IOR Level"].default_value = spec
    nt.links.new(normal, b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return b


# ---------------------------------------------------------------- stone

def stone(name, dark, light, vein, seed, veins=0.5, spots=0.0, spot=(0.5, 0.45, 0.42), seam=None, fresh=1.9, polish=0.30):
    """A carved figure's stone. `dark`/`light` its two tones, `vein` thin mineral lines, `spots` pale crystals (porphyry),
    `seam` a band of another colour that runs once through the block (hers: iron, a trace of the signal's orange)."""
    m, nt, out = _new(name)
    p = _coord(nt, (seed * 1.37, seed * 0.73, seed * 2.11))
    cloud = _noise(nt, p, 6.5, 6.0, 0.62)
    c = _mix(nt, _range(nt, cloud, 0.36, 0.66), dark, light)
    grain = _noise(nt, p, 150.0, 3.0, 0.7)
    c = _mix(nt, 1.0, c, _mix(nt, _range(nt, grain, 0.30, 0.70, smooth=False), (0.62, 0.62, 0.62), (1.34, 1.34, 1.34)), "MULTIPLY")
    if spots:
        d = _voronoi(nt, p, 105.0)
        c = _mix(nt, _math(nt, "MULTIPLY", _range(nt, d, 0.34, 0.20), _math(nt, "MULTIPLY", _range(nt, _noise(nt, p, 60.0, 1.0), 0.45, 0.60), spots)), c, spot)
    warp = nt.nodes.new("ShaderNodeVectorMath")
    warp.operation = "ADD"
    w = nt.nodes.new("ShaderNodeTexNoise")
    nt.links.new(p, w.inputs["Vector"])
    w.inputs["Scale"].default_value, w.inputs["Detail"].default_value = 7.0, 4.0
    wm = nt.nodes.new("ShaderNodeVectorMath")
    wm.operation = "MULTIPLY"
    nt.links.new(w.outputs[1], wm.inputs[0])
    wm.inputs[1].default_value = (0.16, 0.16, 0.16)
    nt.links.new(p, warp.inputs[0])
    nt.links.new(wm.outputs[0], warp.inputs[1])
    e = _voronoi(nt, warp.outputs[0], 5.2, "DISTANCE_TO_EDGE")
    line = _math(nt, "MULTIPLY", _range(nt, e, 0.030, 0.004), _range(nt, _noise(nt, p, 4.0, 2.0), 0.46, 0.62))
    c = _mix(nt, _math(nt, "MULTIPLY", line, veins), c, vein)
    if seam:
        rgb, amount = seam
        sx = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(warp.outputs[0], sx.inputs[0])
        run = _math(nt, "ADD", _math(nt, "MULTIPLY", sx.outputs[2], 0.80), _math(nt, "MULTIPLY", sx.outputs[0], 0.95))
        t = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _math(nt, "FRACT", _math(nt, "MULTIPLY", run, 4.1)), 0.5))
        band = _math(nt, "MULTIPLY", _range(nt, t, 0.085, 0.010), _range(nt, _noise(nt, p, 24.0, 4.0, 0.7), 0.36, 0.58))
        c = _mix(nt, _math(nt, "MULTIPLY", band, amount), c, rgb)
    wear, cav, chip, head = (_attr(nt, k) for k in ("wear", "cav", "chip", "head"))
    patch = _range(nt, _noise(nt, p, 11.0, 3.0), 0.40, 0.64)
    hand = _math(nt, "MULTIPLY", head, _math(nt, "ADD", 0.35, _math(nt, "MULTIPLY", patch, 0.65)))
    # broken places show the fresh, paler stone; edges are rubbed; dirt sits in the hollows
    broken = _mix(nt, 1.0, c, (fresh, fresh, fresh), "MULTIPLY")
    c = _mix(nt, _math(nt, "MULTIPLY", chip, 0.62), c, broken)
    c = _mix(nt, _math(nt, "MULTIPLY", wear, _math(nt, "MULTIPLY", patch, 0.55)), c, _mix(nt, 0.35, broken, (0.42, 0.42, 0.42)))
    c = _mix(nt, _math(nt, "MULTIPLY", cav, 0.70), c, _mix(nt, 1.0, c, (0.34, 0.33, 0.32), "MULTIPLY"))
    s = _scratches(nt, seed)
    c = _mix(nt, _math(nt, "MULTIPLY", s, 0.45), c, (0.46, 0.46, 0.45))
    dust = _math(nt, "MULTIPLY", _range(nt, _up(nt), 0.35, 0.95), _range(nt, _noise(nt, p, 46.0, 5.0, 0.7), 0.38, 0.66))
    dust = _math(nt, "MULTIPLY", dust, _math(nt, "SUBTRACT", 0.52, _math(nt, "MULTIPLY", hand, 0.40)))
    c = _mix(nt, dust, c, (0.235, 0.235, 0.230))
    r = _math(nt, "SUBTRACT", _math(nt, "ADD", 0.66, _math(nt, "MULTIPLY", grain, 0.16)), _math(nt, "MULTIPLY", hand, polish))
    r = _math(nt, "SUBTRACT", r, _math(nt, "MULTIPLY", wear, 0.10))
    r = _math(nt, "ADD", r, _math(nt, "MULTIPLY", dust, 0.5), clamp=True)
    pits = _range(nt, _voronoi(nt, p, 88.0), 0.10, 0.36)
    n = _bump(nt, _noise(nt, p, 34.0, 6.0, 0.62), 0.55, 0.0042)
    n = _bump(nt, _math(nt, "ADD", grain, _math(nt, "MULTIPLY", pits, 0.8)), 0.42, 0.0010, n)
    n = _bump(nt, _math(nt, "MULTIPLY", s, -1.0), 0.6, 0.0006, n)
    _surface(nt, out, c, r, n)
    return m


def slab(name="slab stone", dark=(0.030, 0.033, 0.036), light=(0.082, 0.088, 0.092), seed=3.0, glow=None):
    """The dark matt stone of the table. `glow`: the round stone in the middle also lets some light through (white; only the
    camera sees that, the lamps do the lighting)."""
    m, nt, out = _new(name)
    p = _coord(nt, (seed, seed * 2, 0))
    own = _attr(nt, "head")
    cloud = _noise(nt, p, 5.0, 7.0, 0.64)
    c = _mix(nt, _range(nt, cloud, 0.34, 0.68), dark, light)
    c = _mix(nt, 1.0, c, _mix(nt, own, (0.74, 0.74, 0.74), (1.30, 1.30, 1.30)), "MULTIPLY")
    grain = _noise(nt, p, 130.0, 3.0, 0.7)
    c = _mix(nt, 1.0, c, _mix(nt, _range(nt, grain, 0.3, 0.7, smooth=False), (0.55, 0.55, 0.55), (1.42, 1.42, 1.42)), "MULTIPLY")
    e = _voronoi(nt, p, 3.1, "DISTANCE_TO_EDGE")
    line = _math(nt, "MULTIPLY", _range(nt, e, 0.012, 0.002), _range(nt, _noise(nt, p, 5.0, 3.0), 0.50, 0.62))
    c = _mix(nt, _math(nt, "MULTIPLY", line, 0.28), c, (0.30, 0.31, 0.32))
    wear, cav, chip = (_attr(nt, k) for k in ("wear", "cav", "chip"))
    c = _mix(nt, _math(nt, "MULTIPLY", chip, 0.55), c, (0.150, 0.155, 0.160))
    c = _mix(nt, _math(nt, "MULTIPLY", wear, 0.40), c, (0.185, 0.190, 0.195))
    c = _mix(nt, _math(nt, "MULTIPLY", cav, 0.55), c, (0.012, 0.012, 0.012))
    s = _scratches(nt, seed + 1.0)
    c = _mix(nt, _math(nt, "MULTIPLY", s, 0.42), c, (0.33, 0.33, 0.33))
    dust = _math(nt, "MULTIPLY", _range(nt, _noise(nt, p, 21.0, 6.0, 0.72), 0.44, 0.72), 0.42)
    c = _mix(nt, dust, c, (0.150, 0.152, 0.152))
    r = _math(nt, "ADD", _math(nt, "ADD", 0.70, _math(nt, "MULTIPLY", grain, 0.18)), _math(nt, "MULTIPLY", dust, 0.3), clamp=True)
    pits = _range(nt, _voronoi(nt, p, 70.0), 0.08, 0.34)
    n = _bump(nt, _noise(nt, p, 26.0, 7.0, 0.64), 0.60, 0.0040)
    n = _bump(nt, _math(nt, "ADD", grain, _math(nt, "MULTIPLY", pits, 0.9)), 0.45, 0.0011, n)
    n = _bump(nt, _math(nt, "MULTIPLY", s, -1.0), 0.6, 0.0006, n)
    b = _surface(nt, out, c, r, n, spec=0.28)
    if glow:
        sx = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(_coord(nt), sx.inputs[0])
        rr = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "POWER", sx.outputs[0], 2.0), _math(nt, "POWER", sx.outputs[1], 2.0)))
        k = _math(nt, "ADD", glow[1], _math(nt, "MULTIPLY", _math(nt, "POWER", _range(nt, rr, glow[2], glow[3], smooth=False), 1.7), 1.0 - glow[1]))
        k = _math(nt, "MULTIPLY", k, _range(nt, cloud, 0.28, 0.72, 0.42, 1.35))
        k = _math(nt, "MULTIPLY", k, _range(nt, _noise(nt, p, 19.0, 6.0, 0.7), 0.30, 0.66, 0.55, 1.15))
        k = _math(nt, "MULTIPLY", k, _math(nt, "SUBTRACT", 1.0, _math(nt, "MULTIPLY", dust, 1.3)))
        k = _math(nt, "ADD", k, _math(nt, "MULTIPLY", line, 0.35))
        eye = nt.nodes.new("ShaderNodeLightPath").outputs["Is Camera Ray"]
        b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
        nt.links.new(_math(nt, "MULTIPLY", _math(nt, "MULTIPLY", k, eye), glow[0]), b.inputs["Emission Strength"])
        m.cycles.emission_sampling = "NONE"
    return m


# ---------------------------------------------------------------- light and air

def _glow(nt, out, strength, rgb=(1, 1, 1)):
    """Light laid over what is behind it: nothing solid."""
    e, t, a = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeAddShader")
    e.inputs["Color"].default_value = (*rgb, 1)
    _set(nt, e.inputs["Strength"], strength)
    nt.links.new(e.outputs[0], a.inputs[0])
    nt.links.new(t.outputs[0], a.inputs[1])
    nt.links.new(a.outputs[0], out.inputs["Surface"])


def curtain(name, strength, seed, low=0.05, high=0.17, base=0.30):
    """The light standing over the gap: uneven tongues, tall here and low there, that thin out upwards."""
    m, nt, out = _new(name)
    sx = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(nt.nodes.new("ShaderNodeTexCoord").outputs["Object"], sx.inputs[0])
    ring = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sx.outputs[0], ring.inputs[0])
    nt.links.new(sx.outputs[1], ring.inputs[1])
    ring.inputs[2].default_value = seed
    flat = ring.outputs[0]
    tall = _range(nt, _noise(nt, flat, 8.5, 3.0, 0.6), 0.32, 0.70, low, high)
    fine = _math(nt, "ADD", _math(nt, "MULTIPLY", _noise(nt, flat, 34.0, 2.0, 0.6), 0.6), _math(nt, "MULTIPLY", _noise(nt, flat, 105.0, 1.0, 0.5), 0.4))
    k = _range(nt, fine, 0.36, 0.64, base, 1.25)
    z = _math(nt, "MAXIMUM", sx.outputs[2], 0.0)
    fall = _math(nt, "EXPONENT", _math(nt, "MULTIPLY", _math(nt, "DIVIDE", z, tall), -1.0))
    _glow(nt, out, _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", fall, k), strength))
    m.cycles.emission_sampling = "NONE"
    return m


def light_line(name, strength):
    m, nt, out = _new(name)
    v = _range(nt, _noise(nt, _coord(nt), 46.0, 3.0), 0.30, 0.66, 0.55, 1.2)
    _glow(nt, out, _math(nt, "MULTIPLY", v, strength))
    m.cycles.emission_sampling = "NONE"
    return m


def filament(name, core, rim):
    """Her thread: bright in the middle, softer at its edges."""
    m, nt, out = _new(name)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    _glow(nt, out, _range(nt, lw.outputs["Facing"], 0.0, 0.9, core, rim))
    m.cycles.emission_sampling = "NONE"
    return m


def air(name, density, forward=0.25):
    m, nt, out = _new(name)
    v = nt.nodes.new("ShaderNodeVolumeScatter")
    v.inputs["Color"].default_value = (1, 1, 1, 1)
    v.inputs["Density"].default_value, v.inputs["Anisotropy"].default_value = density, forward
    nt.links.new(v.outputs[0], out.inputs["Volume"])
    return m


def nothing(name="shadow card"):
    """For a card that only stops light."""
    m, nt, out = _new(name)
    b = nt.nodes.new("ShaderNodeBsdfDiffuse")
    b.inputs["Color"].default_value = (0, 0, 0, 1)
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m
