import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
import numpy as np
import setkit as sk
import props
sk.reset()
h = props.load("xray-scanner", size=1.45, axis="z", sat=1.0)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
allp = []
for o in bpy.data.objects:
    if o.type != "MESH": continue
    me = o.data
    mw = o.matrix_world
    print("MESH", o.name, len(me.vertices), [s.material.name for s in o.material_slots if s.material])
    uvl = me.uv_layers.active
    imgs = []
    for s in o.material_slots:
        m = s.material
        for n in m.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image:
                imgs.append((n.label or n.name, n.image.name, n.image.size[:]))
    print("  images", imgs)
    # base colour image: the one linked toward the BSDF base colour
    img = None
    for s in o.material_slots:
        for n in s.material.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image and any(l.to_socket.name in ("Color", "Base Color") for l in n.outputs[0].links):
                img = n.image
    if img is None:
        continue
    W, H = img.size
    px = np.array(img.pixels[:]).reshape(H, W, 4)
    co = np.array([mw @ v.co for v in me.vertices])
    uv = np.zeros((len(me.loops), 2)); uvl.data.foreach_get("uv", uv.ravel())
    vi = np.zeros(len(me.loops), dtype=int); me.loops.foreach_get("vertex_index", vi)
    u = np.clip((uv[:, 0] % 1) * (W - 1), 0, W - 1).astype(int); v = np.clip((uv[:, 1] % 1) * (H - 1), 0, H - 1).astype(int)
    col = px[v, u, :3]
    P = co[vi]
    blue = (col[:, 2] > col[:, 0] + 0.15) & (col[:, 2] > 0.2)
    print("  blue loops", blue.sum())
    if blue.sum():
        q = P[blue]
        print("  blue x", q[:, 0].min(), q[:, 0].max(), "y", q[:, 1].min(), q[:, 1].max(), "z", q[:, 2].min(), q[:, 2].max())
        for zz in np.unique(np.round(q[:, 2], 2)):
            pass
    # monitor: high points beyond the body on +X
    mon = (P[:, 0] > 0.24) & (P[:, 2] > 0.85)
    if mon.sum():
        q = P[mon]; c = col[mon]
        print("  monitor pts", mon.sum(), "x", q[:, 0].min().round(3), q[:, 0].max().round(3), "y", q[:, 1].min().round(3), q[:, 1].max().round(3), "z", q[:, 2].min().round(3), q[:, 2].max().round(3))
        lum = c.mean(1)
        # print a coarse map: for bins of (y,z) the mean x and mean lum, to find the screen plane
        for zb in np.arange(0.85, 1.06, 0.02)[::-1]:
            row = []
            for yb in np.arange(q[:, 1].min(), q[:, 1].max(), 0.02):
                k = (q[:, 2] >= zb) & (q[:, 2] < zb + 0.02) & (q[:, 1] >= yb) & (q[:, 1] < yb + 0.02)
                row.append(f"{q[k,0].max()*100:3.0f}/{lum[k].mean()*9:1.0f}" if k.any() else "  .  ")
            print(f"   z{zb:.2f} " + " ".join(row))
    # +X face top band: body face x ~0.2, z > 1.2: luminance map
    face = (P[:, 0] > 0.17) & (P[:, 0] < 0.25) & (P[:, 2] > 1.15)
    if face.sum():
        q = P[face]; c = col[face]
        print("  face top band", face.sum())
        for zb in np.arange(1.15, 1.46, 0.025)[::-1]:
            row = []
            for yb in np.arange(-0.58, 0.4, 0.04):
                k = (q[:, 2] >= zb) & (q[:, 2] < zb + 0.025) & (q[:, 1] >= yb) & (q[:, 1] < yb + 0.04)
                if k.any():
                    cc = c[k].mean(0)
                    row.append("B" if cc[2] > cc[0] + 0.1 else ("#" if cc.mean() < 0.3 else "."))
                else:
                    row.append(" ")
            print(f"   z{zb:.3f} " + "".join(row))
