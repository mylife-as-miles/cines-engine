"""girl_room by night, for its cameras wide_night and wide_night_off (v2-02-03 and v2-04-06): the same room and the same things as
by dusk, but late, less tidy and nothing pretty in it. girl_room builds this over the finished room when one of the two is asked
for, shows it for them alone and hides what it stands in for, so the room's other pictures are not touched:

  the cover   the old quilt of phone_quilt (its dyes, its squares), slept in: dragged crooked, in deep folds, a hollow in it
  the throw   pulled together into a rope of folds instead of lying flat
  the pillows one flat with a dent in it, one slumped, in older colours
  the chair   a jumper over its back
  the chest   its middle drawer not quite shut
  the window  night: a blue-black sky over the hills, a few far lights
  the desk    a thin film of dust that only the moon shows (the lamp does not light it: on the evening itself it is not there)
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import girl_room_color as gc
import girl_room_mats as mt
import girl_room_props as pr
import girl_room_quilt as gq
import girl_room_set as st
import girl_room_v2 as v2
from girl_room_quilt import _s, fractal, image, noise

M = mt.M
HIDDEN = ("comforter", "throw", "pillow0", "pillow1")          # what this stands in for (and the string of lights)
# the folds of the cover, over the room's x, y: from, to, how far the middle bends out, height, width (m)
FOLDS = (((1.60, 2.88), (2.42, 2.14), 0.10, 0.046, 0.052), ((1.74, 3.04), (2.80, 2.46), -0.12, 0.040, 0.046), ((2.30, 3.06), (2.94, 2.12), 0.08, 0.036, 0.050),
         ((1.58, 2.52), (2.05, 2.02), 0.05, 0.034, 0.040), ((2.02, 2.86), (2.16, 2.36), -0.05, 0.024, 0.030), ((2.50, 2.60), (2.92, 2.72), 0.04, 0.026, 0.034),
         ((1.62, 2.22), (2.30, 2.30), -0.06, 0.022, 0.034), ((2.44, 2.30), (2.86, 1.96), 0.05, 0.030, 0.040))


# ---------------------------------------------------------------- shapes
def _plain(src, name, m=None, levels=0):
    """A copy of an object as it looks, all its modifiers worked in, to be pushed about."""
    if levels:
        sub = src.modifiers.new("finer", "SUBSURF")
        sub.levels = levels
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(src.evaluated_get(dg))
    if levels:
        src.modifiers.remove(sub)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = src.matrix_world.copy()
    if m is not None:
        me.materials.clear()
        me.materials.append(m)
    return ob


def _points(ob):
    v = np.empty(len(ob.data.vertices) * 3, np.float32)
    ob.data.vertices.foreach_get("co", v)
    return v.reshape(-1, 3)


def _move(ob, v):
    ob.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
    ob.data.update()


def _ridge(x, y, a, b, bow, high, wide):
    """One fold: a wall of cloth along a bent line, steep on one side, dying out at its ends."""
    a, b = np.array(a), np.array(b)
    d = b - a
    ln = np.hypot(*d)
    t = ((x - a[0]) * d[0] + (y - a[1]) * d[1]) / ln ** 2
    side = ((x - a[0]) * -d[1] + (y - a[1]) * d[0]) / ln - bow * 4 * np.clip(t, 0, 1) * (1 - np.clip(t, 0, 1)) + 0.020 * noise(t * 3.1, bow * 40, 301)
    w = wide * (0.75 + 0.45 * noise(t * 2.3, high * 90, 302))
    k = np.where(side > 0, np.exp(-(side / (0.62 * w)) ** 2), np.exp(-(side / (1.25 * w)) ** 2))
    return high * k * _s((t + 0.12) / 0.26) * _s((1.12 - t) / 0.26)


def cover():
    """The quilt as somebody left it."""
    ob = _plain(bpy.data.objects["comforter"], "night_cover", worn_patchwork())
    p = _points(ob)
    x, y = p[:, 0].copy(), p[:, 1].copy()
    top = _s((p[:, 2] - 0.52) / 0.08)                           # the bed's top; what hangs at its sides only stirs
    away = _s((3.18 - y) / 0.16)                                # under the pillows it lies as it was
    lift = sum(_ridge(x, y, *f) for f in FOLDS)
    lift = lift + 0.013 * fractal(x / 0.17, y / 0.17, 303, 3) + 0.0045 * fractal(x / 0.045, y / 0.045, 304, 2)
    lift = lift - 0.030 * np.exp(-((x - 2.02) / 0.24) ** 2 - ((y - 2.66) / 0.30) ** 2)      # where someone lay
    p[:, 2] += lift * top * away
    p[:, 0] += (0.030 * noise(x / 0.45, y / 0.45, 305) - 0.05 * _s((2.5 - y) / 0.9) * (0.5 + 0.5 * noise(y / 0.3, 0.7, 306))) * away
    p[:, 1] += 0.030 * noise(x / 0.40, y / 0.50, 307) * away
    _move(ob, p)
    # it does not lie straight on the bed: its squares run crooked, gathered along the folds
    lay = ob.data.uv_layers.active.data
    uv = np.empty(len(lay) * 2, np.float32)
    lay.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    li = np.empty(len(ob.data.loops), np.int32)
    ob.data.loops.foreach_get("vertex_index", li)
    a = math.radians(6.5)
    u, v = uv[:, 0].copy(), uv[:, 1] - 1.2
    pull = lift[li]
    uv[:, 0] = u * math.cos(a) - v * math.sin(a) + 0.045 * noise(u / 0.38, v / 0.38, 308) + 0.9 * pull
    uv[:, 1] = u * math.sin(a) + v * math.cos(a) + 1.2 + 0.045 * noise(u / 0.42, v / 0.36, 309) + 0.5 * pull
    lay.foreach_set("uv", uv.ravel())
    return ob


def throw(bed):
    """The knit throw, pulled together: its width gathered into folds that run along it."""
    src = bpy.data.objects["throw"]
    ob = _plain(src, "night_throw", M["night_throw"], levels=1)
    p = _points(ob)
    x, y0 = p[:, 0].copy(), p[:, 1].copy()
    yc = 1.86 + 0.04 * (x - 2.28)
    t = (y0 - yc) / 0.22
    tight = 0.56 + 0.24 * noise(x / 0.30, 0.3, 311)
    y = yc + 0.045 * noise(x / 0.42, 2.0, 312) + (y0 - yc) * tight
    ph = 2 * math.pi * (t * 1.9 + 0.35 * noise(x / 0.24, t * 0.8, 313))
    fold = 0.030 * (0.5 + 0.5 * np.cos(ph)) ** 1.6 * (0.7 + 0.5 * noise(x / 0.20, t * 1.3, 314)) + 0.012 * fractal(x / 0.12, y0 / 0.07, 315, 2)
    top = _s((p[:, 2] - 0.56) / 0.07)
    # on the bed it lies on the folded cover, at its sides it hangs as it did
    dg = bpy.context.evaluated_depsgraph_get()
    ev, old = bed.evaluated_get(dg), bpy.data.objects["comforter"].evaluated_get(dg)
    down = Vector((0, 0, -1))
    rise = np.zeros(len(p), np.float32)
    for i in np.nonzero(top > 0)[0]:
        h1, a, _, _ = ev.ray_cast(Vector((x[i], y[i], 3.0)), down)
        h0, b, _, _ = old.ray_cast(Vector((x[i], y0[i], 3.0)), down)
        rise[i] = a.z - b.z if h0 and h1 else 0.0
    p[:, 1] = y
    p[:, 2] += (rise + fold) * top
    p[:, 0] -= 0.5 * fold * (1 - top) * np.sign(2.25 - x)
    _move(ob, p)
    return ob


def pillows(bed):
    """One lies flat, a head's hollow still in it; the other has slumped off the headboard."""
    out = []
    for k, (cx, cy, tilt, turn, seed, m) in enumerate(((1.955, 3.215, 9.0, -13.0, 13, "night_pillow_a"), (2.590, 3.255, 25.0, 7.0, 17, "night_pillow_b"))):
        ob = pr.pillow(f"night_pillow{k}", seed=seed, t=0.150 - 0.015 * k)
        ob.data.materials[0] = M[m]
        sub = _plain(ob, f"night_pillow{k}_", None, levels=1)
        bpy.data.objects.remove(ob)
        sub.name = f"night_pillow{k}"
        p = _points(sub)
        ax, ay = p[:, 0] - (0.035 if k == 0 else -0.06), p[:, 1] + 0.01
        r, a = np.hypot(ax, ay * 1.25), np.arctan2(ay, ax)
        up = _s((p[:, 2] + 0.005) / 0.03)
        dent = (0.052 if k == 0 else 0.026) * np.exp(-(r / 0.125) ** 2)
        crease = 0.0075 * (0.5 + 0.5 * np.cos(a * 11 + 3.0 * noise(a * 1.4 + 9, k, 321))) ** 3 * np.exp(-((r - 0.185) / 0.075) ** 2)
        p[:, 2] += up * (crease - dent + 0.006 * fractal(p[:, 0] / 0.09, p[:, 1] / 0.09, 322 + k, 2))
        _move(sub, p)
        rot = Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(tilt), 4, "X")
        low = min((rot @ v.co).z for v in sub.data.vertices)
        sub.matrix_world = Matrix.Translation((cx, cy, pr._top_of(bed, cx, cy - 0.10) - 0.016 - low)) @ rot
        out.append(sub)
    return out


