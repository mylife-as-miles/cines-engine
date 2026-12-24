import sys, bpy, mathutils
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import setkit as sk, rigged, cast
sk.reset()
hd = cast.person("Dawn", gender=0.0, height_cm=168, hair="bun")
bpy.context.view_layer.update()
def wdims(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg)
    pts = [o.matrix_world @ mathutils.Vector(c) for c in e.bound_box]
    return [round(max(p[i] for p in pts) - min(p[i] for p in pts), 3) for i in range(3)], [round(sum(p[i] for p in pts)/8, 3) for i in range(3)]
for o in bpy.data.objects:
    if o.type == "MESH":
        print("OBJ", o.name, "parent", o.parent.name if o.parent else None, o.parent_type, o.parent_bone, "scale", tuple(round(v, 3) for v in o.matrix_world.to_scale()), "dims/centre", wdims(o))
rig = bpy.data.objects[hd["rig"]]
print("RIG scale", tuple(rig.matrix_world.to_scale()), "DEF-spine.006 length", round(rig.data.bones["DEF-spine.006"].length, 3))
