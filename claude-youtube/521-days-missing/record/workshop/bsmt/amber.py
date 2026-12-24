import bpy, numpy as np, subprocess
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Base Contrast"; sc.view_settings.exposure=0
cols=[(1,.5,.13),(1,.38,.06),(1,.30,.03),(1,.25,.01),(1,.21,0),(1,.17,0),(1,.12,0),(1,1,1),(.8,.88,1)]
ints=[.05,.1,.18,.3,.5,.8,1.2,2,3.5,6]
H,W=len(cols)*8,len(ints)*8
a=np.ones((H,W,4),np.float32)
for i,c in enumerate(cols):
  for j,k in enumerate(ints): a[i*8:i*8+8,j*8:j*8+8,:3]=np.array(c)*k
im=bpy.data.images.new("s",W,H,float_buffer=True,alpha=False); im.colorspace_settings.name="Linear Rec.709"
im.pixels.foreach_set(a.ravel()); im.update()
o="$WORK/bsmt/sw.png"
sc.render.image_settings.file_format="PNG"; im.save_render(o,scene=sc)
G=("curves=r='0/0.02 0.5/0.46 1/0.95':g='0/0.03 0.5/0.5 1/0.97':b='0/0.06 0.5/0.56 1/1',hue=s=0.55,format=rgb24")
raw=lambda vf: np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i",o]+(["-vf",vf] if vf else [])+["-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout,np.uint8).reshape(H,W,3)[::-1]
r,g=raw(None),raw(G)
for i,c in enumerate(cols):
  print(c); print("  raw ",*[tuple(int(v) for v in r[i*8+4,j*8+4]) for j in range(len(ints))]); print("  grad",*[tuple(int(v) for v in g[i*8+4,j*8+4]) for j in range(len(ints))])
