import importlib, os, sys
STAGES = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/stages"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, os.path.dirname(STAGES)); sys.path.insert(0, STAGES)
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
import setkit as sk
sk.reset()
mod = importlib.import_module("evidence_table")
mod.build(cast=False)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
c = mod.CAMERAS["purses"]
cam = sk.camera(c["loc"], c["aim"], lens=c["lens"])
mod.apply_camera("purses")
bpy.context.view_layer.update()
tote = bpy.data.objects["handbag-tote"]
o = [m for m in tote.children_recursive if m.type == "MESH"][0]
me = o.data
tree = BVHTree.FromPolygons([v.co for v in me.vertices], [list(p.vertices) for p in me.polygons])
fr = cam.data.view_frame(scene=sc)
tr, br, bl, tl = fr
uvl = me.uv_layers.active.data
img = next(n.image for n in o.material_slots[0].material.node_tree.nodes if n.type == "TEX_IMAGE" and n.label == "BASE COLOR")
W, H = img.size
print("tote image", img.name, W, H)
for (px, py) in [(958, 238), (991, 271), (985, 268), (998, 272), (940, 300), (1000, 330)]:
    u, v = px / 1280, 1 - py / 720
    p = bl + (br - bl) * u + (tl - bl) * v
    d = (cam.matrix_world.to_3x3() @ p).normalized()
    orig = cam.matrix_world.translation
    inv = o.matrix_world.inverted()
    lo, ld = inv @ orig, (inv.to_3x3() @ d).normalized()
    hit = tree.ray_cast(lo, ld)
    if hit[0] is None:
        print("MISS", px, py); continue
    poly = me.polygons[hit[2]]
    vs = [me.vertices[i].co for i in poly.vertices]
    uvs = [uvl[li].uv for li in poly.loop_indices]
    uv = barycentric_transform(hit[0], vs[0], vs[1], vs[2], uvs[0].to_3d(), uvs[1].to_3d(), uvs[2].to_3d())
    print(f"PIX {px},{py} -> uv {uv.x:.4f},{uv.y:.4f} texel col {uv.x*W:.0f} row(bottom-up) {uv.y*H:.0f}")
# texture map of the region after retouch
a = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(H, W, 4)
x0, x1, y0, y1 = 400, 700, 150, 330
blk = a[y0:y1, x0:x1, :3]
ref = np.median(a[215:260, 560:640, :3].reshape(-1, 3), axis=0)
diff = np.abs(blk - ref).sum(axis=2)
for yy in range(y1 - y0 - 6, -1, -6):
    print(f"{y0+yy:4d} " + "".join("#" if diff[yy:yy+6, xx:xx+6].max() > 0.12 else ("+" if diff[yy:yy+6, xx:xx+6].max() > 0.05 else ".") for xx in range(0, x1 - x0, 6)))
print("     " + "".join(str(((x0 + xx) // 10) % 10) if (x0 + xx) % 60 < 6 else " " for xx in range(0, x1 - x0, 6)))
# lamp material
lamp = mod._STATE["lamp"]
for m in {s.material for c2 in lamp.children_recursive if c2.type == "MESH" for s in c2.material_slots if s.material}:
    nt = m.node_tree
    for n in nt.nodes:
        if n.type == "TEX_IMAGE":
            W2, H2 = n.image.size
            b2 = np.empty(W2 * H2 * n.image.channels, np.float32); n.image.pixels.foreach_get(b2); b2 = b2.reshape(-1, n.image.channels)
            print("LAMPTEX", m.name, n.label, W2, H2, "mean", b2.mean(0).round(3), "p10", np.percentile(b2, 10, axis=0).round(3), "p90", np.percentile(b2, 90, axis=0).round(3))
# lamp extents in its own frame (holder at the spread mark)
mod.set_lamp("spread")
bpy.context.view_layer.update()
inv = lamp.matrix_world.inverted()
ps = []
for c2 in lamp.children_recursive:
    if c2.type == "MESH":
        ps += [inv @ (c2.matrix_world @ v.co) for v in c2.data.vertices]
ps = np.array([tuple(p) for p in ps])
print("LAMP local extents", ps.min(0).round(3), ps.max(0).round(3))
for zlo in (0.0, 0.05, 0.1, 0.2, 0.3, 0.35, 0.4, 0.45, 0.5):
    s = ps[(ps[:, 2] >= zlo) & (ps[:, 2] < zlo + 0.05)]
    if len(s):
        print(f"  z {zlo:.2f}-{zlo+0.05:.2f}: x {s[:,0].min():+.3f}..{s[:,0].max():+.3f} y {s[:,1].min():+.3f}..{s[:,1].max():+.3f}")
st = bpy.data.objects["file-folders"]
ps = [c2.matrix_world @ Vector(b) for c2 in st.children_recursive if c2.type == "MESH" for b in c2.bound_box]
print("STACK x %.3f..%.3f y %.3f..%.3f z %.3f" % (min(p.x for p in ps), max(p.x for p in ps), min(p.y for p in ps), max(p.y for p in ps), max(p.z for p in ps) - mod.TOP))
