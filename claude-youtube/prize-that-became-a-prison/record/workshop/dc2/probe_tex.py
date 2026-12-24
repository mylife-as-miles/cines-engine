import sys, os, math, collections
S = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, S); sys.path.insert(0, S + "/stages")
import bpy
from mathutils import Vector
import setkit as sk, props
sk.reset()
OUT = "$WORK/dc2/"
h = props.load("cell-door", size=2.1, axis="z", loc=(0, 0, 0))
ob = [o for o in h.children_recursive if o.type == "MESH"][0]
for n in ob.data.materials[0].node_tree.nodes:
    if n.type == "TEX_IMAGE":
        im = n.image
        im2 = im.copy(); im2.scale(768, 768)
        im2.filepath_raw = OUT + "door_" + n.name.replace(" ", "_").replace(".", "") + ".png"; im2.file_format = "PNG"; im2.save()
hb = props.load("bunk-bed", size=1.95, axis="long", loc=(0,0,0))
bpy.context.view_layer.update()
pp = []
for o in hb.children_recursive:
    if o.type == "MESH":
        pp += [o.matrix_world @ v.co for v in o.data.vertices]
print("bunk verts", len(pp))
for zb in range(0, 18):
    s = [p for p in pp if zb*0.1 <= p.z < zb*0.1+0.1]
    if s:
        print(f" z {zb*0.1:.1f}: n {len(s):5d} y {min(p.y for p in s):.2f}..{max(p.y for p in s):.2f} x {min(p.x for p in s):.2f}..{max(p.x for p in s):.2f}")
for yb in range(-6, 6):
    s = [p for p in pp if yb*0.1 <= p.y < yb*0.1+0.1]
    if s:
        print(f" y {yb*0.1:.1f}: n {len(s):5d} zmax {max(p.z for p in s):.2f} x {min(p.x for p in s):.2f}..{max(p.x for p in s):.2f}")
for o in hb.children_recursive:
    if o.type == "MESH":
        for n in o.data.materials[0].node_tree.nodes:
            if n.type == "TEX_IMAGE" and "Color" in n.image.name:
                im2 = n.image.copy(); im2.scale(512, 512); im2.filepath_raw = OUT + "bunk_color.png"; im2.file_format = "PNG"; im2.save()
