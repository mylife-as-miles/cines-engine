"""old approved raws -> approximate scene-linear (before exposure -1.5), assuming near-neutral light"""
import sys,numpy as np
from PIL import Image
sys.path.insert(0,"$WORK/rvgr"); import dev
xs=2.0**np.linspace(-12,7,2000,dtype=np.float32); g=dev.view(np.repeat(xs[None,:,None],3,2),0.0)[0].mean(1)
def inv(path,size=(960,540)):
    a=np.asarray(Image.open(path).convert("RGB").resize(size,Image.LANCZOS)).astype(np.float32)/255
    return np.interp(a@np.array([.2126,.7152,.0722],np.float32),g,xs).astype(np.float32)*2**1.5
if __name__=="__main__":
    R="/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/relay_void/"
    for n in ("final_phone_one_off","final_phones_00","p6_line_1111"):
        L=inv(R+n+".png"); print(n,"mean %.4f"%L.mean()); 
        for y in (30,120,200,280,330,400,460,520): print("  y",y," ".join("%.4f"%L[y-4:y+4,x-6:x+6].mean() for x in (30,150,280,400,480,560,680,800,930)))
