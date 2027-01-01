"""her_kitchen's room: the kitchen of a small rented house in the English Midlands, at night. Landlord's paint, old laminate, white tiles, a
plastic window on a street of brick terraces. Everything in it has been cleaned many times by somebody who cares and does not own it.

No maker's marks: fridge, cooker, kettle, cars outside are all bare.
"""
import math

import bpy  # first
import numpy as np

import romania_table_kit as k
import romania_table_room as rr
import romania_table_ware as ware
from romania_table_kit import M, fractal, smooth

X0, X1, Y0, Y1, TOP = -1.36, 1.36, -1.95, 1.45, 2.34
WIN = dict(x0=-0.40, x1=0.74, z0=1.08, z1=2.05, deep=0.15)
WORK = dict(z=0.905, front=0.845, x0=-0.72)                        # the worktop along the far wall
TABLE = dict(at=(-1.030, -0.300), w=0.62, l=0.96, h=0.742)


# ---------------------------------------------------------------- materials
def emulsion(name, base, seed=0.0, marks=True):
    """A landlord's emulsion on old plaster: the roller's stipple, a patch touched up from another tin, marks where chairs meet the wall."""
    m, nt, b = k.new(name)
    p = k.world_pos(nt)
    z = k.xyz(nt, p)[2]
    stip, mid, broad = k.nz(nt, p, 430.0, 2, 0.6), k.nz(nt, p, 7.0, 4, 0.6, offset=(seed, 0, 0)), k.nz(nt, p, 0.8, 3, offset=(seed, 2, 0))
    c = k.mix(nt, k.ramp(nt, broad, 0.3, 0.7), tuple(q * 0.84 for q in base), tuple(q * 1.06 for q in base))
    c = k.mix(nt, k.ramp(nt, k.nz(nt, p, 1.7, 2, offset=(seed, 5, 1)), 0.60, 0.612, 0.0, 0.30), c, tuple(min(0.8, q * 1.18) for q in base))
    c = k.mix(nt, k.ramp(nt, mid, 0.52, 0.72, 0.0, 0.30), c, tuple(q * 0.66 for q in base))
    if marks:
        rub = k.mul(nt, k.ramp(nt, k.math_(nt, "ABSOLUTE", k.sub(nt, z, 0.84)), 0.16, 0.03, soft=True), k.ramp(nt, k.nz(nt, p, 2.6, 3, 0.5), 0.46, 0.70, 0.0, 0.16, soft=True))
        c = k.mix(nt, rub, c, tuple(q * 0.72 for q in base))       # a hand's height where chair backs touch: a soft greyness, no strokes
        c = k.mix(nt, k.mul(nt, k.ramp(nt, z, 0.40, 0.0), k.ramp(nt, mid, 0.40, 0.62, 0.15, 0.55)), c, (0.170, 0.135, 0.095))
    k.put(nt, c, b.inputs["Base Color"])
    k.put(nt, k.ramp(nt, mid, 0.3, 0.7, 0.55, 0.74), b.inputs["Roughness"])
    k.set_(b, spec=0.32)
    k.bump(nt, b, k.add(nt, k.mul(nt, stip, 0.10), k.add(nt, k.mul(nt, mid, 0.5), k.mul(nt, broad, 2.2))), 0.55, 0.0040)
    return m


def laminate(name, rgb, worn=(0.33, 0.24, 0.15)):
    """Cupboard doors of the nineties: a satin foil over chipboard, wiped till it shines by the handles, dark in the joints."""
    m, nt, b = k.new(name)
    o = k.obj(nt)
    r = k.rand(nt)
    n, f = k.nz(nt, o, 5.0, 4, 0.6, offset=r), k.nz(nt, o, 60.0, 4, 0.65, stretch=(1, 1, 0.12), offset=r)
    c = k.mix(nt, k.ramp(nt, n, 0.3, 0.7), tuple(q * 0.84 for q in rgb), tuple(q * 1.10 for q in rgb))
    c = k.shade(nt, c, k.ramp(nt, r, 0, 1, 0.92, 1.06))
    a = k.ao(nt, 0.014)
    c = k.mix(nt, k.mul(nt, k.ramp(nt, a, 0.75, 0.35), 0.75), c, tuple(q * 0.22 for q in rgb))
    c = k.mix(nt, k.ramp(nt, f, 0.66, 0.74, 0.0, 0.28), c, worn)
    k.put(nt, c, b.inputs["Base Color"])
    k.put(nt, k.ramp(nt, n, 0.3, 0.7, 0.26, 0.44), b.inputs["Roughness"])
    k.set_(b, spec=0.42)
    k.bump(nt, b, n, 0.12, 0.002)
    return m


def worktop():
    """Laminate printed to look like stone, which nobody believes; rings and scratches."""
    m, nt, b = k.new("worktop")
    p = k.world_pos(nt)
    a, c_, s = k.cells(nt, p, 230.0), k.cells(nt, p, 95.0), k.nz(nt, p, 9.0, 4, 0.6)
    c = k.mix(nt, k.ramp(nt, a, 0.15, 0.55), (0.230, 0.160, 0.105), (0.062, 0.042, 0.032))
    c = k.mix(nt, k.ramp(nt, c_, 0.20, 0.05, 0.0, 0.7), c, (0.016, 0.013, 0.012))
    scr = k.nz(nt, p, 1.0, 3, 0.7, stretch=(6.0, 300.0, 1.0))
    k.put(nt, k.mix(nt, k.ramp(nt, scr, 0.66, 0.72, 0.0, 0.25), c, (0.33, 0.27, 0.20)), b.inputs["Base Color"])
    k.put(nt, k.add(nt, k.ramp(nt, s, 0.3, 0.7, 0.20, 0.40), k.ramp(nt, scr, 0.60, 0.74, 0.0, 0.2)), b.inputs["Roughness"])
    k.set_(b, spec=0.5)
    k.bump(nt, b, a, 0.10, 0.0006)
    return m


def wall_tile(size=0.108):
    """Square white glazed tiles, each set by hand at its own slight tilt; the grout has gone the colour of tea."""
    m, nt, b = k.new("wall tile")
    x, y, z = k.xyz(nt, k.world_pos(nt))
    u, v = k.math_(nt, "DIVIDE", k.add(nt, x, y), size), k.math_(nt, "DIVIDE", k.sub(nt, z, 0.905), size)
    wn = k.node(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="2D")
    nt.links.new(k.vec(nt, k.math_(nt, "FLOOR", u), k.math_(nt, "FLOOR", v)), wn.inputs["Vector"])
    own, hue = wn.outputs["Value"], k.xyz(nt, wn.outputs["Color"])
    fu, fv = k.math_(nt, "FRACT", u), k.math_(nt, "FRACT", v)
    e = k.math_(nt, "MINIMUM", k.math_(nt, "MINIMUM", fu, k.sub(nt, 1.0, fu)), k.math_(nt, "MINIMUM", fv, k.sub(nt, 1.0, fv)))
    grout = k.ramp(nt, e, 0.022, 0.012)
    c = k.mix(nt, own, (0.560, 0.545, 0.470), (0.690, 0.680, 0.610))
    n = k.nz(nt, k.world_pos(nt), 30.0, 4)
    c = k.mix(nt, grout, c, k.mix(nt, k.ramp(nt, n, 0.35, 0.65), (0.300, 0.235, 0.160), (0.120, 0.090, 0.062)))
    k.put(nt, c, b.inputs["Base Color"])
    k.put(nt, k.mix(nt, grout, k.vec(nt, *[k.ramp(nt, own, 0, 1, 0.07, 0.16)] * 3), (0.85, 0.85, 0.85)), b.inputs["Roughness"])
    k.set_(b, spec=0.5)
    tilt = k.add(nt, k.mul(nt, k.sub(nt, fu, 0.5), k.sub(nt, hue[0], 0.5)), k.mul(nt, k.sub(nt, fv, 0.5), k.sub(nt, hue[1], 0.5)))
    k.bump(nt, b, k.add(nt, k.ramp(nt, e, 0.012, 0.055, soft=True), k.add(nt, k.mul(nt, tilt, 0.9), k.mul(nt, n, 0.10))), 0.7, 0.0016)
    return m


