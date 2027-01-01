"""A second state for one finished person, so that a place can film a small real movement: the same garments, skin, hair and
things in the hands, with the same points in the same order, in a pose a few degrees further on.

    $BPY   -I second.py -- dump  <character> <pose>      what stands in $CAST_OUT/<character>-<pose>.blend, as points
    $GFXPY    second.py    solve <character> <pose>      where every point goes, and whether anything comes through on the way
    $BPY   -I second.py -- build <character> <pose>      puts it into the .blend: holder["second"] = 0 (first) .. 1 (second)

The second pose is <pose>_b in cast_spec.json (posefit.py) and $CAST_OUT/cloth/<character>-<pose>_b.npz (cloth_body.py).
Cloth rides on the body it was draped on: every point of it follows the skin under it, turned as that skin turns, more
evenly the further it stands off. That is right for movements of a few centimetres, and keeps every layer where it lay.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.environ.get("CAST_OUT", "/home/user/cast/out")
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)          # noqa: E731
smooth = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))                      # noqa: E731


ADDS = ("MASK", "SUBSURF", "SOLIDIFY", "BEVEL", "MULTIRES", "REMESH", "DECIMATE", "WELD")      # these change which points there are


def holder_of(bpy, cid):
    return next(o for o in bpy.data.objects if o.name.startswith(f"Cast {cid}"))


def world(bpy, o):
    """The points of an object as they are drawn, in their own order, in world axes."""
    M = np.array(o.matrix_world)
    if o.type == "CURVES":
        P = np.empty(3 * len(o.data.points), np.float32)
        o.data.points.foreach_get("position", P)
        P = P.reshape(-1, 3)
    else:
        off = [m for m in o.modifiers if m.type in ADDS or m.name == "Second state"]
        was = [m.show_viewport for m in off]
        for m in off:
            m.show_viewport = False
        dg = bpy.context.evaluated_depsgraph_get()
        dg.update()
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        assert len(me.vertices) == len(o.data.vertices), (o.name, len(me.vertices), len(o.data.vertices))
        P = np.empty(3 * len(me.vertices), np.float32)
        me.vertices.foreach_get("co", P)
        P = P.reshape(-1, 3)
        e.to_mesh_clear()
        for m, w in zip(off, was):
            m.show_viewport = w
    return P.astype(float) @ M[:3, :3].T + M[:3, 3]


CALLED = {}


def path(cid, pose, what):
    return os.path.join(OUT, "cloth", f"{cid}-{CALLED.get(pose, pose)}-second-{what}.npz")


def dump(cid, pose):
    import bpy
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, f"{cid}-{CALLED.get(pose, pose)}.blend"))
    h = holder_of(bpy, cid)
    arr, index = {}, []
    for o in h.children_recursive:
        if o.type not in ("MESH", "CURVES", "LIGHT") or (o.hide_render and o.type != "LIGHT"):
            continue
        i = len(index)
        r = dict(name=o.name, type=o.type, body=bool(o.vertex_groups.get("under_clothes") or any(m and "Character surface" in m.name for m in getattr(o.data, "materials", []))))
        if o.type == "LIGHT":
            arr[f"{i}_P"] = np.array(o.matrix_world)
        else:
            arr[f"{i}_P"] = world(bpy, o)
        if o.type == "MESH":
            o.data.calc_loop_triangles()
            T = np.empty(3 * len(o.data.loop_triangles), np.int32)
            o.data.loop_triangles.foreach_get("vertices", T)
            arr[f"{i}_T"] = T.reshape(-1, 3)
        if o.type == "CURVES":
            n = np.empty(len(o.data.curves), np.int32)
            o.data.curves.foreach_get("points_length", n)
            arr[f"{i}_n"] = n
        index.append(r)
    np.savez(path(cid, pose, "in"), index=json.dumps(index), **arr)
    print("DUMPED", [(r["name"], len(arr[f"{i}_P"])) for i, r in enumerate(index)])


def rigid(A, B):
    a, b = A.mean(0), B.mean(0)
    U, _, V = np.linalg.svd((A - a).T @ (B - b))
    R = V.T @ np.diag([1, 1, np.sign(np.linalg.det(V.T @ U.T))]) @ U.T
    return R, b - R @ a


class Rides:
    """The movement of the skin as a field: every 1.1 cm of it a turn and a shift, taken from the skin round it."""

    def __init__(self, skin_a_pose, A, B, step=0.011, reach=0.045):
        from scipy.spatial import cKDTree
        _, i = np.unique(np.floor(skin_a_pose / step).astype(int), axis=0, return_index=True)
        near = cKDTree(skin_a_pose).query(skin_a_pose[i], k=90, distance_upper_bound=reach)[1]
        ok = near < len(A)
        near = np.where(ok, near, i[:, None])
        P, Q = A[near], B[near]
        c, d = P.mean(1), Q.mean(1)
        H = np.einsum("nki,nkj->nij", P - c[:, None], Q - d[:, None])
        U, _, V = np.linalg.svd(H)
        s = np.sign(np.linalg.det(np.einsum("nji,nkj->nik", V, U)))
        V[:, 2] *= s[:, None]
        self.R = np.einsum("nji,nkj->nik", V, U)
        self.c, self.d, self.tree = A[i], B[i], cKDTree(A[i])
        self.t = d - np.einsum("nij,nj->ni", self.R, c)

    def __call__(self, P, k=56):
        out = np.empty_like(P)
        for a in range(0, len(P), 60000):
            p = P[a:a + 60000]
            r, j = self.tree.query(p, k=k)
            u = (r - r[:, :1]) / np.maximum(r[:, -1:] - r[:, :1], 1e-9)
            w = (1 - u ** 2) ** 3 * np.exp(-((r - r[:, :1]) / 0.030) ** 2)
            w /= w.sum(1, keepdims=True)
            out[a:a + 60000] = np.einsum("nk,nki->ni", w, np.einsum("nkij,nj->nki", self.R[j], p) + self.t[j])
        return out


def few(n, by=6):
    """Some of a strand's points, the first and the last among them, and the weights that bring back all of them."""
    i = np.unique(np.r_[np.arange(0, n - 1, by), n - 1])
    return i, np.stack([np.interp(np.arange(n), i, np.eye(len(i))[k]) for k in range(len(i))], 1)


