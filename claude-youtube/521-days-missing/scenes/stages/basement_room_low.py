"""phone_low and phone_low_lit (v2-05-02, "...gave her another phone."): the same phone on the same blanket, seen from low at
the blanket's corner, across the phone into the length of the cellar. The moon's shaft stands soft and far behind it.

What only this camera has (built when it is asked for, hidden from the others): the folded blanket once more, rumpled, with a
ridge under the phone's far end, so the phone leans a little and its glass can be seen from this low; its nap; the used glass
and the scratched frame; its lamps. One render gives both states: every lamp is in a light group, and the lit one lays the
screen's light over the same picture in the film's orange (after the view transform, as in basement_room_lit)."""
import math
import os
import time

import bpy  # first
import numpy as np
from mathutils import Matrix, Vector

import setkit as sk
import basement_room_lit as lit
import basement_room_mats as mt
import basement_room_set as st
import light_layers as ll
import room_layers as rl

LOC, AZ, PITCH, LENS = (-2.80, -1.62, 0.19), 38.0, -2.5, 35.0      # the eye; which way (from +Y toward +X), how far down
TILT, HEAD = 8.5, 11.0                                             # the phone leans toward the camera; it lies askew on the blanket
EXPOSURE = -0.5
COOL, DEEP, FILL = (0.56, 0.84, 0.95), (0.16, 0.42, 0.62), (0.78, 0.88, 0.86)
# light group -> gain, for the balance of the picture without another render
MIX = {"shaft": 2.2, "key": 4.0, "room": 1.4, "card": 0.28}
SIGNAL = {"screen": 0.85, "spill": 3.0}
CODE = rl.mark(os.path.dirname(os.path.abspath(__file__)), ("basement_room.py", "basement_room_set.py", "basement_room_mats.py", "basement_room_low.py", "basement_room_lit.py", "room_layers.py"))
OBJ, G = {}, {}


def _far():
    """The way from the camera to the phone over the floor, in the world and on the blanket's own plan."""
    at = st.blanket_world(*st.PHONE_LOCAL)
    f = Vector((at.x - LOC[0], at.y - LOC[1], 0.0)).normalized()
    a = -math.radians(st.BLANKET[2])
    return f, (f.x * math.cos(a) - f.y * math.sin(a), f.x * math.sin(a) + f.y * math.cos(a))


def camera():
    a, p = math.radians(AZ), math.radians(PITCH)
    f = Vector((math.sin(a) * math.cos(p), math.cos(a) * math.cos(p), math.sin(p)))
    return dict(loc=LOC, aim=tuple(Vector(LOC) + f), lens=LENS, focus="focus_low", fstop=3.2, exposure=EXPOSURE, low=True)


def focus_at():
    """The near third of the glass."""
    f, _ = _far()
    at = st.blanket_world(*st.PHONE_LOCAL, 0.102)
    return tuple(at - f * 0.022)


# ---------------------------------------------------------------- the rumpled blanket

RUMPLES = [((0.72, 0.03), (0.50, 0.13), 0.022, 0.0100), ((0.06, 0.00), (0.31, 0.10), 0.025, 0.0115), ((-0.01, 0.41), (0.27, 0.35), 0.027, 0.0110),
           ((0.70, 0.47), (0.53, 0.35), 0.025, 0.0120), ((0.18, 0.25), (0.335, 0.20), 0.015, 0.0050), ((0.62, 0.22), (0.50, 0.185), 0.014, 0.0055),
           ((0.40, -0.02), (0.38, 0.09), 0.017, 0.0070), ((0.22, 0.48), (0.36, 0.40), 0.020, 0.0080)]


def _smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _outline(x, y):
    """Metres outside the phone's footprint on the blanket's plan (0 on it)."""
    a = math.radians(HEAD)
    X, Y = x - st.PHONE_LOCAL[0], y - st.PHONE_LOCAL[1]
    u, v = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)
    return np.hypot(np.maximum(np.abs(u) - st.PHONE["w"] / 2, 0), np.maximum(np.abs(v) - st.PHONE["l"] / 2, 0))


