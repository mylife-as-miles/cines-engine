"""basement_room, cameras share and share_off (06.04, "The person sending them was the girl in the stories."): the cellar by night, close, over
her right shoulder from behind and above. Her hair and shoulder lie dark and soft in front; in her hand the phone, its face turned to us: a plain
pale page of grey lines with one black bar where a name would stand. Nothing on it can be read; it is drawn here and copies no paper and no
screen. The page is the only light but for the trace of night from the window. share_off: the same render, the page dark.

The figure is not touched. Only the phone, a thing of its own, is taken a hand's breadth further out, so that her fingers hold its lower end and
its face is free. No camera here sees a point of a face (checked in build(), by casting rays from it)."""
import math
import os

import bpy  # first
import numpy as np
from mathutils import Matrix, Vector

import girl_room_her as gh
import light_layers as ll
import room_layers as rl

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = rl.mark(HERE, ("basement_room.py", "basement_room_set.py", "basement_room_mats.py", "basement_room_share.py", "room_layers.py"))
# in her own frame (she faces -Y): the display's middle, the way it faces; the camera and what it looks at
PHONE, FACE = Vector((0.005, -0.305, 0.478)), Vector((-0.06, 0.74, 0.67))
EYE, AIM, LENS, FSTOP = Vector((-0.155, 0.330, 0.985)), Vector((0.012, -0.262, 0.497)), 50, 3.2
EXPOSURE = -0.5
PAPER = (0.90, 0.965, 1.0)                                         # the page's light: a cool paper white
MIX = {"frame": 0.55, "night": 3.0, "pane": (0.40, 0.95, 2.2), "page": 1.05, "spill": tuple(3.0 * c for c in PAPER), "edge": tuple(2.4 * c for c in PAPER)}
IN_ORANGE = {k: tuple(g * c for c in (1.0, 0.215, 0.017)) for k, g in (("page", 0.72), ("spill", 5.0), ("edge", 4.5))}         # the signal: her page still, its light the film's
G = {}


def world(turn, p):
    return Matrix.Rotation(math.radians(turn), 3, "Z") @ Vector(p)


def camera(turn):
    return dict(loc=tuple(world(turn, EYE)), aim=tuple(world(turn, AIM)), lens=LENS, focus="focus_page", fstop=FSTOP, exposure=EXPOSURE)


