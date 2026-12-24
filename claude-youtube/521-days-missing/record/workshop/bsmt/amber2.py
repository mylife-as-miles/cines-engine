import bpy, numpy as np, subprocess
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Base Contrast"; sc.view_settings.exposure=0
O=np.array((1,.30,.03)); T=np.array((.42,.80,.92))
rows=[("orange .30",O,0),("orange .24",np.array((1,.24,.01)),0),("orange .20",np.array((1,.20,0)),0),("orange .15",np.array((1,.15,0)),0),
 ("orange.30+teal.05",O,.05),("orange.30+teal.12",O,.12),("orange.20+teal.05",np.array((1,.2,0)),.05),("orange.20+teal.12",np.array((1,.2,0)),.12),
 ("teal light on greenblue",T*np.array((.13,.20,.20)),0),("teal on ochregrey",T*np.array((.27,.22,.14)),0),("teal on mint",T*np.array((.26,.46,.36)),0),
 ("teal on ochre blanket",T*np.array((.50,.30,.07)),0),("teal on red",T*np.array((.30,.04,.03)),0),("teal on plum",T*np.array((.205,.05,.125)),0),("moon2 on ochre",np.array((.6,.86,.95))*np.array((.5,.3,.07)),0),
 ("orange on greenblue",O*np.array((.16,.20,.18)),0),("orange on plum",O*np.array((.205,.05,.125)),0),("orange on pine",O*np.array((.34,.25,.14)),0)]
ints=[.05,.1,.18,.3,.5,.8,1.2,2,3.5,6]
H,W=len(rows)*8,len(ints)*8
a=np.ones((H,W,4),np.float32)
for i,(n,c,t) in enumerate(rows):
  for j,k in enumerate(ints): a[i*8:i*8+8,j*8:j*8+8,:3]=np.array(c)*k*(1 if i<8 else 1/max(.05,np.dot(c,(.2126,.7152,.0722)))*.35)+T*t
im=bpy.data.images.new("s",W,H,float_buffer=True,alpha=False); im.colorspace_settings.name="Linear Rec.709"
im.pixels.foreach_set(a.ravel()); im.update()
o="$WORK/bsmt/sw.png"
sc.render.image_settings.file_format="PNG"; im.save_render(o,scene=sc)
src=open("/home/user/cines-engine/claude-youtube/521-days-missing/scenes/shoot.py").read()
import re
i=src.index("\nGRADE = ("); j=src.index("COLD_GRADE"); exec(src[i:j].rsplit("\n",1)[0] if False else src[i:src.index(")\n",src.index("noise",i))+2])
G=GRADE.split(",vignette")[0]
print(G)
raw=lambda vf: np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i",o]+(["-vf",vf] if vf else [])+["-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout,np.uint8).reshape(H,W,3)[::-1]
r,g=raw(None),raw(G)
for i,(n,c,t) in enumerate(rows):
  print(f"{n:26s}",*["%3d,%3d,%3d"%tuple(int(v) for v in g[i*8+4,j*8+4]) for j in range(len(ints))],sep="  ")
