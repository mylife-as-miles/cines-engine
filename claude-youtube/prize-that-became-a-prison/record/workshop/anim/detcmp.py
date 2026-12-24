import bpy, sys, hashlib
out = []
for path in sys.argv[-2:]:
    bpy.ops.wm.open_mainfile(filepath=path, load_ui=False)
    sc = bpy.context.scene
    h = hashlib.sha256()
    for f in (1, 58, 116):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        for o in sorted(bpy.data.objects, key=lambda o: o.name):
            for row in o.matrix_world: h.update(("%.5f" * 4 % tuple(row)).encode())
            if o.name.endswith("_dust"):
                ev = o.evaluated_get(dg)
                pc = ev.data if ev.type == "POINTCLOUD" else None
                geo = ev.evaluated_geometry() if hasattr(ev, "evaluated_geometry") else None
                me = ev.to_mesh() if ev.type == "MESH" else None
                n = 0
                if geo is not None and geo.pointcloud is not None:
                    att = geo.pointcloud.attributes["position"]
                    import numpy as np
                    arr = np.zeros(len(att.data) * 3, dtype=np.float32)
                    att.data.foreach_get("vector", arr)
                    h.update(np.round(arr, 5).tobytes()); n = len(att.data)
                print(o.name, "points hashed", n)
    out.append(h.hexdigest()[:16])
print("DET", out, "same" if out[0] == out[1] else "DIFFERENT")
