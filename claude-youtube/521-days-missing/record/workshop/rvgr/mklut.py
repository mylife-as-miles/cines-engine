import sys, fcntl, os, traceback
R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages"
sys.path.insert(0,R); sys.path.insert(0,R+"/.."); sys.path.insert(0,R+"/../../../../noir-kit"); sys.path.insert(0,"/home/user/cines-engine/claude-youtube/noir-kit")
lock=open("/tmp/cines_render.lock","w"); fcntl.flock(lock,fcntl.LOCK_EX)
import bpy, numpy as np, light_layers as ll
bpy.ops.wm.read_factory_settings(use_empty=True)
if not os.path.exists(sys.argv[1]):
    N=49; ax=2.0**np.linspace(-12,7,N); ax[0]=0
    g=np.stack(np.meshgrid(ax,ax,ax,indexing="ij"),-1).astype(np.float32).reshape(N*N,N,3)
    np.save(sys.argv[1], ll.view(g,0.0).reshape(N,N,N,3).astype(np.float32)); print("LUT ok")
