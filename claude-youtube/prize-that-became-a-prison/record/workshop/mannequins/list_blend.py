import sys, bpy, collections
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1])
body = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("WGT")]
wgt = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("WGT")]
print("body meshes:", len(body), "widgets:", len(wgt))
for o in sorted(body, key=lambda o: -len(o.data.vertices))[:12]:
    print(f"  {o.name:28s} verts {len(o.data.vertices):6d} dims {tuple(round(d,3) for d in o.dimensions)} parent {o.parent.name if o.parent else None} "
          f"mods {[m.type for m in o.modifiers]} hidden {o.hide_render}")
print("scenes:", [s.name for s in bpy.data.scenes], "collections:", [c.name for c in bpy.data.collections][:10])
r = bpy.data.objects.get("rig.001"); print("rig.001 scale", tuple(r.scale), "dims", tuple(round(d,2) for d in r.dimensions), "hidden", r.hide_render)
