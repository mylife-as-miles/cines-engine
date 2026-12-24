"""Probe prop geometry (no render): dims, and ortho splat views saved as PNG with z-buffer shading + base colour."""
import sys, math
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
import numpy as np
import setkit as sk
import props
OUT = "$WORK/ir/"
specs = [a.split(":") for a in sys.argv[sys.argv.index("--") + 1:]]

def world_pts(h):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    P, N = [], []
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        p = o
        ok = False
        while p:
            if p == h: ok = True
            p = p.parent
        if not ok: continue
        me = o.evaluated_get(dg).to_mesh()
        mw = np.array(o.matrix_world)
        co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        no = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("normal", no); no = no.reshape(-1, 3)
        co = co @ mw[:3, :3].T + mw[:3, 3]
        no = no @ mw[:3, :3].T
        no /= np.linalg.norm(no, axis=1, keepdims=True) + 1e-9
        P.append(co); N.append(no)
        o.evaluated_get(dg).to_mesh_clear()
    return np.vstack(P), np.vstack(N)

def splat(P, N, ax_u, ax_v, ax_d, sign, res, fname, lo, hi):
    W = res
    img = np.zeros((W, W, 4), dtype=np.float32); img[..., 3] = 1
    zb = np.full((W, W), -1e9)
    span = max(hi[ax_u] - lo[ax_u], hi[ax_v] - lo[ax_v]) * 1.05
    cu, cv = (hi[ax_u] + lo[ax_u]) / 2, (hi[ax_v] + lo[ax_v]) / 2
    u = ((P[:, ax_u] - cu) / span + 0.5) * (W - 1)
    v = ((P[:, ax_v] - cv) / span + 0.5) * (W - 1)
    d = P[:, ax_d] * sign
    L = np.array([0.3, -0.4, 0.85]); L /= np.linalg.norm(L)
    shade = np.clip(N @ L, 0, 1) * 0.8 + 0.2
    order = np.argsort(d)
    for i in order:
        x, y = int(u[i]), int(v[i])
        for dx in (0, 1):
            for dy in (0, 1):
                xx, yy = x + dx, y + dy
                if 0 <= xx < W and 0 <= yy < W:
                    img[yy, xx, :3] = shade[i]
    im = bpy.data.images.new(fname, W, W)
    im.pixels = img.ravel()
    im.filepath_raw = OUT + fname
    im.file_format = "PNG"
    im.save()

for name, size, axis in specs:
    sk.reset()
    h = props.load(name, size=float(size), axis=axis, sat=1.0)
    P, N = world_pts(h)
    lo, hi = P.min(0), P.max(0)
    print("PROBE", name, "dims", h["dims"], "lo", lo.round(3), "hi", hi.round(3), "n", len(P))
    # height histogram
    zs = np.linspace(lo[2], hi[2], 12)
    for z0, z1 in zip(zs, zs[1:]):
        m = (P[:, 2] >= z0) & (P[:, 2] < z1)
        if m.sum():
            q = P[m]
            print(f"  z {z0:.3f}-{z1:.3f}: n {m.sum():6d} x[{q[:,0].min():.3f},{q[:,0].max():.3f}] y[{q[:,1].min():.3f},{q[:,1].max():.3f}]")
    if len(P) > 120000:
        idx = np.random.default_rng(0).choice(len(P), 120000, replace=False); P2, N2 = P[idx], N[idx]
    else:
        P2, N2 = P, N
    splat(P2, N2, 0, 1, 2, 1, 320, f"{name}_top.png", lo, hi)     # top view: u=x, v=y
    splat(P2, N2, 1, 2, 0, 1, 320, f"{name}_px.png", lo, hi)      # from +X: u=y, v=z
    splat(P2, N2, 0, 2, 1, -1, 320, f"{name}_my.png", lo, hi)     # from -Y: u=x, v=z
    np.save(OUT + f"{name}_P.npy", P)
