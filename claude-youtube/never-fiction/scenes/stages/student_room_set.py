"""The television of the student's room, seen from behind: a dark back in the near left, a seam of light along its edge, and what its light does to
the wall. What is on is never seen. One arrangement of the room, for the camera `wall`: the set, the empty armchair before it, the wall beyond.

    build()         the set itself (things marked "set": hidden for every other camera)
    arrange(c)      before a render: c["corner"] = dict(tv=(x, y, z of the screen's middle), to=degrees, chair=(x, y), chair_to=(x, y))
                    puts the set, its six lamps and the armchair there and takes away what belongs to other pictures. Without "corner" all is as it was. empty=True: no armchair.
"""
import math

import bpy
from mathutils import Matrix, Vector

import hospital_bay_kit as kit
import hospital_bay_mats as mats
from hospital_bay_kit import M, holder, only, rbox, tube
from hospital_bay_layers import group as kit_group

W_, H_ = 0.700, 0.400                                                               # the lit glass
STAYS = ("carpet", "lit wall", "left wall", "near wall", "far wall", "ceiling", "skirting", "putty", "nail", "window board", "window frame")
HOME, GONE = {}, []


def lip(strength=5.0):
    if "set lip" not in M:
        m = kit.Mat("set lip")
        e = m.n("ShaderNodeEmission")
        e.inputs["Strength"].default_value = strength
        m.surface(e.outputs[0])
        m.m.cycles.emission_sampling = "NONE"
        M["set lip"] = m.m
    return M["set lip"]


def build():
    mats.plastic("set back", (0.040, 0.043, 0.048), 0.46, 0.7, 1100.0, dirt=0.35)
    mats.plastic("set gloss", (0.012, 0.013, 0.015), 0.16, 0.05, dirt=0.25)
    mats.metal("set port", (0.35, 0.36, 0.37), 0.35, dull=0.3)
    mats.plastic("set dark", (0.006, 0.007, 0.008), 0.60, 0.2, dirt=0.2)
    mats.plastic("set plug", (0.034, 0.037, 0.041), 0.45, 0.3, dirt=0.3)
    h = holder("tv set")                                                            # faces -y; its zero is the middle of the glass
    w, t, b = W_ / 2 + 0.014, H_ / 2 + 0.014, H_ / 2 + 0.030
    rbox("set body", (2 * w, 0.030, t + b), (0, 0.017, (t - b) / 2), M["set back"], 0.006, 4, parent=h)
    rbox("set hump", (0.50, 0.034, 0.255), (0, 0.046, -0.060), M["set back"], 0.014, 5, parent=h)
    for k in range(29):                                                             # the slits that let the warm air out
        x = -0.266 + 0.019 * k
        rbox("set slit", (0.0085, 0.004, 0.052), (x, 0.0315, 0.122), M["set dark"], 0.001, 2, parent=h)
        if 3 < k < 25:
            rbox("set slit", (0.0085, 0.004, 0.030), (x, 0.0628, 0.036), M["set dark"], 0.001, 2, parent=h)
    for x, z in ((-0.19, 0.02), (0.19, 0.02), (-0.19, -0.15), (0.19, -0.15)):
        kit.lathe("set screw", [(0, 0.0015), (0.003, 0.0012), (0.0038, 0), (0, 0)], M["set port"], 14, parent=h, loc=(x, 0.0632, z), rot=(-math.pi / 2, 0, 0))
    # a sunk panel with the sockets, on the side we see; two plugs in it
    px, pz, pw, ph = -0.165, -0.062, 0.126, 0.058
    rbox("set panel", (pw, 0.004, ph), (px, 0.0622, pz), M["set dark"], 0.002, 2, parent=h)
    for a, c, x, z in ((pw + 0.008, 0.004, px, pz + ph / 2), (pw + 0.008, 0.004, px, pz - ph / 2), (0.004, ph, px + pw / 2, pz), (0.004, ph, px - pw / 2, pz)):
        rbox("set panel rim", (a, 0.006, c), (x, 0.0640, z), M["set back"], 0.0015, 2, parent=h)
    for x, z, a, c in ((-0.046, 0.012, 0.016, 0.007), (-0.020, 0.012, 0.016, 0.007), (0.008, 0.012, 0.014, 0.010), (-0.046, -0.012, 0.012, 0.012), (-0.026, -0.012, 0.012, 0.012)):
        rbox("set port", (a, 0.004, c), (px + x, 0.0650, pz + z), M["set port"], 0.001, 2, parent=h)
    for x, z in ((0.040, 0.008), (0.012, -0.013)):
        rbox("set plug", (0.017, 0.030, 0.013), (px + x, 0.078, pz + z), M["set plug"], 0.002, 3, parent=h)
    # the lip of the front frame: a milky strip round the glass that the screen shines through, each piece with the lamp next to it
    for a, c, x, z, k in ((w / 1.5, 0.003, w / 1.5, t, 4), (w / 1.5, 0.003, 0, t, 5), (w / 1.5, 0.003, -w / 1.5, t, 6), (0.003, t, -w, t / 2, 6), (0.003, b, -w, -b / 2, 3), (0.003, t, w, t / 2, 4), (0.003, b, w, -b / 2, 1)):
        o = rbox("set lip", (a, 0.0042, c), (x, -0.0010, z), lip(), 0.001, 2, parent=h)
        o.visible_diffuse = o.visible_shadow = False
        kit_group(f"tv{k}", o)
    rbox("set neck", (0.110, 0.030, 0.070), (0, 0.040, -b - 0.020), M["set gloss"], 0.006, 3, parent=h)
    rbox("set foot", (0.430, 0.190, 0.014), (0, 0.030, -b - 0.052), M["set gloss"], 0.006, 4, parent=h)
    z0 = -b - 0.059
    tube("set cable", [(px + 0.040, 0.090, pz + 0.008), (px + 0.041, 0.128, pz - 0.002), (px + 0.046, 0.134, pz - 0.10), (px + 0.060, 0.128, z0 - 0.02), (px + 0.050, 0.215, z0 - 0.10), (px + 0.052, 0.22, z0 - 0.34)], 0.0036, M["set plug"], bend=0.030, parent=h)
    tube("set cable", [(px + 0.012, 0.090, pz - 0.013), (px + 0.012, 0.118, pz - 0.022), (px - 0.004, 0.122, pz - 0.11), (px + 0.020, 0.120, z0 - 0.02), (px + 0.075, 0.215, z0 - 0.10), (px + 0.090, 0.22, z0 - 0.34)], 0.0030, M["set dark"], bend=0.030, parent=h)
    # what it stands on: a low shelf unit, two boards and two sides
    d = holder("set stand", (0, 0.04, z0), 0, h)
    for z in (-0.009, -0.235):
        rbox("stand board", (0.86, 0.34, 0.018), (0, 0, z), M["desk side"], 0.002, 2, parent=d)
    for x in (-0.421, 0.421):
        rbox("stand side", (0.018, 0.34, 0.215), (x, 0, -0.1265), M["desk side"], 0.002, 2, parent=d)
    only("set", h)
    f = kit.light("night on the set", "AREA", (-0.75, 1.55, 1.75), 170.0, (0.42, 0.72, 1.00), (0.9, 0.9), aim=(0.6, 3.05, 0.55))         # its dark back keeps a shape
    c = bpy.data.collections.new("the set only")
    for o in h.children_recursive:
        c.objects.link(o)
    f.light_linking.receiver_collection = f.light_linking.blocker_collection = c
    kit_group("back", f)
    return h


