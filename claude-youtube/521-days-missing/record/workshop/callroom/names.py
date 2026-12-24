import sys; R="/home/user/cines-engine/claude-youtube/521-days-missing/"; sys.path[:0]=[R+"../noir-kit",R+"scenes",R+"scenes/stages"]
import bpy, setkit as sk; sk.reset(); import call_room as room; room.build(cast=False)
bpy.context.view_layer.update(); print("TOP", sorted({o.name.split("_")[0] for o in bpy.data.objects}))
print("TABLE", [(o.name,[round(v,2) for v in o.matrix_world.translation]) for o in bpy.data.objects if o.parent is None and 0.6<o.matrix_world.translation.z<0.8 and abs(o.matrix_world.translation.x)<2.5 and -1.5<o.matrix_world.translation.y<0][:60])
print("RENDER", sk.render._orig.__module__, sk.render._orig.__name__)
