"""Export what the solver needs to know about one body: the collision body in the editor's A pose (where garments are
sewn), and the same body carried frame by frame from there into a film pose, with the seat, floor or table it rests on.

    $BPY -I cloth_body.py -- <character> [pose ...]

The body comes from the editor's package of the A pose (editor.cjs package <character>:a). The film pose is made from it on the
package's own rig, by the angles in cast_spec.json (skeleton.py); if the editor has exported that pose itself, that is used.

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
from skeleton import Joints, joint_angles, pose_rig  # noqa: E402

OUT = os.environ.get("CAST_OUT", "/home/user/cast/out")
SPEC = json.load(open(os.path.join(HERE, "cast_spec.json")))["characters"]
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


def folder_of(cid, pose):
    """The editor's package for this pose, and whether it still has to be put into it."""
    own = os.path.join(OUT, "pkg", f"{cid}-{pose}")
    return (own, False) if os.path.isdir(own) else (os.path.join(OUT, "pkg", f"{cid}-a"), True)


def put(cid, pose, arm):
    """Put the rig of the A package into a pose of cast_spec.json. Returns what every joint did, as 4 x 4 matrices."""
    p = SPEC[cid]["poses"][pose]
    moves = Joints(cid).moves(joint_angles(p), p["pelvis"])
    pose_rig(arm, moves)
    bpy.context.view_layer.update()
    return moves


def package(cid, pose):
    """The character as the editor wrote it, in one pose. Also how the head has moved from the package's own pose."""
    folder, bend = folder_of(cid, pose)
    holder, arm, meshes = br.load(os.path.join(folder, "character.glb"), cid)
    head = put(cid, pose, arm)["head"] if bend else np.eye(4)
    body = next(o for o in meshes if any(m and m.name.split(".")[0] == "Character surface" for m in o.data.materials))
    return holder, arm, body, worn(cid, pose, [o for o in meshes if o is not body]), head


def garment_of(o):
    """What the editor says a mesh belongs to: {id, type, name}, or None for the body, eyes and hair."""
    g = o.get("ultrahumanGarment")
    return {k: str(g[k]) for k in ("id", "type", "name") if k in g.keys()} if g is not None else None


def outline(q):
    """Convex outline of flat points, counter-clockwise."""
    q = np.unique(np.round(q, 6), axis=0)
    q = q[np.lexsort((q[:, 1], q[:, 0]))]

    def half(r):
        h = []
        for p in r:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    return np.array(half(q) + half(q[::-1]))


def last(P, step=0.007, n=72):
    """One shoe's outer form as a closed solid: its outline at every height, from the sole to its top edge."""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    u = np.stack([np.cos(a), np.sin(a)], 1)
    rings = []
    for z in np.linspace(P[:, 2].min(), P[:, 2].max(), int(np.ptp(P[:, 2]) / step) + 2):
        h = P[np.abs(P[:, 2] - z) < 0.9 * step, :2]
        if len(h) < 10:
            continue
        h = outline(h)
        c = (h.min(0) + h.max(0)) / 2
        e = np.roll(h, -1, 0) - h
        m = np.stack([e[:, 1], -e[:, 0]], 1) / np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9)
        away, d = m @ u.T, ((h - c) * m).sum(1)[:, None]
        r = np.where(away > 1e-6, d / np.maximum(away, 1e-6), np.inf).min(0)
        rings.append(np.c_[c + u * r[:, None], np.full(n, z)])
    R = np.array(rings)
    k = len(R)
    i, j = np.meshgrid(np.arange(k - 1), np.arange(n), indexing="ij")
    q = (i * n + j).ravel()
    w = (i * n + (j + 1) % n).ravel()
    T = np.vstack([np.stack([q, w, w + n], 1), np.stack([q, w + n, q + n], 1)])
    lo, hi, r = k * n, k * n + 1, np.arange(n)
    T = np.vstack([T, np.stack([np.full(n, lo), (r + 1) % n, r], 1), np.stack([np.full(n, hi), (k - 1) * n + r, (k - 1) * n + (r + 1) % n], 1)])
    return np.vstack([R.reshape(-1, 3), R[0].mean(0), R[-1].mean(0)]), T