def normals(P, T):
    n = np.zeros_like(P)
    f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    for k in range(3):
        np.add.at(n, T[:, k], f)
    return unit(n)


def through(name, P, Q, S, T, N, M, tree, deep=0.0018, log=print):
    """How many points that lay on one side of a surface come to lie on its other side half way and at the end.
    P, Q: the points; S, T: the surface's points; N, M: its normals, in the two states."""
    r, j = tree.query(P)
    ok = r < 0.03
    bad = []
    h0 = ((P - S[j]) * N[j]).sum(1)
    for t in (0.5, 1.0):
        p, s, n = P + t * (Q - P), S + t * (T - S), unit(N + t * (M - N))
        h = ((p - s[j]) * n[j]).sum(1)
        bad.append(int((ok & (np.sign(h) != np.sign(h0)) & (np.abs(h - h0) > deep) & (np.abs(h) > 0.0006)).sum()))
    log(f"  {name}: of {int(ok.sum())} points near it, {bad[0]} change sides half way, {bad[1]} at the end")
    return bad


def solve(cid, pose):
    from scipy.spatial import cKDTree
    d = np.load(path(cid, pose, "in"))
    index = json.loads(str(d["index"]))
    f = lambda p: np.load(os.path.join(OUT, "cloth", f"{cid}-{p}.npz"))                    # noqa: E731
    a0, a, b = f("a"), f(pose), f(f"{pose}_b")
    spec = json.load(open(os.path.join(HERE, "cast_spec.json")))["characters"][cid]["poses"]
    A, B, J = a["skin"].astype(float), b["skin"].astype(float), json.loads(str(a["joints"]))
    i = next(i for i, r in enumerate(index) if r["body"])
    off = d[f"{i}_P"] - A
    lift = np.median(off, 0)
    print(f"{cid} {pose}: the skin in the file lies {np.abs(off - lift).max() * 1000:.2f} mm at most from where it was draped; raised {lift.round(4).tolist()}")
    A, B = A + lift, B + lift + np.array(spec[f"{pose}_b"].get("shift", (0, 0, 0)))
    far = np.linalg.norm(B - A, axis=1)
    head = np.array(J["head"]) + lift
    top = A[:, 2] > head[2] + 0.05 if A[:, 2].max() - head[2] > 0.1 else np.linalg.norm(A - head, axis=1) < 0.16
    Rh, th = rigid(A[top], B[top])
    print(f"  skin moves {far.mean() * 1000:.1f} mm in the middle, {far.max() * 1000:.0f} at most; the head turns {np.degrees(np.arccos(np.clip((np.trace(Rh) - 1) / 2, -1, 1))):.1f} degrees")
    ride = Rides(a0["skin"].astype(float), A, B)
    out, seen = {}, {}
    for i, r in enumerate(index):
        P = d[f"{i}_P"]
        if r["type"] == "LIGHT":
            near = np.argsort(np.linalg.norm(A - P[:3, 3], axis=1))[:900]
            R, t = rigid(A[near], B[near])
            M = P.copy()
            M[:3, :3], M[:3, 3] = R @ P[:3, :3], R @ P[:3, 3] + t
            out[f"{i}_Q"] = M
            continue
        if r["body"]:
            Q = B.copy()
        elif any(w in r["name"] for w in ("phone", "torch")):        # stiff things go with the hand that holds them
            near = np.flatnonzero(cKDTree(P).query(A)[0] < 0.035)
            R, t = rigid(A[near], B[near])
            Q = P @ R.T + t
        elif r["type"] == "CURVES" and "Hair strands" in r["name"]:
            n = d[f"{i}_n"]
            assert (n == n[0]).all()
            X = P.reshape(len(n), n[0], 3)
            S = np.c_[np.zeros(len(X)), np.cumsum(np.linalg.norm(np.diff(X, axis=1), axis=-1), 1)]
            w = 1 - 0.80 * smooth((S - 0.11) / 0.30)                # the roots go with the head, the tips hang back on the shoulders
            at, back = few(n[0])
            D_ = ride(X[:, at].reshape(-1, 3)).reshape(len(X), -1, 3) - X[:, at]
            H, F = X @ Rh.T + th, X + np.einsum("sk,nki->nsi", back, D_)
            Q = (w[..., None] * H + (1 - w[..., None]) * F)
            seen["hair"] = (X, Q, S)
            r["hair"] = True
        elif r["type"] == "MESH" and np.linalg.norm(P.mean(0) - head - [0, -0.03, 0.06]) < 0.13 and np.ptp(P, 0).max() < 0.35 and not r["name"].startswith(f"{cid}_"):
            Q = P @ Rh.T + th                                      # eyes, brows, lashes, teeth
        elif r["type"] == "CURVES":                                # down on the skin: a few millimetres, it goes as its root goes
            n = d[f"{i}_n"]
            first_ = np.r_[0, np.cumsum(n)[:-1]]
            Q = P + np.repeat(ride(P[first_]) - P[first_], n, axis=0)
        else:
            Q = ride(P)
        out[f"{i}_Q"] = Q
    # hair stays as high over the clothes as it lay, or at least on them
    cloth = [i for i, r in enumerate(index) if r["type"] == "MESH" and r["name"].startswith(f"{cid}_") and not any(w in r["name"] for w in ("phone", "torch", "fringe", "dressing"))]
    o = np.cumsum([0] + [len(d[f"{i}_P"]) for i in cloth])
    P, Q, T = np.vstack([d[f"{i}_P"] for i in cloth]), np.vstack([out[f"{i}_Q"] for i in cloth]), np.vstack([d[f"{i}_T"] + k for i, k in zip(cloth, o)])
    N, M = normals(P, T), normals(Q, T)
    tree = cKDTree(P)
    if "hair" in seen:
        X, H, S = seen["hair"]
        at, back = few(X.shape[1], 4)
        x, h, s_ = X[:, at], H[:, at], S[:, at]
        tb = cKDTree(Q)
        r0, j = tree.query(x.reshape(-1, 3))
        h0 = ((x.reshape(-1, 3) - P[j]) * N[j]).sum(1).reshape(s_.shape)
        was = h.copy()
        for _ in range(3):
            r1, j = tb.query(h.reshape(-1, 3))
            o_ = ((h.reshape(-1, 3) - Q[j]) * M[j]).sum(1).reshape(s_.shape)
            up = np.where((r1.reshape(s_.shape) < 0.05) & (h0 > 0), np.clip(np.minimum(h0, 0.0015) - o_, 0, 0.02), 0) * smooth((s_ - 0.05) / 0.06)
            up[:, 1:-1] = np.maximum(up[:, 1:-1], 0.25 * up[:, :-2] + 0.5 * up[:, 1:-1] + 0.25 * up[:, 2:])
            h = h + M[j].reshape(h.shape) * up[..., None]
        H = H + np.einsum("sk,nki->nsi", back, h - was)
        i = next(i for i, r in enumerate(index) if r.get("hair"))
        out[f"{i}_Q"] = H.reshape(-1, 3)
        m = s_.ravel() > 0.03
        through("hair against the clothes", x.reshape(-1, 3)[m], h.reshape(-1, 3)[m], P, Q, N, M, tree)
    i = next(i for i, r in enumerate(index) if r["body"])
    parts = np.load(os.path.join(OUT, "cloth", f"{cid}-{pose}-parts.npz"))
    bare = ~parts["hidden"]
    through("the skin that is seen against the clothes", A[bare], B[bare], P, Q, N, M, tree)
    for i, k0, k1 in zip(cloth, o, o[1:]):
        me, others = np.arange(len(P)) >= k0, None
        me &= np.arange(len(P)) < k1
        others = np.flatnonzero(~me)
        if len(others) < 50 or k1 - k0 < 400:
            continue
        through(f"{index[i]['name']} against the other layers", P[k0:k1], Q[k0:k1], P[others], Q[others], N[others], M[others], cKDTree(P[others]))
    E = np.unique(np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]]]), 1), axis=0)
    l0, l1, lh = (np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1) for V in (P, Q, (P + Q) / 2))
    g = l0 > 0.002
    print("  the cloth's threads, longer or shorter (1st, 50th, 99th of 100): half way", np.percentile(lh[g] / l0[g] - 1, [1, 50, 99]).round(3).tolist(), "at the end", np.percentile(l1[g] / l0[g] - 1, [1, 50, 99]).round(3).tolist())
    np.savez(path(cid, pose, "out"), **out)


