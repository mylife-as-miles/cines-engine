import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
from mathutils import Vector
import setkit as sk, props
sk.reset()
for name, size, axis in (("dawn-suitcase", 0.66, "z"), ("desk-lamp", 0.55, "z")):
    h = props.load(name, size=size, axis=axis, loc=(0, 0, 0))
    print("PROBE", name, h["dims"])
    meshes = [o for o in h.children_recursive if o.type == "MESH"]
    bpy.context.view_layer.update()
    for o in meshes:
        me = o.data
        pts = [o.matrix_world @ v.co for v in me.vertices]
        print("  mesh", o.name, len(me.vertices), [m.name for m in me.materials])
        # profile: for z bands, x/y extents
        zs = sorted(p.z for p in pts); top = zs[-1]
        for z0 in [i * top / 10 for i in range(10)]:
            band = [p for p in pts if z0 <= p.z < z0 + top / 10]
            if band:
                print(f"   z {z0:.3f}: x {min(p.x for p in band):+.3f}..{max(p.x for p in band):+.3f} y {min(p.y for p in band):+.3f}..{max(p.y for p in band):+.3f} n {len(band)}")
    for o in [h] + list(h.children_recursive):
        o.location.z -= 0 
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
