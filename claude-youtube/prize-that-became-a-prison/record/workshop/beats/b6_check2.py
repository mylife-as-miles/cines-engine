import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/anim_beats")
import beats_common as BC
C = BC.C
import bpy
BC.set_clock()
bpy.ops.wm.open_mainfile(filepath="/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/anim_beats/blend/B6_tote.blend")
tote = bpy.data.objects["handbag-tote"]
tm = [o for o in tote.children_recursive if o.type == "MESH" and o.name != "tote front hem"]
suit = [bpy.data.objects["OfficerA_male_elegantsuit01"]]
body = [bpy.data.objects["OfficerA_body"]]
fr = list(range(1, 129, 6)) + [128]
h = C.clearance(tm, suit, fr, "tote vs officer suit"); print("SUIT", h)
h = C.clearance(tm, body, fr, "tote vs officer body (hand)"); print("BODY", h)
