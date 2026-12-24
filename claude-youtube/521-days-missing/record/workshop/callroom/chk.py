import sys, math; R="/home/user/cines-engine/claude-youtube/521-days-missing/"; sys.path[:0]=[R+"../noir-kit",R+"scenes",R+"scenes/stages"]
import bpy, setkit as sk; sk.reset(); import importlib
st=importlib.import_module(sys.argv[sys.argv.index("--")+1]); st.build(cast=True); bpy.context.view_layer.update()
from mathutils import Vector
for c in ("agent_a","agent_b","agent_c"):
    rig=bpy.data.objects[c+"_rig"]; b=rig.pose.bones["head"]; f=-((rig.matrix_world@b.matrix).to_3x3()@Vector((0,1,0))).normalized(); e=bpy.data.objects[c+"_Left_eye"]
    print("HEAD",c,"at",[round(v,3) for v in rig.matrix_world@b.head],"looks",[round(v,3) for v in f],"az %.0f el %.0f"%(math.degrees(math.atan2(f.y,f.x)),math.degrees(math.asin(f.z))),"eye",[round(v,3) for v in e.matrix_world.translation])
import call_room_layers as ly; print("GROUPS",ly.groups())
