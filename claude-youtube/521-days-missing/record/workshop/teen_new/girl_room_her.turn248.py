"""girl_room with her in it, for the lines that speak of her: goodnight and doorway_night, each with a state _off (the same render, her phone
dark). The evening she writes to her mother: she sits on the edge of her bed, on the quilt, her back to us, the phone in both hands over her lap.

The figure is cast_link's ("teen", "sit_bed"), never re-posed, seen from behind only (checked in build()). (Until 23 Dec she was the cellar's
("teen", "sit_floor") set on the bed: knees drawn up, head deep over a phone between them. On a bed, from behind, that read as a broken figure.) No ray that a pane or a lamp's
paint throws back finds her, so the night window shows no face. Nothing here is a record of what anyone wore or where anyone sat.

girl_room builds this over its own night (girl_room_night.py) when one of the four cameras is asked for, and shows it for them alone:

  the quilt   night_cover once more, pressed down where she sits and under her thighs at the bed's edge, pushed up into folds round her
  her lamp    what the desk lamp throws on her, the quilt and the pillows (its cone ends on the desk)
  her phone   its light in a light group of its own: over her hands and lap, the edge of her hair and sleeves, the quilt beside her
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import girl_room_night as gn
import girl_room_set as st
from girl_room_quilt import _s, fractal, noise

# where she sits: on the bed's left edge (the desk's side), her feet down before it; how far along the bed, and how she is turned (270: square
# to the desk wall; a little less, and both cameras at the door stay well behind her)
PLACE = {"goodnight": dict(y=2.15, turn=248.0), "doorway_night": dict(y=2.15, turn=248.0)}
EDGE = st.MATTRESS["x0"] - 0.012                                   # the quilt's face on that side: the front of her seat ends here
SINK = 0.040                                                       # how far the bed gives under her
# a view whose phone is not where her pose has it (none now): the middle of its display and the way it faces, in her own frame (she faces -Y)
PHONE = {}
# the same clothes as in the cellar in other colours (the yarn's; seventeen months lie between the two)
CLOTHES = {"top": "#e6cb94", "trousers": "#6d4a80", "shoes": "#e6ddcd"}
G = {}


# ---------------------------------------------------------------- her
def place(view, top):
    """`top`: the quilt's height where she sits."""
    import cast_link
    sheet = cast_link._sheet()
    spec = sheet.SPEC["teen"]
    keep = spec["color"]
    spec["color"] = dict(keep, **CLOTHES)
    try:
        p = PLACE[view]
        who = cast_link.place("teen", "sit_bed", loc=(0.0, 0.0, 0.0), turn_deg=p["turn"])
        lo, hi = who.furniture["prop_teen_seat"]                   # the seat her clothes were draped on, in her own frame (she faces -Y)
        f = who.front()
        seat = top - SINK
        move = Matrix.Translation((EDGE + f.x * lo[1], p["y"], seat - hi[2]))      # its front edge on the bed's, its top on the quilt
        for o in who.objects:
            if o.parent is None:
                o.matrix_world = move @ o.matrix_world
        bpy.context.view_layer.update()
        G["at"] = Vector((EDGE + f.x * lo[1], p["y"], seat))       # under her, at the height she sits at
        print(f"HER seat {hi[2]:.3f} m over her soles, its front {-lo[1]:.3f} m before her; she sits at {tuple(round(v, 3) for v in G['at'])}, her soles {seat - hi[2]:.3f} m over the floor", flush=True)
    finally:
        spec["color"] = keep
    G["held"] = who.screen_world()[0]                              # where the pose holds it: her hands
    if view in PHONE:
        take_out(who, p["turn"], *PHONE[view])
    for o in who.objects:
        o.visible_glossy = False                                   # no pane, no paint, no glass gives her back
        if any(w in o.name.lower() for w in ("teeth", "eye", "lash", "brow")):
            o.hide_render = True                                   # (nothing of a face is even loaded)
            o["never"] = True
    return who


def take_out(who, turn, at, face):
    """Her phone moved: its display's middle at `at`, turned to `face`, upright (both in her own frame)."""
    r = Matrix.Rotation(math.radians(turn), 3, "Z")
    ph = who.phones[0]
    n, f = (r @ Vector(face)).normalized(), r @ Vector((0.0, -1.0, 0.0))
    up = (f - n * f.dot(n)).normalized()
    m = Matrix((up.cross(n).normalized(), n, up)).transposed().to_4x4()
    m.translation = G["at"] + r @ Vector(at) - n * (min(ph.dimensions) / 2)
    mid, size = sum((Vector(v) for v in ph.bound_box), Vector()) / 8, ph.matrix_world.to_scale()
    ph.matrix_world = m @ Matrix.Diagonal((*size, 1.0)) @ Matrix.Translation(-mid)
    bpy.context.view_layer.update()


