import numpy as np, subprocess, sys, math, json
d=np.load("c1_pts.npz"); P,N,C=d["P"],d["N"],d["C"]
W,H=960,540
def view(name,loc,aim,lens,sx=0,sy=0,elev=None):
    loc=np.array(loc,float); f=np.array(aim,float)-loc; f/=np.linalg.norm(f)
    r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,f)
    Q=P-loc;z=Q@f;ok=z>.08
    k=W*lens/36
    px=W/2+(Q@r)[ok]/z[ok]*k-sx*W; py=H/2-((Q@u)[ok]/z[ok]*k-sy*W); zz=z[ok]
    lam=np.abs((-Q[ok]*N[ok]).sum(1))/np.linalg.norm(Q[ok],axis=1)
    col=C[ok]*(.25+.75*lam)[:,None]
    g=(px>=0)&(px<W-1)&(py>=0)&(py<H-1)
    px,py,zz,col=px[g].astype(int),py[g].astype(int),zz[g],col[g]
    img=np.full((H*W,3),.05,np.float32);zb=np.full(H*W,1e9,np.float32)
    o=np.argsort(-zz)
    for dx in (0,1):
        for dy in (0,1):
            idx=(py+dy)[o]*W+(px+dx)[o]
            cur=np.full(H*W,1e9,np.float32);cur[idx]=zz[o]
            buf=np.zeros((H*W,3),np.float32);buf[idx]=col[o]
            m=cur<zb;img[m]=buf[m];zb[m]=cur[m]
    subprocess.run(["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-i","-","v_"+name+".png"],input=(np.clip(img,0,1)**.7*255).astype(np.uint8).tobytes(),check=True)
exec(open(sys.argv[1]).read())
