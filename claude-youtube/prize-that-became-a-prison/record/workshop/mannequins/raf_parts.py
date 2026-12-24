import bpy, mathutils
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/home/user/cines-engine/claude-youtube/noir-kit/assets/outfits/uniform_jacket_raf.glb")
bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.type == "MESH":
        pts = [o.matrix_world @ v.co for v in o.data.vertices]
        lo = [min(p[i] for p in pts) for i in range(3)]; hi = [max(p[i] for p in pts) for i in range(3)]
        print("PART", o.name, len(o.data.polygons), "faces", "z", round(lo[2], 3), round(hi[2], 3), "size", [round(hi[i]-lo[i], 3) for i in range(3)],
              "mat", [m.name for m in o.data.materials])
bpy.ops.import_scene.fbx(filepath="/home/user/cines-engine/claude-youtube/noir-kit/assets/outfits/peaked_cap_1.fbx")
for o in bpy.data.objects:
    if o.type == "MESH" and "cap" in o.name.lower():
        pts = [o.matrix_world @ v.co for v in o.data.vertices]
        print("CAP", o.name, [round(max(p[i] for p in pts) - min(p[i] for p in pts), 3) for i in range(3)], "min z", round(min(p.z for p in pts), 3), "mats", [m.name for m in o.data.materials])