def _slope(x, y):
    """The leaning plane the phone lies on, as height over the flat top of the stack."""
    fx, fy = _far()[1]
    return 0.0125 + math.tan(math.radians(TILT)) * ((x - st.PHONE_LOCAL[0]) * fx + (y - st.PHONE_LOCAL[1]) * fy)


def _lift(x, y):
    W = st._waves
    w = 0.0024 * (1 + W(x, y, 5, 0.19)) + 0.0011 * (1 + W(x, y, 6, 0.070)) + 0.0004 * (1 + W(x, y, 16, 0.028))
    wx, wy = x + 0.014 * W(x, y, 7, 0.18), y + 0.014 * W(x, y, 8, 0.18)
    for (ax, ay), (bx, by), hw, h in RUMPLES:
        dx, dy = bx - ax, by - ay
        t = np.clip(((wx - ax) * dx + (wy - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        q = ((wx - ax) * dy - (wy - ay) * dx) / math.hypot(dx, dy)
        d = np.hypot(wx - (ax + t * dx), wy - (ay + t * dy)) * np.where(q > 0, 1.45, 0.85)
        w = w + h * (1 - 0.90 * t ** 1.4) * np.exp(-(d / (hw * (1 + 0.5 * t))) ** 2)
    d, plane = _outline(x, y), _slope(x, y)
    prop = 0.030 * (1 - np.exp(-np.maximum(plane, 0.0) / 0.030)) * 1.25            # what holds the far end up, falling away behind it
    near = 1 - _smooth(d / 0.050)
    return near * (plane - 0.0008 * (1 - np.exp(-d / 0.006))) + (1 - near) * (w + (1 - _smooth(d / 0.125)) * prop)


def _cloth():
    """The blanket and its nap, made by basement_room_set with this lift."""
    kept = {k: st.OBJ.get(k) for k in ("blanket", "fibres")}
    lift, st._lift = st._lift, _lift
    try:
        ob = st.blanket()
        ob.name = "blanket_low"
        nap = st.fibres(st.blanket_world(*st.PHONE_LOCAL), half=(0.40, 0.30), n=230000, seed=5)
        nap.name = "wool_fibres_low"
    finally:
        st._lift = lift
        st.OBJ.update(kept)
    return ob, nap


# ---------------------------------------------------------------- the phone, used

def _marks_image():
    """What fingers left on the glass, as a picture over the display: red the light that comes through (0..1 of the lit
    screen's own strength), green how greasy."""
    w, h = 552, 1192
    x, y = np.meshgrid((np.arange(w) + 0.5) / w * 2 - 1, (np.arange(h) + 0.5) / h * 2 - 1)      # y up, as Blender stores it
    m = lit.marks(x, -y)
    r = np.random.RandomState(3)
    k = lambda s, seed: 0.5 + 0.5 * st._waves(x * 0.0345, y * 0.0745, seed, s)
    grease = np.clip(np.abs(m - 1.0) * 5.0, 0, 1) + 0.55 * np.clip(k(0.030, 40) * k(0.011, 41) * 1.7 - 0.35, 0, 1) + 0.10 * k(0.004, 42) + 0.04 * r.random_sample(x.shape)
    fall = np.clip((x * 0.78) ** 2 + (y * 0.74) ** 2, 0, 1.7)
    level = (0.80 - 0.17 * fall) * (1 + lit.WEAR * (m - 1))
    px = np.ones((h, w, 4), np.float32)
    px[..., 0], px[..., 1], px[..., 2] = -np.log(1 - np.clip(level, 0, 0.95)), np.clip(grease, 0, 1), 0
    img = bpy.data.images.new("phone marks", w, h, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(px.ravel())
    img.update()
    img.pack()
    return img


def _glass():
    m, nt, b = mt._new("phone screen low")
    o = mt._obj(nt)
    x, y, _ = mt._xyz(nt, o)
    hw, hl, r = 0.0345, 0.0745, 0.0068
    qx = mt._math(nt, "MAXIMUM", mt._math(nt, "SUBTRACT", mt._math(nt, "ABSOLUTE", x), hw - r), 0.0)
    qy = mt._math(nt, "MAXIMUM", mt._math(nt, "SUBTRACT", mt._math(nt, "ABSOLUTE", y), hl - r), 0.0)
    d = mt._math(nt, "SQRT", mt._add(nt, mt._math(nt, "MULTIPLY", qx, qx), mt._math(nt, "MULTIPLY", qy, qy)))
    inside = mt._maprange(nt, d, r - 0.0002, r + 0.0001, 1.0, 0.0)
    t = mt._n(nt, "ShaderNodeTexImage")
    t.image, t.interpolation, t.extension = _marks_image(), "Cubic", "EXTEND"
    uv = mt._comb(nt, mt._add(nt, mt._math(nt, "DIVIDE", x, 2 * hw), 0.5), mt._add(nt, mt._math(nt, "DIVIDE", y, 2 * hl), 0.5), 0.0)
    mt._link(nt, uv, t.inputs["Vector"])
    s = mt._n(nt, "ShaderNodeSeparateColor")
    mt._link(nt, t.outputs["Color"], s.inputs[0])
    b.inputs["Base Color"].default_value = (0.0045, 0.0048, 0.0055, 1)
    mt._link(nt, mt._maprange(nt, s.outputs[1], 0.0, 1.0, 0.055, 0.34), b.inputs["Roughness"])
    mt._spec(b, 0.45)
    b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    mt._link(nt, mt._mul(nt, s.outputs[0], inside, 2.0 ** -EXPOSURE), b.inputs["Emission Strength"])
    mt._link(nt, inside, b.inputs["Alpha"])
    m.cycles.emission_sampling = "NONE"                               # the lamp over the glass does the lighting
    return m


def _frame():
    """The phone's metal after a year in pockets: dull, rubbed bright along its edges, fine scratches every way."""
    m, nt, b = mt._new("phone body worn")
    o = mt._obj(nt)
    n = mt._noise(nt, o, 700.0, 3.0, 0.6)
    wear = mt._maprange(nt, mt._noise(nt, o, 55.0, 5.0, 0.65), 0.46, 0.66, 0.0, 1.0)
    lines = None
    for turn, seed in ((8.0, 1.0), (-24.0, 4.0), (61.0, 7.0)):          # hairlines: noise drawn out along one way
        mp = mt._n(nt, "ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(turn))
        mp.inputs["Scale"].default_value = (60.0, 2600.0, 900.0)
        mp.inputs["Location"].default_value = (seed, seed * 2, 0.0)
        mt._link(nt, o, mp.inputs["Vector"])
        k = mt._maprange(nt, mt._noise(nt, mp.outputs["Vector"], 1.0, 1.0, 0.4), 0.70, 0.76, 0.0, 1.0)
        lines = k if lines is None else mt._math(nt, "MAXIMUM", lines, k)
    lines = mt._math(nt, "MULTIPLY", lines, mt._maprange(nt, wear, 0.0, 1.0, 0.35, 1.0))
    col = mt._mix(nt, n, (0.070, 0.076, 0.080), (0.115, 0.122, 0.126))
    col = mt._mix(nt, mt._math(nt, "MULTIPLY", wear, 0.45), col, (0.21, 0.215, 0.21))
    mt._link(nt, mt._mix(nt, mt._math(nt, "MULTIPLY", lines, 0.75), col, (0.46, 0.46, 0.44)), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.75
    mt._link(nt, mt._math(nt, "ADD", mt._maprange(nt, n, 0.3, 0.7, 0.32, 0.46), mt._math(nt, "MULTIPLY", lines, 0.12)), b.inputs["Roughness"])
    return m


def _card(at):
    """What the leaning glass mirrors: the shaft's light standing in the dark, a soft cool column with a dim slope beside it."""
    m = bpy.data.materials.new("low glass card")
    m.use_nodes = True
    nt = m.node_tree
    for n in [n for n in nt.nodes if n.type != "OUTPUT_MATERIAL"]:
        nt.nodes.remove(n)
    x, y, _ = mt._xyz(nt, mt._n(nt, "ShaderNodeTexCoord").outputs["Object"])
    lean = mt._math(nt, "SUBTRACT", x, mt._math(nt, "MULTIPLY", y, 0.35))
    col = mt._maprange(nt, mt._math(nt, "ABSOLUTE", mt._math(nt, "SUBTRACT", lean, 0.10)), 0.05, 0.34, 1.0, 0.0, smooth=True)
    up = mt._maprange(nt, y, -0.45, 0.35, 0.25, 1.0, smooth=True)
    em = mt._n(nt, "ShaderNodeEmission")
    em.inputs["Color"].default_value = (*COOL, 1.0)
    mt._link(nt, mt._add(nt, mt._mul(nt, col, up, 2.4), 0.16), em.inputs["Strength"])
    mt._link(nt, em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    f, _ = _far()
    e = math.atan2(LOC[2] - at.z, math.hypot(at.x - LOC[0], at.y - LOC[1]))
    up_ = 2 * math.radians(TILT) + e                                     # the mirrored line of sight's climb
    d = Vector((f.x * math.cos(up_), f.y * math.cos(up_), math.sin(up_)))
    c = sk.box("low_card", (1.5, 1.1, 0.002), at + d * 1.7, m)
    z = -d
    xa = Vector((0, 0, 1)).cross(z).normalized() * -1                    # +x is the picture's right
    ya = z.cross(xa)
    c.matrix_world = Matrix.Translation(at + d * 1.7) @ Matrix((xa, ya, xa.cross(ya))).transposed().to_4x4()
    for k in ("camera", "diffuse", "transmission", "volume_scatter", "shadow"):
        setattr(c, f"visible_{k}", False)
    return c


def build(light, linked, aim):
    """`light`, `linked`, `aim`: basement_room's own helpers."""
    t0 = time.time()
    ob, nap = _cloth()
    root = bpy.data.objects["phone"]
    G["home"] = (root.location.copy(), root.rotation_euler.copy())
    f, _ = _far()
    at = st.blanket_world(*st.PHONE_LOCAL)
    # the cloth under the phone, against the leaning plane
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ev.to_mesh()
    P = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", P)
    M = np.array(ob.matrix_world)
    P = P.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    ev.to_mesh_clear()
    a = math.radians(HEAD + st.BLANKET[2])
    X, Y = P[:, 0] - at.x, P[:, 1] - at.y
    u, v = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)
    h = P[:, 2] - math.tan(math.radians(TILT)) * (X * f.x + Y * f.y)
    k = (np.abs(u) < st.PHONE["w"] / 2) & (np.abs(v) < st.PHONE["l"] / 2)
    top = h[k & (h > h[k].max() - 0.006)]
    rest = float(np.percentile(top, 88))
    n = Vector((-f.x * math.sin(math.radians(TILT)), -f.y * math.sin(math.radians(TILT)), math.cos(math.radians(TILT))))
    G["n"], G["at"] = n, Vector((at.x, at.y, rest)) + n * (st.PHONE["d"] / 2 - 0.0006)
    yaw = math.pi + a
    ya = Vector((-math.sin(yaw), math.cos(yaw), 0.0))
    ya = (ya - ya.dot(n) * n).normalized()
    G["turn"] = Matrix((ya.cross(n), ya, n)).transposed().to_quaternion()
    glass = G["at"] + n * st.PHONE["d"] / 2
    print(f"BASEMENT low: the phone's glass at {glass.z:.4f} m, leaning {TILT} degrees; the cloth under it uneven by {1000 * (top.max() - top.min()):.1f} mm; "
          f"seen at {math.degrees(math.asin(-(glass - Vector(LOC)).normalized().dot(n))):.1f} degrees over the glass, {(glass - Vector(LOC)).length:.3f} m away", flush=True)
    OBJ.update(blanket=ob, nap=nap, card=_card(glass))
    body, scr = bpy.data.objects["phone_body"], st.OBJ["screen"]
    G["mats"] = [(body, 0, body.material_slots[0].material, _frame()), (scr, 0, scr.material_slots[0].material, _glass())]
    parts = [o for o in st.OBJ["phone"]]
    # the shaft's light on what lies nearest to it: from behind on the right, low over the cloth, so every fold has two sides
    q = light("low_key", "AREA", (-1.22, -0.28, 0.72), COOL, shape="RECTANGLE", size=0.42, size_y=0.95)
    aim(q, at + Vector((0, 0, 0.08)) - q.location)
    q["watts"] = 9.0
    linked(q, "receiver", "low key on", [ob, nap, *parts, *st.OBJ["crate"]])
    # the window behind the camera: enough that the near folds keep their ochre
    w = light("low_fill", "POINT", (-1.75, -1.95, 1.35), FILL, shadow_soft_size=0.25)
    w["watts"] = 2.6
    linked(w, "receiver", "low fill on", [ob, nap, *parts])
    # what the shaft leaves in the far end of the room: a deep blue, so the dark there has a colour
    r = light("low_far", "POINT", (1.2, 4.3, 1.7), DEEP, shadow_soft_size=0.6)
    r["watts"] = 20.0
    for o in (q, w, r):
        o.visible_glossy = o.visible_volume_scatter = False
    OBJ.update(key=q, fill=w, far=r)
    print(f"BASEMENT low set built in {time.time() - t0:.1f} s", flush=True)


def show(on):
    if not OBJ:
        return
    for o in OBJ.values():
        o.hide_render = not on
        if o.type == "LIGHT":
            o.data.energy = o["watts"] if on else 0.0
    root = bpy.data.objects["phone"]
    if on:
        root.rotation_mode, root.location, root.rotation_quaternion = "QUATERNION", G["at"], G["turn"]
    else:
        root.rotation_mode, root.location, root.rotation_euler = "XYZ", *G["home"]
    for o, i, plain, used in G["mats"]:
        o.material_slots[i].material = used if on else plain


def groups(cold, halo, lamp):
    """Every lamp that is on, and everything that glows, in its light group. `cold`: name -> objects of the room."""
    rl.groups(dict(cold, key=[*cold.get("key", []), OBJ["key"], OBJ["fill"]], room=[*cold.get("room", []), OBJ["far"]], card=[OBJ["card"]],
                   screen=[st.OBJ["screen"]], spill=[halo, lamp]))


def develop(layers, state, exposure, path):
    d = ll.view(rl.mix(layers, MIX), exposure)
    if state == "lit":
        k = 2.0 ** exposure
        scr, wool = (layers[n][..., 0] * SIGNAL[n] * k for n in ("screen", "spill"))
        d = d * (1.0 - 0.90 * np.clip(scr / 0.35, 0.0, 1.0))[..., None]                 # behind the lit glass nothing of the room is left
        s = scr + wool
        s = s + ll.bloom(np.minimum(s, 3.0), ((3, 0.10), (12, 0.09), (40, 0.06), (130, 0.035)))
        a = (1.0 - np.exp(-s))[..., None]
        d = 1.0 - (1.0 - d * (1.0 - a * np.array(lit.UNDER, np.float32))) * (1.0 - lit.orange(a[..., 0]).astype(np.float32))
    ll.write_png(path, d)
    rl.report(path, d, f" ({state})")
    return d


def render(state, out, samples, res, exposure, noise_threshold=0.03):
    """One render, two states."""
    return develop(rl.layers("phone_low", CODE, samples, res, exposure, noise_threshold), state, exposure, out)
