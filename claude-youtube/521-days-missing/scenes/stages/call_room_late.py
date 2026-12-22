"""Stage: the call room again in the author's reference light (22 Dec 2026, evening): V2 01.04, 07.05
(listen) and 01.03, 07.01 (wide, under the words).

    listen        call_room's camera and places, and nothing of its light
    wide          the same for the wide view

The lamp over the table is out. One light is left in the room: the laptop, in the film's signal orange, from below on the
seated man's face, shirt, tie and hands and a little on the table. Behind the blinds the late daylight has gone blue-grey;
it lies in thin stripes on the wall and the table and hangs in the haze. The two who stand are dark shapes before it, with
a cold edge on hair, shoulder and sleeve. Their heads are turned toward the laptop (heads()); clothes and stance are as
call_room has them. The skin is given pores and an uneven gloss (skin()).

call_room.py is not touched by this file. The two pictures with the date on the wall are call_room_late_words.py's.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import setkit as sk  # noqa: E402
import call_room as room  # noqa: E402
import call_room_layers as ly  # noqa: E402
import call_room_mats as mt  # noqa: E402
import call_room_set as st  # noqa: E402

EXPOSURE = room.EXPOSURE
DAY = (0.50, 0.68, 1.0)                                        # the end of the daylight
HAZE = 0.011
CAMERAS = {n: dict(room.CAMERAS[n]) for n in ("listen", "wide")}
MIX = {
    "listen": (dict(window=(2.2, 1.7, 1.25), day=1.0, rim=7.0, rim_c=6.0, room=(1.0, 1.5, 1.9), lap_light=2.4, lap_stand=0.10), {}),
    "wide": (dict(window=(2.2, 1.7, 1.25), day=1.0, rim=7.0, rim_c=6.0, room=(1.0, 1.5, 1.9), lap_light=2.4, lap_stand=0.10), {}),
}
SCREEN = (0.046, -0.74, 0.80)                                  # what they all look at


# ---------------------------------------------------------------- the people
def _face(rig):
    """Which way a head looks, in the world: against the head bone's own Y."""
    return -((rig.matrix_world @ rig.pose.bones["head"].matrix).to_3x3() @ Vector((0, 1, 0))).normalized()


def heads(who=("agent_b", "agent_c"), at=SCREEN, yaw=0.9, pitch=0.55, neck=0.35):
    """Turn a head toward `at`: this much of the way round, this much of the way down, the upper neck's share first. The
    collar stands on the lower neck, which stays as it is, so no cloth is touched."""
    for cid in who:
        rig = bpy.data.objects.get(f"{cid}_rig")
        if rig is None:
            continue
        P = rig.pose.bones
        eye = rig.matrix_world @ P["head"].head + Vector((0, 0, 0.09))
        f, d = _face(rig), (Vector(at) - eye).normalized()
        turn = (math.atan2(d.y, d.x) - math.atan2(f.y, f.x) + math.pi) % (2 * math.pi) - math.pi
        down = math.asin(d.z) - math.asin(f.z)
        turn, down = turn * yaw, down * pitch
        for bone, share in (("neck_02", neck), ("head", 1.0 - neck)):
            f = _face(rig)
            side = Vector((f.x, f.y, 0)).normalized().cross(Vector((0, 0, 1)))         # up is a positive turn about this
            pb, W = P[bone], rig.matrix_world
            M0 = W @ pb.matrix
            p = M0.translation.copy()
            R = Matrix.Rotation(turn * share, 4, "Z") @ Matrix.Rotation(down * share, 4, side)
            pb.matrix = W.inverted() @ (Matrix.Translation(p) @ R @ Matrix.Translation(-p) @ M0)
            bpy.context.view_layer.update()
        print(f"LATE {cid}: head turned {math.degrees(turn):.0f} degrees round, {math.degrees(down):.0f} up", flush=True)