def page_image():
    """The page: a heading of two heavy lines, a black bar in it, a thin rule, and lines of grey. No letter, no mark, no picture of anybody."""
    w, h = 540, 1110
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.full((h, w), 0.915, np.float32)
    a -= 0.030 * (y / h)

    def bar(x0, x1, yc, half, tone, soft=1.2):
        r = half
        qx, qy = np.maximum(np.maximum(x0 + r - x, x - (x1 - r)), 0.0), np.abs(y - yc)
        d = np.hypot(qx, np.maximum(qy - 0.0, 0.0)) - r
        k = np.clip(0.5 - d / soft, 0, 1)
        a[:] = a * (1 - k) + tone * k
    r = np.random.RandomState(4)
    left, right = 54, w - 54
    bar(left, right - 26, 128, 17, 0.300)
    bar(left, left + 128, 184, 17, 0.300)
    black = (left + 150, right - 60, 184, 25)
    bar(left, left + 96, 240, 17, 0.300)
    bar(left, left + 190, 300, 6, 0.640)
    k = 352
    para = 0
    while k < h - 60:
        n = 5 if para % 2 == 0 else 4
        for i in range(n):
            if k > h - 60:
                break
            end = right - (r.uniform(120, 260) if i == n - 1 else r.uniform(0, 34))
            bar(left, end, k, 7.5, 0.660 + r.uniform(-0.02, 0.02))
            k += 35
        k += 24
        para += 1
    x0, x1, yc, hh = black
    m = np.clip(0.5 - np.maximum(np.maximum(x0 - x, x - x1), np.abs(y - yc) - hh) / 1.2, 0, 1)
    a = a * (1 - m) + 0.008 * m
    img = bpy.data.images.new("share page", w, h, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = (a[::-1, :, None] ** 2.0)
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img


def page(c, rt, up, n, w, l):
    m = bpy.data.materials.new("share page")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    t, e, uv = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeUVMap")
    t.image, t.extension, t.interpolation = page_image(), "EXTEND", "Cubic"
    nt.links.new(uv.outputs[0], t.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
    mul.inputs[0].default_value = 1.0
    nt.links.new(t.outputs["Color"], mul.inputs[6])
    mul.inputs[7].default_value = (*PAPER, 1.0)
    nt.links.new(mul.outputs[2], e.inputs["Color"])
    e.inputs["Strength"].default_value = 1.6
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    me = bpy.data.meshes.new("share_page")
    q = [c + n * 0.0009 + rt * (i * w * 0.462) + up * (j * l * 0.475) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    me.from_pydata([tuple(v) for v in q], [], [(0, 1, 2, 3)])
    lay = me.uv_layers.new(name="UVMap")
    for lo, uvc in zip(me.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lay.data[lo.index].uv = uvc
    me.materials.append(m)
    o = bpy.data.objects.new("share_page", me)
    bpy.context.scene.collection.objects.link(o)
    o.visible_diffuse = o.visible_shadow = o.visible_glossy = False
    return o


def build(who, turn, light, linked, aim):
    """The phone taken further out, its page, and the page's light. `light`, `linked`, `aim` are basement_room's helpers."""
    ph = who.phones[0]
    G["phone"], G["was"] = ph, ph.matrix_world.copy()
    n = world(turn, FACE).normalized()
    c, f = world(turn, PHONE), world(turn, (0.0, -1.0, 0.0))
    up = (f - n * f.dot(n)).normalized()
    rt = up.cross(n).normalized()
    mid = sum((Vector(v) for v in ph.bound_box), Vector()) / 8
    size = ph.matrix_world.to_scale()
    m = Matrix((rt, n, up)).transposed().to_4x4()
    dims = sorted(ph.dimensions)
    m.translation = c - n * (dims[0] / 2)
    G["now"] = m @ Matrix.Diagonal((*size, 1.0)) @ Matrix.Translation(-mid)
    w, l = dims[1], dims[2]
    G["page"] = page(c, rt, up, n, w, l)
    # the display as a lamp; what of it goes on past her: the knee, the slab, the wall before her; and its edge on her hair and sleeve
    a = light("share_page_light", "AREA", c + n * 0.006, (1, 1, 1), shape="RECTANGLE", size=w * 0.9, size_y=l * 0.9)
    aim(a, n)
    a["watts"] = 0.55
    G["spill"] = [a]
    right = world(turn, (-1.0, 0.0, 0.0))
    rest = [o for o in bpy.data.objects if o.type == "MESH" and o not in who.objects and o.name != "share_page"]
    legs = [o for o in who.objects if "trousers" in o.name or "shoes" in o.name]
    for nm, at, watts, on, soft in (("knees", c + n * 0.10 + up * 0.05, 0.60, legs, 0.04), ("room", c + f * 0.16 + Vector((0, 0, 0.10)), 5.0, rest, 0.06)):
        q = light("share_" + nm, "POINT", at, (1, 1, 1), shadow_soft_size=soft)
        q["watts"] = watts
        linked(q, "receiver", q.name + " on", on)
        G["spill"].append(q)
    G["edge"] = []
    hair = [o for o in who.objects if o.type == "CURVES" or "scalp" in o.name]
    top = [o for o in who.objects if "hoodie" in o.name]
    for nm, at, watts, on in (("hair", c + n * 0.02 + right * 0.16 + Vector((0, 0, 0.16)), 1.6, hair), ("sleeve", c + right * 0.20 + Vector((0, 0, 0.10)), 1.8, top)):
        q = light("share_edge_" + nm, "POINT", at, (1, 1, 1), shadow_soft_size=0.05)
        q["watts"] = watts
        linked(q, "receiver", q.name + " on", on)
        G["edge"].append(q)
    for q in [*G["spill"], *G["edge"]]:
        q.visible_glossy = q.visible_volume_scatter = False
    gh.apart(who, [G["page"], a])                                  # straight before her hair, it drew pale limbs into it: `edge` lights it instead
    G["skin"] = hands_only(who, turn)
    faceless(who, world(turn, EYE))


def faceless(who, eye):
    """No point of the front of her head may have a free way to the lens."""
    dg = bpy.context.evaluated_depsgraph_get()
    body = next(o for o in who.objects if "body" in o.name.lower())
    e = body.evaluated_get(dg)
    p = np.empty(len(e.data.vertices) * 3, np.float32)
    e.data.attributes["position"].data.foreach_get("vector", p)
    m = np.array(e.matrix_world)
    p = p.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
    head = p[p[:, 2] > 0.52]
    f = np.array(who.front())
    mid = head.mean(0)
    front = head[(head - mid) @ f > 0.03]
    sc, seen = bpy.context.scene, 0
    for q in front[::max(1, len(front) // 200)]:
        q = Vector(q)
        d = (Vector(eye) - q)
        hit = sc.ray_cast(dg, q + d.normalized() * 0.004, d.normalized(), distance=d.length)
        seen += not hit[0]
    if seen > 2:                                                   # (hair is not in this test: it only hides more)
        raise ValueError(f"share: {seen} points of her face have a free way to the camera")
    print(f"BASEMENT share: {seen} of about 200 points of her face can be seen", flush=True)


def hands_only(who, turn):
    """Of her skin only the hands take light in this picture: everything above them is given a black that throws nothing back, so that what
    shows between two locks of hair is dark, not a face or a neck. Returns (the body, its face list as it was, and as it is here)."""
    b = next(o for o in who.objects if "body" in o.name.lower())
    masks = [m for m in b.modifiers if m.type == "MASK"]
    for m in masks:
        m.show_viewport = False
    bpy.context.view_layer.update()
    e = b.evaluated_get(bpy.context.evaluated_depsgraph_get())
    p = np.empty(len(e.data.vertices) * 3, np.float32)
    e.data.attributes["position"].data.foreach_get("vector", p)
    for m in masks:
        m.show_viewport = True
    if len(e.data.vertices) != len(b.data.vertices):
        raise ValueError("share: her body's points do not match its mesh")
    m = np.array(Matrix.Rotation(math.radians(-turn), 4, "Z") @ e.matrix_world)
    p = p.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
    hand = (p[:, 2] < 0.515) & (p[:, 1] < -0.03) & (np.abs(p[:, 0] - 0.06) < 0.24)
    n = len(b.data.polygons)
    start, was = np.empty(n, np.int32), np.empty(n, np.int32)
    b.data.polygons.foreach_get("loop_start", start)
    b.data.polygons.foreach_get("material_index", was)
    v = np.empty(len(b.data.loops), np.int32)
    b.data.loops.foreach_get("vertex_index", v)
    black = bpy.data.materials.new("share no light")
    black.use_nodes = True
    k = black.node_tree.nodes["Principled BSDF"].inputs
    k["Base Color"].default_value, k["Roughness"].default_value, k["Specular IOR Level"].default_value = (0, 0, 0, 1), 1.0, 0.0
    b.data.materials.append(black)
    now = np.where(hand[v[start]], was, len(b.data.materials) - 1).astype(np.int32)
    print(f"BASEMENT share: {int((now == was).sum())} of {n} faces of her skin take light (her hands)", flush=True)
    return b, was, now


def show(on):
    if not G:
        return
    b, was, now = G["skin"]
    b.data.polygons.foreach_set("material_index", now if on else was)
    b.data.update()
    G["phone"].matrix_world = G["now"] if on else G["was"]
    G["page"].hide_render = not on
    for q in [*G["spill"], *G["edge"]]:
        q.data.energy = q["watts"] if on else 0.0
        q.hide_render = not on


def render(state, frame, night, pane, out, samples, res, exposure, noise_threshold=0.03):
    rl.groups(dict(frame=[frame], night=night, pane=[pane], page=[G["page"]], spill=G["spill"], edge=G["edge"]))
    lay = rl.layers("share", CODE, samples, res, exposure, noise_threshold, bounces=8)
    gains = {**MIX, **({} if state == "on" else IN_ORANGE if state == "signal" else dict.fromkeys(("page", "spill", "edge"), 0.0))}
    d = ll.view(rl.mix(lay, gains, air=((12, 0.05), (45, 0.05), (150, 0.05))), exposure)
    ll.write_png(out, d)
    rl.report(out, d, f" (page {state})")
    return d
