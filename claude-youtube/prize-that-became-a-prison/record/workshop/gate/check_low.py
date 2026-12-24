exec(open("$WORK/gate/check_cast.py").read().split("import departure_gate_aircraft")[0])
d = bpy.data.objects["Dawn"]
dg = bpy.context.evaluated_depsgraph_get()
for o in [d] + list(d.children_recursive):
    if o.type != "MESH":
        continue
    ev = o.evaluated_get(dg); me = ev.to_mesh()
    zs = [(o.matrix_world @ v.co) for v in me.vertices]
    if zs:
        lo = min(zs, key=lambda p: p.z)
        print(o.name, "verts", len(zs), "min z %.3f at (%.2f, %.2f)" % (lo.z, lo.x, lo.y), "max z %.3f" % max(p.z for p in zs))
    ev.to_mesh_clear()
