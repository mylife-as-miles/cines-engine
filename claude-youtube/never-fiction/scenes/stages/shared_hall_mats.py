"""Materials for the inside of the shared house (shared_hall) and its rented room (plain_room): cheap paint over old paper,
worn carpet, yellowed gloss, laminate. Everything used, nothing dirty: no marks, no stains that could be read as anything.
"""
import math

from drive_night_mats import keep
from drive_night_nodes import Mat, S, lin


@keep("paper")
def woodchip(hexa="#CFC6AE", scuff=0.5, chips=1.0):
    """Woodchip paper under many coats of emulsion: chips, seams, grey where coats and shoulders pass."""
    T = Mat("woodchip " + hexa)
    P = T.pos()
    x, y, z = T.xyz()
    c = T.times(lin(hexa), T.noise(P, 1.1, 4, 0.6).ramp(0.2, 0.8, 0.84, 1.05))
    grey = (T.noise(T.stretch(P, (1.6, 1.6, 2.6)), 1.0, 4, 0.62) * 0.9 + z.ramp(0.35, 1.45, 0.22, -0.20)).ramp(0.50, 0.86) * scuff
    c = T.mix(grey * 0.55, c, lin("#8B8472"))
    # roller coats: a slightly different cream where a wall was touched up
    patch = T.noise(P, 0.75, 1, 0.4).ramp(0.60, 0.625)
    c = T.mix(patch * 0.16, c, lin("#E3DCC6"))
    a = T.vor(T.warp(T.stretch(P, (1.0, 1.0, 0.72)), 0.010, 60), 105, "Distance")
    b = T.vor(T.warp(P, 0.012, 50), 47, ("Distance", "Color"))
    r, _, _ = T.sep(b[1], rgb=True)
    chip = (a.ramp(0.12, 0.34, 1.0, 0.0) * 0.55 + b[0].ramp(0.10, 0.26, 1.0, 0.0) * r.over(0.45)).clamp()
    T.set(color=T.times(c, chip.ramp(0, 1, 0.97, 1.03)), rough=T.fmix(grey, 0.70, 0.50), spec=0.35)
    T.bump(chip * chips + T.noise(P, 300, 2, 0.6) * 0.12, 0.0016)
    return T.m


@keep("emulsion")
def emulsion(hexa="#D6CFBC", scuff=0.35):
    """Smooth painted plaster: roller stipple, filled holes, a faint tide of wear."""
    T = Mat("emulsion " + hexa)
    P = T.pos()
    z = T.xyz()[2]
    c = T.times(lin(hexa), T.noise(P, 0.9, 4, 0.6).ramp(0.2, 0.8, 0.86, 1.05))
    grey = (T.noise(T.stretch(P, (2.2, 2.2, 3.4)), 1.0, 4, 0.62) * 0.9 + z.ramp(0.3, 1.3, 0.20, -0.22)).ramp(0.52, 0.88) * scuff
    c = T.mix(grey * 0.5, c, lin("#8C8676"))
    fill = T.vor(T.warp(P, 0.03, 9), 1.9, "Distance").ramp(0.030, 0.044, 1.0, 0.0)
    c = T.mix(fill * 0.30, c, lin("#E9E4D8"))
    T.set(color=c, rough=T.fmix(fill, 0.74, 0.60), spec=0.35)
    T.bump(T.noise(P, 210, 2, 0.6) * 0.7 + T.noise(P, 3.0, 3, 0.5) * 2.2 + fill * 0.5, 0.0007)
    return T.m