def build(cid, pose):
    import bpy
    from mathutils import Matrix
    file = os.path.join(OUT, f"{cid}-{CALLED.get(pose, pose)}.blend")
    bpy.ops.wm.open_mainfile(filepath=file)
    h = holder_of(bpy, cid)
    d, q = np.load(path(cid, pose, "in")), np.load(path(cid, pose, "out"))
    h["second"] = 0.0
    h.id_properties_ui("second").update(min=0.0, max=1.0, description="0: the pose this file is named after; 1: its second state")

    def driven(owner, prop, text="v", index=-1):
        c = owner.driver_add(prop, index) if index >= 0 else owner.driver_add(prop)
        v = c.driver.variables.new()
        v.name = "v"
        v.targets[0].id, v.targets[0].data_path = h, '["second"]'
        c.driver.type, c.driver.expression = "SCRIPTED", text
    old = bpy.data.node_groups.get(f"{cid} second state")
    if old:
        bpy.data.node_groups.remove(old)
    g = bpy.data.node_groups.new(f"{cid} second state", "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n = g.nodes.new
    i_, o_, at, far, mul, sp = n("NodeGroupInput"), n("NodeGroupOutput"), n("GeometryNodeInputNamedAttribute"), n("ShaderNodeValue"), n("ShaderNodeVectorMath"), n("GeometryNodeSetPosition")
    at.data_type = "FLOAT_VECTOR"
    at.inputs["Name"].default_value = "to_second"
    far.name, mul.operation = "how far", "SCALE"
    g.links.new(at.outputs["Attribute"], mul.inputs[0])
    g.links.new(far.outputs[0], mul.inputs["Scale"])
    g.links.new(mul.outputs[0], sp.inputs["Offset"])
    g.links.new(i_.outputs[0], sp.inputs["Geometry"])
    g.links.new(sp.outputs[0], o_.inputs[0])
    driven(far.outputs[0], "default_value")
    for i, r in enumerate(json.loads(str(d["index"]))):
        o = bpy.data.objects[r["name"]]
        if r["type"] == "LIGHT":
            o.rotation_mode = "XYZ"
            pm = o.matrix_parent_inverse
            back = (o.parent.matrix_world @ pm).inverted() if o.parent else Matrix()
            la, lb = back @ Matrix(d[f"{i}_P"].tolist()), back @ Matrix(q[f"{i}_Q"].tolist())
            ea = la.to_euler("XYZ")
            eb = lb.to_euler("XYZ", ea)
            for k in range(3):
                driven(o, "location", f"{la.translation[k]:.6f}+v*({lb.translation[k] - la.translation[k]:.6f})", k)
                driven(o, "rotation_euler", f"{ea[k]:.6f}+v*({eb[k] - ea[k]:.6f})", k)
            continue
        W = np.linalg.inv(np.array(o.matrix_world)[:3, :3])
        D = ((q[f"{i}_Q"] - d[f"{i}_P"]) @ W.T).astype(np.float32)
        was = o.data.attributes.get("to_second")
        if was:
            o.data.attributes.remove(was)
        o.data.attributes.new("to_second", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", D.ravel())
        m = o.modifiers.get("Second state") or o.modifiers.new("Second state", "NODES")
        m.node_group = g
        first_ = next((k for k, q_ in enumerate(o.modifiers) if q_.type in ADDS[1:]), None)
        if first_ is not None and first_ < len(o.modifiers) - 1:
            o.modifiers.move(len(o.modifiers) - 1, first_)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=file, compress=True)
    bpy.ops.wm.open_mainfile(filepath=file)                        # does it arrive?
    h = holder_of(bpy, cid)
    h["second"] = 1.0
    h.update_tag()
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    worst = 0
    for i, r in enumerate(json.loads(str(d["index"]))):
        if r["type"] != "MESH" or r["body"]:
            continue
        o = bpy.data.objects[r["name"]]
        me = o.evaluated_get(dg).to_mesh()
        P = np.empty(3 * len(me.vertices), np.float32)
        me.vertices.foreach_get("co", P)
        M = np.array(o.matrix_world)
        P = P.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        if len(P) == len(q[f"{i}_Q"]):
            worst = max(worst, float(np.abs(P - q[f"{i}_Q"]).max()))
    print(f"SECOND {file}: at 1 every mesh is within {worst * 1000:.2f} mm of its second state")


if __name__ == "__main__":
    what, cid, pose, *more = [a for a in sys.argv[1:] if a not in ("--", "-I")]
    CALLED[pose] = more[0] if more else pose                       # the same pose under another name: trolley-folds
    {"dump": dump, "solve": solve, "build": build}[what](cid, pose)
