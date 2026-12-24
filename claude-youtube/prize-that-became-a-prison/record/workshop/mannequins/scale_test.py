import sys, math, bpy
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import setkit as sk
sk.reset()
A = "/home/user/cines-engine/claude-youtube/noir-kit/assets/rigged_human_structure.blend"
def load(tag, keep_meta):
    names = ["rig.001", "lowman_shoes"] + (["metarig.001"] if keep_meta else [])
    with bpy.data.libraries.load(A, link=False) as (src, dst):
        dst.objects = names
    for o in dst.objects: bpy.context.scene.collection.objects.link(o)
    rig, body = dst.objects[0], dst.objects[1]
    print(tag, "body parent:", body.parent.name if body.parent else None, "rig scale", tuple(round(v,2) for v in rig.scale),
          "mods", [(m.type, m.object.name if m.object else None) for m in body.modifiers])
    return dst.objects
# A: parent everything to an empty scaled 1.75/6.0
objs = load("A", False)
e = bpy.data.objects.new("holder", None); bpy.context.scene.collection.objects.link(e)
objs[0].parent = e; e.scale = (1.75 / 6.0,) * 3; e.location = (-0.6, 0, 0)
for m in list(objs[1].modifiers):
    if m.type == "ARMATURE" and m.object is not objs[0]: objs[1].modifiers.remove(m)
# B: keep the metarig, scale the rig directly
objs2 = load("B", True)
objs2[0].scale = (1.75 / 1.98,) * 3; objs2[0].location = (0.6, 0, 0)
sk.box("floor", (20, 20, 0.02), (0, 0, -0.01), sk.mat("f", (0.3, 0.3, 0.3)))
sk.area_light("k", (-2, -3, 4), (3, 3), 600).constraints.new("TRACK_TO").target = bpy.data.objects["floor"]
sk.camera((0, -5.5, 1.0), (0, 0, 0.9), lens=35)
sk.render(sys.argv[-1], 12, (800, 450), exposure=0.0, world=0.2)