def arrange(c):
    lamps = [bpy.data.objects[f"tv{k}"] for k in range(1, 7)]
    chair, tv = bpy.data.objects["easy chair"], bpy.data.objects["tv set"]
    if not HOME:
        bpy.context.view_layer.update()                                             # else nothing knows yet where it is
        HOME.update({o: (o.matrix_world.copy(), None) for o in (chair, tv)})
        HOME.update({o: (o.matrix_world.copy(), (o.data.size, o.data.size_y, o.data.spread, o.data.energy)) for o in lamps})
    for o, (m, d) in HOME.items():
        o.matrix_world = m
        if d:
            o.data.size, o.data.size_y, o.data.spread, o.data.energy = d
    for o in GONE:
        o.hide_render = False
    GONE.clear()
    bpy.data.objects["left wall"].visible_camera = True
    for o in chair.children_recursive:
        o.hide_render = False
    k = c.get("light_at")                                                           # the screen's light alone stands elsewhere, the set is not in the picture
    if k:
        at, to = Vector(k["loc"]), Vector(k["aim"]) - Vector(k["loc"])
        right = Vector((to.y, -to.x, 0)).normalized()                                # of somebody who looks along with the light
        for i, o in enumerate(lamps):
            o.data.energy, o.data.spread = k.get("watts", 9.0), math.radians(k.get("spread", 125))
            o.matrix_world = Matrix.Translation(at - right * ((i % 3 - 1) * W_ / 3) + Vector((0, 0, (i // 3 - 0.5) * H_ / 2))) @ to.to_track_quat("-Z", "Z").to_matrix().to_4x4()
        bpy.context.view_layer.update()
    k = c.get("corner")
    if not k:
        return
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVE", "CURVES") and o.get("only") not in ("set", "blind_down", "blind_up") and not o.name.startswith(STAYS) and not o.hide_render:
            o.hide_render = True
            if not o.get("only"):
                GONE.append(o)
    bpy.data.objects["left wall"].visible_camera = False                            # the lens stands outside, as on a stage
    for o in chair.children_recursive:
        o.hide_render = bool(k.get("empty"))
    tv.matrix_world = Matrix.Translation(k["tv"]) @ Matrix.Rotation(math.radians(k["to"]) + math.pi / 2, 4, "Z")
    for i, o in enumerate(lamps):                                                   # 1 .. 3 the lower row, from the sitter's left to the right
        x, z = (i % 3 - 1) * W_ / 3, (i // 3 - 0.5) * H_ / 2
        at = tv.matrix_world @ Vector((-x, -0.003, z))
        o.data.size, o.data.size_y, o.data.spread, o.data.energy = W_ / 3, H_ / 2, math.radians(k.get("spread", 125)), k.get("watts", 9.0)
        o.matrix_world = Matrix.Translation(at) @ (tv.matrix_world.to_3x3() @ Vector((0, -1, 0))).to_track_quat("-Z", "Z").to_matrix().to_4x4()
    f = Vector(k["chair_to"]) - Vector(k["chair"])
    chair.matrix_world = Matrix.Translation((*k["chair"], 0)) @ Matrix.Rotation(math.atan2(f.x, -f.y), 4, "Z")
    bpy.context.view_layer.update()