def points(objects):
    """World points of these objects as they are posed."""
    bpy.context.view_layer.update()
    dg, out = bpy.context.evaluated_depsgraph_get(), []
    for o in objects:
        e = o.evaluated_get(dg)
        n = len(e.data.vertices) if o.type == "MESH" else len(e.data.points)
        p = np.empty(n * 3, np.float32)
        e.data.attributes["position"].data.foreach_get("vector", p)
        m = np.array(e.matrix_world)
        out.append(p.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])
    return np.concatenate(out)


# ---------------------------------------------------------------- the quilt round her
CELL, X0, Y0, NX, NY = 0.01, 1.40, 1.15, 176, 246


def _bin(p, f, start):
    a = np.full((NY, NX), start, np.float32)
    i, j = ((p[:, 1] - Y0) / CELL).astype(int), ((p[:, 0] - X0) / CELL).astype(int)
    k = (i >= 0) & (i < NY) & (j >= 0) & (j < NX)
    f.at(a, (i[k], j[k]), p[k, 2])
    return a


def _reach(a, r, weight, start):
    """The highest of what every cell within r (m) gives on by its distance: a soft widening."""
    n, out = int(r / CELL), np.full_like(a, start)
    q = np.pad(a, n, constant_values=start)
    for di in range(-n, n + 1):
        for dj in range(-n, n + 1):
            d = math.hypot(di, dj) * CELL
            if d <= r:
                out = np.maximum(out, weight(q[n + di:n + di + NY, n + dj:n + dj + NX], d))
    return out


def _blur(a, s):
    n = int(3 * s) + 1
    k = np.exp(-0.5 * (np.arange(-n, n + 1) / s) ** 2)
    k /= k.sum()
    q = np.pad(a, n, mode="edge")
    q = np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), 0, q)
    return np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), 1, q).astype(np.float32)


def _at(a, x, y):
    u, v = np.clip((x - X0) / CELL - 0.5, 0, NX - 1.001), np.clip((y - Y0) / CELL - 0.5, 0, NY - 1.001)
    j, i = u.astype(int), v.astype(int)
    fu, fv = u - j, v - i
    return (a[i, j] * (1 - fu) + a[i, j + 1] * fu) * (1 - fv) + (a[i + 1, j] * (1 - fu) + a[i + 1, j + 1] * fu) * fv


def nest(who, src):
    """The quilt with her on it: a copy of `src` pressed down under her seat and thighs, drawn into folds about her. (Her shins and feet hang before
    the bed: they press nothing, and nothing is heaped over them.)"""
    ob = gn._plain(src, "her_cover", None, levels=1)
    p = gn._points(ob)
    m = np.array(ob.matrix_world)
    w = p @ m[:3, :3].T + m[:3, 3]
    x, y, z = w[:, 0].copy(), w[:, 1].copy(), w[:, 2].copy()
    top = _s((z - 0.52) / 0.07)
    high = _bin(w[z > 0.45], np.maximum, -1.0)
    for _ in range(4):                                             # (cells no point of the quilt falls in)
        near = _reach(high, 0.015, lambda a, d: a, -1.0)
        high = np.where(high < 0, near, high)
    high = np.where(high < 0, 0.60, high)
    f = who.front()
    at = G["at"]
    hers = points([o for o in who.objects if o.type == "MESH" and any(k in o.name for k in ("trousers", "hoodie", "shoes"))])
    ahead = (hers[:, 0] - at.x) * f.x + (hers[:, 1] - at.y) * f.y
    # under her: down to her underside, and the bed gives round it
    under = _bin(hers[hers[:, 2] > at.z - 0.05], np.minimum, 9.0)
    under = -_reach(-under, 0.015, lambda a, d: a, -9.0)
    deep = np.clip(high - (under - 0.004), 0.0, 0.12)
    deep = np.maximum(deep, _reach(deep, 0.16, lambda a, d: a * math.exp(-(d / 0.075) ** 2), 0.0))
    # over her feet: a heap that takes their shape and dies away round them
    foot = hers[:0]
    over = _bin(foot, np.maximum, -1.0)
    heap = _reach(over, 0.17, lambda a, d: np.where(a > 0, a + 0.014 - 0.75 * max(0.0, d - 0.02) - 1.4 * max(0.0, d - 0.09), -1.0), -1.0)
    flat = high - deep
    full = np.maximum(flat, heap)
    full = np.maximum(_blur(full, 1.8), np.where(over > 0, over + 0.008, -1.0))
    full = np.maximum(_blur(full, 0.8), np.where(over > 0, over + 0.006, -1.0))
    seat = _reach(np.where(deep > 0.012, 1.0, 0.0).astype(np.float32), 0.02, lambda a, d: a, 0.0)
    full = np.where(seat > 0.5, np.minimum(full, np.where(over > 0, 9.0, high - deep)), full)
    here = _reach(np.where((deep > 0.003) | (heap > flat + 0.002), 1.0, 0.0).astype(np.float32), 0.05, lambda a, d: a, 0.0)
    move = _at((full - high) * _blur(here, 3.0), x, y)
    # folds that run out from under her, and small ones over her feet
    ang, r = np.arctan2(y - at.y, x - at.x), np.hypot(x - at.x, y - at.y)
    fold = (0.5 + 0.5 * np.cos(ang * 8.0 + 3.2 * noise(ang * 1.15 + 7.0, 3.0 * r, 341))) ** 2.2
    ring = np.exp(-((r - 0.30) / 0.085) ** 2)
    onfoot = _s(_at(_blur(np.maximum(full - flat, 0.0), 1.0), x, y) / 0.03)
    dry = 1.0 - _s(_at(seat, x, y))
    z += (move + (0.026 * fold * ring * (1 - onfoot) + 0.011 * fractal(x / 0.055, y / 0.055, 342, 3) * onfoot) * dry) * top
    n = np.linalg.inv(m)
    w = np.stack([x, y, z], 1)
    gn._move(ob, w @ n[:3, :3].T + n[:3, 3])
    return ob