def vinyl(size=0.305):
    """Cushioned vinyl printed as quarry tiles; worn pale in front of the sink, its print gone by the door."""
    m, nt, b = k.new("vinyl floor")
    p = k.world_pos(nt)
    x, y, _ = k.xyz(nt, p)
    u, v = k.math_(nt, "DIVIDE", x, size), k.math_(nt, "DIVIDE", y, size)
    wn = k.node(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="2D")
    nt.links.new(k.vec(nt, k.math_(nt, "FLOOR", u), k.math_(nt, "FLOOR", v)), wn.inputs["Vector"])
    fu, fv = k.math_(nt, "FRACT", u), k.math_(nt, "FRACT", v)
    n, f = k.nz(nt, p, 7.0, 5, 0.62), k.nz(nt, p, 75.0, 4, 0.65)
    e = k.math_(nt, "MINIMUM", k.math_(nt, "MINIMUM", fu, k.sub(nt, 1.0, fu)), k.math_(nt, "MINIMUM", fv, k.sub(nt, 1.0, fv)))
    c = k.mix(nt, wn.outputs["Value"], (0.190, 0.072, 0.036), (0.290, 0.118, 0.058))
    c = k.mix(nt, k.ramp(nt, f, 0.40, 0.66, 0.0, 0.5), c, (0.120, 0.045, 0.026))
    c = k.mix(nt, k.ramp(nt, e, 0.020, 0.012), c, (0.300, 0.240, 0.165))
    worn = k.mul(nt, k.ramp(nt, k.nz(nt, p, 1.4, 3), 0.44, 0.62), k.ramp(nt, n, 0.35, 0.6, 0.2, 1.0))
    c = k.mix(nt, k.mul(nt, worn, 0.45), c, (0.330, 0.200, 0.130))
    k.put(nt, c, b.inputs["Base Color"])
    k.put(nt, k.add(nt, k.ramp(nt, n, 0.3, 0.7, 0.22, 0.38), k.mul(nt, worn, 0.16)), b.inputs["Roughness"])
    k.set_(b, spec=0.45)
    k.bump(nt, b, k.add(nt, k.ramp(nt, e, 0.010, 0.030), k.mul(nt, f, 0.3)), 0.4, 0.0011)
    return m


def plastic(name, rgb, rough=0.35, dirt=0.6, orange=0.0):
    """Moulded plastic or baked enamel: yellowed a little, grime in the joints; `orange`: the peel texture of a fridge door."""
    m, nt, b = k.new(name)
    o = k.obj(nt)
    n = k.nz(nt, o, 8.0, 4, 0.6)
    c = k.mix(nt, k.ramp(nt, n, 0.3, 0.7), tuple(q * 0.90 for q in rgb), rgb)
    c = k.mix(nt, k.mul(nt, k.ramp(nt, k.ao(nt, 0.018), 0.85, 0.35), dirt), c, (0.085, 0.065, 0.040))
    k.put(nt, c, b.inputs["Base Color"])
    k.put(nt, k.ramp(nt, n, 0.3, 0.7, rough - 0.05, rough + 0.10), b.inputs["Roughness"])
    k.set_(b, spec=0.45)
    k.bump(nt, b, k.add(nt, k.mul(nt, k.nz(nt, o, 620.0, 2), orange), k.mul(nt, n, 0.3)), 0.25, 0.0008)
    return m


