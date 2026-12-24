import sys, numpy as np, subprocess
from PIL import Image
S="$WORK/bsmt/"
sys.path[:0]=[S+"new",S]
from grade import GRADE
import basement_room_lit as lit
def rd(p):
    w,h=Image.open(p).size; r=subprocess.run(["ffmpeg","-loglevel","error","-i",p,"-f","rawvideo","-pix_fmt","gray16le","-"],check=True,capture_output=True).stdout
    return (np.frombuffer(r,"<u2").reshape(h,w).astype(np.float64)/65535)**2*4
names="phone face_hair face_cloth face_denim edge_hair edge_sleeve edge_sleeve_far edge_knee floor crate".split()
L={n:rd(f"{S}n1_call_light.amber_{n}.png") for n in names}
base=np.asarray(Image.open("/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/basement_room/color_call.png").convert("RGB").resize((1920,1080))).astype(np.float64)/255
up=lambda a:np.asarray(Image.fromarray(a.astype(np.float32),"F").resize((1920,1080),Image.BICUBIC)).astype(np.float64)
s=0
for n in names: s=s+up(L[n])*float(dict(a.split("=") for a in sys.argv[2:]).get(n,1))
s=np.maximum(s,0)*2**-0.75
s=s+sum(w*lit.blur(np.minimum(s,3),sg) for sg,w in ((4,.12),(16,.10),(60,.05)))
a=1-np.exp(-s); o=lit.orange(a)
d=1-(1-base*(1-a[...,None]*np.array(lit.UNDER)))*(1-o)
p=S+sys.argv[1]+".png"; Image.fromarray(np.clip(np.round(d*255),0,255).astype(np.uint8)).save(p)
subprocess.run(["ffmpeg","-loglevel","error","-y","-i",p,"-vf",GRADE,p.replace(".png","_g.png")],check=True)
Image.open(p.replace(".png","_g.png")).crop((620,560,1420,1010)).resize((1600,900),Image.LANCZOS).save(p.replace(".png","_z.png"))
