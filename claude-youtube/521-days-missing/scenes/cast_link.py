"""Put a finished cast member into a stage, in the channel's stone look. The only way people enter a V2 stage.

    import cast_link
    who = cast_link.place("agent_b", "stand", loc=(1.2, 0.4, 0), turn_deg=-30)

The people are the .blend files scenes/cast/assemble.py makes ($CAST_OUT, outside Git: they hold Epic-derived geometry).
In its file each stands on z = 0 at about the origin and faces -Y; turn_deg turns them about Z, then loc moves them.

V2's cast: ("agent_a", "seated"), ("agent_b", "stand"), ("agent_c", "stand"), ("parent", "stand"), ("parent",
"call_hold"), ("teen", "sit_floor"). The clothes are draped for that one pose and that pose's furniture: never re-pose or
scale a person. Seated people come with the seat and table they were draped against: match the set's furniture to
who.furniture (sizes in metres, in the person's own space before turn and loc), or keep theirs with furniture=True.

who.root       the empty that carries them (already placed)
who.objects    every object linked
who.phones     the slab phone they hold, if any; its material is replaced with a plain dark one, and
               who.screen_world() gives the centre, normal and size of the phone's screen side for a light
who.furniture  {name: (min xyz, max xyz)} of the props in their file

The teen may only be framed from behind: call check_teen(who, camera_location) for every camera that sees her; it raises
if the camera is less than 100 degrees off her front.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
CAST = os.path.join(HERE, "cast")
OUT = os.environ.get("CAST_OUT", "/home/user/BeyondEngine/Projects/521-cast")


class Person:
    def __init__(self, cid, pose):
        self.cid, self.pose = cid, pose
        self.root, self.objects, self.phones, self.furniture = None, [], [], {}

    def front(self):
        """The way they face, in the world."""
        d = self.root.matrix_world.to_3x3() @ Vector((0, -1, 0))
        return Vector((d.x, d.y, 0)).normalized()

    def screen_world(self):
        """(centre, normal toward the face, (short, long)) of the held phone's screen side, in the world."""
        o = self.phones[0]
        P = [Vector(c) for c in o.bound_box]
        lo = Vector([min(p[i] for p in P) for i in range(3)])
        hi = Vector([max(p[i] for p in P) for i in range(3)])
        s = hi - lo
        thin = min(range(3), key=lambda i: s[i])
        n = Vector((0, 0, 0))
        n[thin] = 1
        N = (o.matrix_world.to_3x3() @ n).normalized()
        c = o.matrix_world @ ((lo + hi) / 2)
        if self.cid + "_rig" in bpy.data.objects:                  # the side nearer the eyes is the screen
            arm = bpy.data.objects[self.cid + "_rig"]
            head = arm.matrix_world @ arm.pose.bones["head"].tail
            if (head - c).dot(N) < 0:
                N = -N
        size = sorted((o.matrix_world.to_3x3() @ Vector([s[i] if i == k else 0 for i in range(3)])).length
                      for k in range(3))
        return c + N * size[0] / 2, N, (size[1], size[2])


def _sheet():
    if CAST not in sys.path:
        sys.path.append(CAST)
    import sheet
    return sheet


def place(cid, pose, loc=(0, 0, 0), turn_deg=0.0, furniture=False, look="color"):
    path = os.path.join(OUT, f"{cid}-{pose}.blend")
    if not os.path.exists(path):
        raise FileNotFoundError(f"{path}: build it with scenes/cast/assemble.py")
    if cid in bpy.data.objects:
        raise ValueError(f"{cid} is already in this scene")
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = list(src.objects)
    who = Person(cid, pose)
    col = bpy.data.collections.new(f"cast {cid}")
    bpy.context.scene.collection.children.link(col)
    for o in dst.objects:
        col.objects.link(o)
    bpy.context.view_layer.update()
    root = bpy.data.objects[cid]
    spin = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(math.radians(turn_deg), 4, "Z")
    for o in list(dst.objects):
        if o.get("cast_prop") and "phone" not in o.name:
            P = [o.matrix_world @ Vector(c) for c in o.bound_box]
            who.furniture[o.name] = (tuple(round(min(p[i] for p in P), 3) for i in range(3)),
                                     tuple(round(max(p[i] for p in P), 3) for i in range(3)))
            if not furniture:
                bpy.data.objects.remove(o, do_unlink=True)
                continue
        who.objects.append(o)
    for o in who.objects:                                          # everything without a parent moves with the root
        if o.parent is None and o is not root:
            o.matrix_world = spin @ o.matrix_world
    root.matrix_world = spin @ root.matrix_world
    bpy.context.view_layer.update()
    who.root = root
    if look == "stone":
        _sheet().stone_look(cid)
    elif look == "color":
        _sheet().color_look(cid)
    for o in who.objects:
        if o.get("cast_prop") and "phone" in o.name:
            m = bpy.data.materials.new(f"{cid} phone")
            m.use_nodes = True
            b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Base Color"].default_value = (0.012, 0.012, 0.014, 1)
            b.inputs["Roughness"].default_value = 0.4
            o.data.materials.clear()
            o.data.materials.append(m)
            who.phones.append(o)
    return who


def check_teen(who, cam_loc):
    d = Vector(cam_loc) - who.root.matrix_world.translation
    a = math.degrees(who.front().angle(Vector((d.x, d.y, 0)).normalized()))
    if who.cid == "teen" and a < 100:
        raise ValueError(f"camera is {a:.0f} degrees off the teen's front: she is seen only from behind")
    return a
