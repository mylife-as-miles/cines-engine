import sys, os
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
import numpy as np
import props
bpy.ops.wm.read_factory_settings(use_empty=True)
h = props.load("visiting-phone", size=0.30, axis="z")
bpy.context.view_layer.update()
o = [c for c in h.children_recursive if c.type == "MESH"][0]
me = o.data
img = [i for i in bpy.data.images if i.name.startswith("Color")][0]
W, H = img.size
px = np.array(img.pixels[:]).reshape(H, W, 4)
uv = me.uv_layers.active.data
vcol = np.zeros(len(me.vertices)); cnt = np.zeros(len(me.vertices))
for l in me.loops:
    u, v = uv[l.index].uv
    c = px[min(H-1,int(v*H)), min(W-1,int(u*W)), :3]
    vcol[l.vertex_index] += c.mean(); cnt[l.vertex_index] += 1
vcol /= np.maximum(cnt, 1)
P = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices])
dark = vcol < 0.12
print("vcol percentiles", np.percentile(vcol, [5, 15, 18, 20, 25, 50, 90]).round(3))
# ascii map: front view (y horizontal, z vertical), max x of light / dark per cell
ny, nz = 28, 30
ys = np.linspace(-0.07, 0.07, ny + 1); zs = np.linspace(0.0, 0.30, nz + 1)
print("front view: char = which is frontmost (D dark handset, L light), digit = frontmost x in cm (+5 offset)")
for j in range(nz - 1, -1, -1):
    row = ""
    for i in range(ny):
        s = (P[:,1] >= ys[i]) & (P[:,1] < ys[i+1]) & (P[:,2] >= zs[j]) & (P[:,2] < zs[j+1])
        if not s.any():
            row += " ."; continue
        k = np.argmax(np.where(s, P[:,0], -9))
        row += ("D" if dark[k] else "L") + str(min(9, max(0, int(round(P[k,0]*100)) + 5)))
    print(f"{zs[j]:.2f} {row}")
print("side view (y-), x horizontal: frontmost-y light")
nx = 20
xs = np.linspace(-0.05, 0.05, nx + 1)
for j in range(nz - 1, -1, -1):
    row = ""
    for i in range(nx):
        s = (P[:,0] >= xs[i]) & (P[:,0] < xs[i+1]) & (P[:,2] >= zs[j]) & (P[:,2] < zs[j+1])
        if not s.any():
            row += " ."; continue
        d = dark[s].mean()
        row += " D" if d > 0.5 else " L"
    print(f"{zs[j]:.2f} {row}")
