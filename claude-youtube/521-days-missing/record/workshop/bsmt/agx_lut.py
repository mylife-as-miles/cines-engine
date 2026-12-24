"""Blender's AgX (Base Contrast), sampled once: lut.npy[r,g,b] -> display 0..1 for scene linear 2**(-13 + 20*i/63)"""
import sys; sys.path[:0]=["/home/user/cines-engine/claude-youtube/noir-kit","/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages"]
import bpy, numpy as np, setkit as sk, light_layers as ll
sk.reset(); n=64; v=2.0**(-13+20*np.arange(n)/(n-1)); v[0]=0.0
sc=bpy.context.scene; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Base Contrast"
a=np.stack(np.meshgrid(v,v,v,indexing="ij"),-1).reshape(512,512,3).astype(np.float32)
d=ll.view(a,0.0); np.save("$WORK/bsmt/lut.npy",d.reshape(n,n,n,3).astype(np.float32))
t=np.random.default_rng(1).random((64,64,3)).astype(np.float32)**3*4; np.savez("$WORK/bsmt/lut_test.npz",t=t,d=ll.view(t,0.0)); print("lut done")
