import sys, math
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
from mathutils import Vector
import setkit as sk, props
for name, size, axis in (("judge-chair", 1.25, "z"), ("gallery-bench", 2.0, "long"), ("microphone", 0.45, "z")):
    sk.reset()
    h = props.load(name, size=size, axis=axis)
    bpy.context.view_layer.update()
    pts = []
    for o in h.children_recursive:
        if o.type == "MESH":
            mw = o.matrix_world
            pts += [mw @ v.co for v in o.data.vertices]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    print(name, "dims", h["dims"], "n", len(pts), "x", round(min(xs),3), round(max(xs),3), "y", round(min(ys),3), round(max(ys),3), "z", round(min(zs),3), round(max(zs),3))
    H = max(zs)
    for lo, hi in ((0.0, 0.1), (0.1, 0.3), (0.3, 0.45), (0.45, 0.6), (0.6, 0.8), (0.8, 1.0)):
        sel = [p for p in pts if lo * H <= p.z < hi * H]
        if sel:
            print(f"  z {lo:.2f}-{hi:.2f}: n {len(sel)} cx {sum(p.x for p in sel)/len(sel):+.3f} cy {sum(p.y for p in sel)/len(sel):+.3f} "
                  f"x[{min(p.x for p in sel):+.3f},{max(p.x for p in sel):+.3f}] y[{min(p.y for p in sel):+.3f},{max(p.y for p in sel):+.3f}]")
    mats = set()
    for o in h.children_recursive:
        if o.type == "MESH":
            for s in o.material_slots:
                if s.material: mats.add(s.material.name)
    print("  mats", mats)
    for m in mats:
        mm = bpy.data.materials[m]
        b = next((n for n in mm.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        imgs = [n.image.name + str(tuple(n.image.size)) for n in mm.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]
        print("   ", m, imgs, "rough", b.inputs["Roughness"].default_value if b else None, "metal", b.inputs["Metallic"].default_value if b else None)
