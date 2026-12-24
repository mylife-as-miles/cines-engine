exec(open("$WORK/et/buildcheck2.py").read().split("c = et.CAMERAS")[0])
dg = bpy.context.evaluated_depsgraph_get()
for nm in ("folder_back", "folder_tab", "folder_front"):
    o = bpy.data.objects[nm]
    ev = o.evaluated_get(dg)
    vs = [ev.matrix_world @ v.co for v in ev.data.vertices]
    low = sorted(vs, key=lambda v: v.z)[:6]
    print(nm, len(vs), [("%.3f %.3f %.4f" % (v.x, v.y, v.z - et.TOP)) for v in low])
    print("   mods", [m.type for m in o.modifiers], "parent", o.parent.name if o.parent else None)
o = bpy.data.objects["mug"]; ev = o.evaluated_get(dg)
vs = [ev.matrix_world @ v.co for v in ev.data.vertices]
print("mug y range %.3f %.3f x range %.3f %.3f" % (min(v.y for v in vs), max(v.y for v in vs), min(v.x for v in vs), max(v.x for v in vs)))
for ob in bpy.data.objects:
    if ob.name.startswith("mug") and ob.type in ("MESH", "CURVE"):
        e2 = ob.evaluated_get(dg)
        if ob.type == "MESH":
            v2 = [e2.matrix_world @ v.co for v in e2.data.vertices]
            print(ob.name, "y %.3f %.3f x %.3f %.3f" % (min(v.y for v in v2), max(v.y for v in v2), min(v.x for v in v2), max(v.x for v in v2)))
print("table front y", -et.TW / 2)
