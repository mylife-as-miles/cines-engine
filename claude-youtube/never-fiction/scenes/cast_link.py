"""Put a finished person into a set. The only way people enter a stage of this film.

    import cast_link
    him = cast_link.place("student", "trolley", at="student_spot")          # on a marked place of the set (an empty)
    she = cast_link.place("maria", "window", loc=(-0.08, 0.48, 0), turn=180)     # or by numbers: turn in degrees about Z

Everybody is a file scenes/cast/assemble.py makes, $CAST_OUT/<who>-<pose>.blend (outside Git: it holds Epic-derived geometry),
and in it looks along -Y with the shoes on z = 0. A mark's -Y looks the way the person looks; the mark of somebody who sits is
at the height of the seat, and place() sees to that by itself. Clothes and hair are draped for that one pose and for the seat and
table of cast_spec.json ("props"): never bend, scale or re-pose a person, and give them furniture of those heights.

him.root        the empty that carries them (already placed)          him.objects     everything that came with them
him.show(False) hides them in the picture (and True shows them)       him.joint("hand_l")   where a joint is, in the world
him.phone       the phone they hold, or None; him.glow(4.0) lights its screen, him.screen() gives its middle and the way it faces

Some can move a little (scenes/cast/second.py: clothes, hair, skin and what they hold go from a first to a second state together):
him.moves(1, 96)            from the first to the second state between two frames, easing in and out (moves(1, 96, 1, 0) goes back)
him.breathes(1, 240)        there and back every 4.2 s, for somebody sitting still;  him.second(0.5) sets it by hand
him.can_move                False where a file has no second state          officer.torch(25) gives an officer's torch its light, in watts

Maria and the student are seen from behind only: call him.behind(camera location) for every camera that has them in the picture;
it raises when a camera stands less than 100 degrees from the way they face. Poses there are: cast_link.poses().
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("CAST_OUT", "/home/user/cast/out")
SPEC = json.load(open(os.path.join(HERE, "cast", "cast_spec.json")))["characters"]


def made(who, pose):
    """The file of a person in a pose; where the pose was made again with real folds in the cloth, that one."""
    folds = os.path.join(OUT, f"{who}-{pose}-folds.blend")
    return folds if os.path.exists(folds) else os.path.join(OUT, f"{who}-{pose}.blend")


def poses():
    """{who: [pose, ...]} of everybody who is finished."""
    have = {}
    for who in SPEC:
        for p in SPEC[who]["poses"]:
            if os.path.exists(made(who, p)):
                have.setdefault(who, []).append(p)
    return have


class Person:
    def __init__(self, who, pose):
        self.who, self.pose, self.spec = who, pose, SPEC[who]["poses"].get(pose.split("-")[0], {})      # "trolley-folds": the trolley pose in another cloth
        self.root, self.objects, self.phone, self.rig = None, [], None, None

    def front(self):
        """The way they face, level."""
        d = self.root.matrix_world.to_3x3() @ Vector((0, -1, 0))
        return Vector((d.x, d.y, 0)).normalized()

    def joint(self, name):
        return self.rig.matrix_world @ self.rig.pose.bones[name].head

    def show(self, on=True):
        for o in self.objects:
            if not o.get("never_rendered"):
                o.hide_render = not on

    def behind(self, camera):
        """How far a camera (the object, or its place) is from the way they face, in degrees; refuses what would show a face that
        is never shown."""
        at = camera.matrix_world.translation if hasattr(camera, "matrix_world") else Vector(camera)
        d = at - self.joint("head")
        a = math.degrees(self.front().angle(Vector((d.x, d.y, 0)).normalized()))
        if SPEC[self.who].get("behind") and a < 100:
            raise ValueError(f"{self.who} is seen from behind only: this camera is {a:.0f} degrees from the way they face")
        return a

    @property
    def can_move(self):
        return "second" in self.root.keys()

    def second(self, t, frame=None):
        """How far this person is between the two states (0 to 1); with a frame, a key there."""
        if not self.can_move:
            raise ValueError(f"{self.who} {self.pose} has no second state")
        self.root["second"] = float(t)
        if frame is not None:
            self.root.keyframe_insert('["second"]', frame=frame)
        self.root.update_tag()

    def moves(self, start, end, a=0.0, b=1.0):
        """One slow movement: slow out, slow in (eleven keys on a cosine, straight between them)."""
        for i in range(11):
            u = i / 10
            self.second(a + (b - a) * (0.5 - 0.5 * math.cos(math.pi * u)), start + (end - start) * u)

    def breathes(self, start, end, every=4.2, deep=1.0):
        """Breathing: in a little quicker than out, never twice the same."""
        fps = bpy.context.scene.render.fps
        n, k = every * fps, 0
        f = start
        while f <= end + n:
            long = n * (1 + 0.10 * math.sin(2.3 * k))
            for u, v in ((0, 0), (0.10, 0.10), (0.25, 0.62), (0.38, 0.96), (0.44, 1.0), (0.52, 0.93), (0.68, 0.45), (0.84, 0.08), (0.94, 0.0)):
                self.second(deep * v * (1 - 0.12 * (k % 2)), f + long * u)
            f, k = f + long, k + 1

    def torch(self, watts):
        """Light in the torch this person holds: the beam, and its glass."""
        for o in self.objects:
            if o.type == "LIGHT" and "torch" in o.name:
                o.data.energy = watts
            if o.type == "MESH" and "torch" in o.name:
                for s in o.material_slots:
                    if s.material and s.material.name.startswith("torch glass"):
                        s.material.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 40.0 if watts else 0.0

    def screen(self):
        """(middle, way it faces) of the phone's screen, in the world."""
        m = self.phone.matrix_world
        return m @ Vector((0, 0, 0.004)), (m.to_3x3() @ Vector((0, 0, 1))).normalized()

    def glow(self, strength, colour=(0.66, 0.82, 1.0)):
        for s in self.phone.material_slots:
            if s.material and s.material.name.startswith("phone screen"):
                b = s.material.node_tree.nodes["Principled BSDF"]
                b.inputs["Emission Color"].default_value = (*colour, 1)
                b.inputs["Emission Strength"].default_value = strength


