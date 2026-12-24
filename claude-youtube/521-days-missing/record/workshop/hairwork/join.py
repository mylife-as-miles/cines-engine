# join pngs side by side via ffmpeg-free: uses bpy-less PNG read through bpy image
import bpy,sys,numpy as np
out=sys.argv[sys.argv.index('--')+1];fs=sys.argv[sys.argv.index('--')+2:]
A=[]
for f in fs:
    im=bpy.data.images.load(f);w,h=im.size;a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);A.append(a.reshape(h,w,4))
H=max(a.shape[0] for a in A);A=[np.pad(a,((H-a.shape[0],0),(0,6),(0,0))) for a in A]
J=np.concatenate(A,1);J[...,3]=1
im=bpy.data.images.new('o',J.shape[1],J.shape[0]);im.pixels.foreach_set(J.ravel());im.filepath_raw=out;im.file_format='PNG';im.save()
