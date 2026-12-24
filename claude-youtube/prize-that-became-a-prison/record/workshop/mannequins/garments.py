import sys, bpy, mathutils, os
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import setkit as sk, rigged
O = "/home/user/cines-engine/claude-youtube/noir-kit/assets/outfits/"
sk.reset()
def bbox(objs):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    pts = [o.matrix_world @ mathutils.Vector(c) for o in objs for c in o.evaluated_get(dg).bound_box]
    lo = mathutils.Vector([min(p[i] for p in pts) for i in range(3)]); hi = mathutils.Vector([max(p[i] for p in pts) for i in range(3)])
    return lo, hi
for i, f in enumerate(["female_overcoat.glb", "man_black_business_suit.glb", "scrubs_clothing.glb", "uniform_jacket_raf.glb", "peaked_cap_1.fbx"]):
    before = set(bpy.data.objects)
    (bpy.ops.import_scene.fbx if f.endswith(".fbx") else bpy.ops.import_scene.gltf)(filepath=O + f)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    lo, hi = bbox(meshes)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in meshes)
    arms = [o for o in new if o.type == "ARMATURE"]
    print(f"GARMENT {f}: {len(meshes)} meshes, {tris} tris, size {[round(v,3) for v in (hi-lo)]}, min {[round(v,2) for v in lo]}, "
          f"armature {[ (a.name, len(a.data.bones)) for a in arms]}, mesh names {[o.name for o in meshes][:6]}")
    # put each garment in a row, keep its own scale, rest it on the floor
    roots = [o for o in new if o.parent is None]
    off = mathutils.Vector((i * 1.3 - 2.6, 0, 0)) - mathutils.Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z if f != "peaked_cap_1.fbx" else lo.z - 1.62))
    for r in roots: r.location += off
rigged.figure("Ref", 1.75, rigged.Outfit(), pose={}, location=(4.0, 0, 0))
sk.box("floor", (30, 30, 0.02), (0, 0, -0.01), sk.mat("f", (0.3, 0.3, 0.3)))
for loc, en in (((-3, -6, 5), 1500), ((5, -3, 3), 500), ((0, 5, 4), 800)):
    l = sk.area_light("k", loc, (4, 4), en); c = l.constraints.new("TRACK_TO"); c.target = bpy.data.objects["floor"]
sk.camera((0.7, -9.5, 1.1), (0.7, 0, 0.95), lens=40)
sk.render(sys.argv[-1], 16, (1600, 600), exposure=0.0, world=0.15)
