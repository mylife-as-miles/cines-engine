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


def skin_over_cloth(holder, deep=0.012):
    """Looked at from outside: places where a camera meets skin although cloth lies just under it. Hands and feet are not asked about
    (they lie on cloth, and in shoes). Returns their points in world axes."""
    rig = next(o for o in holder.children_recursive if o.type == "ARMATURE")
    at = lambda n: np.array(rig.matrix_world @ rig.pose.bones[n].head)      # noqa: E731
    dg = bpy.context.evaluated_depsgraph_get()
    body, V, F = None, [], []
    for o in holder.children_recursive:
        if o.type != "MESH" or o.hide_render or any(w in o.name for w in NOT_BODY):
            continue
        skin = any(m and "Character surface" in m.name for m in o.data.materials)
        if not skin and not o.name.startswith(holder.name.split()[1].split(".")[0] + "_"):
            continue
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        M = np.array(o.matrix_world)
        p, n = np.empty(3 * len(me.vertices), np.float32), np.empty(3 * len(me.vertices), np.float32)
        me.vertices.foreach_get("co", p)
        me.vertex_normals.foreach_get("vector", n)
        p = p.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        if skin:
            body = (p, n.reshape(-1, 3) @ M[:3, :3].T)
        else:
            me.calc_loop_triangles()
            t = np.empty(3 * len(me.loop_triangles), np.int32)
            me.loop_triangles.foreach_get("vertices", t)
            F.append(t.reshape(-1, 3) + sum(len(v) for v in V))
            V.append(p)
        e.to_mesh_clear()
    if body is None or not V:
        return np.zeros((0, 3))
    P, N = body
    ask = P[:, 2] > max(at("foot_l")[2], at("foot_r")[2]) + 0.04
    for sd in "lr":
        E, W = at(f"lowerarm_{sd}"), at(f"hand_{sd}")
        ask &= ~(((P - W) @ ((W - E) / np.linalg.norm(W - E)) > -0.03) & (np.linalg.norm(P - W, axis=1) < 0.25))
    cloth, out = BVHTree.FromPolygons(np.vstack(V).tolist(), np.vstack(F).tolist()), []
    for i in np.flatnonzero(ask):
        p, n = Vector(P[i]), Vector(N[i])
        if cloth.ray_cast(p - n * 0.0002, -n, deep)[0] is not None and cloth.ray_cast(p + n * 0.0004, n, 0.5)[0] is None:
            out.append(i)
    return P[out]


def stop_if_not(holder, share=0.03, strict=False):
    """Nobody is shown with a gap in an arm or a leg, and (strict: when a file is built) nobody with skin on the outside of their clothes."""
    bare = skin_over_cloth(holder)
    if len(bare):
        print(f"OUTSIDE {holder.name}: {len(bare)} points of skin come before the cloth, from {bare.min(0).round(3).tolist()} to {bare.max(0).round(3).tolist()}")
    if strict and len(bare) > 8:
        raise SystemExit(f"{holder.name} has holes: skin lies on the outside of the cloth at {bare[:: max(1, len(bare) // 6)].round(3).tolist()}. Nothing is saved.")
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
