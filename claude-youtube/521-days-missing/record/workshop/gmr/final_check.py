"""Before the line: build the stage as shoot.py does, switch to every camera, and check what is on, what each light reaches and the frame."""
import sys, resource
R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages"
sys.path[:0]=[R, R+"/..", R+"/../../../noir-kit"]
import bpy, setkit as sk
sk.reset()
import gamer_room as g, gamer_room_set as st
g.build(cast=True)
sc=bpy.context.scene
for cam,c in g.CAMERAS.items():
    co=sk.camera(c["loc"],c["aim"],c["lens"],focus=c["focus"],fstop=c["fstop"]); co["stage_camera"]=cam; g.apply_camera(cam)
    on={n:round(o.data.energy,3) for n,o in st.LIGHTS.items() if not o.hide_render}
    miss=[k for k in g.WATTS[cam] if not any(n==k or n.rstrip("0123456789")==k for n in on)]
    print("CHECK",cam,"on:",on,"| listed but missing:",miss)
    ppl=sorted({k for k,v in g._CAST.items() for o in v["objects"] if o.type!="EMPTY" and not o.hide_render}); print("CHECK",cam,"people in frame:",ppl)
    m=g.frame_metadata(cam,sc,(1920,1080)); print("CHECK",cam,"corners:",m["corners"] if m else None)
for n in ("k_hair","k_thru","h_hand","d_glow"):
    o=st.LIGHTS[n]; r=o.light_linking.receiver_collection; b=o.light_linking.blocker_collection
    print("CHECK",n,[round(v,2) for v in o.location],"lights",[x.name for x in r.objects] if r else "all","| not shaded by",len(b.objects) if b else 0,"objects")
print("CHECK monitor material",[m.material.name for m in bpy.data.objects["screen_monitor"].material_slots],"| peak MB",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)