def wet_pane():
    """The window of a warm kitchen on a mild wet night: dark, under an even soft mist that is a little thicker towards the foot, with beads and runs
    of water in it (the picture `wet_glass`, painted in this lane). To the eye, and in the telephone's glass, the mist has the blue of the street as
    its own quiet glow, so it can never burn out; what the pane does to the light of the room, and how it looks from the road, is the older mist."""
    m = bpy.data.materials.new("kitchen pane")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    N = lambda s: k.node(nt, s)
    pic, _ = k.image(nt, "wet_glass", k.uvs(nt), data=True, extend="EXTEND")
    mist, high, on = k.xyz(nt, pic)
    low = k.ramp(nt, k.xyz(nt, k.uvs(nt))[1], 0.300, 0.090, 0.0, 0.92, soft=True)

    def mixed(f, a, b):
        s = N("ShaderNodeMixShader")
        k.put(nt, f, s.inputs[0])
        nt.links.new(a.outputs[0], s.inputs[1])
        nt.links.new(b.outputs[0], s.inputs[2])
        return s
    tr, gl, fr = N("ShaderNodeBsdfTransparent"), N("ShaderNodeBsdfGlossy"), N("ShaderNodeFresnel")
    tr.inputs[0].default_value = (0.90, 0.93, 0.94, 1)
    gl.inputs["Roughness"].default_value = 0.012
    fr.inputs["IOR"].default_value = 1.5
    nt.links.new(k.bump(nt, None, k.nz(nt, k.obj(nt), 3.0, 2), 0.2, 0.002), gl.inputs["Normal"])
    clear = mixed(k.mul(nt, fr.outputs[0], 1.5), tr, gl)           # two sheets of glass: each light stands in them twice
    fog, white, back = N("ShaderNodeBsdfRefraction"), N("ShaderNodeBsdfTranslucent"), N("ShaderNodeBsdfDiffuse")
    fog.inputs["Color"].default_value = (0.64, 0.67, 0.70, 1)
    fog.inputs["Roughness"].default_value, fog.inputs["IOR"].default_value = 0.56, 1.45
    white.inputs[0].default_value = back.inputs[0].default_value = (0.36, 0.40, 0.45, 1)          # nothing cold is brighter than the cloth on the table
    misty = mixed(0.30, fog, mixed(0.45, white, back))
    lens, shine, f2 = N("ShaderNodeBsdfRefraction"), N("ShaderNodeBsdfGlossy"), N("ShaderNodeFresnel")
    nm = k.bump(nt, None, high, 1.0, 0.0030)
    lens.inputs["Color"].default_value = (0.96, 0.98, 0.99, 1)
    lens.inputs["Roughness"].default_value, lens.inputs["IOR"].default_value = 0.0, 1.33
    shine.inputs["Roughness"].default_value, f2.inputs["IOR"].default_value = 0.02, 1.33
    for q in (lens, shine, f2):
        nt.links.new(nm, q.inputs["Normal"])
    water = mixed(k.mul(nt, f2.outputs[0], 1.3), lens, shine)
    old = mixed(on, mixed(k.mul(nt, low, 0.86), clear, misty), water)
    glow, bead = N("ShaderNodeEmission"), N("ShaderNodeEmission")
    k.put(nt, k.mix(nt, k.ramp(nt, mist, 0.35, 1.0), (0.016, 0.036, 0.092), (0.040, 0.084, 0.190)), glow.inputs["Color"])
    k.put(nt, k.mix(nt, k.ramp(nt, k.xyz(nt, nm)[2], -0.05, -0.65), (0.008, 0.018, 0.046), (0.105, 0.190, 0.360)), bead.inputs["Color"])      # a drop turns the street over: its foot is bright
    beads = N("ShaderNodeValue")                                   # a camera may ask for the mist without its drops (`beads`): half blurred they are dirt
    beads.name, beads.outputs[0].default_value = "beads", 1.0
    shown = mixed(k.mul(nt, on, beads.outputs[0]), mixed(k.ramp(nt, mist, 0.0, 1.0, 0.0, 0.84), clear, glow), mixed(k.mul(nt, f2.outputs[0], 1.3), bead, shine))
    way, geo = N("ShaderNodeLightPath"), N("ShaderNodeNewGeometry")
    eye = k.math_(nt, "MAXIMUM", way.outputs["Is Camera Ray"], k.math_(nt, "MAXIMUM", way.outputs["Is Glossy Ray"], way.outputs["Is Transmission Ray"]))
    last = mixed(k.mul(nt, eye, k.sub(nt, 1.0, geo.outputs["Backfacing"])), old, shown)
    m.cycles.emission_sampling = "NONE"
    nt.links.new(last.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def brick():
    m, nt, b = k.new("terrace brick")
    x, y, z = k.xyz(nt, k.world_pos(nt))
    br = k.node(nt, "ShaderNodeTexBrick")
    for q, v in (("Scale", 1.0), ("Mortar Size", 0.007), ("Brick Width", 0.225), ("Row Height", 0.075)):
        br.inputs[q].default_value = v
    for q, v in (("Color1", (0.170, 0.066, 0.040)), ("Color2", (0.105, 0.043, 0.030)), ("Mortar", (0.140, 0.125, 0.105))):
        br.inputs[q].default_value = (*v, 1)
    nt.links.new(k.vec(nt, k.add(nt, x, y), z), br.inputs["Vector"])
    k.put(nt, k.mix(nt, k.ramp(nt, k.nz(nt, k.world_pos(nt), 1.5, 4), 0.4, 0.7, 0.0, 0.5), br.outputs["Color"], (0.050, 0.030, 0.026)), b.inputs["Base Color"])
    k.set_(b, rough=0.85, spec=0.2)
    k.bump(nt, b, br.outputs["Fac"], -0.4, 0.006)
    return m


def front_brick():
    """The brick we stand in front of: every brick its own red, soot under the sills, pale salts low down, mortar raked back."""
    m, nt, b = k.new("front brick")
    p = k.world_pos(nt)
    x, _, z = k.xyz(nt, p)
    row = k.math_(nt, "FLOOR", k.math_(nt, "DIVIDE", z, 0.075))
    u = k.add(nt, k.math_(nt, "DIVIDE", x, 0.225), k.mul(nt, k.math_(nt, "FRACT", k.mul(nt, row, 0.5)), 1.0))
    wn = k.node(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="2D")
    nt.links.new(k.vec(nt, k.math_(nt, "FLOOR", u), row), wn.inputs["Vector"])
    fu, fv = k.math_(nt, "FRACT", u), k.math_(nt, "FRACT", k.math_(nt, "DIVIDE", z, 0.075))
    fine, mid = k.nz(nt, p, 90.0, 4, 0.65), k.nz(nt, p, 2.2, 4, 0.6)
    wob = k.mul(nt, k.sub(nt, k.nz(nt, p, 38.0, 3), 0.5), 0.045)
    eu = k.math_(nt, "MINIMUM", fu, k.sub(nt, 1.0, fu))
    ev = k.math_(nt, "MINIMUM", fv, k.sub(nt, 1.0, fv))
    face = k.mul(nt, k.ramp(nt, k.add(nt, eu, k.mul(nt, wob, 0.35)), 0.018, 0.040, soft=True), k.ramp(nt, k.add(nt, ev, wob), 0.055, 0.115, soft=True))
    own, hue = wn.outputs["Value"], k.xyz(nt, wn.outputs["Color"])
    c = k.mix(nt, own, (0.235, 0.082, 0.046), (0.140, 0.052, 0.034))
    c = k.mix(nt, k.ramp(nt, hue[1], 0.80, 0.84, 0.0, 0.8), c, (0.070, 0.036, 0.034))
    c = k.shade(nt, c, k.ramp(nt, fine, 0.3, 0.7, 0.72, 1.16))
    c = k.mix(nt, face, k.shade(nt, (0.190, 0.168, 0.138), k.ramp(nt, fine, 0.3, 0.7, 0.7, 1.1)), c)
    c = k.mix(nt, k.ramp(nt, mid, 0.44, 0.72, 0.0, 0.55), c, (0.046, 0.028, 0.024))
    c = k.mix(nt, k.mul(nt, k.ramp(nt, z, 0.55, -0.20), k.ramp(nt, k.nz(nt, p, 6.0, 4, 0.7), 0.50, 0.66, 0.0, 0.35)), c, (0.330, 0.310, 0.280))
    k.put(nt, c, b.inputs["Base Color"])
    k.put(nt, k.ramp(nt, fine, 0.3, 0.7, 0.68, 0.90), b.inputs["Roughness"])
    k.set_(b, spec=0.25)
    k.bump(nt, b, k.add(nt, face, k.mul(nt, fine, 0.22)), 0.9, 0.0065)
    return m


def drawn(name, rgb, strength, seed=0.0):
    """Curtains drawn over a lit room across the road: light comes through the folds, strongest in the middle, none at the hems."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    x, _, z = k.xyz(nt, k.gen(nt))
    wx = k.xyz(nt, k.world_pos(nt))[0]
    fold = k.nz(nt, k.vec(nt, k.mul(nt, wx, 9.0), k.mul(nt, z, 0.6), seed), 1.0, 3, 0.6)
    body = k.mul(nt, k.ramp(nt, z, 0.0, 0.55, 0.35, 1.0, soft=True), k.ramp(nt, z, 1.0, 0.75, 0.45, 1.0, soft=True))
    e = k.node(nt, "ShaderNodeEmission")
    k.put(nt, k.mix(nt, fold, tuple(q * p for q, p in zip(rgb, (0.80, 0.58, 0.40))), rgb), e.inputs["Color"])
    k.put(nt, k.mul(nt, k.mul(nt, body, k.ramp(nt, fold, 0.28, 0.72, 0.35, 1.15)), strength), e.inputs["Strength"])
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    return m


def tarmac():
    """The road after rain: black, with water lying where the surface dips, so that every light stands in it twice."""
    m, nt, b = k.new("wet road")
    p = k.world_pos(nt)
    n, f = k.nz(nt, p, 0.75, 4, 0.55), k.nz(nt, p, 130.0, 3, 0.7)
    pool = k.ramp(nt, n, 0.47, 0.56)
    k.put(nt, k.mix(nt, pool, k.mix(nt, f, (0.016, 0.018, 0.022), (0.060, 0.062, 0.066)), (0.008, 0.010, 0.013)), b.inputs["Base Color"])
    k.put(nt, k.mix(nt, pool, (0.48,) * 3, (0.045,) * 3), b.inputs["Roughness"])
    k.set_(b, spec=0.5)
    k.bump(nt, b, k.mul(nt, f, k.sub(nt, 1.0, pool)), 0.5, 0.006)
    return m


def materials():
    k.textures(["wet_glass"])
    M.update({
        "emulsion": emulsion("primrose emulsion", (0.560, 0.450, 0.245)), "emulsion top": emulsion("ceiling emulsion", (0.560, 0.520, 0.420), 3.0, False),
        "laminate": laminate("teal laminate", (0.060, 0.165, 0.160)), "worktop": worktop(), "wall tile": wall_tile(), "vinyl": vinyl(),
        "upvc": plastic("window plastic", (0.640, 0.630, 0.570), 0.34, 0.75), "fridge": plastic("fridge enamel", (0.610, 0.590, 0.510), 0.26, 0.7, 0.9), "cooker": plastic("cooker enamel", (0.120, 0.135, 0.125), 0.22, 0.8),
        "black plastic": plastic("black plastic", (0.014, 0.014, 0.016), 0.34, 0.3), "black glass": plastic("oven glass", (0.006, 0.006, 0.008), 0.06, 0.2),
        "sink": ware.metal("sink steel", (0.500, 0.505, 0.500), 0.26, (0.300, 0.290, 0.270), 0.5), "chrome": ware.metal("chrome", (0.620, 0.620, 0.620), 0.09, (0.350, 0.340, 0.320), 0.25, False),
        "kitchen pane": wet_pane(), "brick": brick(), "road": tarmac(), "pavement": rr.iron("wet pavement", (0.075, 0.078, 0.082), 0.42), "slate": rr.iron("wet slate", (0.030, 0.034, 0.042), 0.38),
        "house paint": plastic("house paint", (0.420, 0.420, 0.400), 0.5), "door red": plastic("front door", (0.120, 0.016, 0.018), 0.3), "door green": plastic("front door 2", (0.016, 0.062, 0.050), 0.3),
        "dark room": plastic("dark window", (0.008, 0.012, 0.020), 0.06, 0.0), "curtain lit": drawn("curtains lit", (1.0, 0.56, 0.22), 0.75), "curtain lit 2": drawn("curtains lit 2", (1.0, 0.66, 0.34), 0.42, 4.0),
        "front brick": front_brick(), "brass plain": ware.metal("letter plate", (0.560, 0.390, 0.170), 0.30, (0.260, 0.170, 0.070), 0.6), "concrete": rr.iron("concrete sill", (0.230, 0.220, 0.200), 0.85), "frosted": plastic("frosted fanlight", (0.060, 0.075, 0.095), 0.35, 0.3),
        "car": plastic("parked car", (0.022, 0.030, 0.042), 0.16, 0.2), "car 2": plastic("parked car 2", (0.085, 0.018, 0.020), 0.18, 0.2), "tyre": plastic("tyre", (0.010, 0.010, 0.011), 0.7, 0.0),
        "lamp head": k.glow_mat("street lamp", (0.66, 0.80, 1.0), 42.0)})
    for q in ("pavement", "slate", "concrete"):
        M[q].node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.0


# ---------------------------------------------------------------- the room
def shell():
    w = WIN
    L = X1 - X0
    rr.rough_wall("k_wall_far", (X1, Y1, 0), (-1, 0, 0), (0, 0, 1), L, TOP, M["emulsion"], hole=(X1 - w["x1"], X1 - w["x0"], w["z0"], w["z1"]), depth=0.004)
    rr.rough_wall("k_wall_left", (X0, Y1, 0), (0, -1, 0), (0, 0, 1), Y1 - Y0, TOP, M["emulsion"], depth=0.005, seed=2)
    rr.rough_wall("k_wall_right", (X1, Y0, 0), (0, 1, 0), (0, 0, 1), Y1 - Y0, TOP, M["emulsion"], depth=0.005, seed=3)
    rr.rough_wall("k_wall_near", (X0, Y0, 0), (1, 0, 0), (0, 0, 1), L, TOP, M["emulsion"], depth=0.005, seed=4)
    rr.rough_wall("k_ceiling", (X0, Y1, TOP), (1, 0, 0), (0, -1, 0), L, Y1 - Y0, M["emulsion top"], depth=0.006, seed=5)
    k.span("k_floor", (X0 - 0.1, X1 + 0.1), (Y0 - 0.1, Y1 + 0.3), (-0.04, 0.0), M["vinyl"], 0)
    k.span("k_skirting", (X0, X0 + 0.016), (Y0, Y1), (0, 0.095), M["upvc"], 0.004)
    D = Y1 + w["deep"]
    for n, V in (("l", [(w["x0"], Y1, w["z0"]), (w["x0"], D, w["z0"]), (w["x0"], D, w["z1"]), (w["x0"], Y1, w["z1"])]), ("r", [(w["x1"], Y1, w["z1"]), (w["x1"], D, w["z1"]), (w["x1"], D, w["z0"]), (w["x1"], Y1, w["z0"])]),
                 ("t", [(w["x0"], Y1, w["z1"]), (w["x0"], D, w["z1"]), (w["x1"], D, w["z1"]), (w["x1"], Y1, w["z1"])])):
        k.mesh("k_reveal_" + n, V, np.array([[0, 1, 2, 3]]), M["emulsion top"], False)
    # tiles behind the worktop: a thin slab each side of and under the window
    t = 0.007
    z0, z1 = WORK["z"], 1.445
    for n, xx, zz in (("a", (X0, w["x0"]), (z0, z1)), ("b", (w["x1"], X1), (z0, z1)), ("c", (w["x0"], w["x1"]), (z0, w["z0"]))):
        k.span("k_tiles_" + n, xx, (Y1 - t, Y1), zz, M["wall tile"], 0.0015)
    k.span("k_tiles_r", (X1 - t, X1), (-0.75, Y1 - t), (z0, z1), M["wall tile"], 0.0015)
    k.span("k_sill", (w["x0"], w["x1"]), (Y1 - 0.022, D), (w["z0"] - 0.018, w["z0"]), M["wall tile"], 0.004)


def window():
    """Plastic window: a wide fixed pane and a narrow one that opens, its handle."""
    w = WIN
    y = Y1 + w["deep"] - 0.035
    x0, x1, z0, z1, f = w["x0"], w["x1"], w["z0"], w["z1"], 0.058
    mid = x1 - 0.40
    # the upright bars go all the way; the others end inside them and lie half a millimetre deeper (two faces in one place made a black square in every corner)
    e = 0.012
    V = dict(l=((x0, x0 + f), (z0, z1)), r=((x1 - f, x1), (z0, z1)), b=((x0 + f - e, x1 - f + e), (z0, z0 + f)), t=((x0 + f - e, x1 - f + e), (z1 - f, z1)), m=((mid - f / 2, mid + f / 2), (z0 + f - e, z1 - f + e)))
    for n, (xx, zz) in V.items():
        s = 0.0 if n in "lr" else 0.0010 if n == "m" else 0.0005
        k.span("k_frame_" + n, xx, (y - 0.035 + s, y + 0.035 - s), zz, M["upvc"], 0.006 if n in "lr" else 0.003)
    q = 0.042                                                      # the casement's own frame stands proud
    a, b = mid + f / 2, x1 - f
    for n, xx, zz in (("l", (a, a + q), (z0 + f, z1 - f)), ("r", (b - q, b), (z0 + f, z1 - f)), ("b", (a + q - e, b - q + e), (z0 + f, z0 + f + q)), ("t", (a + q - e, b - q + e), (z1 - f - q, z1 - f))):
        s = 0.0 if n in "lr" else 0.0005
        k.span("k_sash_" + n, xx, (y - 0.052 + s, y + 0.02 - s), zz, M["upvc"], 0.006 if n in "lr" else 0.003)
    k.span("k_handle_plate", (a + 0.008, a + 0.032), (y - 0.062, y - 0.050), (1.50, 1.60), M["upvc"], 0.004)
    k.sweep("k_handle", k.curve([(a + 0.020, y - 0.062, 1.55), (a + 0.020, y - 0.088, 1.55), (a + 0.020, y - 0.092, 1.535), (a + 0.020, y - 0.092, 1.43)], 6), k.rrect(0.016, 0.011, 0.004, 3), M["upvc"], up=(1, 0, 0))
    for n, (p0, p1), (s0, s1), (u0, u1) in (("big", (x0 + f, mid - f / 2), (z0 + f, z1 - f), (0.0, 1.0)), ("small", (a + q, b - q), (z0 + f + q, z1 - f - q), (0.65, 1.0))):
        h, v = (p1 - p0) / 2, (s1 - s0) / 2
        g = k.mesh("k_pane_" + n, [(-h, 0, -v), (h, 0, -v), (h, 0, v), (-h, 0, v)], np.array([[0, 1, 2, 3]]), M["kitchen pane"], False, uv=[(u0, 0), (u1, 0), (u1, 2 * v / 0.86), (u0, 2 * v / 0.86)])
        g.location = ((p0 + p1) / 2, y, (s0 + s1) / 2)
        g.visible_shadow = False
        for zz, xx in (((s0, s0 + 0.006), (p0, p1)), ((s1 - 0.006, s1), (p0, p1))):
            k.span("k_gasket", xx, (y - 0.010, y + 0.004), zz, M["black plastic"], 0)


def _door(x0, x1, z0, z1, face, at, m="laminate", handle="top"):
    """A cupboard door 18 mm thick on a run of units: face "y" (looks along -y, its front at y = at) or "x" (looks along -x)."""
    g = 0.0016
    c = (at - 0.018, at)
    if face == "y":
        o = k.span("unit_door", (x0 + g, x1 - g), c, (z0 + g, z1 - g), M[m], 0.0022)
    else:
        o = k.span("unit_door", c, (x0 + g, x1 - g), (z0 + g, z1 - g), M[m], 0.0022)
    if handle:
        zz = z1 - 0.055 if handle == "top" else z0 + 0.055
        mid = (x0 + x1) / 2
        p = [(-0.048, 0, 0), (-0.048, -0.022, 0), (-0.040, -0.027, 0), (0.040, -0.027, 0), (0.048, -0.022, 0), (0.048, 0, 0)]
        q = k.curve(p, 5)
        if face == "y":
            P = q + np.array((mid, at - 0.018, zz))
        else:
            P = np.stack([q[:, 1] + at - 0.018, -q[:, 0] + mid, q[:, 2] + zz], 1)
        k.tube("unit_handle", P, 0.0045, M["chrome"], 10)
    return o


def units():
    """The worktop under the window with the sink in it, cupboards under it, the cooker and a cupboard on the right-hand wall."""
    z, f, x0 = WORK["z"], WORK["front"], WORK["x0"]
    t = 0.038
    s = (-0.06, 0.42, 1.005, 1.345)                                # the hole for the bowl: x, x, y, y
    for n, xx, yy in (("a", (x0, s[0]), (f, Y1)), ("b", (s[1], X1), (f, Y1)), ("c", (s[0], s[1]), (f, s[2])), ("d", (s[0], s[1]), (s[3], Y1))):
        k.span("worktop_" + n, xx, yy, (z - t, z), M["worktop"], 0.006 if n in "ab" else 0.0)
    k.tube("worktop_nose", [(x0, f + 0.002, z - t / 2), (X1, f + 0.002, z - t / 2)], t / 2, M["worktop"], 20)
    # the bowl and its drainer, one pressing
    rows = []
    for e, h in ((0.022, 0.0035), (0.010, 0.0040), (0.002, 0.0025), (-0.004, -0.006), (-0.010, -0.130), (-0.022, -0.150), (-0.050, -0.158), (-0.150, -0.160)):
        q = k.rrect(s[1] - s[0] + 2 * e, s[3] - s[2] + 2 * e, max(0.01, 0.045 + e * 0.6), 6)
        rows.append(np.stack([q[:, 0] + (s[0] + s[1]) / 2, q[:, 1] + (s[2] + s[3]) / 2, np.full(len(q), z + h)], 1))
    R = np.array(rows)
    k.mesh("sink_bowl", R.reshape(-1, 3), [k.grid_faces(R.shape[1], len(rows), wrap=True), (np.arange(R.shape[1]) + (len(rows) - 1) * R.shape[1])[None].astype(np.int32)], M["sink"])
    u, v = np.meshgrid(np.linspace(0, 1, 90), np.linspace(0, 1, 30))
    rib = 0.0016 * np.clip(np.sin(v * 9 * 2 * np.pi), 0, 1) * smooth((u - 0.06) / 0.08) * smooth((0.94 - u) / 0.08) * smooth((v - 0.06) / 0.05) * smooth((0.94 - v) / 0.05)
    k.mesh("sink_drainer", np.stack([s[1] + 0.020 + 0.40 * u, s[2] - 0.015 + 0.37 * v, z + 0.0035 + rib - 0.0025 * (np.maximum(np.abs(u - 0.5), np.abs(v - 0.5)) > 0.497)], -1).reshape(-1, 3), k.grid_faces(90, 30), M["sink"])
    # the tap
    cx, cy = 0.20, 1.385
    k.lathe("tap_foot", [(0.0, z), (0.026, z), (0.026, z + 0.006), (0.019, z + 0.012), (0.018, z + 0.085), (0.012, z + 0.095), (0.0, z + 0.095)], M["chrome"], 40).location = (cx, cy, 0)
    k.tube("tap_neck", k.curve([(cx, cy, z + 0.085), (cx, cy, z + 0.20), (cx, cy - 0.045, z + 0.255), (cx, cy - 0.110, z + 0.250), (cx, cy - 0.145, z + 0.205)], 8), 0.0098, M["chrome"], 16)
    k.tube("tap_lever", [(cx + 0.016, cy, z + 0.060), (cx + 0.075, cy - 0.012, z + 0.085)], [0.0062, 0.0048], M["chrome"], 12)
    # cupboards
    y = f + 0.030
    k.span("plinth", (x0 + 0.02, X1), (y + 0.045, y + 0.06), (0.0, 0.150), M["laminate"], 0)
    k.span("unit_box", (x0 + 0.004, X1), (y + 0.001, Y1), (0.150, z - t), M["black plastic"], 0)
    k.span("unit_end", (x0, x0 + 0.018), (y - 0.018, Y1), (0.0, z - t), M["laminate"], 0.001)
    for a, b in ((x0, -0.21), (-0.21, 0.29), (0.29, 0.79)):
        _door(a, b, 0.155, z - t - 0.006, "y", y)
    # right-hand wall: cooker between two cupboards, one cupboard above
    xf = X1 - 0.600
    for a, b, n in ((0.50, 0.845, "u"), (-0.75, -0.10, "u")):
        k.span("unit_box", (xf + 0.032, X1), (a, b), (0.150, z - t), M["black plastic"], 0)
        k.span("plinth", (xf + 0.07, xf + 0.085), (a, b), (0.0, 0.150), M["laminate"], 0)
        k.span("worktop_r", (xf, X1), (a, b), (z - t, z), M["worktop"], 0.006)
        _door(a, b, 0.155, z - t - 0.006, "x", xf + 0.030)
    cooker(xf, -0.10, 0.50, z)
    for a, b in ((-0.75, -0.15), (-0.15, 0.45), (0.45, 1.05)):
        k.span("wall_box", (X1 - 0.300, X1), (a, b), (1.45, 2.14), M["laminate"], 0.002)
        _door(a, b, 1.445, 2.145, "x", X1 - 0.300, handle="bottom")


def cooker(xf, y0, y1, z):
    """A dark grey freestanding cooker, four gas rings, an oven with a glass door and a tea towel over its bar."""
    k.span("cooker", (xf + 0.012, X1 - 0.01), (y0 + 0.004, y1 - 0.004), (0.02, z - 0.012), M["cooker"], 0.005)
    k.span("cooker_top", (xf + 0.004, X1 - 0.01), (y0 + 0.002, y1 - 0.002), (z - 0.012, z + 0.006), M["cooker"], 0.006)
    k.span("oven_door", (xf - 0.016, xf + 0.012), (y0 + 0.012, y1 - 0.012), (0.20, 0.700), M["cooker"], 0.006)
    k.span("oven_glass", (xf - 0.0175, xf - 0.010), (y0 + 0.085, y1 - 0.085), (0.30, 0.580), M["black glass"], 0.003)
    k.tube("oven_bar", [(xf - 0.016, y0 + 0.05, 0.660), (xf - 0.046, y0 + 0.055, 0.660), (xf - 0.046, y1 - 0.055, 0.660), (xf - 0.016, y1 - 0.05, 0.660)], 0.0075, M["cooker"], 12)
    for i in range(5):
        o = k.mesh("cooker_knob", *k.lathe_geo([(0.0, 0.0), (0.019, 0.0), (0.018, 0.016), (0.014, 0.020), (0.0, 0.020)], 28), M["black plastic"])
        o.location, o.rotation_euler = (xf + 0.012, y0 + 0.10 + 0.10 * i, 0.800), (0, -math.pi / 2, 0)
    for cx in (xf + 0.17, xf + 0.43):
        for cy in (y0 + 0.155, y1 - 0.155):
            k.lathe("burner", [(0.0, z + 0.022), (0.030, z + 0.022), (0.033, z + 0.018), (0.040, z + 0.010), (0.046, z + 0.006)], M["black plastic"], 36).location = (cx, cy, 0)
            for a in range(4):
                c, s = math.cos(a * math.pi / 2 + 0.785), math.sin(a * math.pi / 2 + 0.785)
                k.tube("grate", k.curve([(cx + 0.030 * c, cy + 0.030 * s, z + 0.036), (cx + 0.095 * c, cy + 0.095 * s, z + 0.036), (cx + 0.118 * c, cy + 0.118 * s, z + 0.030), (cx + 0.120 * c, cy + 0.120 * s, z + 0.006)], 4), 0.0048, M["black plastic"], 8)


def fridge(x0=-1.335, x1=-0.775, y0=0.890, y1=1.440, h=1.520):
    """A tall old fridge, freezer below; its front looks along -y. Returns the y of its front."""
    k.span("fridge_body", (x0, x1), (y0 + 0.050, y1), (0.02, h), M["fridge"], 0.010)
    k.span("fridge_gasket", (x0 + 0.010, x1 - 0.010), (y0 + 0.040, y0 + 0.052), (0.06, h - 0.010), M["black plastic"], 0)
    for a, b in ((0.055, 0.600), (0.612, h)):
        k.span("fridge_door", (x0, x1), (y0, y0 + 0.042), (a, b), M["fridge"], 0.012)
    for a, b in ((0.430, 0.585), (0.640, 0.860)):
        k.sweep("fridge_handle", k.curve([(x1 - 0.045, y0 + 0.004, a), (x1 - 0.045, y0 - 0.026, a + 0.012), (x1 - 0.045, y0 - 0.030, (a + b) / 2), (x1 - 0.045, y0 - 0.026, b - 0.012), (x1 - 0.045, y0 + 0.004, b)], 6), k.rrect(0.022, 0.011, 0.004, 3), M["fridge"], up=(1, 0, 0))
    return y0


# ---------------------------------------------------------------- the street
def street():
    """Across the road: a row of brick terraces after rain, most people's curtains drawn, one lamp post, two parked cars."""
    gz = -0.28
    k.span("pavement_near", (-14, 14), (Y1 + 0.20, Y1 + 2.0), (gz - 0.1, gz + 0.10), M["pavement"], 0.01)
    k.span("road", (-22, 22), (Y1 + 2.0, Y1 + 9.2), (gz - 0.1, gz), M["road"], 0)
    k.span("pavement_far", (-22, 22), (Y1 + 9.2, Y1 + 11.2), (gz - 0.1, gz + 0.11), M["pavement"], 0.01)
    yf = Y1 + 12.3
    k.span("terrace", (-16, 16), (yf, yf + 0.3), (gz, 5.3), M["brick"], 0)
    k.mesh("terrace_roof", [(-16, yf - 0.30, 5.15), (16, yf - 0.30, 5.15), (16, yf + 4.0, 8.3), (-16, yf + 4.0, 8.3)], np.array([[0, 1, 2, 3]]), M["slate"], False)
    k.span("garden_wall", (-16, 16), (yf - 1.05, yf - 0.85), (gz, gz + 0.72), M["brick"], 0.01)
    rng = np.random.default_rng(3)
    w = 4.7
    for i in range(7):
        x = -14.6 + w * i
        lit = {2: "curtain lit", 4: "curtain lit 2"}.get(i)
        k.span("t_door_case", (x + 0.35, x + 1.45), (yf - 0.06, yf), (gz + 0.15, gz + 2.55), M["house paint"], 0.01)
        k.span("t_door", (x + 0.45, x + 1.35), (yf - 0.075, yf - 0.05), (gz + 0.15, gz + 2.10), M["door red" if i % 2 else "door green"], 0.01)
        k.span("t_fanlight", (x + 0.45, x + 1.35), (yf - 0.075, yf - 0.05), (gz + 2.14, gz + 2.47), M["curtain lit 2" if i in (2, 3) else "dark room"], 0)
        for xa, wd, z0, ht, m in ((x + 1.95, 1.85, 0.55, 1.55, lit), (x + 0.55, 0.95, 3.05, 1.45, None), (x + 2.40, 0.95, 3.05, 1.45, "curtain lit 2" if i == 3 else None)):
            k.span("t_sill", (xa - 0.12, xa + wd + 0.12), (yf - 0.11, yf), (z0 - 0.12, z0 - 0.02), M["house paint"], 0.01)
            k.span("t_glass", (xa, xa + wd), (yf - 0.030, yf - 0.02), (z0, z0 + ht), M["dark room"], 0)
            if m:                                                  # curtains behind the glass, not quite shut
                g = rng.uniform(0.02, 0.10)
                for a, b in ((xa, xa + wd / 2 - g), (xa + wd / 2 + g * 0.4, xa + wd)):
                    n = 40
                    u = np.linspace(a, b, n)
                    V = np.concatenate([np.stack([u, yf - 0.034 - 0.02 * np.abs(np.sin(u * 17)), np.full(n, zz)], 1) for zz in (z0, z0 + ht)])
                    k.mesh("t_curtain", V, k.grid_faces(n, 2), M[m])
            for xx, zz in (((xa - 0.05, xa + 0.03), (z0, z0 + ht)), ((xa + wd - 0.03, xa + wd + 0.05), (z0, z0 + ht)), ((xa, xa + wd), (z0 + ht - 0.04, z0 + ht + 0.05)), ((xa, xa + wd), (z0 - 0.03, z0 + 0.05)), ((xa + wd / 2 - 0.03, xa + wd / 2 + 0.03), (z0, z0 + ht)), ((xa, xa + wd), (z0 + ht * 0.62, z0 + ht * 0.62 + 0.05))):
                k.span("t_bar", xx, (yf - 0.085, yf - 0.035), zz, M["house paint"], 0)
            k.span("t_lintel", (xa - 0.16, xa + wd + 0.16), (yf - 0.02, yf), (z0 + ht + 0.05, z0 + ht + 0.26), M["house paint"], 0.008)
    # the lamp post
    lx, ly = 2.55, Y1 + 9.6
    k.tube("lamp_post", [(lx, ly, gz), (lx, ly, 1.2), (lx, ly, 1.25), (lx, ly, 4.75), (lx, ly - 0.25, 5.05), (lx, ly - 0.95, 5.12)], [0.075, 0.072, 0.050, 0.040, 0.034, 0.030], M["slate"], 14)
    k.span("lamp_box", (lx - 0.12, lx + 0.12), (ly - 1.45, ly - 0.85), (5.06, 5.15), M["slate"], 0.02)
    k.span("lamp_glass", (lx - 0.09, lx + 0.09), (ly - 1.40, ly - 0.92), (5.045, 5.06), M["lamp head"], 0)
    li = k.light("street_lamp", "SPOT", (lx, ly - 1.15, 5.02), (0.62, 0.78, 1.0), 2400.0, (lx - 0.3, ly - 2.2, 0.0), spot_size=2.45, spot_blend=0.7, shadow_soft_size=0.12)
    for x, y, m, t in ((-2.9, Y1 + 8.05, "car", 0.0), (4.6, Y1 + 8.10, "car 2", 0.0), (-8.4, Y1 + 8.05, "car 2", 0.0)):
        car(x, y, gz, m)
    # sky
    m = bpy.data.materials.new("night over the roofs")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    zz = k.xyz(nt, k.world_pos(nt))[2]
    e = k.node(nt, "ShaderNodeEmission")
    c = k.mix(nt, k.ramp(nt, zz, 3.0, 20.0), (0.270, 0.385, 0.640), (0.050, 0.125, 0.360))      # as it is at dusk; the night is this layer turned down
    c = k.mix(nt, k.ramp(nt, zz, 8.5, 3.5, 0.0, 0.40, soft=True), c, (0.480, 0.330, 0.340))
    c = k.mix(nt, k.ramp(nt, k.nz(nt, k.world_pos(nt), 0.11, 4, 0.55, stretch=(1, 1, 3.5)), 0.44, 0.68, 0.0, 0.5), c, (0.110, 0.165, 0.300))
    k.put(nt, c, e.inputs["Color"])
    k.light("sky_over_road", "AREA", (0.0, Y1 + 5.0, 13.0), (0.26, 0.47, 1.0), 2600.0, (0.0, Y1 + 8.0, 0.0), shape="RECTANGLE", size=30.0, size_y=9.0)
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    o = k.mesh("night_back", [(-40, 30, -2), (40, 30, -2), (40, 30, 26), (-40, 30, 26)], np.array([[3, 2, 1, 0]]), m, False)
    o.visible_diffuse = o.visible_shadow = False
    far_lights()
    return li


def far_lights():
    """Two lights over the road, each as soft as wet air and a misted pane make it: a street lamp and one small window somebody has lit. Only for the eye: they give no light here."""
    for n, at, r, soft, rgb, much in (("far_light_1", (5.70, 13.6, 3.85), 1.50, 0.30, (0.62, 0.74, 0.80), 1.9), ("far_light_2", (7.20, 13.6, 3.30), 1.10, 0.20, (1.0, 0.56, 0.22), 0.55)):
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.remove(nt.nodes["Principled BSDF"])
        u, v, _ = k.xyz(nt, k.uvs(nt))
        q = k.add(nt, k.math_(nt, "POWER", k.math_(nt, "ABSOLUTE", k.sub(nt, u, 0.5)), 2.0), k.math_(nt, "POWER", k.math_(nt, "ABSOLUTE", k.sub(nt, v, 0.5)), 2.0))
        core = k.math_(nt, "EXPONENT", k.mul(nt, q, -((2 * r / soft) ** 2)))
        e, tr, both = k.node(nt, "ShaderNodeEmission"), k.node(nt, "ShaderNodeBsdfTransparent"), k.node(nt, "ShaderNodeAddShader")
        e.inputs["Color"].default_value = (*rgb, 1)
        k.put(nt, k.mul(nt, core, much), e.inputs["Strength"])
        nt.links.new(e.outputs[0], both.inputs[0])
        nt.links.new(tr.outputs[0], both.inputs[1])
        nt.links.new(both.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
        m.cycles.emission_sampling = "NONE"
        o = k.mesh(n, [(-r, 0, -r), (r, 0, -r), (r, 0, r), (-r, 0, r)], np.array([[0, 1, 2, 3]]), m, False, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        o.location = at
        o.visible_diffuse = o.visible_shadow = o.visible_volume_scatter = False


def facade():
    """This house from the road: brick, the one lit window, a front door, a drainpipe, a bin, the low wall. Only for the camera outside."""
    gz, yo, w = -0.28, Y1 + 0.285, WIN
    L, H, x0 = 9.6, 5.9, -4.4
    o = k.mesh("front_wall", *_holed(x0, x0 + L, gz, gz + H, [(w["x0"], w["x1"], w["z0"], w["z1"]), (1.34, 2.20, gz + 0.16, gz + 2.62), (w["x0"] - 0.02, w["x1"] + 0.10, 3.10, 4.25), (1.50, 2.30, 3.25, 4.25)], yo), M["front brick"], False)
    o.visible_shadow = True
    for (a, b, c, d), m in (((w["x0"], w["x1"], w["z0"], w["z1"]), "front brick"), ((1.34, 2.20, gz + 0.16, gz + 2.62), "house paint"), ((w["x0"] - 0.02, w["x1"] + 0.10, 3.10, 4.25), "front brick"), ((1.50, 2.30, 3.25, 4.25), "front brick")):
        y1 = Y1 + 0.17
        for n, V in (("l", [(a, yo, c), (a, y1, c), (a, y1, d), (a, yo, d)]), ("r", [(b, yo, d), (b, y1, d), (b, y1, c), (b, yo, c)]), ("t", [(a, yo, d), (a, y1, d), (b, y1, d), (b, yo, d)])):
            k.mesh("front_reveal_" + n, V, np.array([[0, 1, 2, 3]]), M[m], False)
        if c > 0:
            k.span("front_sill", (a - 0.10, b + 0.10), (y1 - 0.02, yo + 0.055), (c - 0.085, c - 0.001), M["concrete"], 0.010)
            k.span("front_lintel", (a - 0.14, b + 0.14), (yo - 0.02, yo + 0.006), (d, d + 0.215), M["concrete"], 0.006)
    for a, b, c, d in ((w["x0"] - 0.02, w["x1"] + 0.10, 3.10, 4.25), (1.50, 2.30, 3.25, 4.25)):       # upstairs: dark, curtains drawn
        y = Y1 + 0.175
        k.span("up_glass", (a, b), (y - 0.01, y), (c, d), M["dark room"], 0)
        for xx, zz in (((a, a + 0.06), (c, d)), ((b - 0.06, b), (c, d)), ((a, b), (c, c + 0.06)), ((a, b), (d - 0.06, d)), (((a + b) / 2 - 0.03, (a + b) / 2 + 0.03), (c, d))):
            k.span("up_bar", xx, (y, y + 0.05), zz, M["upvc"], 0.006)
    # the front door
    a, b, y = 1.34, 2.20, Y1 + 0.19
    k.span("front_door", (a + 0.05, b - 0.05), (y - 0.03, y + 0.015), (gz + 0.20, gz + 2.12), M["door green"], 0.006)
    for zz in ((gz + 0.34, gz + 0.98), (gz + 1.16, gz + 1.98)):
        for xx in ((a + 0.14, (a + b) / 2 - 0.035), ((a + b) / 2 + 0.035, b - 0.14)):
            k.span("front_panel", xx, (y + 0.005, y + 0.026), zz, M["door green"], 0.012)
    k.span("front_letters", ((a + b) / 2 - 0.13, (a + b) / 2 + 0.13), (y + 0.014, y + 0.024), (gz + 1.035, gz + 1.105), M["brass plain"], 0.003)
    for xx, zz in (((a, a + 0.05), (gz + 0.16, gz + 2.62)), ((b - 0.05, b), (gz + 0.16, gz + 2.62)), ((a, b), (gz + 2.12, gz + 2.20)), ((a, b), (gz + 2.55, gz + 2.62))):
        k.span("front_frame", xx, (y - 0.03, y + 0.045), zz, M["house paint"], 0.006)
    k.span("front_fanlight", (a + 0.05, b - 0.05), (y - 0.01, y), (gz + 2.20, gz + 2.55), M["frosted"], 0)
    k.span("front_step", (a - 0.06, b + 0.06), (yo - 0.1, yo + 0.34), (gz, gz + 0.16), M["concrete"], 0.012)
    # pipe, its brackets, a bin, the ground, the low wall in front
    x = -1.05
    k.tube("front_pipe", [(x, yo + 0.055, gz + 0.02), (x, yo + 0.055, gz + H)], 0.036, M["black plastic"], 16)
    for zz in (0.55, 2.25, 3.95):
        k.span("front_bracket", (x - 0.060, x + 0.060), (yo, yo + 0.05), (gz + zz, gz + zz + 0.05), M["black plastic"], 0.006)
    k.span("front_bin", (-2.05, -1.50), (yo + 0.12, yo + 0.78), (gz + 0.06, gz + 1.02), M["door green"], 0.05)
    k.block("front_bin_lid", (0.60, 0.74, 0.07), (-1.775, yo + 0.46, gz + 1.06), M["door green"], 0.03, rot=(0.06, 0, 0))
    k.span("front_ground", (-8, 8), (Y1 + 0.1, Y1 + 2.0), (gz - 0.05, gz + 0.004), M["pavement"], 0)
    for xx in ((-6.0, 1.05), (2.45, 6.0)):
        k.span("front_low_wall", xx, (Y1 + 1.55, Y1 + 1.77), (gz, gz + 0.62), M["front brick"], 0.004)
        k.span("front_coping", (xx[0] - 0.02, xx[1] + 0.02), (Y1 + 1.52, Y1 + 1.80), (gz + 0.62, gz + 0.685), M["concrete"], 0.012)
    k.light("front_lamp", "SPOT", (-5.2, Y1 + 3.2, 4.9), (0.62, 0.78, 1.0), 900.0, (0.4, Y1 + 0.3, 1.2), spot_size=1.7, spot_blend=0.9, shadow_soft_size=0.10)


def _holed(x0, x1, z0, z1, holes, y):
    """A flat wall facing +y with rectangular holes in it."""
    xs, zs = sorted({x0, x1, *[q for h in holes for q in h[:2]]}), sorted({z0, z1, *[q for h in holes for q in h[2:]]})
    V = [(x, y, z) for z in zs for x in xs]
    n = len(xs)
    F = []
    for j in range(len(zs) - 1):
        for i in range(n - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if not any(a < cx < b and c < cz < d for a, b, c, d in holes):
                F.append((j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1))
    return V, np.array(F, np.int32)


def headlights():
    """A car passing close by the house: two lamps low over the road that carry the window's shape across ceiling and wall. Frames 1 to 120."""
    for i, dx in enumerate((-0.62, 0.62)):
        o = k.light(f"headlight_{i}", "SPOT", (0, 0, 0), (1.0, 0.90, 0.74), 1500.0, None, spot_size=1.15, spot_blend=0.8, shadow_soft_size=0.055)
        for f in range(1, 122, 6):
            t = (f - 1) / 120
            x = 6.8 - 12.6 * t + dx
            y = Y1 + 3.1 + 1.6 * (2 * t - 1) ** 2
            o.location = (x, y, 0.40)
            o.rotation_euler = (k.Vector((0.17, Y1, 1.62)) - k.Vector(o.location)).to_track_quat("-Z", "Y").to_euler()
            o.data.energy = 1500.0 * float(smooth(t / 0.16) * smooth((1 - t) / 0.16))
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
            o.data.keyframe_insert("energy", frame=f)


def car(x, y, z, m):
    """A parked car seen from across a road at night: a body of two boxes drawn in, glass, wheels; no badge, no plate."""
    L = np.array([(-1.95, 0.42), (-1.93, 0.68), (-1.80, 0.86), (-1.05, 0.96), (-0.45, 1.38), (0.55, 1.43), (1.35, 1.05), (1.84, 0.92), (1.96, 0.66), (1.94, 0.36)])
    P = k.curve(L, 6)
    n = len(P)
    rows = []
    for s, inset in ((-0.82, 0.10), (-0.84, 0.03), (-0.78, 0.0), (0.0, -0.01), (0.78, 0.0), (0.84, 0.03), (0.82, 0.10)):
        q = P.copy()
        q[:, 0] *= 1 - 0.4 * inset
        up = smooth((q[:, 1] - 0.90) / 0.5)
        yy = s * (1 - 0.20 * up)
        q[:, 1] -= inset * 0.5
        rows.append(np.stack([x + q[:, 0], y + yy, z + q[:, 1]], 1))
    R = np.array(rows)
    bottom = np.stack([R[:, 0], R[:, -1]], 1)
    k.mesh("car_body", R.reshape(-1, 3), [k.grid_faces(n, len(rows)), np.arange(n)[::-1][None].astype(np.int32), (np.arange(n) + (len(rows) - 1) * n)[None].astype(np.int32)], M[m])
    del bottom
    for s in (-1, 1):
        k.mesh("car_glass", [(x - 0.86, y + s * 0.795, z + 1.01), (x + 1.16, y + s * 0.795, z + 1.01), (x + 0.52, y + s * 0.690, z + 1.34), (x - 0.42, y + s * 0.690, z + 1.32)], np.array([[0, 1, 2, 3]]), M["dark room"], False)
        for dx in (-1.22, 1.24):
            o = k.lathe("car_wheel", [(0.0, -0.09), (0.28, -0.09), (0.315, -0.06), (0.315, 0.06), (0.28, 0.09), (0.0, 0.09)], M["tyre"], 30)
            o.location, o.rotation_euler = (x + dx, y + s * 0.74, z + 0.31), (math.pi / 2, 0, 0)
