import sys, os
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
from mathutils import Vector
import setkit as sk
import props
OUT = "$WORK/home/tex"
os.makedirs(OUT, exist_ok=True)
for name, size, axis in [("kitchen-table", 0.76, "z"), ("dining-chair", 0.95, "z"), ("dining-table", 1.8, "long"), ("laptop", 0.33, "long")]:
    sk.reset()
    h = props.load(name, size, axis)
    bpy.context.view_layer.update()
    meshes = [o for o in h.children_recursive if o.type == "MESH"]
    for o in meshes:
        for sl in o.material_slots:
            for n in sl.material.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image and n.image.name.startswith("Color"):
                    im = n.image.copy()
                    im.scale(1024, 1024)
                    im.filepath_raw = f"{OUT}/{name}.png"
                    im.file_format = "PNG"
                    im.save()
    if name == "kitchen-table":
        pts = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
        top = [p for p in pts if p.z > 0.7]
        rmax = max((p.x**2 + p.y**2) ** 0.5 for p in top)
        print("KT top corner radius max", rmax, "count near corner", sum(1 for p in top if abs(p.x) > 0.4 and abs(p.y) > 0.4))
        zs = sorted(set(round(p.z, 3) for p in top))
        print("KT top z levels", zs[-10:])
    if name == "dining-chair":
        pts = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
        seat = [p for p in pts if -0.15 < p.x < 0.25 and abs(p.y) < 0.15]
        print("chair seat top z (centre region) max", max(p.z for p in seat if p.z < 0.6))
        for x in (-0.1, 0.0, 0.1, 0.2):
            s = [p.z for p in pts if abs(p.x - x) < 0.02 and abs(p.y) < 0.05 and p.z < 0.6]
            print("  seat z at x", x, round(max(s), 3) if s else None)
        for z in (0.55, 0.65, 0.75, 0.85, 0.92):
            s = [p.x for p in pts if abs(p.z - z) < 0.02 and abs(p.y) < 0.05]
            print("  back front x at z", z, round(max(s), 3) if s else None, round(min(s), 3) if s else None)
    if name == "laptop":
        pts = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
        for z in (0.03, 0.08, 0.13, 0.18, 0.22):
            s = [p.x for p in pts if abs(p.z - z) < 0.006 and abs(p.y) < 0.1]
            print("  lid x at z", z, round(min(s), 4), round(max(s), 4))
        base = [p for p in pts if p.z < 0.025]
        print("  base x", min(p.x for p in base), max(p.x for p in base), "top z of base (x<0.05)", max(p.z for p in pts if p.x < 0.05))