@keep("gloss")
def gloss(hexa="#DAD5C4", wear=0.4):
    """White gloss gone cream: brush lines along the wood, chips to an older coat at the edges and low down."""
    T = Mat("gloss " + hexa)
    r, g, b, a = T.rnd()
    P = T.pos()
    z = T.xyz()[2]
    c = T.times(lin(hexa), T.noise(P, 2.2, 3, 0.6).ramp(0.2, 0.8, 0.88, 1.04))
    edge = S(T, T.geo().outputs["Pointiness"]).ramp(0.52, 0.60)
    chip = (T.noise(P, 62, 4, 0.66) * 0.62 + edge * 0.26).ramp(0.66, 0.70) * wear              # only where an edge has been knocked: a fleck on an open face would read as a stain
    c = T.mix(chip, c, lin("#8A7C62"))
    dust = T.up().ramp(0.6, 0.95) * T.noise(P, 30, 3, 0.6).ramp(0.3, 0.8)
    c = T.mix(dust * 0.35, c, lin("#9C968A"))
    T.set(color=c, rough=(T.noise(P, 6, 3, 0.6).ramp(0.3, 0.8, 0.20, 0.36) + dust * 0.3), spec=0.5)
    T.bump(T.noise(T.stretch(P, (70, 70, 9)), 1.0, 2, 0.6) * 0.5 + T.noise(P, 9, 2, 0.5) * 1.5 - chip * 0.6, 0.0006)
    return T.m


@keep("doorpaint")
def door_green(hexa="#1A3D33"):
    """The front door's own paint, seen from inside."""
    T = Mat("door green inside")
    P = T.pos()
    c = T.times(lin(hexa), T.noise(P, 5, 3, 0.6).ramp(0.2, 0.8, 0.82, 1.16))
    chip = (T.noise(P, 55, 4, 0.66) * 0.62 + S(T, T.geo().outputs["Pointiness"]).ramp(0.52, 0.60) * 0.26).ramp(0.66, 0.70) * 0.4
    c = T.mix(chip, c, lin("#B9AE95"))
    T.set(color=c, rough=T.noise(P, 8, 3, 0.6).ramp(0.3, 0.8, 0.22, 0.42))
    T.bump(T.noise(T.stretch(P, (70, 70, 4)), 1.0, 3, 0.6), 0.0006)
    return T.m


@keep("carpet")
def carpet(a="#4A5A4B", b="#8A7F63", kind="stair"):
    """Cheap patterned carpet, flattened pale where feet go: `worn` (0..1) comes from the mesh."""
    T = Mat(f"carpet {kind} {a}")
    P = T.pos()
    u = T.uv()
    ux, uy, _ = T.sep(u)
    worn = T.attr("worn")
    # a small woven figure, one every 9 cm, half-dropped
    row = (uy / 0.090).floor()
    fx, fy = (ux / 0.090 + (row * 0.5).fract()).fract() - 0.5, (uy / 0.090).fract() - 0.5
    d = (fx.abs() + fy.abs())
    fig = d.ramp(0.16, 0.20, 1.0, 0.0) * d.ramp(0.07, 0.10, 0.35, 1.0)
    tuft = T.noise(P, 480, 2, 0.75)
    base = T.mix(fig * worn.ramp(0.15, 0.9, 0.85, 0.12), lin(a), lin(b))
    base = T.times(base, tuft.ramp(0.2, 0.8, 0.50, 1.42) * T.noise(P, 9, 4, 0.6).ramp(0.2, 0.8, 0.78, 1.14))
    base = T.mix(worn.ramp(0.35, 1.0) * T.noise(P, 26, 4, 0.66).ramp(0.28, 0.66) * 0.80, base, T.times(lin("#9A9078"), tuft.ramp(0.2, 0.8, 0.7, 1.2)))
    lint = T.noise(P, 130, 2, 0.5).ramp(0.735, 0.75)
    base = T.mix(lint * 0.5, base, lin("#C9C4B8"))
    T.set(color=base, rough=0.96, sheen=T.fmix(worn, 0.35, 0.08), spec=0.15)
    T.bump(tuft, T.fmix(worn, 0.0052, 0.0016))
    return T.m


