"""house_window: the basement window of house_exterior at night with a phone's glow behind it (v2-05-07, v2-07-08), corrected.

The first `window_amber1` lit both panes from edge to edge and read as a house on fire. Here a phone lies on its back on the
shelf in the dark cellar; what one sees from outside is only the soft patch it throws on the side of a cardboard box, low in one
pane, and a trace on the steel frame. The rest of the glass stays nearly black. The lens, the wall and the night are those of
house_exterior (imported, not changed); the grass before the glass has lost its broad pale seed heads, one of which looked like
a mouse pointer in the lower corner of the pane.

Camera `window_amber1`; its picture belongs to house_exterior. One render, two pictures that match to the pixel:

    python3 tools/room_queue.py add 2 house_window window_amber1 out/stages/house_exterior/color.png ...
    color_window_amber1.png            the glow (the signal's orange, light_layers.py)
    color_window_amber1_dark.png       the same frame without it
"""
import math

import bpy
import numpy as np
from mathutils import Vector

import setkit as sk
import house_exterior as he
import house_exterior_mats as hm
import house_exterior_set as hs
import light_layers as LL
import state_pictures as SP

CAMERAS = {"window_amber1": dict(he.CAMERAS["window_amber1"], exposure=he.EXPOSURE)}
GLOW, TRACE = 14.0, 8.0                                    # a phone's worth of light, seen through old glass in a dark night
NIGHT = (0.186, 0.24, 0.336)                                # what the set's lamps leave on the wall: it read as noon at full strength
SHELF_Z = 0.1


def _empty(name, loc, rz):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler = loc, (0, 0, math.radians(rz))
    return o


def no_seed_heads(*names):
    """A blade of house_exterior_veg.bunchgrass has nine vertices; a stem with a head is widest at its third row."""
    for n in names:
        me = bpy.data.objects[n].data
        v = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", v)
        v = v.reshape(-1, 9, 3)
        foot, top = (np.linalg.norm(v[:, i] - v[:, i + 1], axis=1) for i in (0, 6))
        gone = top > 1.3 * foot
        v[gone, :, 2] -= 6.0
        me.vertices.foreach_set("co", v.ravel())
        me.update()
        print(f"WINDOW {n}: {int(gone.sum())} of {len(gone)} blades carried a head", flush=True)


def cellar():
    """What the glow falls on: an old box on the shelf, a second one half behind it, and the phone on its back before them."""
    card = hm.pbr("old cardboard", (0.30, 0.205, 0.125), rough=(0.85, 0.95), nscale=14.0, cvar=0.22, bump=0.25)
    tape = hm.pbr("old tape", (0.23, 0.165, 0.10), rough=(0.45, 0.6), nscale=20.0, cvar=0.1)
    b = _empty("box_a", (2.93, 13.35, SHELF_Z), 4.0)
    for nm, size, loc, m in (("a", (0.44, 0.26, 0.25), (0, 0, 0.125), card), ("a_flap", (0.215, 0.10, 0.004), (-0.112, -0.165, 0.262), card),
                             ("a_tape", (0.055, 0.002, 0.10), (0.02, -0.131, 0.20), tape)):
        o = sk.box("cel_" + nm, size, loc, m, bevel=0.003, rot=(math.radians(24), 0, 0) if nm == "a_flap" else (0, 0, 0))
        o.parent = b
    c = _empty("box_b", (2.50, 13.42, SHELF_Z), -7.0)
    sk.box("cel_b", (0.33, 0.24, 0.17), (0, 0, 0.085), card, bevel=0.003).parent = c
    p = _empty("phone_lying", (2.885, 13.105, SHELF_Z), 24.0)
    sk.box("cel_phone", (0.152, 0.074, 0.009), (0, 0, 0.0045), hs.M["phone_body"], bevel=0.003).parent = p

    def lamp(name, size, loc, aim, watts, group):
        li = bpy.data.lights.new(name, "AREA")
        li.shape, li.size, li.size_y, li.energy, li.color = "RECTANGLE", size[0], size[1], watts, hm.AMBER
        o = bpy.data.objects.new(name, li)
        bpy.context.scene.collection.objects.link(o)
        o.location = loc
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = Vector(aim).to_track_quat("-Z", "Y")
        o.visible_camera = o.visible_glossy = o.visible_transmission = False
        LL.group(group, o)
        return o
    up = lamp("phone_up", (0.142, 0.066), (2.885, 13.105, SHELF_Z + 0.011), (0, 0, 1), 0.30, "phone")
    up.rotation_mode = "XYZ"
    up.rotation_euler = (math.pi, 0, math.radians(24.0))
    x0, x1, z0, z1 = hs.BWIN
    lamp("trace", (0.10, 0.03), (2.96, 13.00, SHELF_Z + 0.05), (0.02, -1.0, 0.09), 0.030, "trace")


def world(w):
    hm.build_world(w, "night", "window", he.STATE.get("star_r", 0.0007))
    w["house_sky"] = True


def render(out, samples=24, res=(1600, 900), exposure=0.0, world_=0.0, noise_threshold=0.03, **_):
    he.apply_camera("window_amber1")
    for o in hs.OBJ["amber"]:                                       # the old blaze: its three lamps and the standing phone
        o.hide_render = True
    for n in ("phone_body", "phone_screen"):
        bpy.data.objects[n].hide_render = True
    LL.group("sky")
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVE", "LIGHT") and not o.lightgroup:
            o.lightgroup = "sky"
    SP.shoot(out, samples * 4, res, exposure, world, {"dark": {"sky": NIGHT, "signal": None}}, {"sky": NIGHT}, keep="window", clip=(0.03, 30000.0),
             signal={"phone": GLOW, "trace": TRACE}, glow=((6, 0.16), (24, 0.10), (80, 0.05)), cold_bloom=((14, 0.03), (60, 0.02)))


def build(cast=True):
    """`cast` is ignored: nobody."""
    he.build()
    no_seed_heads("grass_window", "grass_window_fg")
    for o in bpy.data.objects:                                      # a pale dash in the pane was some far roof's reflection
        if o.type in ("MESH", "CURVE") and o.name.startswith(("nb_", "mailbox", "town", "pole", "line_", "car")):
            o.visible_glossy = False
    cellar()
    sk.render = render


def frame_metadata(cam, scene, res):
    return None
