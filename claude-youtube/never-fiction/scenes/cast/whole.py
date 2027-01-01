"""Before a person is saved or rendered: is every limb one connected piece? From every point of the bones inside arms, legs, neck
and trunk, rays go out on all sides; each has to meet cloth or skin close by. Where one gets out there is a hole between a
garment's opening and the skin, and some camera would look through it at the background. Blender only.

    "$BPY" -I whole.py -- file.blend [...]                          looks at finished files
    import whole; whole.stop_if_not(holder)                          stops a build or a render (SystemExit)
"""
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

LIMBS = [(f"{n}_{sd}", a, b, t0, t1) for sd in "lr" for n, a, b, t0, t1 in (
    ("upper arm", "upperarm", "lowerarm", 0.22, 1.0), ("forearm", "lowerarm", "hand", 0.0, 1.0), ("thigh", "thigh", "calf", 0.22, 1.0),
    ("shin", "calf", "foot", 0.0, 0.96))] + [("neck", "neck_01", "head", 0.0, 0.8), ("trunk", "pelvis", "spine_05", 0.0, 1.0)]
NOT_BODY = ("phone", "torch", "dressing")


def surface(holder):
    """Everything of the person that a camera sees, hair and things in the hand left out."""
    dg = bpy.context.evaluated_depsgraph_get()
    V, F = [], []
    for o in holder.children_recursive:
        if o.type != "MESH" or o.hide_render or any(w in o.name for w in NOT_BODY):
            continue
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        p = np.empty(3 * len(me.vertices), np.float32)
        me.vertices.foreach_get("co", p)
        M = np.array(e.matrix_world)
        p = p.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        me.calc_loop_triangles()
        t = np.empty(3 * len(me.loop_triangles), np.int32)
        me.loop_triangles.foreach_get("vertices", t)
        F.append(t.reshape(-1, 3) + sum(len(v) for v in V))
        V.append(p)
        e.to_mesh_clear()
    return BVHTree.FromPolygons(np.vstack(V).tolist(), np.vstack(F).tolist())


def holes(holder, step=0.012, around=24, high=(-12, 8, 35)):
    """[(limb, where along it 0..1, share of the looks that go right through)], worst first. high: how far above the level
    the eye stands, in degrees; nobody looks at a person from under the floor."""
    rig = next(o for o in holder.children_recursive if o.type == "ARMATURE")
    at = lambda n: np.array(rig.matrix_world @ rig.pose.bones[n].head)      # noqa: E731
    tree, out = surface(holder), []
    looks = [(np.cos(k) * np.cos(w), np.cos(k) * np.sin(w), np.sin(k)) for k in np.radians(high) for w in np.linspace(0, 2 * np.pi, around, endpoint=False)]
    for name, a, b, t0, t1 in LIMBS:
        sd = f"_{name[-1]}" if name[-2] == "_" else ""
        A, B = at(a + sd), at(b + sd)
        d = (B - A) / np.linalg.norm(B - A)
        mine = [Vector(r) for r in looks if abs(np.dot(r, d)) < 0.87]                  # not along the inside of a sleeve
        for t in np.linspace(t0, t1, max(3, int(np.linalg.norm(B - A) * (t1 - t0) / step))):
            lost = sum(tree.ray_cast(Vector(A + (B - A) * t), r, 4.0)[0] is None for r in mine)
            if lost:
                out.append((name, round(float(t), 2), round(lost / len(mine), 3)))
    return sorted(out, key=lambda h: -h[2])


def stop_if_not(holder, share=0.03):
    """Nobody is shown with a gap in an arm or a leg."""
    bad = [h for h in holes(holder) if h[2] > share]
    if bad:
        limbs = {n: [h[1:] for h in bad if h[0] == n][:4] for n in dict.fromkeys(h[0] for h in bad)}
        raise SystemExit(f"{holder.name} has holes (limb: where along it, share of looks that pass through): {limbs}. Nothing is rendered or saved.")
    print(f"WHOLE {holder.name}: every limb is one closed piece")


if __name__ == "__main__":
    for path in sys.argv[sys.argv.index("--") + 1:]:
        bpy.ops.wm.open_mainfile(filepath=path)
        for h in [o for o in bpy.data.objects if o.name.startswith("Cast ") and o.parent is None]:
            print("HOLES", path.split("/")[-1], [x for x in holes(h) if x[2] > 0.01][:14], flush=True)