@keep("vinyl")
def floor_vinyl():
    """Sheet flooring printed like boards: grain, a printed joint, dulled down the middle."""
    T = Mat("floor vinyl")
    P = T.pos()
    x, y, z = T.xyz()
    w, L = 0.112, 0.92
    c = (x / w).floor()
    off = T.white(T.comb(c, 3.0, 1.0))
    v = y / L + off
    r = T.white(T.comb(c, v.floor(), 7.0))
    fx, fy = (x / w).fract(), v.fract()
    j = (fx.min(1.0 - fx) * w).ramp(0.0006, 0.0020, 1.0, 0.0).max((fy.min(1.0 - fy) * L).ramp(0.0006, 0.0020, 1.0, 0.0))
    q = T.comb(x * 24.0 + r * 31.0, y * 1.7 + r * 9.0, 0.0)
    gr = T.noise(T.warp(q, 0.7, 0.6), 1.0, 4, 0.62)
    col = T.stops(gr, (0.22, lin("#3F342B")), (0.5, lin("#6A594A")), (0.78, lin("#8B7A67")))
    col = T.times(col, r.ramp(0, 1, 0.74, 1.18, False))
    col = T.mix(j * 0.8, col, lin("#241D18"))
    traffic = T.attr("worn")
    dull = (traffic * 0.8 + (T.noise(P, 4, 4, 0.62) - 0.4) * 0.8).clamp()
    col = T.mix(dull * 0.26, col, lin("#8D857A"))
    T.set(color=col, rough=T.fmix(dull, 0.24, 0.52), spec=0.45)
    T.bump(gr * 0.3 - j * 1.0 + T.noise(P, 5, 2) * 0.5, 0.0007)
    return T.m


@keep("varnish")
def varnished(hexa="#6B4426", rough=0.28, along=(50.0, 3.0, 50.0)):
    """A varnished rail or a cheap table: grain under a worn coat."""
    T = Mat("varnish " + hexa)
    P = T.pos()
    r, g, b, a = T.rnd()
    gr = T.noise(T.stretch(T.warp(P, 0.02, 4), along), 1.0, 4, 0.62)
    c = T.times(lin(hexa), gr.ramp(0.2, 0.8, 0.55, 1.45) * g.ramp(0, 1, 0.85, 1.15, False))
    hand = T.noise(P, 7, 3, 0.6).ramp(0.5, 0.75)
    T.set(color=T.mix(hand * 0.25, c, lin("#9A7A55")), rough=T.fmix(hand, rough, rough + 0.22))
    T.bump(gr, 0.0005)
    return T.m


@keep("laminate")
def laminate(hexa="#A58D6C", along=(38.0, 38.0, 1.6), rough=0.36):
    """Foil-faced chipboard: printed grain, too even, a pale bruise at the corners."""
    T = Mat("laminate " + hexa)
    P = T.pos()
    r, g, b, a = T.rnd()
    q = T.vec("ADD", P, T.comb(r * 5.0, g * 3.0, b * 7.0))
    gr = T.noise(T.stretch(T.warp(q, 0.05, 2.0), along), 1.0, 4, 0.60)
    line = T.noise(T.stretch(q, tuple(v * 3.4 for v in along)), 1.0, 2, 0.6)
    c = T.times(lin(hexa), (gr * 0.7 + line * 0.3).ramp(0.25, 0.75, 0.70, 1.22))
    bv = T.n("ShaderNodeBevel", samples=4)                                                  # the true edge, however few corners a board has
    bv.inputs["Radius"].default_value = 0.0035
    edge = (1.0 - T.vec("DOT_PRODUCT", bv.outputs[0], T.geo().outputs["True Normal"])).ramp(0.03, 0.22)
    c = T.mix(edge * T.noise(P, 40, 3).ramp(0.5, 0.62) * 0.8, c, lin("#CDBFA4"))
    T.set(color=c, rough=T.noise(P, 5, 3).ramp(0.3, 0.8, rough - 0.05, rough + 0.14), spec=0.45)
    T.bump(line, 0.00025)
    return T.m


