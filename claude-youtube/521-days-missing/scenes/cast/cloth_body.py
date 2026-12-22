"""Export what the solver needs to know about one body: the collision body in the editor's A pose (where garments are
sewn), and the same body carried frame by frame from there into a film pose, with the seat, floor or table it rests on.

    $BPY -I cloth_body.py -- <character> [pose ...]

Writes $CAST_OUT/cloth/<character>-a.npz (form, landmarks) and <character>-<pose>.npz (frames, props). These hold
Epic-derived geometry: they stay outside Git.

The collision body ("form") is a closed voxel remesh of the body's skin. It carries the body's skin weights, so it can
be moved by the rig; the path from the A pose to the film pose turns every joint the short way, and the last frame is
the film pose's own skin, corrective shapes included.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402  (first)
import bmesh  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Quaternion, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import beyond_rig as br  # noqa: E402

SPEC = json.load(open(os.path.join(HERE, "cast_spec.json")))["characters"]
OUT = os.environ.get("CAST_OUT", "/home/user/BeyondEngine/Projects/521-cast")
FRAMES = 48
VOXEL = 0.009
SPREAD = 6.0


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def bone_worlds(arm):
    return {b.name: arm.matrix_world @ b.matrix for b in arm.pose.bones}, {b.name: (b.parent.name if b.parent else None)
                                                                         for b in arm.pose.bones}


def raw_mesh(ob):
    """Undeformed vertices in world space, triangles, and dense skin weights (vertex x bone)."""
    me = ob.data
    n = len(me.vertices)
    P = np.empty(n * 3)
    me.vertices.foreach_get("co", P)
    P = P.reshape(-1, 3) @ np.array(ob.matrix_world.to_3x3()).T + np.array(ob.matrix_world.translation)
    me.calc_loop_triangles()
    T = np.empty(len(me.loop_triangles) * 3, np.int64)
    me.loop_triangles.foreach_get("vertices", T)
    names = [g.name for g in ob.vertex_groups]
    W = np.zeros((n, len(names)), np.float32)
    for v in me.vertices:
        for g in v.groups:
            W[v.index, g.group] = g.weight
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    return P, T.reshape(-1, 3), names, W


def posed_points(ob):
    return np.array([p[:] for p in br.eval_points(ob)])


def form(P, T):
    """The closed collision body: a voxel remesh of the skin."""
    me = bpy.data.meshes.new("form")
    me.from_pydata(P.tolist(), [], T.tolist())
    ob = bpy.data.objects.new("form", me)
    bpy.context.scene.collection.objects.link(ob)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.holes_fill(bm, edges=bm.edges, sides=400)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    m = ob.modifiers.new("r", "REMESH")
    m.mode, m.voxel_size = "VOXEL", VOXEL
    s = ob.modifiers.new("s", "SMOOTH")
    s.factor, s.iterations = 0.5, 4
    t = ob.modifiers.new("t", "TRIANGULATE")
    t.quad_method = "BEAUTY"
    dg = bpy.context.evaluated_depsgraph_get()
    e = ob.evaluated_get(dg).to_mesh()
    Q = np.array([v.co[:] for v in e.vertices])
    F = np.array([p.vertices[:] for p in e.polygons])
    # keep the largest closed piece (eyeballs and mouth pockets go)
    par = np.arange(len(Q))

    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for a, b, c in F:
        ra, rb, rc = find(a), find(b), find(c)
        par[rb] = ra
        par[find(rc)] = ra
    root = np.array([find(i) for i in range(len(Q))])
    big = np.bincount(root).argmax()
    keep = root == big
    idx = -np.ones(len(Q), int)
    idx[keep] = np.arange(keep.sum())
    F = idx[F[keep[F].all(1)]]
    bpy.data.objects.remove(ob, do_unlink=True)
    return Q[keep], F


def bind(Q, P, T):
    bvh = BVHTree.FromPolygons([Vector(p) for p in P], T.tolist())
    tri, bary = np.empty(len(Q), int), np.empty((len(Q), 3))
    for i, q in enumerate(Q):
        loc, _, f, _ = bvh.find_nearest(Vector(q))
        a, b, c = P[T[f]]
        n = np.cross(b - a, c - a)
        d = n @ n + 1e-18
        l = np.array(loc)
        v = np.cross(l - a, c - a) @ n / d
        w = np.cross(b - a, l - a) @ n / d
        tri[i], bary[i] = f, (1 - v - w, v, w)
    return T[tri], np.clip(bary, 0, 1)


def landmarks(arm):
    names = [b.name for b in arm.pose.bones]
    want = [n for n in names if not any(s in n for s in ("twist", "corrective", "bck", "fwd", "_in_", "_out_"))]
    return {n: tuple(br.bone_head(arm, n)) for n in want}


def skinned(P, W, names, now, inv):
    """Linear blend skinning: world bone matrices `now` against inverse bind matrices `inv`."""
    out = np.zeros_like(P)
    for i, n in enumerate(names):
        k = W[:, i]
        on = k > 0
        if on.any() and n in now:
            D = np.array(now[n] @ inv[n])
            out[on] += k[on, None] * (P[on] @ D[:3, :3].T + D[:3, 3])
    return out


def spread_legs(M, parents, deg=SPREAD):
    """The A pose with the feet a little further apart, so cloth can be sewn between the thighs."""
    def under(n, top):
        while n:
            if n == top:
                return True
            n = parents.get(n)
        return False
    out = dict(M)
    for sd, sg in (("l", 1), ("r", -1)):
        h = M[f"thigh_{sd}"].translation
        R = Matrix.Translation(h) @ Matrix.Rotation(np.radians(-sg * deg), 4, "Y") @ Matrix.Translation(-h)
        for n in M:
            if under(n, f"thigh_{sd}"):
                out[n] = R @ M[n]
    return out


def a_pose(cid):
    fresh()
    holder, arm, meshes = br.load(os.path.join(OUT, "editor", f"{cid}-a.glb"), cid)
    body = bpy.data.objects[f"{cid}_Fitted_body"]
    P, T, names, W = raw_mesh(body)
    E = posed_points(body)
    print("A pose: raw against evaluated, max mm", np.abs(P - E).max() * 1000)
    M0, parents = bone_worlds(arm)
    M = spread_legs(M0, parents)
    E = skinned(E, W, names, M, {n: m.inverted() for n, m in M0.items()})
    Q, F = form(E, T)
    ids, bary = bind(Q, E, T)
    wq = np.einsum("ij,ijk->ik", bary, W[ids])
    dom = {}
    for i, n in enumerate(names):
        dom[n] = wq[:, i]
    arm_w = sum(dom[n] for n in names if any(n.startswith(k) for k in ("upperarm", "lowerarm", "hand", "thumb", "index",
                                                                       "middle", "ring", "pinky")))
    head_w = sum(dom[n] for n in names if n.startswith(("head", "FACIAL", "neck_02")))
    leg_w = sum(dom[n] for n in names if n.startswith(("thigh", "calf", "foot", "ball")))
    side_l = Q[:, 0] > 0
    J = {n: tuple(M[n].translation) for n in landmarks(arm)}
    path = os.path.join(OUT, "cloth", f"{cid}-a.npz")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    np.savez_compressed(path, form=Q.astype(np.float32), faces=F.astype(np.int32), arm=arm_w.astype(np.float32),
                        head=head_w.astype(np.float32), leg=leg_w.astype(np.float32), left=side_l,
                        joints=json.dumps(J), skin=E.astype(np.float32), skin_faces=T.astype(np.int32))
    print("FORM", cid, len(Q), "verts", path)
    return dict(P=E, T=T, names=names, W=W, M=M, parents=parents, Q=Q, F=F, ids=ids, bary=bary, wq=wq)


def mix(A, B, t):
    """Between two world matrices' local transforms: turn the short way."""
    la, qa, _ = A.decompose()
    lb, qb, _ = B.decompose()
    if qa.dot(qb) < 0:
        qb = Quaternion((-qb.w, -qb.x, -qb.y, -qb.z))
    return Matrix.Translation(la.lerp(lb, t)) @ qa.slerp(qb, t).to_matrix().to_4x4()


