"""Load a Beyond Engine "Rigged model" GLB in Blender and pose it.

The editor's rigged export is a Y-up glTF in metres whose bind pose is the pose shown in the editor at export
(an Unreal-style skeleton: root, pelvis, spine_01-05, neck_01-02, head, clavicle/upperarm/lowerarm/hand, fingers,
thigh/calf/foot/ball, plus twist and corrective helper bones that are not driven here). The body and garments are
skinned; the eyes, teeth, brows, lashes and baked hair cards are parented to the head bone.

Everything is posed by rotating bones in WORLD space about their heads (rot_world, aim), so a pose reads as
"turn the forearm 30 degrees about the world X axis", independent of the importer's bone rolls. A two-bone arm
solve (reach) puts a wrist on a point with the elbow toward a pole, as the channel's cast helpers do.

No Epic data lives in this file; it only reads the GLB the user exports.
"""
import math
import re

import bpy  # noqa: F401  (first)
from mathutils import Matrix, Vector


def load(path, name):
    """Import one GLB into the current scene under an empty called `name`; returns (holder, armature, meshes)."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    junk = [o for o in new if o.type == "MESH" and o.parent is None]   # the importer's bone display shape
    new = [o for o in new if o not in junk]
    for o in junk:
        bpy.data.objects.remove(o, do_unlink=True)
    arm = next(o for o in new if o.type == "ARMATURE")
    top = arm.parent
    holder = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(holder)
    top.parent = holder
    arm.name = name + "_rig"
    for o in new:
        if o.type == "MESH":
            o.name = name + "_" + o.name.replace(" ", "_")
    bpy.context.view_layer.update()
    meshes = [o for o in new if o.type == "MESH" and o.name in bpy.data.objects]
    arm.data.pose_position = "POSE"
    return holder, arm, meshes


def eval_points(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    mw = obj.matrix_world
    pts = [mw @ v.co for v in me.vertices]
    ev.to_mesh_clear()
    return pts


def lowest_z(objs):
    bpy.context.view_layer.update()
    return min(p.z for o in objs for p in eval_points(o))


def ground(holder, objs, z=0.0):
    """Move the holder so the lowest point of objs sits at z."""
    holder.location.z += z - lowest_z(objs)
    bpy.context.view_layer.update()


def bone_head(arm, name):
    return arm.matrix_world @ arm.pose.bones[name].head


def bone_tail(arm, name):
    return arm.matrix_world @ arm.pose.bones[name].tail


def _arm_space(arm, v):
    return arm.matrix_world.inverted().to_3x3() @ v


def rot_world(arm, name, axis, deg):
    """Rotate pose bone `name` by deg about a world-space axis through its head."""
    pb = arm.pose.bones[name]
    ax = _arm_space(arm, Vector(axis)).normalized()
    m = pb.matrix.copy()
    h = m.to_translation()
    pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, ax) @ Matrix.Translation(-h) @ m
    bpy.context.view_layer.update()


# The exported rig's bones do not point along the limbs (their local Y is square to the limb: the UE axes come
# through the importer as they are), so every direction below is measured joint to joint instead.
CHILD = {"upperarm": "lowerarm", "lowerarm": "hand", "hand": "middle_01", "thigh": "calf", "calf": "foot",
         "foot": "ball", "neck_01": "neck_02", "neck_02": "head", "spine_01": "spine_02", "spine_02": "spine_03",
         "spine_03": "spine_04", "spine_04": "spine_05", "spine_05": "neck_01", "clavicle": "upperarm"}


def child_of(name):
    m = re.match(r"(.*?)_([lr])$", name)
    base, side = (m.group(1), m.group(2)) if m else (name, None)
    if base in CHILD:
        c = CHILD[base]
        return f"{c}_{side}" if side and not c.startswith(("neck", "head", "spine")) else c
    m = re.match(r"(thumb|index|middle|ring|pinky)_0([12])_([lr])$", name)
    if m:
        return f"{m.group(1)}_0{int(m.group(2)) + 1}_{m.group(3)}"
    return None


def limb_dir(arm, name):
    """World direction along a bone: toward its child joint (or along its parent's line for a last phalanx)."""
    c = child_of(name)
    if c and c in arm.pose.bones:
        return (bone_head(arm, c) - bone_head(arm, name)).normalized()
    m = re.match(r"(thumb|index|middle|ring|pinky)_03_([lr])$", name)
    if m:
        p = f"{m.group(1)}_02_{m.group(2)}"
        return (bone_head(arm, name) - bone_head(arm, p)).normalized()
    pb = arm.pose.bones[name]
    return (arm.matrix_world.to_3x3() @ pb.matrix.to_3x3() @ Vector((0, 1, 0))).normalized()


def aim(arm, name, direction):
    """Turn bone `name` (shortest arc) so its joint-to-child line points along a world direction."""
    cur = limb_dir(arm, name)
    want = Vector(direction).normalized()
    ang = math.degrees(cur.angle(want)) if cur.length and want.length else 0.0
    if ang < 1e-4:
        return
    axis = cur.cross(want)
    if axis.length < 1e-9:
        return
    rot_world(arm, name, axis.normalized(), ang)


def twist(arm, name, deg):
    """Roll a bone about its own limb line."""
    rot_world(arm, name, limb_dir(arm, name), deg)


def reach(arm, side, target, pole):
    """Two-bone solve: wrist (hand_<side> head) onto `target`, elbow bent toward the world point `pole`."""
    up, lo, hand = f"upperarm_{side}", f"lowerarm_{side}", f"hand_{side}"
    return reach_chain(arm, up, lo, hand, target, pole)


def reach_chain(arm, up, lo, end, target, pole):
    s = bone_head(arm, up)
    a = (bone_head(arm, lo) - s).length
    b = (bone_head(arm, end) - bone_head(arm, lo)).length
    t = Vector(target)
    d = t - s
    dist = min(d.length, (a + b) * 0.999)
    d.normalize()
    cos_a = (a * a + dist * dist - b * b) / (2 * a * dist)
    ang = math.acos(max(-1.0, min(1.0, cos_a)))
    pv = Vector(pole) - s
    pv = (pv - d * pv.dot(d)).normalized()
    elbow = s + d * (a * math.cos(ang)) + pv * (a * math.sin(ang))
    wrist = s + d * dist
    aim(arm, up, elbow - s)
    aim(arm, lo, wrist - bone_head(arm, lo))
    return bone_head(arm, end)


def palm_frame(arm, side):
    """World vectors of a hand: forward (wrist to middle knuckle), across (index to pinky knuckles), palm normal
    (out of the palm)."""
    w = bone_head(arm, f"hand_{side}")
    mid = bone_head(arm, f"middle_01_{side}")
    across = bone_head(arm, f"pinky_01_{side}") - bone_head(arm, f"index_01_{side}")
    fwd = (mid - w).normalized()
    normal = across.cross(fwd).normalized()     # out of the palm (checked: palms set to face down do)
    if side == "r":
        normal = -normal
    return fwd, across.normalized(), normal


FINGERS = ("index", "middle", "ring", "pinky")


def curl(arm, side, amount=(25, 35, 25), thumb=(10, 15, 10), spread=None, sign=1.0):
    """Bend the fingers (degrees per joint, root first) toward the palm, and the thumb."""
    for f in FINGERS:
        for i, deg in enumerate(amount, 1):
            n = f"{f}_0{i}_{side}"
            if n not in arm.pose.bones:
                continue
            fwd = limb_dir(arm, n)
            _, across, normal = palm_frame(arm, side)
            axis = fwd.cross(normal).normalized()
            rot_world(arm, n, axis, sign * deg)
    for i, deg in enumerate(thumb, 1):
        n = f"thumb_0{i}_{side}"
        fwd = limb_dir(arm, n)
        _, _, normal = palm_frame(arm, side)
        rot_world(arm, n, fwd.cross(normal).normalized(), sign * deg)


def world_bone_positions(arm, names):
    return {n: bone_head(arm, n) for n in names if n in arm.pose.bones}