# ---------------------------------------------------------------- light
def _lamp(name, kind, loc, watts, on=None, aim=None, **kw):
    li = bpy.data.lights.new(name, kind)
    li.color, li.energy = (1.0, 1.0, 1.0), watts
    for k, v in kw.items():
        setattr(li, k, v)
    ob = bpy.data.objects.new(name, li)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.visible_camera = ob.visible_glossy = False
    if aim is not None:
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = Vector(aim).normalized().to_track_quat("-Z", "Y")
    if on is not None:
        c = bpy.data.collections.new(name + " on")
        for o in on:
            c.objects.link(o)
        ob.light_linking.receiver_collection = c
    return ob


def shade(who):
    """Her head, neck and body in the colour of her hair, without a shine; only her hands and forearms keep their skin. What shows between two
    locks of hair is then more hair, not a cheek or a neck."""
    b = next(o for o in who.objects if "body" in o.name.lower())
    arm = np.array([any(k in g.name for k in ("lowerarm", "hand", "pinky", "ring", "middle", "index", "thumb", "wrist")) for g in b.vertex_groups])
    n = len(b.data.vertices)
    keep = np.zeros(n, bool)
    for v in b.data.vertices:
        if v.groups:
            keep[v.index] = sum(g.weight for g in v.groups if arm[g.group]) > 0.5
    start, loops = np.empty(len(b.data.polygons), np.int32), np.empty(len(b.data.loops), np.int32)
    b.data.polygons.foreach_get("loop_start", start)
    b.data.loops.foreach_get("vertex_index", loops)
    was = np.empty(len(start), np.int32)
    b.data.polygons.foreach_get("material_index", was)
    m = bpy.data.materials.new("more hair")
    m.use_nodes = True
    k = m.node_tree.nodes["Principled BSDF"].inputs
    k["Base Color"].default_value, k["Roughness"].default_value, k["Specular IOR Level"].default_value = (0.018, 0.010, 0.007, 1.0), 1.0, 0.0
    b.data.materials.append(m)
    b.data.polygons.foreach_set("material_index", np.where(keep[loops[start]], was, len(b.data.materials) - 1).astype(np.int32))
    b.data.update()
    print(f"HER {int(keep.sum())} of {n} points of her skin are hands and forearms, the rest is as dark as her hair", flush=True)


def apart(who, lamps):
    """These lamps pass her hair by. It lies over the hood like over a shelf: light from in front and above draws a pale band across it there,
    and the long hair then reads as a short cut over a collar. `her` and `phone` light it instead."""
    for la in lamps:
        c = la.light_linking.receiver_collection
        if c is None:
            c = bpy.data.collections.new(la.name + " but her hair")
            la.light_linking.receiver_collection = c
        for o in (o for o in who.objects if o.type == "CURVES" or "scalp" in o.name):
            if o.name not in c.objects:
                c.objects.link(o)
            c.collection_objects[list(c.objects).index(o)].light_linking.link_state = "EXCLUDE"


