"""linear scene colour -> AgX -> the film's grade. usage: python calc.py swatches.json (name: [r,g,b,exposure])"""
import json, subprocess, sys, os
import bpy
H=os.path.dirname(os.path.abspath(__file__))
src=open("/home/user/cines-engine/claude-youtube/521-days-missing/scenes/shoot.py").read()
i=src.index("GRADE = ("); j=src.index("COLD_GRADE = ")
ns={}; exec(src[i:j],ns); G=ns["GRADE"].split(",format=rgb24")[0]+",format=rgb24"
sw=json.load(open(sys.argv[-1]))
sc=bpy.context.scene
sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Base Contrast"; sc.view_settings.exposure=0
sc.render.image_settings.file_format="PNG"
n=len(sw); W=8
im=bpy.data.images.new("s",n*W,W,float_buffer=True)
px=[]
for y in range(W):
    for k,(r,g,b,e) in sw.items():
        f=2**e
        px+=[r*f,g*f,b*f,1.0]*W
im.pixels.foreach_set(px)
p=H+"/sw.png"; im.save_render(p,scene=sc)
q=H+"/swg.png"
subprocess.run(["ffmpeg","-loglevel","error","-y","-i",p,"-vf",G,q],check=True)
raw=subprocess.run(["ffmpeg","-loglevel","error","-i",q,"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
for i,k in enumerate(sw):
    o=((W//2)*n*W+i*W+W//2)*3
    r,g,b=raw[o:o+3]; l=.2126*r+.7152*g+.0722*b
    print(f"{k:34s} {r:3d} {g:3d} {b:3d}  #{r:02x}{g:02x}{b:02x} luma {l:.0f} sat {(max(r,g,b)-min(r,g,b))/max(r,g,b,1):.2f}")
