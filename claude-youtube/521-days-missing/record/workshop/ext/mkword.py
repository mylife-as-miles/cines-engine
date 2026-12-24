import json,textwrap
S="$WORK/ext/"
d=json.load(open(S+"outl_s.json"))
rows=[]
for c,(adv,cs) in d["g"].items():
    body=repr([[(round(x,3),round(y,3)) for x,y in k] for k in cs]).replace(" ","").replace("),(","), (").replace("],[","], [")
    rows.append(textwrap.fill(f"    {c!r}: ({adv}, {body}),",118,subsequent_indent="        ",break_long_words=False,break_on_hyphens=False))
src='''"""The words that stand in the film's places: solid letters of painted metal, set on the ground of a stage and lit by it.

build() makes one mesh per letter: the outline extruded, a small bevel on both faces, each letter on its own ground
and a hair out of true, as if set there by hand. Warm off-white paint, chalked, chipped to rust in places, dust from
the ground up the lowest part. Never the film's reserved orange. A stage switches a word with show(), so a camera
renders with and without it from one build, one seed and one state, and the edit can wipe from one to the other.

GLYPHS: the outlines of Archivo (SIL Open Font License 1.1, gfx/fonts/archivo/OFL.txt) at weight 800, width 84, made
from the variable font with fontTools and flattened to polygons; unit: the capital's height. (advance, [contours]).
"""
import math
import random

import bpy
from mathutils import Matrix

import house_exterior_sky as sky

SPACE = %s
KERN = {"TA": -0.108, "O,": -0.036, "RT": -0.017, "CT": -0.029, "TO": -0.047}
GLYPHS = {
%s
}


def paint(name="word paint", rgb=(0.82, 0.755, 0.62), dust=(0.36, 0.205, 0.115), size=1.0):
    """Old enamel on sheet metal: cream, chalky in drifts, a few rain streaks, chips to rust with a pale halo, dust low."""
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    o = sky._n(nt, "ShaderNodeNewGeometry").outputs["Position"]
    z = sky._xyz(nt, sky._n(nt, "ShaderNodeTexCoord").outputs["Object"])[2]
    k = 1.0 / size                                     # the wear keeps its scale against the letter
    r, g, bl = rgb
    col = sky._mix(nt, sky._step(nt, sky._noise(nt, o, 2.2 * k, 5.0, 0.62), 0.34, 0.66), (r * 0.90, g * 0.86, bl * 0.80), rgb)
    pt = sky._v(nt, "MULTIPLY", o, (9.0 * k, 9.0 * k, 0.7 * k))
    col = sky._mix(nt, sky._step(nt, sky._noise(nt, pt, 1.0, 4.0, 0.6), 0.56, 0.76, 0.0, 0.30), col, (r * 0.62, g * 0.50, bl * 0.38))
    n = sky._noise(nt, o, 5.5 * k, 8.0, 0.68)
    low = sky._step(nt, z, 0.0, 0.30 * size, 0.045, 0.0)
    n = sky._m(nt, "ADD", n, low)
    chip = sky._step(nt, n, 0.692, 0.700)
    halo = sky._step(nt, n, 0.660, 0.692, 0.0, 0.35)
    col = sky._mix(nt, halo, col, (0.55, 0.33, 0.17))
    col = sky._mix(nt, chip, col, (0.235, 0.085, 0.035))
    edge = sky._m(nt, "ADD", z, sky._m(nt, "MULTIPLY", sky._noise(nt, o, 7.0 * k, 4.0, 0.6), 0.10 * size))
    col = sky._mix(nt, sky._step(nt, edge, 0.05 * size, 0.22 * size, 0.55, 0.0), col, dust)
    sky._set(nt, b.inputs["Base Color"], col)
    sky._set(nt, b.inputs["Roughness"], sky._m(nt, "ADD", sky._m(nt, "MULTIPLY", chip, 0.35),
                                               sky._step(nt, sky._noise(nt, o, 3.0 * k, 3.0, 0.6), 0.3, 0.7, 0.42, 0.62)))
    bump = sky._n(nt, "ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.006 * size
    sky._set(nt, bump.inputs["Height"], sky._m(nt, "SUBTRACT", 1.0, chip))
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def _letter(name, contours, size, depth, bevel, lift):
    """One glyph as a closed, bevelled solid: standing in local XZ, its face toward -Y, its foot at z = 0."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.fill_mode = "2D", "BOTH"
    cu.extrude = depth / 2 - bevel
    cu.bevel_depth, cu.bevel_resolution, cu.offset = bevel, 2, -bevel
    for c in contours:
        sp = cu.splines.new("POLY")
        sp.points.add(len(c) - 1)
        for p, (x, y) in zip(sp.points, c):
            p.co = (x * size, (y + lift) * size, 0.0, 1.0)
        sp.use_cyclic_u = True
    tmp = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(tmp)
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    me.transform(Matrix.Rotation(math.radians(90.0), 4, "X"))
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(32.0))
    return me


def layout(text, tracking=0.035):
    """[(character, x)] and the word's width, in capital heights."""
    x, out = 0.0, []
    for i, c in enumerate(text):
        if c == " ":
            x += SPACE + tracking
            continue
        out.append((c, x))
        x += GLYPHS[c][0] + tracking + KERN.get(text[i:i + 2], 0.0)
    return out, x - tracking


def build(name, text, size, centre, yaw, ground, depth=0.26, bevel=0.018, material=None, seed=5, sink=0.02, tilt=1.0):
    """Stand `text` with its middle at centre (x, y): capitals `size` metres tall, `depth` and `bevel` in capital
    heights, the line of the word turned `yaw` degrees from +X (its face looks toward -Y at yaw 0). ground(x, y) gives
    each letter's own ground. Returns the letters, hidden from the render."""
    rng = random.Random(seed)
    letters, width = layout(text)
    a = math.radians(yaw)
    m = material or paint(size=size)
    parts = []
    for i, (c, x) in enumerate(letters):
        adv, contours = GLYPHS[c]
        foot = min(q[1] for k in contours for q in k)
        lift = -foot if foot < -0.05 else 0.0                     # a comma stands on its tail
        mid = adv / 2
        cs = [[(q[0] - mid, q[1]) for q in k] for k in contours]
        me = _letter(f"{name}_{i}", cs, size, depth * size, bevel * size, lift)
        me.materials.append(m)
        ob = bpy.data.objects.new(f"{name}_{i}", me)
        bpy.context.scene.collection.objects.link(ob)
        t = (x + mid - width / 2) * size
        px, py = centre[0] + math.cos(a) * t, centre[1] + math.sin(a) * t
        ob.location = (px, py, float(ground(px, py)) - sink * size)
        ob.rotation_euler = (math.radians(rng.uniform(-0.5, 0.5) * tilt), math.radians(rng.uniform(-0.45, 0.45) * tilt),
                             a + math.radians(rng.uniform(-1.2, 1.2) * tilt))
        parts.append(ob)
    show(parts, False)
    return parts


def show(parts, on):
    for o in parts:
        o.hide_render = not on
        o.hide_viewport = not on
''' % (round(d["space"],4),"\n".join(rows))
open("/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/house_exterior_word.py","w").write(src)
