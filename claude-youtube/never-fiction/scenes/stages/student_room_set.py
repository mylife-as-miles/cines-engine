"""The television of the student's room, seen from behind: a dark back in the near left, a seam of light along its edge, and what its light does to
the wall. What is on is never seen. One arrangement of the room, for the camera `wall`: the set, the empty armchair before it, the wall beyond.

    build()         the set itself (things marked "set": hidden for every other camera)
    arrange(c)      before a render: c["corner"] = dict(tv=(x, y, z of the screen's middle), to=degrees, chair=(x, y), chair_to=(x, y))
                    puts the set, its six lamps and the armchair there and takes away what belongs to other pictures. Without "corner" all is as it was.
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
HOME = {}


def build():
    mats.plastic("set back", (0.020, 0.022, 0.025), 0.50, 0.7, 1100.0, dirt=0.35)
    mats.plastic("set gloss", (0.012, 0.013, 0.015), 0.16, 0.05, dirt=0.25)
    mats.plastic("set lip", (0.62, 0.66, 0.68), 0.35, 0.0, dirt=0.0, through=0.75)
    mats.metal("set port", (0.35, 0.36, 0.37), 0.35, dull=0.3)
    h = holder("tv set")                                                            # faces -y; its zero is the middle of the glass
    w, t, b = W_ / 2 + 0.014, H_ / 2 + 0.014, H_ / 2 + 0.030
    rbox("set body", (2 * w, 0.030, t + b), (0, 0.017, (t - b) / 2), M["set back"], 0.006, 4, parent=h)
    rbox("set hump", (0.50, 0.034, 0.255), (0, 0.046, -0.060), M["set back"], 0.014, 5, parent=h)
    for k in range(15):                                                             # the slits that let the warm air out
        rbox("set slit", (0.0045, 0.004, 0.050), (-0.175 + 0.025 * k, 0.0315, 0.118), M["set gloss"], 0.001, 2, parent=h)
        rbox("set slit", (0.0045, 0.004, 0.034), (-0.175 + 0.025 * k, 0.0628, 0.030), M["set gloss"], 0.001, 2, parent=h)
    for x, z in ((-0.19, 0.02), (0.19, 0.02), (-0.19, -0.15), (0.19, -0.15)):
        kit.lathe("set screw", [(0, 0.0015), (0.003, 0.0012), (0.0038, 0), (0, 0)], M["set port"], 14, parent=h, loc=(x, 0.0632, z), rot=(-math.pi / 2, 0, 0))
    for k, x in enumerate((-0.205, -0.180, -0.152)):
        rbox("set port", (0.017, 0.006, 0.0065), (x, 0.0630, -0.105 - 0.002 * (k % 2)), M["set port"], 0.001, 2, parent=h)
    # the lip of the front frame: a milky strip round the glass; what the screen sends sideways makes it glow
    for a, c, x, z in ((2 * w + 0.005, 0.004, 0, t), (2 * w + 0.005, 0.004, 0, -b), (0.004, t + b, w, (t - b) / 2), (0.004, t + b, -w, (t - b) / 2)):
        rbox("set lip", (a, 0.010, c), (x, -0.004, z), M["set lip"], 0.0015, 2, parent=h)
    rbox("set neck", (0.110, 0.030, 0.070), (0, 0.040, -b - 0.020), M["set gloss"], 0.006, 3, parent=h)
    rbox("set foot", (0.430, 0.190, 0.014), (0, 0.030, -b - 0.052), M["set gloss"], 0.006, 4, parent=h)
    z0 = -b - 0.059
    tube("set cable", [(-0.16, 0.066, -0.110), (-0.165, 0.110, -0.150), (-0.150, 0.120, z0 + 0.02), (-0.10, 0.17, z0 - 0.06), (-0.11, 0.19, z0 - 0.30)], 0.0034, M["set back"], bend=0.05, parent=h)
    tube("set cable", [(0.20, 0.064, -0.120), (0.215, 0.105, -0.170), (0.18, 0.125, z0 + 0.01), (0.12, 0.18, z0 - 0.05), (0.09, 0.19, z0 - 0.30)], 0.0030, M["set back"], bend=0.05, parent=h)
    # what it stands on: a low shelf unit, two boards and two sides
    d = holder("set stand", (0, 0.04, z0), 0, h)
    for z in (-0.009, -0.235):
        rbox("stand board", (0.86, 0.34, 0.018), (0, 0, z), M["desk side"], 0.002, 2, parent=d)
    for x in (-0.421, 0.421):
        rbox("stand side", (0.018, 0.34, 0.215), (x, 0, -0.1265), M["desk side"], 0.002, 2, parent=d)
    only("set", h)
    f = kit.light("night on the set", "AREA", (-0.75, 1.55, 1.75), 9.0, (0.42, 0.72, 1.00), (0.9, 0.9), aim=(0.6, 3.05, 0.55))         # its dark back keeps a shape
    c = bpy.data.collections.new("the set only")
    for o in h.children_recursive:
        c.objects.link(o)
    f.light_linking.receiver_collection = c
    kit_group("back", f)
    return h


def arrange(c):
    lamps = [bpy.data.objects[f"tv{k}"] for k in range(1, 7)]
    chair, tv = bpy.data.objects["easy chair"], bpy.data.objects["tv set"]
    if not HOME:
        HOME.update({o: (o.matrix_world.copy(), None) for o in (chair, tv)})
        HOME.update({o: (o.matrix_world.copy(), (o.data.size, o.data.size_y, o.data.spread, o.data.energy)) for o in lamps})
    for o, (m, d) in HOME.items():
        o.matrix_world = m
        if d:
            o.data.size, o.data.size_y, o.data.spread, o.data.energy = d
    k = c.get("corner")
    if not k:
        return
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVE", "CURVES") and o.get("only") != "set" and not o.name.startswith(STAYS):
            o.hide_render = True
    bpy.data.objects["left wall"].visible_camera = False                            # the lens stands outside, as on a stage
    for o in chair.children_recursive:
        o.hide_render = False
    tv.matrix_world = Matrix.Translation(k["tv"]) @ Matrix.Rotation(math.radians(k["to"]) + math.pi / 2, 4, "Z")
    for i, o in enumerate(lamps):                                                   # 1 .. 3 the lower row, from the sitter's left to the right
        x, z = (i % 3 - 1) * W_ / 3, (i // 3 - 0.5) * H_ / 2
        at = tv.matrix_world @ Vector((-x, -0.003, z))
        o.data.size, o.data.size_y, o.data.spread, o.data.energy = W_ / 3, H_ / 2, math.radians(k.get("spread", 125)), k.get("watts", 9.0)
        o.matrix_world = Matrix.Translation(at) @ (tv.matrix_world.to_3x3() @ Vector((0, -1, 0))).to_track_quat("-Z", "Z").to_matrix().to_4x4()
    f = Vector(k["chair_to"]) - Vector(k["chair"])
    chair.matrix_world = Matrix.Translation((*k["chair"], 0)) @ Matrix.Rotation(math.atan2(f.x, -f.y), 4, "Z")
    bpy.context.view_layer.update()


