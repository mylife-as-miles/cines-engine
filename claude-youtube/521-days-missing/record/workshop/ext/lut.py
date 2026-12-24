import subprocess, os, numpy as np, bpy
H=os.path.dirname(os.path.abspath(__file__))
src=open("/home/user/cines-engine/claude-youtube/521-days-missing/scenes/shoot.py").read()
i=src.index("GRADE = ("); j=src.index("COLD_GRADE = ")
ns={}; exec(src[i:j],ns); G=ns["GRADE"].split(",format=rgb24")[0]+",format=rgb24"
sc=bpy.context.scene
sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Base Contrast"; sc.view_settings.exposure=0
sc.render.image_settings.file_format="PNG"; sc.render.image_settings.color_depth="8"
N=64
ax=np.concatenate([[0.0],2.0**np.linspace(-11,4.5,N-1)]).astype(np.float32)
R,Gg,B=np.meshgrid(ax,ax,ax,indexing="ij")
P=np.stack([R,Gg,B,np.ones_like(R)],-1).reshape(-1,4)
w=512; h=len(P)//w
im=bpy.data.images.new("s",w,h,float_buffer=True); im.pixels.foreach_set(P.ravel())
p=H+"/lut.png"; im.save_render(p,scene=sc)
raw=subprocess.run(["ffmpeg","-loglevel","error","-i",p,"-vf",G,"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
o=np.frombuffer(raw,np.uint8).reshape(h,w,3)[::-1].reshape(N,N,N,3)
np.savez_compressed(H+"/lut.npz",ax=ax,o=o)
