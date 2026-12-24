import sys, bpy
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1])
b = bpy.data.objects["lowman_shoes"]; r = bpy.data.objects["rig.001"]
print("vgroups", len(b.vertex_groups), sorted(g.name for g in b.vertex_groups)[:80])
ctrl = [pb.name for pb in r.pose.bones if not pb.name.startswith(("DEF-", "ORG-", "MCH-", "VIS"))]
print("controls", len(ctrl), ctrl[:90])