@keep("fabric")
def fabric(hexa, weave=620.0, rough=0.9, sheen=0.3, fade=0.25, wool=0.0, bump=0.0006, tag=""):
    """Cloth in the object's own coordinates: weave, fading, a little fluff."""
    T = Mat(f"fabric {hexa} {tag}")
    P = T.obj()
    x, y, z = T.oxyz()
    c = T.times(lin(hexa), T.noise(P, 3.0, 4, 0.6).ramp(0.2, 0.8, 0.80, 1.14))
    c = T.mix(T.noise(P, 6, 4, 0.62).ramp(0.48, 0.80) * fade, c, T.times(lin(hexa), 1.9))
    th = T.noise(P, weave, 1, 0.5)
    fz = T.noise(P, 150, 3, 0.7)
    T.set(color=T.times(c, th.ramp(0.2, 0.8, 0.80, 1.18)), rough=rough, sheen=sheen, sheen_rough=0.5, spec=0.25)
    T.bump(th * (1 - wool) + fz * wool, bump)
    return T.m


@keep("plasticin")
def plastic(hexa, rough=0.4, trans=0.0):
    T = Mat(f"plastic in {hexa} {trans}")
    P = T.pos()
    c = T.times(lin(hexa), T.noise(P, 4, 3, 0.6).ramp(0.2, 0.8, 0.86, 1.06))
    T.set(color=c, rough=rough, sss=trans, sss_s=0.02, sss_r=(1.0, 0.96, 0.90))
    T.bump(T.noise(P, 260, 2), 0.00015)
    return T.m


@keep("metalin")
def metal(hexa="#9C9A92", rough=0.32, metal_=1.0):
    T = Mat(f"metal in {hexa}")
    P = T.pos()
    n = T.noise(P, 70, 4, 0.66)
    T.set(color=T.times(lin(hexa), n.ramp(0.2, 0.8, 0.88, 1.06)), rough=n.ramp(0.3, 0.8, rough - 0.05, rough + 0.10), metal=metal_)
    T.bump(T.noise(T.warp(P, 0.01, 90), 500, 2), 0.00012)
    return T.m


@keep("paperpost")
def paper(hexa="#E6E2D6", rough=0.62):
    """Envelopes: fibres, a soft crease, each a slightly different white."""
    T = Mat("paper " + hexa)
    r, g, b, a = T.rnd()
    P = T.pos()
    c = T.times(lin(hexa), r.ramp(0, 1, 0.82, 1.03, False) * T.noise(P, 26, 4, 0.6).ramp(0.2, 0.8, 0.94, 1.03))
    T.set(color=c, rough=rough, spec=0.3)
    T.bump(T.noise(P, 20, 3, 0.55) * 1.0 + T.noise(P, 420, 2) * 0.1, 0.0009)
    return T.m


@keep("doorglow")
def door_glass(strength=1.0, hot=(0.28, 0.74), size=0.42, cold=(0.52, 0.78, 1.0)):
    """The patterned glass of the front door from inside, at night: the street lamp broken into cells, brightest where it
    stands, dim blue below. UV 0..1 over the pane."""
    T = Mat("door glass from inside")
    u = T.uv()
    ux, uy, _ = T.sep(u)
    P = T.obj()
    x, y, z = T.sep(P)
    q = T.comb(x, z, 0.0)
    d, cc = T.vor(q, 62, ("Distance", "Color"))
    r, g, b = T.sep(cc, rgb=True)
    dx, dy = ux - hot[0], (uy - hot[1]) * 1.25
    rad = (dx * dx + dy * dy).sqrt()
    glow = (-(rad / size) ** 2.0 * 1.0)
    halo = T.math("POWER", 2.718, glow)
    core = T.math("POWER", 2.718, -(rad / (size * 0.28)) ** 2.0)
    cell = d.ramp(0.0, 0.62, 1.0, 0.25) * r.ramp(0, 1, 0.55, 1.35, False)
    k = (uy.ramp(0.0, 1.0, 0.05, 0.14) + halo * 0.62 + core * 2.2) * cell
    col = T.mix((halo * 0.7 + core).clamp(), (cold[0] * 0.45, cold[1] * 0.70, cold[2]), (cold[0] * 1.35, cold[1] * 1.12, cold[2]))
    em = T.shader("ShaderNodeEmission", Color=col, Strength=k * strength)
    nm = T.bumped(d.ramp(0.05, 0.75, 1.0, 0.0), 0.0045)
    gl = T.shader("ShaderNodeBsdfGlossy", Color=(0.9, 0.95, 1.0), Roughness=0.10, Normal=nm)
    add = T.n("ShaderNodeAddShader")
    fn = T.n("ShaderNodeFresnel")
    fn.inputs["IOR"].default_value = 1.5
    T.put(fn.inputs["Normal"], nm)
    blk = T.shader("ShaderNodeBsdfDiffuse", Color=(0.03, 0.035, 0.04))
    T.nt.links.new(em, add.inputs[0])
    T.nt.links.new(T.blend(S(T, fn.outputs[0]), blk, gl), add.inputs[1])
    T.surface(add.outputs[0])
    T.m.cycles.emission_sampling = "AUTO"
    return T.m


