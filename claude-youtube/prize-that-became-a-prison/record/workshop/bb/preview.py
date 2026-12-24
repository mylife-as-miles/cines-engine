"""Wireframe composition preview (no rendering): project mesh edges through each stage camera, dump segments.
    <bpy python> -I preview.py out.npz [cam ...]
Cameras may be overridden with env-free edits in baggage_belt.CAMERAS; this only reads them."""
import sys, time, math, json
S = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, S); sys.path.insert(0, S + "/stages")
import bpy
from mathutils import Vector
import numpy as np
import setkit as sk
sk.reset()
import baggage_belt as bb
bb.build()
out = sys.argv[1]
cams = sys.argv[2:] or list(bb.CAMERAS)
W, H = 960, 540
rng = np.random.default_rng(1)
data = {}
dg = None
for cam in cams:
    c = bb.CAMERAS[cam]
    bb.set_layout(cam)
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    co = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35))
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    mw_inv = co.evaluated_get(dg).matrix_world.inverted()
    f = c.get("lens", 35) / 36.0 * W
    segs, cols = [], []
    for o in bpy.data.objects:
        if o.type != "MESH" or o.hide_render or o.name == "haze":
            continue
        n = o.name
        if n.startswith("tag_"): col = 5
        else: col = 0
        # classify by root
        r = o
        while r.parent is not None:
            r = r.parent
        if r.name in ("dawn_case", "dawn_duffel"): col = 1 if not n.startswith("tag_") else 5
        elif r.name in bb._STATE["roots"]: col = 2 if not n.startswith("tag_") else 5
        elif n.startswith("strip"): col = 3
        elif n.startswith(("batten", "bulk", "sodium", "panel", "sign", "isolator", "fexit", "fdoor")): col = 4
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        nv, ne = len(me.vertices), len(me.edges)
        if ne == 0:
            ev.to_mesh_clear(); continue
        v = np.empty(nv * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
        e = np.empty(ne * 2, np.int32); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2)
        ev.to_mesh_clear()
        if ne > 2500:
            e = e[rng.choice(ne, 2500, replace=False)]
        M = np.array(mw_inv @ o.matrix_world)
        vc = v @ M[:3, :3].T + M[:3, 3]
        a, b = vc[e[:, 0]], vc[e[:, 1]]
        ok = (a[:, 2] < -0.05) & (b[:, 2] < -0.05)
        a, b = a[ok], b[ok]
        if not len(a): continue
        pa = np.stack([W / 2 + a[:, 0] / -a[:, 2] * f, H / 2 - a[:, 1] / -a[:, 2] * f], 1)
        pb = np.stack([W / 2 + b[:, 0] / -b[:, 2] * f, H / 2 - b[:, 1] / -b[:, 2] * f], 1)
        keep = ((pa[:, 0] > -200) & (pa[:, 0] < W + 200) & (pa[:, 1] > -200) & (pa[:, 1] < H + 200)) | \
               ((pb[:, 0] > -200) & (pb[:, 0] < W + 200) & (pb[:, 1] > -200) & (pb[:, 1] < H + 200))
        segs.append(np.concatenate([pa[keep], pb[keep]], 1)); cols.append(np.full(keep.sum(), col, np.int8))
    data[cam + "_segs"] = np.concatenate(segs); data[cam + "_cols"] = np.concatenate(cols)
    print("PREVIEW", cam, len(data[cam + "_segs"]), "segments")
np.savez_compressed(out, **data)
