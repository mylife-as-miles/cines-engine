"""Surfaces of lantern.py, the film's own invented game world: a night freighter and its lamp-headed crew. Oiled canvas, harness
leather, old painted steel, fluted lamp glass, the air, the sky behind the window. Everything is computed; no picture files. Lengths in
metres. The lamps are white: their colour is given when the light layers are mixed (lantern.py)."""
import bpy


# ---------------------------------------------------------------- small node helpers

def new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    return m, nt, nt.nodes.new("ShaderNodeOutputMaterial")


def put(nt, sock, v):
    if hasattr(v, "is_output"):
        nt.links.new(v, sock)
    elif isinstance(v, (tuple, list)) and sock.type == "RGBA":
        sock.default_value = (*v[:3], 1.0)
    else:
        sock.default_value = v


def op(nt, kind, a, b=0.0, c=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation, n.use_clamp = kind, clamp
    put(nt, n.inputs[0], a)
    put(nt, n.inputs[1], b)
    if c is not None:
        put(nt, n.inputs[2], c)
    return n.outputs[0]


def mix(nt, f, a, b, mode="MIX"):
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type, n.blend_type = "RGBA", mode
    put(nt, n.inputs["Factor"], f)
    ab = [s for s in n.inputs if s.type == "RGBA"]
    put(nt, ab[0], a)
    put(nt, ab[1], b)
    return next(s for s in n.outputs if s.type == "RGBA")


def ramp(nt, v, a, b, c=0.0, d=1.0, smooth=True):
    n = nt.nodes.new("ShaderNodeMapRange")
    n.interpolation_type, n.clamp = "SMOOTHSTEP" if smooth else "LINEAR", True
    for i, x in enumerate((v, a, b, c, d)):
        put(nt, n.inputs[i], x)
    return n.outputs[0]


def noise(nt, vec, scale, detail=4.0, rough=0.55, dist=0.0):
    n = nt.nodes.new("ShaderNodeTexNoise")
    put(nt, n.inputs["Vector"], vec)
    for k, v in (("Scale", scale), ("Detail", detail), ("Roughness", rough), ("Distortion", dist)):
        n.inputs[k].default_value = v
    return n.outputs[0]


def coord(nt, shift=(0, 0, 0), scale=(1, 1, 1), turn=(0, 0, 0), kind="Object"):
    n = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(nt.nodes.new("ShaderNodeTexCoord").outputs[kind], n.inputs["Vector"])
    n.inputs["Location"].default_value, n.inputs["Scale"].default_value, n.inputs["Rotation"].default_value = shift, scale, turn
    return n.outputs[0]


def axes(nt, vec=None):
    n = nt.nodes.new("ShaderNodeSeparateXYZ")
    put(nt, n.inputs[0], vec if vec is not None else coord(nt))
    return n.outputs


def geo(nt, what):
    return nt.nodes.new("ShaderNodeNewGeometry").outputs[what]


def bump(nt, height, strength, distance, normal=None):
    n = nt.nodes.new("ShaderNodeBump")
    n.inputs["Strength"].default_value, n.inputs["Distance"].default_value = strength, distance
    put(nt, n.inputs["Height"], height)
    if normal is not None:
        nt.links.new(normal, n.inputs["Normal"])
    return n.outputs[0]


def body(nt, out, color, rough, normal=None, spec=0.4, **more):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    put(nt, b.inputs["Base Color"], color)
    put(nt, b.inputs["Roughness"], rough)
    b.inputs["Specular IOR Level"].default_value = spec
    for k, v in more.items():
        put(nt, b.inputs[k.replace("_", " ")], v)
    if normal is not None:
        nt.links.new(normal, b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return b


def scratches(nt, seed, lo=0.735, hi=0.775, many=0.5):
    """Fine pale lines in two directions, where something hard ran over the surface."""
    res = None
    for k, (sc, turn) in enumerate((((240, 8, 8), (0.3, 0.9, 0.5)), ((9, 260, 9), (0.7, 0.2, 1.1)))):
        line = ramp(nt, noise(nt, coord(nt, (seed * 3.7 + k, seed, 0), sc, turn), 1.0, 1.0, 0.4), lo, hi)
        res = line if res is None else op(nt, "MAXIMUM", res, line)
    return op(nt, "MULTIPLY", res, ramp(nt, noise(nt, coord(nt, (seed, 9, 2)), 7.0, 2.0), many, many + 0.12))


# ---------------------------------------------------------------- the crew

def canvas(name, rgb, seed):
    """Heavy oiled work cloth: pale where it is rubbed, dark in its folds, dusty from the boots up, double sewn."""
    m, nt, out = new(name)
    p = coord(nt, (seed * 1.7, seed * 0.9, seed * 2.3))
    x, y, z = axes(nt)
    cloud = noise(nt, p, 5.0, 5.0, 0.6)
    col = mix(nt, ramp(nt, cloud, 0.30, 0.72), tuple(c * 0.60 for c in rgb), tuple(c * 1.15 for c in rgb))
    runs = noise(nt, coord(nt, (seed, seed * 2, 0), (16, 16, 1.4)), 1.0, 3.0, 0.6)
    col = mix(nt, op(nt, "MULTIPLY", ramp(nt, runs, 0.52, 0.74), 0.6), col, tuple(c * 0.28 for c in rgb))
    rub = op(nt, "MULTIPLY", ramp(nt, geo(nt, "Pointiness"), 0.505, 0.57), ramp(nt, noise(nt, p, 44.0, 4.0, 0.7), 0.38, 0.62))
    lum = 0.3 * rgb[0] + 0.55 * rgb[1] + 0.15 * rgb[2]
    pale = tuple(0.5 * c + 0.5 * (lum + 0.12) for c in rgb)
    col = mix(nt, op(nt, "MULTIPLY", rub, 0.7), col, pale)
    col = mix(nt, op(nt, "MULTIPLY", ramp(nt, geo(nt, "Pointiness"), 0.494, 0.44), 0.75), col, tuple(c * 0.14 for c in rgb))
    low = ramp(nt, op(nt, "ADD", z, op(nt, "MULTIPLY", noise(nt, p, 8.0, 4.0), 0.4)), 0.95, 0.25)
    dust = op(nt, "MULTIPLY", op(nt, "MULTIPLY", low, 0.5), ramp(nt, noise(nt, p, 26.0, 5.0, 0.7), 0.30, 0.66))
    col = mix(nt, dust, col, (0.115, 0.105, 0.090))
    n = bump(nt, noise(nt, p, 330.0, 2.0, 0.6), 0.22, 0.0008)
    n = bump(nt, noise(nt, p, 70.0, 4.0, 0.62), 0.25, 0.004, n)
    rough = op(nt, "ADD", ramp(nt, noise(nt, p, 17.0, 4.0), 0.3, 0.7, 0.44, 0.70), op(nt, "MULTIPLY", dust, 0.3), clamp=True)
    body(nt, out, col, rough, n, spec=0.40)
    return m


def leather(name="leather", rgb=(0.085, 0.040, 0.018), seed=2.0):
    m, nt, out = new(name)
    p = coord(nt, (seed, seed * 2, seed))
    col = mix(nt, ramp(nt, noise(nt, p, 9.0, 5.0, 0.65), 0.34, 0.70), tuple(c * 0.45 for c in rgb), tuple(c * 1.25 for c in rgb))
    col = mix(nt, op(nt, "MULTIPLY", ramp(nt, geo(nt, "Pointiness"), 0.51, 0.58), 0.7), col, tuple(c * 2.0 + 0.03 for c in rgb))
    v = nt.nodes.new("ShaderNodeTexVoronoi")
    put(nt, v.inputs["Vector"], p)
    v.inputs["Scale"].default_value = 210.0
    n = bump(nt, v.outputs["Distance"], 0.22, 0.0012)
    body(nt, out, col, ramp(nt, noise(nt, p, 24.0, 4.0), 0.3, 0.7, 0.34, 0.62), bump(nt, noise(nt, p, 40.0, 4.0), 0.25, 0.003, n), spec=0.45)
    return m


def fluted(name="lamp glass", flutes=40, middle=(0.0, 0.0)):
    """The lamp's outer glass: clear, pressed into fine upright flutes, a mirror where one looks along it. No refraction (no noise)."""
    m, nt, out = new(name)
    x, y, _ = axes(nt)
    a = op(nt, "ARCTAN2", op(nt, "SUBTRACT", y, middle[1]), op(nt, "SUBTRACT", x, middle[0]))
    w = op(nt, "SINE", op(nt, "MULTIPLY", a, float(flutes)))
    g, t = nt.nodes.new("ShaderNodeBsdfGlossy"), nt.nodes.new("ShaderNodeBsdfTransparent")
    g.inputs["Roughness"].default_value = 0.07
    put(nt, g.inputs["Color"], (0.9, 0.9, 0.9))
    nt.links.new(bump(nt, w, 0.55, 0.0030), g.inputs["Normal"])
    dirt = ramp(nt, noise(nt, coord(nt), 22.0, 5.0, 0.7), 0.42, 0.78, 1.0, 0.55)
    put(nt, t.inputs["Color"], mix(nt, dirt, (0.35, 0.33, 0.30), (0.92, 0.94, 0.94)))
    f = nt.nodes.new("ShaderNodeFresnel")
    f.inputs["IOR"].default_value = 1.45
    s = nt.nodes.new("ShaderNodeMixShader")
    put(nt, s.inputs[0], op(nt, "ADD", f.outputs[0], 0.015, clamp=True))
    nt.links.new(t.outputs[0], s.inputs[1])
    nt.links.new(g.outputs[0], s.inputs[2])
    nt.links.new(s.outputs[0], out.inputs["Surface"])
    return m


def frost(name, seen, thrown, mid=(0.0, 0.0, 0.0), high=0.075, cover=0.55):
    """The frosted inner tube round the filament. `seen`: how bright the eye sees it; `thrown`: how much light it gives to the things
    near it (a lens cannot hold both). It is brightest in the middle and lets the filament through."""
    m, nt, out = new(name)
    _, _, z = axes(nt)
    lp = nt.nodes.new("ShaderNodeLightPath")
    near = op(nt, "DIVIDE", op(nt, "SUBTRACT", z, mid[2]), high)
    fall = op(nt, "ADD", op(nt, "MULTIPLY", op(nt, "POWER", 2.718, op(nt, "MULTIPLY", op(nt, "MULTIPLY", near, near), -1.0)), 0.8), 0.2)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.4
    face = ramp(nt, lw.outputs["Facing"], 0.0, 1.0, 1.0, 0.30)
    dirty = ramp(nt, noise(nt, coord(nt), 26.0, 5.0, 0.7), 0.35, 0.72, 1.0, 0.62)
    see = op(nt, "MULTIPLY", op(nt, "MULTIPLY", op(nt, "MULTIPLY", fall, face), dirty), seen)
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type = "FLOAT"
    fl = [s for s in n.inputs if s.type == "VALUE"]
    put(nt, fl[0], op(nt, "MAXIMUM", lp.outputs["Is Camera Ray"], lp.outputs["Is Glossy Ray"]))
    put(nt, fl[1], thrown)
    put(nt, fl[2], see)
    e, t = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeBsdfTransparent")
    put(nt, e.inputs["Strength"], next(s for s in n.outputs if s.type == "VALUE"))
    s = nt.nodes.new("ShaderNodeMixShader")
    s.inputs[0].default_value = cover
    nt.links.new(t.outputs[0], s.inputs[1])
    nt.links.new(e.outputs[0], s.inputs[2])
    nt.links.new(s.outputs[0], out.inputs["Surface"])
    return m


def rubber(name="rubber", rgb=(0.016, 0.016, 0.017)):
    m, nt, out = new(name)
    p = coord(nt)
    col = mix(nt, ramp(nt, noise(nt, p, 40.0, 5.0, 0.7), 0.44, 0.72), rgb, tuple(c * 3.2 + 0.012 for c in rgb))
    body(nt, out, col, ramp(nt, noise(nt, p, 22.0, 4.0), 0.3, 0.7, 0.42, 0.72), bump(nt, noise(nt, p, 90.0, 4.0), 0.25, 0.002))
    return m


# ---------------------------------------------------------------- the ship

def metal(name, rgb, seed, bare=(0.16, 0.165, 0.17), wear=0.5, tile=None, gloss=0.42, grid=(0.0, 0.0)):
    """Old painted steel: chipped at the edges to the bare metal, scratched, greasy. `tile`: plates of that size on the floor."""
    m, nt, out = new(name)
    p = coord(nt, (seed * 1.3, seed * 2.1, seed))
    cloud = noise(nt, p, 2.4, 6.0, 0.62)
    col = mix(nt, ramp(nt, cloud, 0.32, 0.70), tuple(c * 0.55 for c in rgb), tuple(c * 1.2 for c in rgb))
    chips = op(nt, "MULTIPLY", ramp(nt, noise(nt, p, 34.0, 6.0, 0.72), 0.62 - 0.10 * wear, 0.66 - 0.10 * wear), ramp(nt, noise(nt, p, 3.1, 3.0), 0.46, 0.60))
    s = scratches(nt, seed, 0.72, 0.765, 0.44)
    grease = ramp(nt, noise(nt, p, 5.5, 5.0, 0.7), 0.50, 0.74)
    col = mix(nt, op(nt, "MULTIPLY", grease, 0.6), col, tuple(c * 0.28 for c in rgb))
    col = mix(nt, op(nt, "MULTIPLY", op(nt, "MAXIMUM", chips, op(nt, "MULTIPLY", s, 0.6)), 0.8), col, bare)
    n = bump(nt, noise(nt, p, 85.0, 4.0, 0.6), 0.10, 0.002)
    n = bump(nt, op(nt, "SUBTRACT", 1.0, chips), 0.35, 0.0015, n)
    if tile:
        x, y, _ = axes(nt)
        gap = None
        for a, shift in ((x, grid[0]), (y, grid[1])):
            f = op(nt, "FRACT", op(nt, "DIVIDE", op(nt, "ADD", a, 50.0 * tile + shift), tile))
            d = op(nt, "MULTIPLY", op(nt, "MINIMUM", f, op(nt, "SUBTRACT", 1.0, f)), tile)
            g = ramp(nt, d, 0.0055, 0.0025)
            gap = g if gap is None else op(nt, "MAXIMUM", gap, g)
        col = mix(nt, op(nt, "MULTIPLY", gap, 0.92), col, (0.004, 0.004, 0.005))
        n = bump(nt, op(nt, "SUBTRACT", 1.0, gap), 0.8, 0.004, n)
    rough = ramp(nt, noise(nt, p, 8.0, 5.0, 0.65), 0.30, 0.72, gloss - 0.16, gloss + 0.20)
    body(nt, out, col, rough, n, spec=0.5, Metallic=op(nt, "MULTIPLY", op(nt, "MAXIMUM", chips, s), 0.7))
    return m


def glow(name, strength, dirty=0.0, seed=1.0, mirrored=1.0):
    """A shining surface. `mirrored`: how strong it stands in a mirror (the table's ring drew a mouth in every visor)."""
    m, nt, out = new(name)
    e = nt.nodes.new("ShaderNodeEmission")
    v = strength
    if mirrored != 1.0:
        v = op(nt, "MULTIPLY", v, ramp(nt, nt.nodes.new("ShaderNodeLightPath").outputs["Is Glossy Ray"], 0.0, 1.0, 1.0, mirrored, smooth=False))
    if dirty:
        v = op(nt, "MULTIPLY", v, ramp(nt, noise(nt, coord(nt, (seed, 0, 0)), 11.0, 4.0, 0.65), 0.28, 0.62, 1.0 - dirty, 1.0))
    put(nt, e.inputs["Strength"], v)
    nt.links.new(e.outputs[0], out.inputs["Surface"])
    return m


def air(name, density, forward=0.35):
    m, nt, out = new(name)
    v = nt.nodes.new("ShaderNodeVolumeScatter")
    v.inputs["Color"].default_value, v.inputs["Density"].default_value, v.inputs["Anisotropy"].default_value = (1, 1, 1, 1), density, forward
    nt.links.new(v.outputs[0], out.inputs["Volume"])
    return m


def stars(name="stars", strength=1.0):
    """The sky behind the window: few, small, uneven stars and a faint band of dust."""
    m, nt, out = new(name)
    p = coord(nt)
    tot = None
    for k, (sc, size, lim, amp) in enumerate(((0.26, 0.060, 0.60, 1.6), (0.55, 0.080, 0.52, 0.50), (1.10, 0.110, 0.45, 0.16))):
        v = nt.nodes.new("ShaderNodeTexVoronoi")
        put(nt, v.inputs["Vector"], p)
        v.inputs["Scale"].default_value = sc
        r = axes(nt, v.outputs["Color"])
        s = op(nt, "MULTIPLY", ramp(nt, v.outputs["Distance"], size, 0.0), op(nt, "MULTIPLY", ramp(nt, r[0], lim, 1.0), amp))
        tot = s if tot is None else op(nt, "ADD", tot, s)
    dust = op(nt, "MULTIPLY", ramp(nt, noise(nt, coord(nt, (3, 1, 0), (0.012, 0.012, 0.032), (0, 0.6, 0)), 1.0, 6.0, 0.62), 0.46, 0.86), 0.0007)
    e = nt.nodes.new("ShaderNodeEmission")
    put(nt, e.inputs["Strength"], op(nt, "MULTIPLY", op(nt, "ADD", tot, dust), strength))
    nt.links.new(e.outputs[0], out.inputs["Surface"])
    return m


def planet(name="planet", sun=(0.86, 0.25, 0.44)):
    """A far world, lit from one side: only its edge and a little of its clouds are seen. It shines by itself (no lamp needed)."""
    m, nt, out = new(name)
    n = nt.nodes.new("ShaderNodeVectorMath")
    n.operation = "DOT_PRODUCT"
    nt.links.new(geo(nt, "Normal"), n.inputs[0])
    n.inputs[1].default_value = sun
    lit = ramp(nt, n.outputs["Value"], -0.05, 0.75)
    cloud = ramp(nt, noise(nt, coord(nt, (2, 5, 1), (1, 1, 2.4), (0.3, 0.2, 0)), 0.09, 9.0, 0.62, 0.7), 0.36, 0.72, 0.18, 1.0)
    f = nt.nodes.new("ShaderNodeLayerWeight")
    f.inputs["Blend"].default_value = 0.25
    rim = op(nt, "MULTIPLY", f.outputs["Facing"], 0.9)
    e = nt.nodes.new("ShaderNodeEmission")
    put(nt, e.inputs["Strength"], op(nt, "MULTIPLY", lit, op(nt, "ADD", cloud, rim)))
    nt.links.new(e.outputs[0], out.inputs["Surface"])
    return m
