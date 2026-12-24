import sys, os, re, subprocess
sys.path.insert(0, os.environ["S"])
import numpy as np, lutq
from PIL import Image
RT=os.environ["ROOT"]; S=os.environ["S"]
GR = eval(re.search(r"^GRADE = (\(.*?\))$", open(RT + "/scenes/shoot.py").read(), re.S | re.M).group(1)).replace(",noise=alls=4:allf=u","").replace(",vignette=angle=PI/5.6","")
def grade(cols):
    a=np.clip(np.array(cols),0,255).round().astype(np.uint8); n=len(a); W=256; H=(n+W-1)//W; im=np.zeros((H*2,W*2,3),np.uint8)
    for i,c in enumerate(a): im[(i//W)*2:(i//W)*2+2,(i%W)*2:(i%W)*2+2]=c
    Image.fromarray(im).save(S+"/_g.png"); subprocess.run(["ffmpeg","-loglevel","error","-y","-i",S+"/_g.png","-vf",GR,S+"/_h.png"],check=True); b=np.array(Image.open(S+"/_h.png").convert("RGB")); os.remove(S+"/_g.png"); os.remove(S+"/_h.png")
    return np.array([b[(i//W)*2,(i%W)*2] for i in range(n)]).astype(float)
ev=-0.45; alb=np.array((.74,.735,.72)); fill=np.array((.22,.28,.45))
if __name__=="__main__":
    K=[(1,g_,b_) for g_ in (.12,.18,.25,.32,.40) for b_ in (.35,.50,.65,.80,1.0)]; P=(5,8,12)
    rows=[(c,p) for c in K for p in P]; A=grade([lutq.fwd(alb*(np.array(c)*p*.65/np.pi+fill*.6),ev) for c,p in rows]); B=grade([lutq.fwd(alb*(np.array(c)*p*.25/np.pi+fill*.6),ev) for c,p in rows])
    T=np.array((234,158,172.)); e=np.abs(A-T).max(1)
    print("lamp (rgb, W): flank graded | grazing graded")
    for i in np.argsort(e)[:9]: print(rows[i], A[i].astype(int), B[i].astype(int), "off by", int(e[i]))
    G=[(r_,g_,b_) for r_ in (.3,.6,1,1.8) for g_ in (.6,1,1.8,3) for b_ in (2,4,8,14)]; C=grade([lutq.fwd(np.array(c),ev) for c in G]); lum=C@np.array((.2126,.7152,.0722)); cold=C[:,2]-C[:,0]
    print("glow colour: graded, luma")
    for i in np.argsort(-(np.minimum(cold,25)+np.minimum(lum,215)*0.6))[:9]: print(G[i], C[i].astype(int), int(lum[i]))