def jumper():
    """A thick jumper thrown over the chair's back, one shoulder lower, its sleeves hanging."""
    ch, rail = bpy.data.objects["chair"], bpy.data.objects["chair_toprail"]
    bpy.context.view_layer.update()
    mw = ch.matrix_world.copy()
    at = mw.inverted() @ (rail.matrix_world @ Vector((0, 0, 0)))
    skew = Matrix.Rotation(math.radians(-4.0), 4, "Y")

    def drape(u, v):
        q = pr._jacket_drape(u * 0.94, v * (0.90 + 0.10 * math.cos(u * 9.0 + 1.0)), at.y, at.z)
        c = Vector((0.0, at.y, at.z))
        q = skew @ (q - c) + c
        q.x += 0.022
        q.y -= 0.006 * math.sin(q.x * 38.0 + v * 9.0) * min(1.0, abs(v) / 0.12)
        return tuple(mw @ q)
    keep, M["jacket"] = M.get("jacket"), M["night_jumper"]
    before = set(bpy.data.objects)
    ob = pr.cloth_sheet("night_jumper", lambda u, v: abs(u) <= 0.24 and -0.50 <= v <= 0.46, (-0.8, 0.8), (-0.54, 0.54), 0.018, drape, M["night_jumper"])
    pr.soften(ob, 0.007, 1.0, 1)
    tilt = mw @ Matrix.Translation((0.022, at.y, at.z)) @ skew @ Matrix.Translation((0.0, -at.y, -at.z))
    for s in (-1, 1):
        pr._sleeve(f"night_sleeve{s}", s, tilt, at.y, at.z)
    if keep is not None:
        M["jacket"] = keep
    return list(set(bpy.data.objects) - before)