def place(who, pose, at=None, loc=(0, 0, 0), turn=0.0, name=None):
    path = made(who, name or pose)
    if not os.path.exists(path):
        raise FileNotFoundError(f"{path} is not made yet (finished people: {poses()})")
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = list(src.objects)
    p = Person(who, pose)
    col = bpy.data.collections.new(f"cast {who} {pose}")
    bpy.context.scene.collection.children.link(col)
    p.objects = [o for o in dst.objects if o is not None]
    for o in p.objects:
        col.objects.link(o)
        if o.hide_render:
            o["never_rendered"] = True
    p.root = next(o for o in p.objects if o.parent is None and o.name.startswith(f"Cast {who}"))
    p.rig = next(o for o in p.objects if o.type == "ARMATURE")
    p.phone = next((o for o in p.objects if "phone" in o.name), None)
    if at is not None:
        mark = bpy.data.objects[at] if isinstance(at, str) else at
        bpy.context.view_layer.update()
        where, way = mark.matrix_world.translation.copy(), mark.matrix_world.to_euler().z
        seat = p.spec.get("props", {}).get("seat")
        if seat and where.z > 0.05:                                # the mark lies on the seat, the person's own z = 0 on the floor
            where.z -= seat[1][2]
    else:
        where, way = Vector(loc), math.radians(turn)
    p.root.matrix_world = Matrix.Translation(where) @ Matrix.Rotation(way, 4, "Z")
    bpy.context.view_layer.update()
    sys.path.insert(0, os.path.join(HERE, "cast"))
    import whole
    whole.stop_if_not(p.root)                                      # an arm or a leg with a gap in it is never rendered
    return p