def frames(cid, pose, a):
    import assemble
    fresh()
    holder, arm, body = assemble.load(cid, pose)
    import poses
    poses.apply(cid, pose, holder, arm, type("B", (), {"obj": body}), [])
    bpy.context.view_layer.update()
    Mb, parents = bone_worlds(arm)
    final = posed_points(body)
    assert len(final) == len(a["P"]), (len(final), len(a["P"]))
    names, order = a["names"], []

    def visit(n):
        if n in order or n not in a["M"]:
            return
        if parents.get(n):
            visit(parents[n])
        order.append(n)
    for n in a["M"]:
        visit(n)
    inv = {n: a["M"][n].inverted() for n in order}
    # the pelvis stays where the film pose has it; the A pose is brought there
    shift = Mb["pelvis"].translation - a["M"]["pelvis"].translation
    A = {n: Matrix.Translation(shift) @ m for n, m in a["M"].items()}

    def pose_at(t):
        w = {}
        for n in order:
            p = parents[n]
            if p in w:
                w[n] = w[p] @ mix(A[p].inverted() @ A[n], Mb[p].inverted() @ Mb[n], t)
            else:
                w[n] = mix(A[n], Mb[n], t)
        return w

    skin = lambda P, W, w: skinned(P, W, names, w, inv)  # noqa: E731
    end = pose_at(1.0)
    fix = final - skin(a["P"], a["W"], end)
    print("corrective, max mm", np.abs(fix).max() * 1000, "95%", np.percentile(np.linalg.norm(fix, axis=1), 95) * 1000)
    fq = np.einsum("ij,ijk->ik", a["bary"], fix[a["ids"]])
    seq = []
    for k in range(FRAMES + 1):
        t = k / FRAMES
        seq.append(skin(a["Q"], a["wq"], pose_at(t)) + (t * t * (3 - 2 * t)) * fq)
    # the exact last frame: the film pose's own skin, carrying the form's small offset
    J = landmarks(arm)
    props = {}
    for o in bpy.data.objects:
        if o.get("cast_prop") and o.type == "MESH" and "phone" not in o.name and "laptop" not in o.name:
            c = [o.matrix_world @ Vector(v) for v in o.bound_box]
            lo = [min(p[i] for p in c) for i in range(3)]
            hi = [max(p[i] for p in c) for i in range(3)]
            props[o.name] = (lo, hi)
    if "floor" in pose:                                          # sitting on it: the seat is pressed flat against it
        pel = J["pelvis"]
        z = poses.floor_under(final, pel)
        final = poses.press_seat(final, pel, z)
        for k in range(FRAMES + 1):
            t = k / FRAMES
            on = np.clip((t - 0.6) / 0.4, 0, 1)
            seq[k] = seq[k] + on * (poses.press_seat(seq[k], pel, z) - seq[k])
        props["floor"] = ([-1.2, -1.6, z - 0.06], [1.2, 1.0, z])
    path = os.path.join(OUT, "cloth", f"{cid}-{pose}.npz")
    np.savez_compressed(path, frames=np.array(seq, np.float32), shift=np.array(shift), joints=json.dumps(J),
                        props=json.dumps(props), skin=final.astype(np.float32))
    print("FRAMES", cid, pose, np.array(seq).shape, path, "floor", final[:, 2].min(), json.dumps(props)[:300])


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    a = a_pose(argv[0])
    for p in argv[1:]:
        frames(argv[0], p, a)
