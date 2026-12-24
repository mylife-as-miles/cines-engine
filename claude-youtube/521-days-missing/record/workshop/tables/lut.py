"""AgX (Base Contrast, exposure 0) + the film's GRADE as a table: linear scene rgb -> graded 8-bit. No render."""
import bpy, numpy as np, subprocess, re
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.view_settings.view_transform="AgX"
sc.view_settings.look="AgX - Base Contrast"
sc.view_settings.exposure=0
n=41
ax=2.0**np.linspace(-13,5,n)
g=np.stack(np.meshgrid(ax,ax,ax,indexing="ij"),-1).reshape(-1,3)
W=n*n; H=n
px=np.ones((H,W,4),np.float32); px[...,:3]=g.reshape(H,W,3)
im=bpy.data.images.new("t",W,H,float_buffer=True); im.colorspace_settings.name="Linear Rec.709"
im.pixels.foreach_set(px.ravel())
sc.render.image_settings.file_format="PNG"; sc.render.image_settings.color_depth="8"
im.save_render("agx.png",scene=sc)
src=open("/home/user/cines-engine/claude-youtube/521-days-missing/scenes/shoot.py").read()
ns={}; exec(src[src.index("\nGRADE = (")+1:src.index("\nCOLD_GRADE = ")],ns)
G=ns["GRADE"].split("format=rgb24")[0]+"format=rgb24"
subprocess.run(["ffmpeg","-loglevel","error","-y","-i","agx.png","-vf",G,"agx_graded.png"],check=True)