def worn(cid, pose, meshes):
    """What the editor dressed them in for this pose, as plain triangles; and its shoes once more as closed solids,
    for a trouser leg to break on."""
    out, index = {}, []
    for o in meshes:
        g = garment_of(o)
        if o.type != "MESH" or g is None:
            continue
        P = posed_points(o)
        o.data.calc_loop_triangles()
        T = np.empty(3 * len(o.data.loop_triangles), np.int64)
        o.data.loop_triangles.foreach_get("vertices", T)
        k = str(len(index))
        out[f"{k}:P"], out[f"{k}:T"] = P.astype(np.float32), T.reshape(-1, 3).astype(np.int32)
        index.append(dict(g, mesh=o.name.removeprefix(cid + "_"), material=[m.name for m in o.data.materials if m],
                          shoe=bool(P[:, 2].max() < 0.45 and P[:, 2].min() < 0.08)))
        print("WORN", index[-1], len(P), "z %.3f to %.3f" % (P[:, 2].min(), P[:, 2].max()))
    feet = [out[f"{i}:P"] for i, g in enumerate(index) if g["shoe"]]
    if feet:
        Q = np.vstack(feet).astype(float)
        for sd, sg in (("l", 1), ("r", -1)):
            out[f"last_{sd}:P"], out[f"last_{sd}:T"] = last(Q[Q[:, 0] * sg > 0])
    path = os.path.join(OUT, "cloth", f"{cid}-{pose}-worn.npz")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    np.savez_compressed(path, index=json.dumps(index), **out)
    return out


def a_pose(cid):
    fresh()
    holder, arm, body, on, _ = package(cid, "a")
    P, T, names, W = raw_mesh(body)
    E = posed_points(body)
    print("A pose: raw against evaluated, max mm", np.abs(P - E).max() * 1000)
    M0, parents = bone_worlds(arm)
    M = spread_legs(M0, parents)
    E = skinned(E, W, names, M, {n: m.inverted() for n, m in M0.items()})
    A, B = [E], [T]                                                # the body stands in its shoes: cloth meets those
    for sd in "lr":
        if f"last_{sd}:P" in on:
            D = np.array(M[f"foot_{sd}"] @ M0[f"foot_{sd}"].inverted())
            B.append(on[f"last_{sd}:T"] + sum(len(q) for q in A))
            A.append(on[f"last_{sd}:P"] @ D[:3, :3].T + D[:3, 3])
    Q, F = form(np.vstack(A), np.vstack(B))
    print("FORM stands from %.3f to %.3f, bare sole %.3f" % (Q[:, 2].min(), Q[:, 2].max(), E[:, 2].min()))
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
                        joints=json.dumps(J), skin=E.astype(np.float32), skin_faces=T.astype(np.int32), shod=len(A) > 1)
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
    fresh()
    holder, arm, body, _, head = package(cid, pose)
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
    At = {n: Matrix.Translation(shift) @ m for n, m in a["M"].items()}

    def pose_at(t):
        w = {}
        for n in order:
            p = parents[n]
            if p in w:
                w[n] = w[p] @ mix(At[p].inverted() @ At[n], Mb[p].inverted() @ Mb[n], t)
            else:
                w[n] = mix(At[n], Mb[n], t)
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
    props = SPEC[cid]["poses"][pose].get("props", {})               # what they sit on or lean on, as boxes: {name: [lowest corner, highest]}
    path = os.path.join(OUT, "cloth", f"{cid}-{pose}.npz")
    np.savez_compressed(path, frames=np.array(seq, np.float32), shift=np.array(shift), joints=json.dumps(J),
                        props=json.dumps(props), skin=final.astype(np.float32), head=head)
    print("FRAMES", cid, pose, np.array(seq).shape, path, "floor", final[:, 2].min(), json.dumps(props)[:300])


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    a = a_pose(argv[0])
    for p in argv[1:]:
        frames(argv[0], p, a)
