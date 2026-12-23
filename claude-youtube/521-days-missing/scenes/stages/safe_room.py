"""Stage: a hospital room at night (V2 08.06, "...and she received medical care."), the warm answer to basement_room.

There, one cold shaft of light on concrete; here, one small bedside lamp. A plain, used room, a little too large for its one bed:
two-tone oil paint with the scuffs of beds and chairs, worn marbled lino, a ribbed radiator under a window with the last blue of
the evening, a curtain in washed-out green-blue half drawn round the bed on its rail. The lamp stands behind the curtain and
throws onto it the soft shadow of someone who sits on the bed. A glass of water, a folded blanket, clean sheets; over the back
of the chair in front hangs a hooded jacket. The rest is dark. No drip, no monitor, no name plate, no letters.

Camera (beat):
  night   08.06: from the doorway, its jamb dark and soft at the picture's right edge. Output color_night
  window  the film's last picture: the morning, a tall window, she stands before it with her back to us. A set of its own, built when
          it alone is asked for (safe_room_window.py). Output color_window

    <bpy python> -I scenes/shoot.py -- safe_room night out/stages/safe_room/color_night.png --res 1600x900 --spp 24 --noise-threshold 0.03 --deliver 1920x1080

The shadow is cast by cast_link's ("teen", "sit_floor"), never re-posed, sitting on the bed: every ray but the lamp's shadow ray
passes through her, so she is in no picture, no mirror and no window. She faces the bed's head and the lamp, her back to the curtain, so what
falls on it is a head, shoulders and drawn-up knees from nearly straight on: no profile, no feature (checked in build()). The lamp's light is
pale gold; the film's signal orange is not in this room. Every light is in its own light group, balanced in MIX without another
render (room_layers.py). Geometry: safe_room_set.py, the jacket safe_room_jacket.py; materials: safe_room_mats.py.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402

import setkit as sk  # noqa: E402
import light_layers as ll  # noqa: E402
import room_layers as rl  # noqa: E402
import safe_room_mats as mt  # noqa: E402
import safe_room_set as st  # noqa: E402
import safe_room_window as sw  # noqa: E402

EXPOSURE = 0.0
GOLD = (1.0, 0.74, 0.44)            # the lamp
EVENING = (0.150, 0.330, 0.720)     # the window
SHADE = (0.120, 0.300, 0.420)       # what is left of both in the dark half of the room
SEAT, TURN = (0.24, -0.42, st.BED[4] - 0.022), 178.0          # where she sits, and turned to: the bed's head and the lamp, her back to the curtain
EYE = (1.46, -5.75, 1.22)
CAMERAS = {
    "night": dict(loc=EYE, aim=(0.42, 0.0, 1.16), lens=33, focus="focus_curtain", fstop=2.4, exposure=EXPOSURE, beat="08.06"),
    "window": sw.CAMERA,
}
MIX = {"lamp": 1.0, "shade": 1.0, "window": 1.0, "sky": 1.0, "room": 1.0}
CODE = rl.mark(HERE, ("safe_room.py", "safe_room_set.py", "safe_room_mats.py", "safe_room_jacket.py", "room_layers.py"))
G = {}


def _light(name, kind, loc, rgb, watts, **kw):
    li = bpy.data.lights.new(name, kind)
    li.color, li.energy = rgb, watts
    for k, v in kw.items():
        setattr(li, k, v)
    ob = bpy.data.objects.new(name, li)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.visible_camera = False
    return ob


def _aim(ob, d):
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector(d).normalized().to_track_quat("-Z", "Y")


def lights():
    # the bulb, a soft ball the size of its shade
    G["lamp"] = _light("lamp_light", "POINT", st.LAMP, GOLD, 30.0, shadow_soft_size=0.085)
    G["lamp"].visible_glossy = False                                  # reflections see the shade itself
    x0, x1, z0, z1 = st.WIN
    w = _light("window_light", "AREA", ((x0 + x1) / 2, st.YB + 0.05, (z0 + z1 - 0.40) / 2), EVENING, 16.0, shape="RECTANGLE", size=x1 - x0 - 0.1, size_y=z1 - z0 - 0.5)
    _aim(w, (0.12, -1.0, -0.22))
    w.visible_glossy = False
    G["window"] = w
    r = _light("room_shade", "AREA", (0.2, -6.4, 2.6), SHADE, 14.0, shape="RECTANGLE", size=5.0, size_y=2.4)
    _aim(r, (-0.05, 0.75, -0.65))
    r.visible_glossy = False
    G["room"] = r


def jamb():
    """The door frame the picture is taken from: near, dark, out of focus."""
    f = (Vector(CAMERAS["night"]["aim"]) - Vector(EYE)).normalized()
    right = Vector((f.y, -f.x, 0.0)).normalized()
    k = 1.15                                                           # metres in front of the lens
    edge = Vector(EYE) + f * k + right * (k * 18.0 / CAMERAS["night"]["lens"] * 0.86)
    o = sk.box("jamb", (0.30, 0.10, 2.4), edge + right * 0.15 + Vector((0, 0, 1.2 - edge.z)), mt.M["jamb"], bevel=0.012)
    o.rotation_euler.z = math.atan2(right.y, right.x)
    G["jamb"] = o


def shadow_figure():
    """She sits on the bed for the lamp alone."""
    import cast_link
    who = cast_link.place("teen", "sit_floor", loc=SEAT, turn_deg=TURN)
    to = Vector((st.LAMP.x - SEAT[0], st.LAMP.y - SEAT[1], 0.0))
    off = math.degrees(who.front().angle(to))                           # how far from straight on the lamp has her
    if off > 45:
        raise ValueError(f"the lamp has her {off:.0f} degrees off her front: her shadow would near a profile")
    flat = bpy.data.materials.new("shadow only")
    for o in who.objects:
        for k in ("camera", "diffuse", "glossy", "transmission", "volume_scatter"):
            setattr(o, f"visible_{k}", False)
        if o in who.phones or any(w in o.name.lower() for w in ("eye", "teeth", "lash", "brow", "tear")):
            o.hide_render = True                                        # (nothing of a face is even loaded)
        elif o.type == "MESH":
            for s in o.material_slots:
                s.material = flat
    G["who"] = who
    # where the shadow falls: through the lamp's middle onto the curtain's front line
    bpy.context.view_layer.update()
    dg, Q = bpy.context.evaluated_depsgraph_get(), []
    for o in who.objects:
        if o.hide_render or o.type not in ("MESH", "CURVES"):
            continue
        e = o.evaluated_get(dg)
        n = len(e.data.vertices) if o.type == "MESH" else len(e.data.points)
        P = np.empty(n * 3, np.float32)
        e.data.attributes["position"].data.foreach_get("vector", P)
        M = np.array(e.matrix_world)
        Q.append(P.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
    Q = np.concatenate(Q)
    low, high = Q.min(0), Q.max(0)
    t = (st.FRONT - st.LAMP.y) / (Q[:, 1] - st.LAMP.y)
    X, Z = st.LAMP.x + (Q[:, 0] - st.LAMP.x) * t, st.LAMP.z + (Q[:, 2] - st.LAMP.z) * t
    G["shadow"] = (X, Z)
    # the camera's lines of sight past the curtain's edge: nothing of her may stand beyond them
    clear = float((st.EDGE + (st.EDGE - EYE[0]) / (st.FRONT - EYE[1]) * (Q[:, 1] - st.FRONT) - Q[:, 0]).min())
    print(f"SAFE she sits at x {low[0]:.2f}..{high[0]:.2f}, y {low[1]:.2f}..{high[1]:.2f}, z {low[2]:.2f}..{high[2]:.2f}, the lamp {off:.0f} degrees off her front; her shadow on the curtain "
          f"x {X.min():.2f}..{X.max():.2f}, z {Z.min():.2f}..{Z.max():.2f}; {100 * clear:.0f} cm behind the curtain's edge for the camera", flush=True)
    if clear < 0.02:
        raise ValueError("the curtain does not cover her place")


def render(out, samples, res, exposure, noise_threshold=0.03):
    sc = bpy.context.scene
    sc.cycles.seed, sc.cycles.use_animated_seed, sc.cycles.sample_clamp_indirect = 7, False, 4.0
    sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    sc.cycles.transparent_max_bounces = 16
    rl.groups(dict(lamp=[G["lamp"]], shade=[st.OBJ["shade"]], window=[G["window"]], sky=[st.OBJ["evening"]], room=[G["room"]]))
    lay = rl.layers("safe_room_night", CODE, samples, res, exposure, noise_threshold)
    d = ll.view(rl.mix(lay, MIX), exposure)
    ll.write_png(out, d)
    rl.report(out, d)
    return d


def asked():
    """The cameras on the command line of shoot.py and depth.py."""
    try:
        return set(sys.argv[sys.argv.index("--") + 2].split(","))
    except (ValueError, IndexError):
        return set()


def build(cast=True):
    if "window" in asked():
        if asked() != {"window"}:
            raise ValueError("safe_room: window has a set of its own; ask for it alone")
        sw.build(cast)
        return
    st.build()
    lights()
    jamb()
    e = bpy.data.objects.new("focus_curtain", None)
    bpy.context.scene.collection.objects.link(e)
    e.location = (0.1, st.FRONT, 1.1)
    if cast:
        shadow_figure()
    sk.render = render


def where(*points):
    """Frame places (0..1 from the top left) of world points, for the notes."""
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    return [(round(q.x, 3), round(1 - q.y, 3), round(q.z, 2)) for q in (world_to_camera_view(sc, sc.camera, Vector(p)) for p in points)]
