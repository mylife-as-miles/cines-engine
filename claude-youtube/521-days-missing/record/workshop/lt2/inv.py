import sys,os,json; sys.path.insert(0,os.environ["S"])
from sw import *
# LUT: log2 grid -> graded display colour
N=33; ax=np.concatenate([[0.0],2.0**np.linspace(-9,4.5,N-1)])
R_,G_,B_=np.meshgrid(ax,ax,ax,indexing="ij"); L=np.stack([R_,G_,B_],-1).reshape(-1,3).astype(np.float32)
W=N*N; a=np.ones((N,W,4),np.float32); a[...,:3]=L.reshape(N,W,3)
im=bpy.data.images.new("l",W,N,float_buffer=True); im.colorspace_settings.name="Linear Rec.709"; im.pixels.foreach_set(a.ravel())
sc=bpy.context.scene; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Base Contrast"; sc.view_settings.exposure=0
sc.render.image_settings.file_format="PNG"; sc.render.image_settings.color_depth="16"; sc.render.image_settings.color_mode="RGB"
im.save_render(S+"/lut.png",scene=sc)
raw=subprocess.run(["ffmpeg","-loglevel","error","-i",S+"/lut.png","-vf",G+",format=rgb48le","-f","rawvideo","-pix_fmt","rgb48le","-"],capture_output=True).stdout
p=np.frombuffer(raw,np.uint16).reshape(N,W,3)[::-1].reshape(-1,3)/65535.*255
np.savez(S+"/lut.npz",ax=ax,p=p.reshape(N,N,N,3).astype(np.float32))