def lights(who, quilt, pillows):
    """Two light groups: `her`, what the desk lamp gives her side of the room, and `phone`."""
    skin = [o for o in who.objects if "body" in o.name.lower()]
    hair = [o for o in who.objects if o.type == "CURVES" or "scalp" in o.name]
    top = [o for o in who.objects if "hoodie" in o.name]
    legs = [o for o in who.objects if "trousers" in o.name]
    phone = list(who.phones)
    cloth = [quilt, *pillows]
    mouth = st.LAMP_HEAD + Vector((0.06, -0.03, -0.02))            # the light leaves the shade's mouth toward the bed
    lamp = [_lamp("her_lamp", "POINT", mouth, 60.0, on=hair + top + legs + cloth + phone, shadow_soft_size=0.055),
            # the same lamp off the violet wall beside it: broad, from her left and a little behind her
            _lamp("her_wall", "AREA", (0.30, 1.75, 1.55), 14.0, on=hair + top + legs, aim=(1.85, 0.55, -0.45), shape="DISK", size=0.9)]
    c, n, (w, l) = who.screen_world()
    h = G["held"]                                                  # the helpers below stand about her hands, wherever the phone is
    f = who.front()
    right, up = Vector((f.y, -f.x, 0.0)), Vector((0, 0, 1))
    e = bpy.data.materials.new("her screen")                       # the display itself: seen, if at all, as a thin bright edge
    e.use_nodes = True
    nt = e.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 2.0
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    me = bpy.data.meshes.new("her_screen")
    ph = who.phones[0]
    axes = [(ph.matrix_world.to_3x3() @ Vector(a)).normalized() for a in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
    axes = [a for a in axes if abs(a.dot(n)) < 0.5]
    size = [(ph.matrix_world.to_3x3() @ Vector(a)).length * d for a, d in zip(((1, 0, 0), (0, 1, 0), (0, 0, 1)), [max(b[i] for b in ph.bound_box) - min(b[i] for b in ph.bound_box) for i in range(3)])]
    long = (ph.matrix_world.to_3x3() @ Vector([1.0 if i == int(np.argmax(size)) else 0.0 for i in range(3)])).normalized()
    short = long.cross(n).normalized()
    q = [c + n * 0.0012 + short * (s * w * 0.46) + long * (t * l * 0.47) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    me.from_pydata([tuple(v) for v in q], [], [(0, 1, 2, 3)])
    me.materials.append(e)
    face = bpy.data.objects.new("her_screen", me)
    bpy.context.scene.collection.objects.link(face)
    face.visible_diffuse = face.visible_glossy = face.visible_shadow = False
    glow = [face, _lamp("her_phone", "AREA", c + n * 0.004, 2.2, aim=n, shape="RECTANGLE", size=w, size_y=l)]
    # where the same light leaves her: past her knees on the quilt, along her sleeves, her hair and her knee. None of these lights her
    # skin: a lit ear or cheek would be the one feature in the picture
    # (on the bed's edge the quilt lies beside and behind her: a little of the light reaches it by her hip, none of it the pillows)
    for nm, on, ahead, side, high, watts, soft in (("quilt_side", cloth, 0.05, 0.25, -0.12, 0.9, 0.05), ("knees", legs, 0.16, 0.0, 0.14, 7.0, 0.05),
                                                   ("chest", top, 0.12, 0.0, 0.08, 6.0, 0.05), ("sleeve", top, 0.12, 0.44, 0.10, 11.0, 0.05), ("sleeve_far", top, 0.24, -0.42, 0.10, 8.0, 0.05),
                                                   ("hair", hair, 0.30, 0.27, 0.24, 14.0, 0.07), ("hair_far", hair, 0.30, -0.27, 0.22, 10.0, 0.07)):
        glow.append(_lamp("her_glow_" + nm, "POINT", h + f * ahead + right * side + up * high, watts, on=on, shadow_soft_size=soft))
    G["screen"] = c
    return dict(her=lamp, phone=glow), skin


def build(view, cameras, night):
    """`view`: goodnight or doorway_night; `cameras`: girl_room's; `night`: what girl_room_night built. Returns (her things, their light groups)."""
    import cast_link
    src = bpy.data.objects["night_cover"]
    q = points([src])
    x, y = EDGE + 0.22, PLACE[view]["y"]
    near = (np.hypot(q[:, 0] - x, q[:, 1] - y) < 0.15) & (q[:, 2] > 0.55)
    who = place(view, float(np.median(q[near, 2])))
    x, y, z = G["at"]
    off = cast_link.check_teen(who, cameras[view]["loc"])
    if off < 130:
        raise ValueError(f"the camera is only {off:.0f} degrees off her front")
    quilt = nest(who, src)
    pillows = [o for o in night if o.name.startswith("night_pillow")]
    layers, _ = lights(who, quilt, pillows)
    G.update(who=who, quilt=quilt)
    print(f"GIRLROOM she sits at ({x:.2f}, {y:.2f}, {z:.3f}), the camera {off:.0f} degrees off her front", flush=True)
    return [quilt, *who.objects], layers
