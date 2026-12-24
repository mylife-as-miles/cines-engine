import sys, os
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
import numpy as np
from mathutils import Vector
import props
bpy.ops.wm.read_factory_settings(use_empty=True)
for name, size in (("visiting-phone", 0.30), ("visitor-chair", 0.82)):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    h = props.load(name, size=size, axis="z")
    bpy.context.view_layer.update()
    o = [c for c in h.children_recursive if c.type == "MESH"][0]
    me = o.data
    img = [i for i in bpy.data.images if i.name.startswith("Color") and o.data.materials[0].name.split("_")[-1] in i.name][0]
    W, H = img.size
    px = np.array(img.pixels[:]).reshape(H, W, 4)
    uv = me.uv_layers.active.data
    vcol = np.zeros(len(me.vertices)); cnt = np.zeros(len(me.vertices))
    for l in me.loops:
        u, v = uv[l.index].uv
        x = min(W - 1, max(0, int(u * W))); y = min(H - 1, max(0, int(v * H)))
        c = px[y, x, :3]
        vcol[l.vertex_index] += c.mean(); cnt[l.vertex_index] += 1
    vcol /= np.maximum(cnt, 1)
    P = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices])
    dark = vcol < 0.12
    print(name, "dark frac", dark.mean().round(3))
    for lab, m in (("dark", dark), ("light", ~dark)):
        q = P[m]
        print(" ", lab, "min", q.min(0).round(3), "max", q.max(0).round(3), "mean", q.mean(0).round(3))
    # slice by z for phone
    if name == "visiting-phone":
        for z0 in np.arange(0, 0.3, 0.03):
            s = (P[:, 2] >= z0) & (P[:, 2] < z0 + 0.03)
            for lab, m in (("D", dark), ("L", ~dark)):
                q = P[s & m]
                if len(q):
                    print(f"   z {z0:.2f} {lab} n{len(q):5d} x[{q[:,0].min():+.3f},{q[:,0].max():+.3f}] y[{q[:,1].min():+.3f},{q[:,1].max():+.3f}]")
    else:
        for z0 in np.arange(0, 0.82, 0.06):
            s = (P[:, 2] >= z0) & (P[:, 2] < z0 + 0.06)
            q = P[s]
            if len(q):
                print(f"   z {z0:.2f} n{len(q):5d} x[{q[:,0].min():+.3f},{q[:,0].max():+.3f}] y[{q[:,1].min():+.3f},{q[:,1].max():+.3f}] col {vcol[s].mean():.2f}")
