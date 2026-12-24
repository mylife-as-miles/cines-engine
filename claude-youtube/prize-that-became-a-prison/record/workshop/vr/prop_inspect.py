import sys, os
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
from mathutils import Vector
import props
bpy.ops.wm.read_factory_settings(use_empty=True)
OUT = os.path.dirname(os.path.abspath(__file__))
for name, size, axis in (("visiting-phone", 0.30, "z"), ("visitor-chair", 0.82, "z")):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    h = props.load(name, size=size, axis=axis)
    bpy.context.view_layer.update()
    print(name, "dims", h["dims"])
    meshes = [o for o in h.children_recursive if o.type == "MESH"]
    for o in meshes:
        me = o.data
        print(" mesh", o.name, len(me.vertices), "mats", [s.material.name for s in o.material_slots])
        pts = [o.matrix_world @ v.co for v in me.vertices]
        # histogram of points by y and x bins and z
        import collections
        for ax in "xyz":
            i = "xyz".index(ax)
            vals = sorted(p[i] for p in pts)
            lo, hi = vals[0], vals[-1]
            bins = collections.Counter(int((v - lo) / (hi - lo + 1e-9) * 10) for v in vals)
            print("  ", ax, round(lo, 3), round(hi, 3), [bins.get(k, 0) for k in range(11)])
        # normals: count of faces facing each direction weighted by area
        acc = collections.Counter()
        for p in me.polygons:
            n = (o.matrix_world.to_3x3() @ p.normal).normalized()
            k = max(range(3), key=lambda j: abs(n[j]))
            acc[("+" if n[k] > 0 else "-") + "xyz"[k]] += p.area
        print("   area by facing", {k: round(v, 4) for k, v in acc.items()})
    for img in bpy.data.images:
        if img.size[0] > 0:
            p = os.path.join(OUT, f"{name}_{img.name}.png".replace(" ", "_"))
            img.filepath_raw = p
            img.file_format = "PNG"
            try:
                img.save()
                print(" saved", p, img.size[:])
            except Exception as e:
                print(" save fail", e)
