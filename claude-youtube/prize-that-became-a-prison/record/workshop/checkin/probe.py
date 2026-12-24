import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
from mathutils import Vector
import setkit as sk, props
sk.reset()
for name, size, axis, kw in (("dawn-suitcase", 0.66, "z", {}), ("extra-bag-closed", 0.75, "long", {}), ("luggage-trolley", 1.0, "long", {})):
    h = props.load(name, size=size, axis=axis, loc=(0, 0, 0), **kw)
    bpy.context.view_layer.update()
    ms = [o for o in h.children_recursive if o.type == "MESH"]
    pts = [o.matrix_world @ v.co for o in ms for v in o.data.vertices]
    print(name, "dims", h["dims"], "nverts", len(pts))
    # height profile along x and y: max z in bins
    for ax in (0, 1):
        lo = min(p[ax] for p in pts); hi = max(p[ax] for p in pts)
        bins = 8
        row = []
        for i in range(bins):
            a = lo + (hi - lo) * i / bins; b = lo + (hi - lo) * (i + 1) / bins
            zs = [p.z for p in pts if a <= p[ax] <= b]
            row.append((round(a, 2), round(max(zs), 2) if zs else None, len(zs)))
        print("  axis", "xy"[ax], row)
    # centroid of high points (top 10%)
    zmax = max(p.z for p in pts)
    top = [p for p in pts if p.z > zmax * 0.9]
    c = sum(top, Vector()) / len(top)
    print("  top centroid", tuple(round(v, 3) for v in c))
    bot = [p for p in pts if p.z < zmax * 0.08]
    c = sum(bot, Vector()) / len(bot)
    print("  bottom centroid", tuple(round(v, 3) for v in c), len(bot))
    for o in list(h.children_recursive) + [h]:
        bpy.data.objects.remove(o, do_unlink=True)
