"""Take a garment of the editor's own off its A-pose export as even sheets the solver can move.

    $BPY -I editor_clothes.py -- <character> [garment ...]          hoodie

Writes $CAST_OUT/cloth/<character>-editor.npz: each garment's points on the spread A pose of cloth_body.py, its triangles and
materials, and one even open sheet for every cut piece. Epic-derived weights: outside Git.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import bmesh  # noqa: E402
import numpy as np
from mathutils import Vector  # noqa: E402

import beyond_rig as br  # noqa: E402
from cloth_body import OUT, bone_worlds, fresh, garment_of, raw_mesh, skinned, spread_legs  # noqa: E402

# the sheets the solver moves; everything else (seams, stitches, pockets, cord) rides on them
SHEETS = {"hoodie": ["body", "sleeves", "ribbing", "hood"]}
EVEN = 0.0135


def islands(n, T):
    par = np.arange(n)

    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for a, b, c in T.tolist():
        par[find(b)] = find(a)
        par[find(c)] = find(a)
    return np.array([find(i) for i in range(n)])


def open_edges(T):
    """Edges with one triangle, and how many separate loops they make."""
    e, c = np.unique(np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0, return_counts=True)
    e = e[c == 1]
    if not len(e):
        return e, 0
    root = islands(T.max() + 1, np.c_[e, e[:, :1]])
    return e, len(np.unique(root[e[:, 0]]))


def even(P, T, spacing=EVEN):
    """An even, coarser mesh of one open sheet: what the solver moves in its place. The remesher sometimes patches an
    opening shut; try until every opening of the garment is there, and otherwise cut the patches away."""
    from mathutils.bvhtree import BVHTree
    area = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1).sum() / 2
    tree = BVHTree.FromPolygons(P.tolist(), T.tolist())
    want = open_edges(T)[1]
    best = None
    for seed in range(1, 13):
        me = bpy.data.meshes.new("sheet")
        me.from_pydata(P.tolist(), [], T.tolist())
        ob = bpy.data.objects.new("sheet", me)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.objects.active = ob
        for o in bpy.context.selected_objects:
            o.select_set(False)
        ob.select_set(True)
        bpy.ops.object.quadriflow_remesh(mode="FACES", target_faces=int(area / spacing ** 2 * (1 + 0.04 * (seed - 1))), use_preserve_boundary=True,
                                         use_preserve_sharp=False, seed=seed)
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="SHORT_EDGE")
        X = np.array([v.co[:] for v in bm.verts])
        F = np.array([[v.index for v in f.verts] for f in bm.faces])
        bm.free()
        bpy.data.objects.remove(ob, do_unlink=True)
        far = np.array([max(tree.find_nearest(Vector(p))[3] or 0.0 for p in (X[f].mean(0), *((X[f] + X[np.roll(f, 1)]) / 2))) for f in F])
        F = F[far < spacing * 0.75]
        root = islands(len(X), F)
        F = F[root[F[:, 0]] == np.bincount(root[F[:, 0]]).argmax()]
        e, n = open_edges(F)
        cut = np.linalg.norm(X[e[:, 0]] - X[e[:, 1]], axis=1).sum()
        score = abs(n - want) + cut * 0.5
        if best is None or score < best[0]:
            ids = np.unique(F)
            k = np.zeros(len(X), int)
            k[ids] = np.arange(len(ids))
            best = (score, X[ids], k[F], seed, n, cut)
        if best[4] == want and seed >= 4:
            break
    print("  even: seed", best[3], "openings", best[4], "of", want, "edge", round(best[5], 2), "m;", round(area, 3), "m2", len(T), "->", len(best[2]))
    return best[1], best[2]


def sheets(P, T, mats, names, want):
    out, n = {}, 0
    X, F, L = [], [], []
    for w in want:
        i = [k for k, m in enumerate(names) if m.split(".")[0] == w][0]
        t = T[mats == i]
        u, inv = np.unique(np.round(P, 5), axis=0, return_inverse=True)
        t = inv.ravel()[t]
        t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
        root = islands(len(u), t)
        parts = []
        for r in np.unique(root[t]):
            f = t[root[t[:, 0]] == r]
            ids = np.unique(f)
            k = np.zeros(len(u), int)
            k[ids] = np.arange(len(ids))
            parts.append((u[ids], k[f]))
        if w == "ribbing":                                      # a band is two layers: keep the outer one
            keep = []
            for a in parts:
                c = (a[0].min(0) + a[0].max(0)) / 2
                twin = [b for b in parts if b is not a and np.linalg.norm((b[0].min(0) + b[0].max(0)) / 2 - c) < 0.03]
                if all(np.prod(np.ptp(a[0], 0)) >= np.prod(np.ptp(b[0], 0)) for b in twin):
                    keep.append(a)
            parts = keep
        elif w == "hood":
            parts = [max(parts, key=lambda q: len(q[0]))]
        for a in parts:
            x, f = even(*a)
            X.append(x)
            F.append(f + n)
            L += [w] * len(f)
            n += len(x)
    out = dict(P=np.vstack(X).astype(np.float32), T=np.vstack(F).astype(np.int32), of=np.array(L))
    return out


def main(cid, want=()):
    fresh()
    _, arm, meshes = br.load(os.path.join(OUT, "pkg", f"{cid}-a", "character.glb"), cid)
    M0, parents = bone_worlds(arm)
    inv = {n: m.inverted() for n, m in M0.items()}
    M = spread_legs(M0, parents)
    out = {}
    for ob in meshes:
        g = garment_of(ob)
        k = g and next((k for k in want or SHEETS if k in g.values()), None)
        if not k:
            continue
        P, T, names, W = raw_mesh(ob)
        mats = np.array([t.material_index for t in ob.data.loop_triangles])
        out[f"{k}_P"] = skinned(P, W, names, M, inv).astype(np.float32)
        out[f"{k}_T"], out[f"{k}_mat"] = T.astype(np.int32), mats.astype(np.int16)
        out[f"{k}_names"] = np.array([m.material.name for m in ob.material_slots])
        out[f"{k}_mesh"] = ob.name.removeprefix(cid + "_")
        for q, v in sheets(out[f"{k}_P"].astype(float), T, mats, list(out[f"{k}_names"]), SHEETS[k]).items():
            out[f"{k}_sheet_{q}"] = v
    path = os.path.join(OUT, "cloth", f"{cid}-editor.npz")
    np.savez_compressed(path, **out)
    print("EDITOR", path, {k: np.shape(v) for k, v in out.items()})


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    main(a[0], a[1:])
