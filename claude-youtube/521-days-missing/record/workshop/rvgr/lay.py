"""lay.py: stand-in for the word plates (no Blender): the letters' real outlines, extruded, seen by the phone_one camera"""
import sys,json,math,types
from unittest.mock import MagicMock
import numpy as np
from PIL import Image, ImageDraw
R="/home/user/cines-engine/claude-youtube/521-days-missing"; SP="$WORK"
sys.path[:0]=[R+"/scenes/stages"]
for n in ("bpy","mathutils","house_exterior_sky"): sys.modules.setdefault(n,MagicMock())
import house_exterior_word as word, words
W,H=1920,1080
loc=np.array((0,-1.23,0.17)); aim=np.array((0,0,0.19)); f=50/36*W
fw=(aim-loc)/np.linalg.norm(aim-loc); rt=np.cross(fw,(0,0,1)); rt/=np.linalg.norm(rt); up=np.cross(rt,fw)
def P(p):
    d=np.asarray(p,float)-loc; z=d@fw; return (W/2+f*(d@rt)/z, H/2-f*(d@up)/z)
def letters(text,size,cx,y,anchor="c",yaw=0.0):
    L,w=word.layout(text); w*=size; x0={"c":cx-w/2,"r":cx-w,"l":cx}[anchor]; a=math.radians(yaw); out=[]
    for c,x in L:
        adv,cont=word.GLYPHS[c]; out.append((c,[[(x0+(x+q[0])*size,q[1]*size) for q in k] for k in cont]))
    return out,w
def draw(img,groups,y,depth,face0,face1,side,yaw=(0,0)):
    """front faces with a vertical gradient (foot colour, top colour), the solid's sides darker behind"""
    S=2; big=img.resize((W*S,H*S)); 
    for (ls,w),ya in groups:
        for c,cont in ls:
            for k in range(8,-1,-1):
                m=Image.new("L",(W*S,H*S),0); d=ImageDraw.Draw(m)
                yy=y+depth*k/8
                for cc in cont:
                    pts=[tuple(S*v for v in P((qx,yy,qz))) for qx,qz in cc]
                    t=Image.new("L",(W*S,H*S),0); ImageDraw.Draw(t).polygon(pts,fill=255)
                    from PIL import ImageChops
                    m=ImageChops.logical_xor(m.convert("1"),t.convert("1")).convert("L")
                if k: big.paste(side,mask=m)
                else:
                    ys=[S*P((qx,yy,qz))[1] for cc in cont for qx,qz in cc]; a,b=min(ys),max(ys)
                    g=np.clip((np.arange(H*S)-a)/(b-a),0,1)[:,None]; col=(np.array(face1)*(1-g)+np.array(face0)*g).astype(np.uint8)
                    big.paste(Image.fromarray(np.repeat(col[:,None],W*S,1)),mask=m)
    return big.resize((W,H),Image.LANCZOS)
if __name__=="__main__":
    for t in ("9:44","PM","10:37","9:44 PM","10:37 PM"): print(t, round(words.width(t,1.0),3))
