import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1], load_ui=False)
for n in ("cd6_glass", "cd6_win_night", "cell6_night"):
    o = bpy.data.objects.get(n)
    print(n, o and (tuple(round(v,3) for v in o.matrix_world.translation), o.visible_shadow, o.visible_transmission if o.type=='MESH' else o.data.energy))
print([o.name for o in bpy.data.objects if o.name.startswith("cd6")][:30])
sc = bpy.context.scene
print("caustics", sc.cycles.caustics_refractive, sc.cycles.caustics_reflective, "transp", sc.cycles.transparent_max_bounces)
