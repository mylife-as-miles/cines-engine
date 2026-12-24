import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
from mathutils import Vector
import setkit as sk, props
sk.reset()
for name, size, axis in (("dawn-suitcase", 0.66, "z"), ("extra-bag-closed", 0.75, "long")):
    h = props.load(name, size=size, axis=axis)
    meshes = [o for o in h.children_recursive if o.type == "MESH"]
    print(name, h["dims"], [ (o.name, len(o.data.vertices), [m.name for m in o.data.materials]) for o in meshes])
    for o in meshes:
        for m in o.data.materials:
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            print("  mat", m.name, [n.type for n in m.node_tree.nodes])
            for img in [n.image for n in m.node_tree.nodes if n.type == "TEX_IMAGE"]:
                print("   img", img.name, img.size[:])
    # sample: where are the extreme points? (handle on top etc.)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
    import statistics
    for ax in range(3):
        lo = min(p[ax] for p in pts); hi = max(p[ax] for p in pts)
        print("  axis", "xyz"[ax], round(lo,3), round(hi,3))
    # top-region extents (handle)
    hz = max(p.z for p in pts)
    top = [p for p in pts if p.z > hz - 0.06]
    print("  top region x", round(min(p.x for p in top),3), round(max(p.x for p in top),3), "y", round(min(p.y for p in top),3), round(max(p.y for p in top),3))
    low = [p for p in pts if p.z < 0.05]
    print("  low region x", round(min(p.x for p in low),3), round(max(p.x for p in low),3), "y", round(min(p.y for p in low),3), round(max(p.y for p in low),3))
    # profile: x extents at heights
    for z in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6):
        band = [p for p in pts if abs(p.z - z) < 0.02]
        if band:
            print("   z", z, "x", round(min(p.x for p in band),3), round(max(p.x for p in band),3), "y", round(min(p.y for p in band),3), round(max(p.y for p in band),3))
    h.location = (5, 5, 0)
