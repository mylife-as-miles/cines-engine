"""Cast sheet: the film's whole cast (scenes/people.py) on a plain dark floor, so every stage shows the same people.

Four islands on one floor, far apart so no camera sees another island's people from the front, each lit by one soft
key and one rim light:

    lineup (origin)   the adults standing in a row, facing -Y: deputy 0, agent 2, agent 0 (arms folded), the parent
                      (phone at the ear), the mother (porch pose), agent 1 (by a window, hand on a jamb), deputy 1 (cap);
                      the teen stands apart at x = 4.7, y = 1.1, outside the front camera, facing away from it
    teens (-10, 0)    the teen seated on the floor (sit_floor) and, 1.7 m in front of her, on a bed edge (sit_edge)
    agents (10, 0)    the three agents seated, leaning in to listen, facing the camera
    desk (-10, 10)    deputy 0's twin at a desk, seen from behind (deputy_desk camera)

Cameras: lineup_front, lineup_back, teen_back, teen_side, parent_call, agents, deputy_desk.
face_check() ray-casts every camera to the teen's face (the darkened front of her head) and reports any it can see.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
import setkit as sk  # noqa: E402

EXPOSURE = -1.5

LINEUP_X = {"DeputyA": -2.85, "AgentC": -1.9, "AgentA": -0.95, "Parent": 0.0, "Mother": 0.95, "AgentB": 1.9,
            "DeputyB": 3.1}
TEEN_STAND = (4.7, 1.1)
TEENS = (-10.0, 0.0)
EDGE_DY = -1.7
AGENTS_AT = (10.0, 0.0)
DESK_AT = (-10.0, 10.0)

CAMERAS = {
    "lineup_front": dict(loc=(0.12, -8.2, 1.45), aim=(0.12, 0.0, 0.95), lens=38, focus=None, fstop=8.0),
    "lineup_back": dict(loc=(0.95, 8.6, 1.65), aim=(0.95, 0.0, 0.92), lens=32, focus=None, fstop=8.0),
    "teen_back": dict(loc=(-9.62, 1.3, 1.32), aim=(-10.0, -0.12, 0.5), lens=50, focus="Teen_hood", fstop=4.0),
    "teen_side": dict(loc=(-12.75, -0.95, 0.78), aim=(-10.0, -0.95, 0.6), lens=40, focus=None, fstop=6.0),
    "parent_call": dict(loc=(-0.5, 1.15, 1.72), aim=(-0.1, 0.0, 1.47), lens=55, focus="Parent_phone", fstop=4.0),
    "agents": dict(loc=(10.0, -3.7, 1.3), aim=(10.0, 0.0, 0.82), lens=40, focus=None, fstop=6.0),
    "deputy_desk": dict(loc=(-9.35, 12.5, 1.6), aim=(-10.0, 9.7, 0.9), lens=40, focus=None, fstop=6.0),
}


def _aim_light(name, loc, target, size, energy, colour=(0.86, 0.9, 1.0)):
    li = sk.area_light(name, loc, size, energy, colour)
    li.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return li


def _floor():
    def build(nt, b):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 3.0
        nz.inputs["Detail"].default_value = 6.0
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color = (0.026, 0.027, 0.03, 1)
        cr.color_ramp.elements[1].color = (0.04, 0.041, 0.045, 1)
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    m = sk.mat("cast floor", (0.035, 0.036, 0.04), 0.72, nodes=build)
    sk.box("floor", (60, 60, 0.02), (0, 0, -0.01), m)


def _local(holder, p):
    return holder.matrix_world @ Vector(p)


def build(cast=True):
    _floor()
    furniture = sk.mat("furniture", (0.06, 0.062, 0.066), 0.7)
    cloth = sk.mat("bed cover", (0.1, 0.102, 0.108), 0.9)
    wood = sk.mat("jamb", (0.11, 0.1, 0.09), 0.6)

    # lights: one soft key and one rim per island
    _aim_light("key_lineup", (-2.5, -5.5, 4.2), (0.2, 0, 1.0), (3.5, 1.5), 1500)
    _aim_light("rim_lineup", (2.5, 4.5, 3.6), (0.4, 0, 1.2), (3.0, 1.0), 900)
    tx, ty = TEENS
    _aim_light("key_teens", (tx - 2.2, ty - 2.6, 2.6), (tx, ty - 0.9, 0.5), (1.4, 1.4), 280)
    _aim_light("rim_teens", (tx + 1.6, ty + 2.0, 2.2), (tx, ty - 0.8, 0.6), (1.2, 0.6), 220)
    ax, ay = AGENTS_AT
    _aim_light("key_agents", (ax - 2.2, ay - 3.0, 2.8), (ax, ay, 0.9), (1.8, 1.4), 420)
    _aim_light("rim_agents", (ax + 1.8, ay + 2.4, 2.6), (ax, ay, 1.0), (1.4, 0.6), 300)
    dx, dy = DESK_AT
    _aim_light("key_desk", (dx - 1.8, dy - 1.2, 2.4), (dx, dy - 0.5, 0.8), (1.0, 1.0), 200)
    _aim_light("rim_desk", (dx + 1.6, dy + 2.0, 2.4), (dx, dy, 1.0), (1.2, 0.6), 220)

    # furniture
    sk.box("bed_base", (1.9, 0.9, 0.3), (tx, ty + EDGE_DY - 0.18 + 0.45, 0.15), furniture, bevel=0.01)
    sk.box("bed_mattress", (1.88, 0.88, 0.15), (tx, ty + EDGE_DY - 0.18 + 0.45, 0.375), cloth, bevel=0.03)
    if not cast:
        return
    import people

    # --- the lineup
    who = {}
    who["DeputyA"] = people.deputy("DeputyA", 0)
    people.stand(who["DeputyA"])
    who["AgentC"] = people.agent("AgentC", 2)
    people.stand(who["AgentC"], head=(2, 6))
    who["AgentA"] = people.agent("AgentA", 0)
    people.fold_arms(who["AgentA"])
    who["Parent"] = people.parent_("Parent")
    people.phone_call(who["Parent"])
    who["Mother"] = people.mother("Mother")
    people.porch(who["Mother"])
    who["AgentB"] = people.agent("AgentB", 1)
    rest = people.window(who["AgentB"], side=1)
    who["DeputyB"] = people.deputy("DeputyB", 1, cap=True)
    people.stand(who["DeputyB"], head=(3, -5))
    for n, h in who.items():
        h.location.x = LINEUP_X[n]
        print(f"CAST height {n}: {people.height_of(h):.3f} m", flush=True)
    sk.box("window_jamb", (0.09, 0.14, 2.2), (LINEUP_X["AgentB"] + rest.x + 0.045, rest.y, 1.1), wood, bevel=0.006)

    t = people.teen("Teen", pose="stand")
    print(f"CAST height Teen: {people.height_of(t):.3f} m", flush=True)
    t.location.x, t.location.y = TEEN_STAND

    # --- the teen seated, twice
    tf = people.teen("TeenFloor", pose="sit_floor")
    tf.location.x, tf.location.y = TEENS
    te = people.teen("TeenEdge", pose="sit_edge", seat_z=0.45)
    te.location.x, te.location.y = tx, ty + EDGE_DY

    # --- the agents listening
    for i, (name, v, ox, oy, turn) in enumerate((("AgentA2", 0, -0.85, 0.12, -12), ("AgentB2", 1, 0.0, 0.0, 0),
                                                  ("AgentC2", 2, 0.85, 0.12, 12))):
        h = people.agent(name, v)
        people.listen(h, seat_z=0.46, lean=(18, 22, 16)[i], head=((-12, -8), (-14, 4), (-10, 6))[i])
        h.location.x, h.location.y = ax + ox, ay + oy
        h.rotation_euler.z = math.radians(turn)
        bpy.context.view_layer.update()
        c = _local(h, (0, 0.06, 0))
        stool = sk.box(f"stool_{name}", (0.44, 0.42, 0.06), (c.x, c.y, 0.43), furniture, bevel=0.012)
        stool.rotation_euler.z = math.radians(turn)
        for sx in (-0.19, 0.19):
            for sy in (-0.17, 0.17):
                p = _local(h, (sx, 0.06 + sy, 0))
                sk.box(f"stool_leg_{name}_{sx}_{sy}", (0.035, 0.035, 0.40), (p.x, p.y, 0.2), furniture, bevel=0.004)

    # --- a deputy at a desk, from behind
    dd = people.deputy("DeputyDesk", 0)
    edge = people.at_desk(dd, seat_z=0.47, desk_z=0.76)
    dd.location.x, dd.location.y = DESK_AT
    sk.box("desk_top", (1.4, 0.75, 0.04), (dx, dy + edge - 0.375, 0.74), furniture, bevel=0.006)
    for sx in (-0.65, 0.65):
        sk.box(f"desk_side_{sx}", (0.04, 0.7, 0.72), (dx + sx, dy + edge - 0.375, 0.36), furniture, bevel=0.004)
    sk.box("desk_chair", (0.46, 0.44, 0.06), (dx, dy + 0.06, 0.44), furniture, bevel=0.012)
    sk.box("desk_chair_back", (0.44, 0.05, 0.5), (dx, dy + 0.31, 0.72), furniture, bevel=0.01)
    for sx in (-0.2, 0.2):
        for sy in (-0.18, 0.18):
            sk.box(f"desk_chair_leg_{sx}_{sy}", (0.035, 0.035, 0.41), (dx + sx, dy + 0.06 + sy, 0.205), furniture,
                   bevel=0.004)
    sk.box("desk_papers", (0.3, 0.22, 0.004), (dx + 0.05, dy + edge - 0.3, 0.762),
           sk.mat("paper", (0.5, 0.49, 0.47), 0.9))
    # fourteen people in one scene: one render-time subdivision level is enough (memory is shared by every agent);
    # the hoods keep two, they are judged close up
    for o in bpy.data.objects:
        for md in o.modifiers:
            if md.type == "SUBSURF" and "_hood" not in o.name:
                md.render_levels = min(md.render_levels, 1)
    bpy.context.view_layer.update()


def face_check(res=(1280, 720)):
    """For each camera, how many points of every teen's face it can see (should be 0 everywhere)."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    dg = bpy.context.evaluated_depsgraph_get()
    faces = {}
    for name in ("Teen", "TeenFloor", "TeenEdge"):
        body = bpy.data.objects[f"{name}_body"]
        ev = body.evaluated_get(dg)
        me = ev.to_mesh()
        dark = [i for i, m in enumerate(me.materials) if m and "shadowed face" in m.name]
        faces[name] = (body, [ev.matrix_world @ p.center for p in me.polygons if p.material_index in dark])
        ev.to_mesh_clear()
    report = {}
    for cam_name, c in CAMERAS.items():
        cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35))
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        origin = cam.matrix_world.translation
        for name, (body, pts) in faces.items():
            seen = 0
            for p in pts:
                v = world_to_camera_view(sc, cam, p)
                if not (0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0):
                    continue
                d = p - origin
                hit, loc, _, _, obj, _ = sc.ray_cast(dg, origin, d.normalized(), distance=d.length + 0.01)
                if hit and obj.name == body.name and (loc - p).length < 0.006:
                    seen += 1
            report[(cam_name, name)] = (seen, len(pts))
        for o in [o for o in bpy.data.objects if o.type == "CAMERA" or o.name.startswith("aim")]:
            bpy.data.objects.remove(o, do_unlink=True)
    for (cam_name, name), (seen, n) in report.items():
        print(f"FACECHECK {cam_name:13s} {name:10s} visible face points {seen} of {n}", flush=True)
    return report
