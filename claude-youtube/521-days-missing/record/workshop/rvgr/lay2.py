import sys,math,numpy as np
from PIL import Image, ImageDraw, ImageChops
sys.argv=["x"]; exec(open("lay.py").read().split('if __name__')[0])
R0=R+"/out/stages/relay_void/"
def poly_mask(pts,S): m=Image.new("1",(W*S,H*S),0); ImageDraw.Draw(m).polygon(pts,fill=1); return m
def group(img,text,h,cx,y,yaw,depth,cols,anchor):
    """text standing with its middle at (cx,y) turned yaw; cols=(foot,top,side)"""
    S=2; big=img.resize((W*S,H*S)); L,w=word.layout(text); w*=h; a=math.radians(yaw); ca,sa=math.cos(a),math.sin(a)
    off={"r":-w/2,"l":w/2,"c":0}[anchor]; box=[1e9,1e9,-1e9,-1e9]
    order=sorted(L,key=lambda t:-abs(cx+off+(t[1]+.4)*h-w/2))
    for c,x in order:
        cont=word.GLYPHS[c][1]
        for k in range(10,-1,-1):
            dy=(k/10-.5)*depth*h; m=None; ys=[]
            for cc in cont:
                pts=[]
                for q in cc:
                    t=(x+q[0])*h-w/2; X=cx+off*ca+ca*t-sa*dy; Y=y+off*sa+sa*t+ca*dy; p=P((X,Y,q[1]*h)); pts.append((p[0]*S,p[1]*S)); ys.append(p[1]*S); 
                    if k==0: box=[min(box[0],p[0]),min(box[1],p[1]),max(box[2],p[0]),max(box[3],p[1])]
                t=poly_mask(pts,S); m=t if m is None else ImageChops.logical_xor(m,t)
            if k: big.paste(cols[2] if k<10 else tuple(int(v*.6) for v in cols[2]),mask=m)
            else:
                lo,hi=min(ys),max(ys); g=np.clip((np.arange(H*S)-lo)/(hi-lo),0,1)[:,None]**1.3; col=(np.array(cols[1])*(1-g)+np.array(cols[0])*g).astype(np.uint8)
                big.paste(Image.fromarray(np.repeat(col[:,None],W*S,1)),mask=m)
    return big.resize((W,H),Image.LANCZOS),[round(v) for v in box]
def plate(name,left,h,gap,y,yaw,depth,cols,out):
    img=Image.open(R0+name).convert("RGB"); a=np.asarray(img).astype(float); a=a@np.array([[.75,.55,1.5],[.0,.55,.2],[.1,.1,.9]])*0+a*np.array([1.0,.86,1.5])+np.array([8,6,24]); img=Image.fromarray(np.clip(a,0,255).astype(np.uint8))
    img,b1=group(img,left,h,-gap/2,y,yaw,depth,cols,"r"); img,b2=group(img,"PM",h,gap/2,y,-yaw,depth,cols,"l")
    ph=Image.open(R0+name).convert("RGB").crop((908,618,1010,964)); img.paste(ph,(908,618))
    print(out,b1,b2,"width %.1f%%"%((b2[2]-b1[0])/19.2)); img.save(out)
WARM=((255,212,160),(228,132,66),(120,48,18)); COOL=((150,190,215),(92,128,170),(40,52,104))
for tag,h,gap,y,yaw,depth in (("a",.0815,.118,.20,0,.40),("b",.0815,.130,.20,14,.40)):
    plate("final_phone_one_on_graded.png","9:44",h,gap,y,yaw,depth,WARM,f"L{tag}_on.png"); plate("final_phone_one_off_graded.png","10:37",h,gap,y,yaw,depth,COOL,f"L{tag}_off.png")