def skin():
    """Pores, blotches and an uneven gloss over the cast's own skin maps (there is no light under the skin to take away)."""
    for m in {s.material for o in bpy.data.objects if o.name.endswith("_Fitted_body") for s in o.material_slots if s.material}:
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        o = mt._obj(nt)
        for n in nt.nodes:
            if n.type == "NORMAL_MAP":
                n.inputs["Strength"].default_value = 1.5
        col, rough, nor = (b.inputs[k].links[0].from_socket for k in ("Base Color", "Roughness", "Normal"))
        blotch = mt._maprange(nt, mt._noise(nt, o, 70.0, 4.0, 0.62), 0.32, 0.68, 0.0, 1.0)
        c = mt._mix(nt, blotch, (0.74, 0.70, 0.68), (1.10, 1.02, 0.97))
        c = mt._mix(nt, 1.0, col, c, "MULTIPLY")
        pore = mt._noise(nt, o, 620.0, 3.0, 0.65)
        c = mt._mix(nt, mt._maprange(nt, pore, 0.54, 0.72, 0.0, 0.30), c, (0.050, 0.022, 0.014))
        mt._link(nt, c, b.inputs["Base Color"])
        r = mt._math(nt, "ADD", mt._math(nt, "MULTIPLY", rough, 0.72), mt._maprange(nt, mt._noise(nt, o, 260.0, 3.0, 0.6), 0.32, 0.68, 0.10, 0.34), clamp=True)
        mt._link(nt, r, b.inputs["Roughness"])
        bump = mt._n(nt, "ShaderNodeBump")
        bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.55, 0.0009
        mt._link(nt, mt._math(nt, "ADD", pore, mt._math(nt, "MULTIPLY", mt._noise(nt, o, 240.0, 3.0, 0.6), 0.8)), bump.inputs["Height"])
        mt._link(nt, nor, bump.inputs["Normal"])
        mt._link(nt, bump.outputs["Normal"], b.inputs["Normal"])
        b.inputs["Specular IOR Level"].default_value = 0.42


# ---------------------------------------------------------------- the light
def _people(*cids):
    return [o for o in bpy.context.scene.objects if o.get("call_room_cast") in cids]


def _link(light, people, state):
    col = bpy.data.collections.new(f"{light.name} {state.lower()}")
    for o in people:
        col.objects.link(o)
    for c in col.collection_objects:
        c.light_linking.link_state = state
    light.light_linking.receiver_collection = col


def lights():
    c = Vector(((st.WIN["x0"] + st.WIN["x1"]) / 2, st.R["y1"], 1.6))
    h, el = Vector((0.66, 0.75, 0)).normalized(), math.radians(11.0)
    day = st.spot("day", c + h * 12.0 + Vector((0, 0, 12.0 * math.tan(el))), c, 26000.0, DAY, 44.0, 0.15, 0.020)
    ly.group("day", day)
    lap = st.LIGHTS["lap_light"]
    two = lap.copy()                                           # what of the laptop's light reaches the two who stand
    two.data, two.name = lap.data.copy(), "lap_stand"
    bpy.context.scene.collection.objects.link(two)
    ly.group("lap_stand", two)
    if _people("agent_a", "agent_b", "agent_c"):
        _link(day, _people("agent_a", "agent_b", "agent_c"), "EXCLUDE")
        _link(two, _people("agent_b", "agent_c"), "INCLUDE")
    for nd in bpy.data.objects["room_haze"].active_material.node_tree.nodes:
        if "Density" in nd.inputs:
            nd.inputs["Density"].default_value = HAZE


def relight(cast=True):
    """What makes call_room's finished scene this one."""
    room.CAMERAS.update(CAMERAS)
    room.MIX.update(MIX)
    if cast:
        heads()
        skin()
    lights()


def build(cast=True):
    room.build(cast=cast)
    relight(cast)


def frame_metadata(name, scene, resolution):
    return sk.plate_optics(name, scene, resolution)
