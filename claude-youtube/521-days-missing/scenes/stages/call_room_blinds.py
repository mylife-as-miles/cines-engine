"""Stage: the call room from the dark corridor outside, through the louvre blinds of an inside window (V2 01.08: "...get
all the way to the FBI?"). The room, the people and their light are call_room's; nothing in call_room.py is changed.

    blinds    the man at the laptop and the two who stand, small, under the one lamp; the slats near the lens, soft and dark

The corridor wall is not built: in its place, farther from the table (PANE_Y), hangs a line of upright office louvres. They
are upright so that a camera sliding sideways carries them over the people. All are named vane_*: a camera move can leave
them out ("hide": "^vane") and lay them on again.

Lights of its own, on the louvres alone (light linking): vane_edge, the room's lamp as it catches their far edges, and
vane_cold, what little light the corridor has.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import bmesh  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402

import setkit as sk  # noqa: E402
import call_room as room  # noqa: E402
import call_room_late as late  # noqa: E402
import call_room_layers as ly  # noqa: E402
import call_room_mats as mt  # noqa: E402
import call_room_set as st  # noqa: E402

EXPOSURE = room.EXPOSURE
PANE_Y = -5.65                                                 # the louvres' line; the camera stands 0.9 m behind it
VANE = dict(w=0.089, pitch=0.081, x0=0.25, x1=2.55, z0=0.20, z1=2.30, t=0.0012, cup=0.005)
TURN = 22.0                                                    # degrees: how far each stands off the line of sight
PHASE = 0.001                                                 # metres: moves the whole line, so that he sits in a gap
HEADING = 101.0
CAMERAS = {"blinds": room._level((1.55, -6.55, 1.08), HEADING, 70.0, shift_y=0.0, focus="fx_a", fstop=4.8, hide=("pad",), beat="01.08")}
MIX = {"blinds": (dict(street_people=0.4, window=0.36, down=5.4, pend=2.4, key=0.6, rim=5.0, rim_c=4.0, room=1.8,
                       vane_edge=(12.0, 9.6, 6.4), vane_cold=0.26), {})}
LIFT = 0.10                                                    # metres: the lamp hangs a little higher than in call_room, clear of a head
HAZE = 0.012
ODD = {12: (-0.012, 0.0), 13: (-0.003, 0.0), 16: (0.004, 9.0), 17: (-0.006, 14.0)}      # slats that hang out of line: metres, degrees
CHAIRS_AT = {"chair_near_b": (-1.30, -1.80), "chair_near_c": (2.20, -1.90)}     # call_room's stand between us and him


def louvres():
    """The slats: 89 mm of dull fabric each, a little cupped, none quite in line with the next."""
    m, nt, b = mt._new("louvre fabric")
    nt.nodes.remove(b)
    df, tr, mx = (nt.nodes.new(k) for k in ("ShaderNodeBsdfDiffuse", "ShaderNodeBsdfTranslucent", "ShaderNodeMixShader"))
    # no two alike: some have yellowed or hang turned from the light, and each has handled and dusty stretches
    amount = mt._math(nt, "MULTIPLY", mt._maprange(nt, mt._rand(nt), 0.0, 1.0, 0.28, 1.0),
                      mt._maprange(nt, mt._noise(nt, mt._world(nt), 3.2, 3.0, 0.6), 0.32, 0.68, 0.45, 1.0))
    nt.links.new(mt._mix(nt, amount, (0.0, 0.0, 0.0), (0.30, 0.27, 0.22)), df.inputs["Color"])
    tr.inputs["Color"].default_value = (0.42, 0.30, 0.17, 1)
    mx.inputs[0].default_value = 0.16
    nt.links.new(df.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
    rng, out, v = random.Random(11), [], VANE
    sight = math.radians(90.0 - HEADING)                          # the line of sight, from +Y toward +X
    n = int((v["x1"] - v["x0"]) / v["pitch"])
    for i in range(n):
        bm, seg = bmesh.new(), 8
        rows = []
        for z in (v["z0"], v["z1"]):
            rows.append([bm.verts.new((v["cup"] * (1 - (2 * k / seg - 1) ** 2), v["w"] * (k / seg - 0.5), z)) for k in range(seg + 1)])
        for k in range(seg):
            bm.faces.new((rows[0][k], rows[0][k + 1], rows[1][k + 1], rows[1][k]))
        me = bpy.data.meshes.new(f"vane_{i:02d}")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(m)
        for p in me.polygons:
            p.use_smooth = True
        o = bpy.data.objects.new(me.name, me)
        bpy.context.scene.collection.objects.link(o)
        so = o.modifiers.new("thick", "SOLIDIFY")
        so.thickness = v["t"]
        dx, dt = ODD.get(i, (0.0, 0.0))
        o.location = (v["x0"] + PHASE + dx + i * v["pitch"] + rng.gauss(0, 0.0022), PANE_Y + rng.gauss(0, 0.002), 0)
        o.rotation_euler = (0, 0, -(sight + math.radians(TURN + dt + rng.gauss(0, 2.2))))
        out.append(o)
    return out


def link(light, objects):
    col = bpy.data.collections.new(f"{light.name} on")
    for o in objects:
        col.objects.link(o)
    for c in col.collection_objects:
        c.light_linking.link_state = "INCLUDE"
    light.light_linking.receiver_collection = col


def build(cast=True):
    room.CAMERAS.update(CAMERAS)                               # call_room's own render hook looks its cameras up there
    room.MIX.update(MIX)
    room.build(cast=cast)
    sc = bpy.context.scene
    for o in [o for o in sc.objects if o.name.startswith(("wall_door", "door_", "base_d"))]:
        bpy.data.objects.remove(o)                             # the corridor wall: we look in from where it stands
    if cast:
        late.heads()                                           # the two who stand look at the laptop, not into the air
    for n, (x, y) in CHAIRS_AT.items():
        o = bpy.data.objects[n]
        o.location.x, o.location.y = x, y
    for nd in bpy.data.objects["room_haze"].active_material.node_tree.nodes:
        if "Density" in nd.inputs:
            nd.inputs["Density"].default_value = HAZE
    for o in sc.objects:
        if o.name.startswith("pend_") and not o.name.startswith(("pend_wire", "pend_rose", "pend_flex")) or o.name == "down":
            o.location.z += LIFT
    vanes = louvres()
    edge = st.area("vane_edge", (4.0, PANE_Y + 0.17, 1.4), (0.10, 0.9), 120.0, st.WARM, aim=(1.4, PANE_Y, 1.1))
    cold = st.area("vane_cold", (3.2, PANE_Y - 1.9, 1.9), (1.2, 0.8), 40.0, st.COLD, aim=(1.4, PANE_Y, 1.1))
    for li in (edge, cold):
        link(li, vanes)
        ly.group(li.name, li)


def frame_metadata(name, scene, resolution):
    """For the camera move: the point to hold, in fractions of the frame, how far it is, and what may be left out."""
    out = sk.plate_optics(name, scene, resolution)
    p = bpy.data.objects["fx_a"].matrix_world.translation
    v = world_to_camera_view(scene, scene.camera, p)
    near = min(-(scene.camera.matrix_world.inverted() @ o.matrix_world.translation).z for o in scene.objects if o.type == "MESH" and o.name.startswith("vane_"))
    return {**out, "hold": [round(v.x, 3), round(1 - v.y, 3)], "hold_m": round(v.z, 2), "slats_m": round(near, 2), "hide": "^vane"}
