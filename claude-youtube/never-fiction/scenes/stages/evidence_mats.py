"""Materials of the evidence table (Cycles): dark oiled oak seen from a hand's breadth away, printed paper with torn or cut
edges, steel, leather, watch glass, a phone's glass. Everything in object space, in metres, real sizes.

The node helpers and the idea of the worn table come from the last film (521-days-missing/scenes/stages/evidence_table_mats.py)."""
import os

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.normpath(os.path.join(HERE, "..", "..", "out", "gfx", "tex"))


def new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree, m.node_tree.nodes["Principled BSDF"]


class N:
    """A few short words for building node trees."""
    def __init__(s, nt): s.t = nt

    def n(s, kind, **kw):
        n = s.t.nodes.new(kind)
        for k, v in kw.items():
            if k in n.inputs: n.inputs[k].default_value = v
            else: setattr(n, k, v)
        return n

    def l(s, a, b): s.t.links.new(a, b)

    def m(s, op, a, b=0.0, clamp=False):
        n = s.n("ShaderNodeMath", operation=op); n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: s.l(v, n.inputs[i])
        return n.outputs[0]

    def r(s, v, a, b, c, d, smooth=False):
        n = s.n("ShaderNodeMapRange")
        if smooth: n.interpolation_type = "SMOOTHSTEP"
        for k, x in (("From Min", a), ("From Max", b), ("To Min", c), ("To Max", d)): n.inputs[k].default_value = x
        s.l(v, n.inputs["Value"]); return n.outputs["Result"]

    def mix(s, f, a, b, blend="MIX"):
        n = s.n("ShaderNodeMix", data_type="RGBA", blend_type=blend)
        for k, v in (("Factor", f), ("A", a), ("B", b)):
            i = next(q for q in n.inputs if q.name == k and q.enabled)
            if isinstance(v, (int, float)): i.default_value = v
            elif isinstance(v, tuple): i.default_value = (*v[:3], 1)
            else: s.l(v, i)
        return next(o for o in n.outputs if o.enabled)

    def noise(s, vec, scale=1.0, detail=2.0, rough=.5, stretch=None, at=None):
        if stretch or at:
            q = s.n("ShaderNodeMapping")
            if stretch: q.inputs["Scale"].default_value = stretch
            if at: q.inputs["Location"].default_value = at
            s.l(vec, q.inputs["Vector"]); vec = q.outputs["Vector"]
        n = s.n("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough
        s.l(vec, n.inputs["Vector"]); return n.outputs[0]

    def obj(s): return s.n("ShaderNodeTexCoord").outputs["Object"]

    def xyz(s, v):
        n = s.n("ShaderNodeSeparateXYZ"); s.l(v, n.inputs[0]); return n.outputs[0], n.outputs[1], n.outputs[2]

    def vec(s, x, y, z=0.0):
        n = s.n("ShaderNodeCombineXYZ")
        for i, v in enumerate((x, y, z)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: s.l(v, n.inputs[i])
        return n.outputs[0]

    def bump(s, b, h, strength, dist, normal=None):
        n = s.n("ShaderNodeBump"); n.inputs["Strength"].default_value = strength; n.inputs["Distance"].default_value = dist; s.l(h, n.inputs["Height"])
        if normal is not None: s.l(normal, n.inputs["Normal"])
        s.l(n.outputs["Normal"], b.inputs["Normal"]); return n.outputs["Normal"]


def oak(name="table oak", light=(.088, .046, .024), dark=(.022, .0115, .0068), rough=.44, turn=0.0):
    """Old dark oak, boards along X, as the eye finds it from 20 cm: growth rings in long slanting arches, open pores lying in the
    early wood like short dark strokes, pale flecks across the grain, an oil finish worn dull where hands go, hair scratches."""
    m, nt, b = new(name); q = N(nt); o = q.obj()
    if turn:
        t = q.n("ShaderNodeMapping"); t.inputs["Rotation"].default_value = (0, 0, turn); q.l(o, t.inputs["Vector"]); o = t.outputs["Vector"]
    x, y, z = q.xyz(o)
    slow = q.noise(o, 1, 2, .5, (1.6, 9, 9)); wob = q.noise(o, 1, 2, .5, (9, 60, 60), (3, 1, 0))
    r = q.m("ADD", q.m("ADD", y, q.m("MULTIPLY", x, .055)), q.m("ADD", q.m("MULTIPLY", q.m("SUBTRACT", slow, .5), .085), q.m("MULTIPLY", q.m("SUBTRACT", wob, .5), .0035)))
    grow = q.noise(q.vec(q.m("MULTIPLY", r, 36.0), 0.0), 1, 2, .5)
    ring = q.m("FRACT", q.m("ADD", q.m("MULTIPLY", r, 210.0), q.m("MULTIPLY", grow, 5.0)))
    early = q.m("MULTIPLY", q.r(ring, 0.0, .10, 0, 1, True), q.r(ring, .28, .58, 1, 0, True))          # the porous part of each year
    late = q.r(ring, .55, .97, 0, 1, True)
    p1 = q.r(q.noise(o, 1, 1.5, .55, (70, 2300, 2300)), .565, .635, 0, 1, True)
    p2 = q.r(q.noise(o, 1, 1.5, .55, (105, 3900, 3900), (7, 3, 0)), .60, .66, 0, 1, True)
    pore = q.m("ADD", q.m("MULTIPLY", p1, q.m("ADD", q.m("MULTIPLY", early, .95), .05)), q.m("MULTIPLY", p2, q.m("ADD", q.m("MULTIPLY", early, .35), .30)), True)
    fleck = q.m("MULTIPLY", q.r(q.noise(o, 1, 2, .5, (150, 520, 520), (1, 9, 0)), .63, .72, 0, 1, True), q.r(slow, .42, .62, 0, 1, True))
    fine = q.noise(o, 1, 3, .6, (26, 1500, 1500), (2, 2, 0)); cloud = q.noise(o, 11, 4, .6)
    col = q.mix(q.m("ADD", q.m("MULTIPLY", late, .42), q.r(fine, .3, .7, 0, .30), True), light, dark)
    col = q.mix(q.m("MULTIPLY", fleck, .30), col, tuple(c * 1.75 for c in light))
    col = q.mix(1.0, col, q.mix(q.r(cloud, .3, .7, 0, 1), (.68, .66, .64), (1.22, 1.18, 1.14)), "MULTIPLY")
    col = q.mix(q.m("MULTIPLY", pore, .88), col, (.0065, .0038, .0026))
    # hair scratches in two directions and one long old one
    scr = None
    for ang, den, sc in ((.5, .60, 1500.0), (-1.05, .63, 1900.0), (1.35, .66, 1100.0)):
        t = q.n("ShaderNodeMapping"); t.inputs["Rotation"].default_value = (0, 0, ang); q.l(o, t.inputs["Vector"])
        ln = q.noise(t.outputs["Vector"], 1, 1, .4, (5.0, sc, 1.0)); thin = q.m("MULTIPLY", q.r(ln, .4965, .5, 0, 1), q.r(ln, .5035, .5, 0, 1))
        k = q.m("MULTIPLY", thin, q.r(q.noise(o, 17, 2, .5, None, (ang, 2, 0)), den, den + .1, 0, 1, True)); scr = k if scr is None else q.m("MAXIMUM", scr, k)
    col = q.mix(q.m("MULTIPLY", scr, .40), col, (.20, .135, .085))
    q.l(col, b.inputs["Base Color"])
    wear = q.r(q.noise(o, 6.5, 4, .6, None, (5, 5, 0)), .40, .68, 0, 1, True)
    rg = q.m("ADD", q.m("ADD", rough, q.m("MULTIPLY", wear, .13)), q.m("ADD", q.m("MULTIPLY", pore, .25), q.r(fine, .3, .7, -.05, .05)), True)
    q.l(rg, b.inputs["Roughness"]); b.inputs["Specular IOR Level"].default_value = .46
    h = q.m("SUBTRACT", q.m("MULTIPLY", fine, .30), q.m("ADD", q.m("MULTIPLY", pore, 1.0), q.m("MULTIPLY", scr, .35)))
    first = q.bump(b, h, .55, .00014)
    q.bump(b, q.noise(o, 1, 3, .6, (600, 2600, 2600)), .10, .00006, first)
    return m


def image(nt, path, data=False, interp="Cubic"):
    im = bpy.data.images.load(path, check_existing=True); im.alpha_mode = "CHANNEL_PACKED"
    im.colorspace_settings.name = "Non-Color" if data else "sRGB"
    n = nt.nodes.new("ShaderNodeTexImage"); n.image, n.interpolation, n.extension = im, interp, "EXTEND"
    return n


def printed(name, tex, alpha=False, glow=.10, rough=.84, tooth=.16, gain=1.0):
    """Paper with something on it: the picture from out/gfx/tex on the sheet's own UVs, felted tooth, a little light coming through."""
    m, nt, b = new(name); q = N(nt); o = q.obj(); im = image(nt, os.path.join(TEX, tex + ".png"))
    col = im.outputs["Color"] if gain == 1.0 else q.mix(1.0, im.outputs["Color"], (gain,) * 3, "MULTIPLY")
    q.l(col, b.inputs["Base Color"])
    lum = q.n("ShaderNodeRGBToBW"); q.l(im.outputs["Color"], lum.inputs[0])
    q.l(q.r(lum.outputs[0], .02, .5, .66, rough), b.inputs["Roughness"]); q.l(q.r(lum.outputs[0], .02, .5, .16, .32), b.inputs["Specular IOR Level"])     # toner: a faint sheen
    b.inputs["Sheen Weight"].default_value = .08
    h = q.m("ADD", q.m("MULTIPLY", q.noise(o, 1, 4, .6, (900, 2400, 900)), .55), q.noise(o, 5200, 3, .6)); first = q.bump(b, h, tooth, .00010)
    nrm = q.bump(b, q.noise(o, 420, 3, .55), .10, .00022, first)
    out = nt.nodes["Material Output"]; sh = b.outputs[0]
    if glow:
        tl = q.n("ShaderNodeBsdfTranslucent"); q.l(col, tl.inputs["Color"]); q.l(nrm, tl.inputs["Normal"])
        mx = q.n("ShaderNodeMixShader"); mx.inputs[0].default_value = glow; q.l(sh, mx.inputs[1]); q.l(tl.outputs[0], mx.inputs[2]); sh = mx.outputs[0]
    if alpha:
        tr = q.n("ShaderNodeBsdfTransparent"); mx = q.n("ShaderNodeMixShader"); q.l(im.outputs["Alpha"], mx.inputs[0]); q.l(tr.outputs[0], mx.inputs[1]); q.l(sh, mx.inputs[2]); sh = mx.outputs[0]
    q.l(sh, out.inputs["Surface"])
    return m


def metal(name, rgb, rough=.3, brush=.06):
    m, nt, b = new(name); q = N(nt); o = q.obj()
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Metallic"].default_value = 1
    q.l(q.m("ADD", rough, q.r(q.noise(o, 900, 3, .6), .3, .7, -brush, brush), True), b.inputs["Roughness"])
    return m


def leather(name, rgb=(.020, .013, .010)):
    m, nt, b = new(name); q = N(nt); o = q.obj()
    v = q.n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE"); v.inputs["Scale"].default_value = 950; q.l(o, v.inputs["Vector"]); c = q.r(v.outputs["Distance"], 0, .18, 0, 1)
    s = q.noise(o, 60, 4, .6); q.l(q.mix(q.r(s, .35, .75, 0, 1), rgb, tuple(k * 2.3 for k in rgb)), b.inputs["Base Color"])
    q.l(q.r(s, .3, .7, .42, .62), b.inputs["Roughness"]); q.bump(b, c, .30, .00012); return m


def lacquer(name, rgb, rough=.35, spec=.5):
    m, nt, b = new(name); q = N(nt); o = q.obj(); b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Specular IOR Level"].default_value = spec
    q.l(q.m("ADD", rough, q.r(q.noise(o, 220, 4, .6), .3, .7, -.05, .05), True), b.inputs["Roughness"]); return m


def enamel(name, rgb=(.016, .022, .021)):
    """Dark stove enamel on steel, chipped and rubbed through where hands and years have been at it."""
    m, nt, b = new(name); q = N(nt); o = q.obj(); g = q.n("ShaderNodeNewGeometry"); edge = q.r(g.outputs["Pointiness"], .515, .56, 0, 1, True)
    worn = q.m("MULTIPLY", edge, q.r(q.noise(o, 130, 4, .7), .42, .60, 0, 1, True)); chip = q.r(q.noise(o, 330, 3, .6, None, (4, 1, 2)), .70, .72, 0, .8); k = q.m("MAXIMUM", worn, chip)
    q.l(q.mix(k, rgb, (.30, .28, .25)), b.inputs["Base Color"]); q.l(k, b.inputs["Metallic"])
    q.l(q.m("ADD", .33, q.r(q.noise(o, 60, 5, .65), .35, .7, -.06, .20), True), b.inputs["Roughness"]); q.bump(b, q.noise(o, 420, 2, .5), .06, .0004); return m


def thin_glass(name, tint=(.97, .985, .98), ior=1.5, rough=.02, smear=.05):
    """A single sheet of glass seen as what it lets through and what it mirrors: no caustics, no dark shadow."""
    m, nt, b = new(name); q = N(nt); nt.nodes.remove(b); o = q.obj()
    f = q.n("ShaderNodeFresnel"); f.inputs["IOR"].default_value = ior; g = q.n("ShaderNodeBsdfGlossy")
    q.l(q.m("ADD", rough, q.m("MULTIPLY", q.r(q.noise(o, 95, 4, .65), .52, .72, 0, 1, True), smear), True), g.inputs["Roughness"])
    t = q.n("ShaderNodeBsdfTransparent"); t.inputs["Color"].default_value = (*tint, 1)
    mx = q.n("ShaderNodeMixShader"); q.l(q.m("MULTIPLY", f.outputs[0], 1.6, True), mx.inputs[0]); q.l(t.outputs[0], mx.inputs[1]); q.l(g.outputs[0], mx.inputs[2])
    q.l(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"]); return m


def screen(name, tex, power):
    """A lit display behind glass: the picture's own light, and the room's reflections over it."""
    m, nt, b = new(name); q = N(nt); im = image(nt, os.path.join(TEX, tex + ".png")); o = q.obj()
    b.inputs["Base Color"].default_value = (.003, .003, .004, 1); b.inputs["Specular IOR Level"].default_value = .5
    q.l(q.r(q.noise(o, 70, 4, .65), .45, .75, .05, .16), b.inputs["Roughness"])
    q.l(im.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = power
    return m


def glow(name, rgb, power):
    m, nt, b = new(name); nt.nodes.remove(b); q = N(nt); e = q.n("ShaderNodeEmission"); e.inputs["Color"].default_value = (*rgb, 1); e.inputs["Strength"].default_value = power
    q.l(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"]); m.cycles.emission_sampling = "NONE"; return m
