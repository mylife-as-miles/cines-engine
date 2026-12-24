"""the stage without the figure, one of its low cameras, small: low_chk.py <width> <spp> <tag> [cam]"""
import sys, time, os, subprocess, resource; R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes"; S="$WORK/bsmt/"
sys.path[:0]=[R+"/../../noir-kit",R,S+"new",R+"/stages"]
os.environ["LAYERS_DIR"]=S+"layers"; os.environ["LAYERS_TMP"]=S
import bpy, numpy as np, setkit as sk
sk.reset(); t=time.time(); import basement_room as b, basement_room_low as lo
assert b.__file__.startswith(S) and lo.__file__.startswith(S), (b.__file__,lo.__file__)
W,spp,tag=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; H=W*9//16; mem=lambda:resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6; sc=bpy.context.scene
b.build(cast=False); print("build %.1f s, %.1f GB"%(time.time()-t,mem()),flush=True); exec(open(S+"grade.py").read()); sc.render.threads_mode="FIXED"; sc.render.threads=3
from bpy_extras.object_utils import world_to_camera_view as w2c
for n in ("phone_low","phone_low_lit"):
    c=b.CAMERAS[n]
    for o in [o for o in bpy.data.objects if o.type=="CAMERA"]: bpy.data.objects.remove(o)
    cam=sk.camera(c["loc"],c["aim"],lens=c["lens"],focus=c["focus"],fstop=c["fstop"]); cam["stage_camera"]=n; sc.render.resolution_x,sc.render.resolution_y=W,H
    p=S+f"low_{tag}_{c['state']}.png"; t=time.time()
    sk.render(p,spp,(W,H),exposure=c["exposure"],noise_threshold=0.03)
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",p,"-vf",GRADE,p.replace(".png","_g.png")],check=True)
    m=b.frame_metadata(n,sc,(W,H)); print(n,"%.0f s"%(time.time()-t),"%.1f GB"%mem(),"centre",m["screen_centre"],m["state"],{k:[round(v[0]/W,3),round(v[1]/H,3)] for k,v in m["corners"].items()},m["depth_m"],flush=True)