@keep("nightstreet")
def night_street(strength=1.0):
    """The street behind an open door, far out of focus: dark hedges and roofs under a slightly lighter sky, two dim windows."""
    T = Mat("night street")
    u, v, _ = T.sep(T.uv())
    n = T.noise(T.comb(u * 9.0, 0.0, 0.0), 1.0, 3, 0.6)
    roof = 0.30 + (n - 0.5) * 0.16 + ((u * 5.0).fract() - 0.5).abs() * 0.10
    sky = (v - roof).ramp(0.0, 0.03)
    c = T.mix(sky, T.times((0.0045, 0.0080, 0.0115), T.noise(T.comb(u * 30.0, v * 20.0, 0.0), 1.0, 4, 0.6).ramp(0.2, 0.8, 0.4, 1.8)), T.stops(v, (0.3, (0.030, 0.052, 0.070)), (1.0, (0.014, 0.028, 0.042))))
    for cu, cv, hu, hv, k in ((0.335, 0.20, 0.010, 0.022, (0.30, 0.16, 0.17)), (0.715, 0.235, 0.008, 0.018, (0.16, 0.22, 0.34))):
        on = (u - cu).abs().ramp(hu, hu * 1.25, 1.0, 0.0) * (v - cv).abs().ramp(hv, hv * 1.2, 1.0, 0.0)
        c = T.mix(on, c, k)
    T.surface(T.shader("ShaderNodeEmission", Color=c, Strength=strength))
    return T.m


@keep("glassblue")
def glass_blue(strength=5.0):
    """Blue light from the street in the same patterned glass, laid over what is there already."""
    T = Mat("door glass blue")
    ux, uy, _ = T.sep(T.uv())
    x, y, z = T.sep(T.obj())
    d, cc = T.vor(T.comb(x, z, 0.0), 62, ("Distance", "Color"))
    r, g, b = T.sep(cc, rgb=True)
    dx, dy = ux - 0.66, (uy - 0.38) * 1.1
    rad = (dx * dx + dy * dy).sqrt()
    k = (rad.ramp(0.0, 0.75, 1.0, 0.16)) * d.ramp(0.0, 0.62, 1.0, 0.25) * r.ramp(0, 1, 0.45, 1.4, False)
    em = T.shader("ShaderNodeEmission", Color=(0.030, 0.17, 1.0), Strength=k * strength)
    add = T.n("ShaderNodeAddShader")
    T.nt.links.new(em, add.inputs[0])
    T.nt.links.new(T.shader("ShaderNodeBsdfTransparent", Color=(1, 1, 1)), add.inputs[1])
    T.surface(add.outputs[0])
    return T.m


@keep("opal")
def opal(rgb, strength):
    """A cheap opal plastic shade lit from within: brighter in its middle, dust lying in the bottom of it."""
    T = Mat("opal shade")
    f = T.facing()
    P = T.pos()
    dust = T.noise(P, 60, 3, 0.66).ramp(0.60, 0.72) * 0.30
    em = T.shader("ShaderNodeEmission", Color=rgb, Strength=f.ramp(0.0, 1.0, 0.45, 1.0) * (1.0 - dust) * strength)
    gl = T.shader("ShaderNodeBsdfGlossy", Color=(1, 1, 1), Roughness=0.18)
    T.surface(T.blend(0.06, em, gl))
    T.m.cycles.emission_sampling = "AUTO"
    return T.m
