import sys, bpy
def report(tag):
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    v = sum(len(o.data.vertices) for o in meshes); f = sum(len(o.data.polygons) for o in meshes)
    print(f"== {tag}: {len(meshes)} meshes, {v} verts, {f} faces; materials: {[m.name for m in bpy.data.materials][:6]}")
    for a in arms:
        names = [b.name for b in a.data.bones]
        print(f"   armature {a.name}: {len(names)} bones, e.g. {names[:12]}")
        print(f"   rigify-like: {any(n.startswith(('ORG-','DEF-','MCH-')) for n in names)}; has hands/fingers: {any('finger' in n.lower() or 'thumb' in n.lower() or 'index' in n.lower() for n in names)}")
    import mathutils
    pts = [o.matrix_world @ mathutils.Vector(c) for o in meshes for c in o.bound_box]
    if pts:
        mn = [min(p[i] for p in pts) for i in range(3)]; mx = [max(p[i] for p in pts) for i in range(3)]
        print(f"   size (m): {[round(mx[i]-mn[i],3) for i in range(3)]}; shape keys: {[o.name for o in meshes if o.data.shape_keys]}")
    for t in bpy.data.texts: print("   text block:", t.name, t.as_string()[:300].replace("\n"," | "))
    print("   actions:", [a.name for a in bpy.data.actions][:10])
src = sys.argv[sys.argv.index("--") + 1]
if src.endswith(".blend"):
    bpy.ops.wm.open_mainfile(filepath=src)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src)
report(src.split("/")[-1])
