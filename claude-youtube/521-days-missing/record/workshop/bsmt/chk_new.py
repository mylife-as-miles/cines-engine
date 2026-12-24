import sys; R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path[:0]=[R+"/../../noir-kit",R,"$WORK/bsmt/new",R+"/stages"]
import bpy, time, setkit as sk
sk.reset(); t=time.time()
import basement_room as b
b.build(cast=True); print("build",time.time()-t)
for n,c in b.CAMERAS.items():
    cam=sk.camera(c["loc"],c["aim"],lens=c["lens"],focus=c["focus"],fstop=c["fstop"]); cam["stage_camera"]=n
    bpy.context.scene.render.resolution_x,bpy.context.scene.render.resolution_y=960,540; b.apply_camera(n)
    bpy.context.scene.render.resolution_x,bpy.context.scene.render.resolution_y=1920,1080
    bpy.context.view_layer.update()
    m=b.frame_metadata(n,bpy.context.scene,(1920,1080))
    if m: print(n,m["corners"],m["screen_centre"])
print("phone z",bpy.data.objects["phone"].location, "blanket verts",len(bpy.data.objects["blanket"].data.vertices))