def dust():
    """A film over the desk's top that only adds light and takes none: girl_room lets the moon light it, not the lamp."""
    d = st.DESK
    x0, x1, y0, y1, px = d["x0"] + 0.004, d["x1"] - 0.004, d["y0"] + 0.004, d["y1"] - 0.004, 0.0008
    nx, ny = int((x1 - x0) / px), int((y1 - y0) / px)
    x = (x0 + (np.arange(nx, dtype=np.float32) + 0.5) * px)[None, :].repeat(ny, 0)
    y = (y0 + (np.arange(ny, dtype=np.float32) + 0.5) * px)[:, None].repeat(nx, 1)
    rng = np.random.default_rng(6)
    v = 0.44 + 0.26 * fractal(x / 0.09, y / 0.09, 331, 4, 0.62) + 0.10 * fractal(x / 0.012, y / 0.012, 332, 2)
    mote = (rng.random((ny, nx)) > 0.9945).astype(np.float32) * rng.random((ny, nx)).astype(np.float32)
    v = v + 0.9 * np.maximum(mote, 0.7 * np.roll(mote, 1, 1))
    # drawn through once by the side of a hand, and the clean ring where something round stood
    q = np.abs((y - 3.16) - 0.10 * np.sin((x - 0.62) * 4.6)) + 0.010 * noise(x / 0.02, y / 0.05, 333)
    v = v * (1 - 0.72 * _s((0.034 - q) / 0.016) * _s((x - 0.50) / 0.05) * _s((0.98 - x) / 0.10))
    v = v * (1 - 0.65 * np.exp(-((np.hypot(x - 0.42, y - 3.24) - 0.036) / 0.0035) ** 2))
    m = bpy.data.materials.new("desk dust")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    t, tr, df, add = (nt.nodes.new(k) for k in ("ShaderNodeTexImage", "ShaderNodeBsdfTransparent", "ShaderNodeBsdfDiffuse", "ShaderNodeAddShader"))
    t.image, t.extension = image("desk_dust", (np.clip(v, 0, 1)[..., None] * np.array((0.200, 0.195, 0.190), np.float32)).astype(np.float32)), "EXTEND"
    nt.links.new(mt._uv(nt), t.inputs["Vector"])
    nt.links.new(t.outputs["Color"], df.inputs["Color"])
    nt.links.new(tr.outputs[0], add.inputs[0])
    nt.links.new(df.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    me = bpy.data.meshes.new("night_dust")
    z = d["top"] + 0.0006
    me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
    lay = me.uv_layers.new(name="UVMap")
    for lo, c in zip(me.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lay.data[lo.index].uv = c
    me.materials.append(m)
    ob = bpy.data.objects.new("night_dust", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.visible_shadow = ob.visible_diffuse = False
    return ob


def far_lights():
    """A few lamps left on, kilometres off."""
    m = bpy.data.materials.new("far lamp")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Strength"].default_value = 30.0
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    out = []
    # x, z on a plane 33 m out, along the foot of the hills as the wide camera sees them
    for i, (x, z, r) in enumerate(((-2.9, 1.30, 0.050), (-1.55, 1.46, 0.034), (-1.20, 1.40, 0.046), (0.72, 1.62, 0.030), (1.75, 1.34, 0.056), (3.60, 1.44, 0.036), (4.05, 1.50, 0.028))):
        o = st.sk.sphere(f"night_far{i}", r, (x, 33.0, z), m, segs=12)
        o.visible_diffuse = o.visible_shadow = o.visible_glossy = False
        out.append(o)
    return out


# ---------------------------------------------------------------- materials
def worn_patchwork():
    """The cover of the room in the dyes and the squares of phone_quilt, a little paler: it is seen from three metres."""
    names = ("CORAL", "TEAL", "YELLOW", "BLUE", "ROSE", "WHITE")
    before = {k: getattr(gc, k) for k in names}
    try:
        for k, c, f in zip(names, (gq.WINE, gq.TEAL, gq.OCHRE, gq.BLUE, gq.ROSE, gq.OAT), (1.7, 1.9, 1.35, 2.0, 1.35, 1.25)):
            setattr(gc, k, tuple(f * v for v in c))
        return gc.patchwork("night_cover", box=gq.BOX)
    finally:
        for k, c in before.items():
            setattr(gc, k, c)


def materials():
    v2.view("night", sky=((0.060, 0.125, 0.270), (0.050, 0.108, 0.255), (0.036, 0.082, 0.215), (0.024, 0.058, 0.165), (0.013, 0.033, 0.110)), cloud=(0.075, 0.125, 0.240),
            far=(0.017, 0.034, 0.078), near=(0.009, 0.018, 0.042), trees=(0.004, 0.008, 0.016), mist=(0.016, 0.030, 0.058), ground=(0.006, 0.011, 0.020), shrubs=(0.003, 0.005, 0.009))
    mt.knit("night_throw", (0.215, 0.150, 0.095), uv=True)
    mt.knit("night_jumper", (0.255, 0.205, 0.135), col_w=0.0085, row_h=0.0068, uv=True)
    mt.fabric("night_pillow_a", (0.300, 0.105, 0.112), rough=0.85, pitch=0.0005, bump=0.05, sheen=0.25, slub=0.12, cvar=0.18)
    mt.fabric("night_pillow_b", (0.052, 0.105, 0.240), rough=0.85, pitch=0.0005, bump=0.05, sheen=0.25, slub=0.12, cvar=0.18)


def build():
    """Over the finished room. Returns (the night's own things, what they stand in for, the far lights)."""
    materials()
    bed = cover()
    things = [bed, *pillows(bed), *jumper(), dust()]          # without `throw`: gathered this tightly its knit stood up in spikes
    far = far_lights()
    gone = [o for o in bpy.data.objects if o.name in HIDDEN or o.name.startswith("fairy")]
    return things + far, gone, far
