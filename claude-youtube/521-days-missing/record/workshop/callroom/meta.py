import sys, json
R="/home/user/cines-engine/claude-youtube/521-days-missing/"
sys.path[:0]=[R+"../noir-kit",R+"scenes",R+"scenes/stages"]
import bpy, setkit as sk
sk.reset()
import call_room as cr
cr.build(False)
sc=bpy.context.scene
for n in ("speaker","speaker_unlit","over"):
    c=cr.CAMERAS[n]; cam=sk.camera(c["loc"],c["aim"],lens=c["lens"],focus=c["focus"],fstop=c["fstop"]); cam["stage_camera"]=n
    sc.render.resolution_x,sc.render.resolution_y=1920,1080; bpy.context.view_layer.update()
    print("META",n,json.dumps(cr.frame_metadata(n,sc,(1920,1080))))
