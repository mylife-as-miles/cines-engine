# Stage 1: per-frame drift, ship matte, background without ship or station, premultiplied ship.
import sys, numpy as np
sys.path.insert(0, sys.path[0])
from common import *
from PIL import ImageDraw
from scipy.ndimage import map_coordinates, binary_opening, binary_closing, binary_fill_holes, label, binary_dilation, binary_erosion, median_filter, gaussian_filter1d
D=sys.argv[1]; src=sys.argv[2]; S2=int(sys.argv[3])
v=read_video(src); N=len(v)
P=np.array(Image.open(f'{D}/plate_median.png')).astype(np.float32)
C=np.array(Image.open(f'{D}/clean7.png')).astype(np.float32)
mf=np.load(f'{D}/mf7.npy')[...,None]
def limbs(img,cols):
    L=gaussian_filter(img.mean(2).astype(np.float32),1.5); g=L[1:]-L[:-1]
    out=[]
    for x in cols:
        i=100+np.argmax(g[100:420,x]); a,b,c=g[i-1,x],g[i,x],g[i+1,x]
        out.append(i+0.5*(a-c)/(a-2*b+c+1e-6))
    return np.array(out)
CL=np.arange(20,341,4); CR=np.arange(1120,1251,4)
pl=limbs(P,CL); pr=limbs(P,CR)
dl=np.zeros(N); dr=np.zeros(N)
for i in range(S2,N):
    a=limbs(v[i],CL)-pl; b=limbs(v[i],CR)-pr
    a=a[np.abs(a)<6]; b=b[np.abs(b)<6]
    dl[i]=np.median(a) if len(a)>10 else np.nan; dr[i]=np.median(b) if len(b)>8 else np.nan
for arr in (dl,dr):
    s=arr[S2:]; idx=np.arange(len(s)); ok=~np.isnan(s)
    s[:]=np.interp(idx,idx[ok],s[ok]); s[:]=gaussian_filter1d(median_filter(s,9,mode='nearest'),3,mode='nearest')
print('drift L',np.round(dl[S2::12],2)); print('drift R',np.round(dr[S2::12],2))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def warp(img,dy):
    if np.abs(dy).max()<0.05: return img
    o=np.empty_like(img)
    for ch in range(3): o[...,ch]=map_coordinates(img[...,ch],[yy-dy[None,:],xx],order=1,mode='nearest')
    return o
# grain level from residual in a quiet region late in the shot
res=[]
for i in range(N-30,N):
    r=v[i,260:600,20:340].astype(np.float32)-P[260:600,20:340]; res.append(r-gaussian_filter(r,(3,3,0)))
sig=np.std(np.stack(res),axis=(0,1,2)); print('grain sigma',sig)
rng=np.random.default_rng(7)
A_all=np.zeros((N,H,W),np.uint8); FG_all=np.zeros((N,H,W,3),np.uint8); BG_all=np.zeros((N,H,W,3),np.uint8)
gap=(xx>=345)&(xx<=952)
gw=np.clip(np.minimum(xx-339,958-xx)/6,0,1)
xl=np.clip((875-xx)/12,0,1)
SHIP0,SHIP1=108,163; C0,C1=161,180   # edit3: was 153; frames 153-160 hold the ship tail left of x 869 and no second craft yet
r=10; DISK=((np.arange(-r,r+1)[:,None]**2+np.arange(-r,r+1)[None,:]**2)<=r*r)
STN=(mf[...,0]>0.3)&gap
for i in range(S2,N):
    dy=dl[i]+(dr[i]-dl[i])*np.clip((xx[0]-180)/(1185-180),-0.2,1.2)
    Pw=warp(P,dy); Cw=warp(C,dy)
    F=v[i].astype(np.float32)
    dif=gaussian_filter(np.abs(F-Pw).max(2),1.5)
    A0=smooth(dif,12,35)
    B=binary_opening(A0>0.5,structure=np.ones((7,7)))
    lab,n=label(B)
    if n:
        sz=np.bincount(lab.ravel()); ing=np.bincount(lab.ravel(),weights=gap.ravel().astype(float))
        frac=ing/np.maximum(sz,1)
        keep=(sz>=300)&((frac<0.5)|(sz>=1500)); keep[0]=False
        K=keep[lab]
    else: K=np.zeros_like(B)
    K=binary_dilation(K,iterations=6)
    # fill holes / small concavities inside the ship, then use difference to the clean planet there
    A=A0*K
    if not (SHIP0<=i<=SHIP1): A=A*(1-gw)
    else:
        Kp=np.pad(A>0.5,1,mode='edge')
        Kp=binary_closing(Kp,structure=DISK)
        Kp=binary_fill_holes(Kp)[1:-1,1:-1]
        lab2,n2=label(Kp)
        Ks=np.zeros_like(Kp)
        if n2:
            sz2=np.bincount(lab2.ravel()); sz2[0]=0; j=np.argmax(sz2)
            comp=lab2==j
            near=binary_dilation(comp[::4,::4],iterations=15).repeat(4,0).repeat(4,1)[:H,:W]
            hit=np.unique(lab2[near&(lab2>0)])
            parts=np.isin(lab2,[q for q in hit if sz2[q]>=1200])|comp
            # leave the engine fire out of the outline
            warm=(F[...,0]-F[...,2]>80)&(F.mean(2)>140)
            core=parts&~binary_dilation(warm,iterations=4)
            ys_,xs_=np.nonzero(core[::2,::2])
            if len(xs_)>50:
                from scipy.spatial import ConvexHull
                pts=np.c_[xs_*2,ys_*2]; hu=ConvexHull(pts)
                im=Image.new('L',(W,H),0); ImageDraw.Draw(im).polygon([tuple(p) for p in pts[hu.vertices]],fill=255)
                hull=binary_erosion(np.array(im)>127,iterations=3)
                has=core.any(0); top=np.where(has,np.argmax(core,axis=0),H)
                hull&=(np.arange(H)[:,None]>=top[None,:]-2)
                Ks=hull|parts
            # inside the old station area keep only the ship's own body
            A=np.where(gap,A*binary_dilation(parts,iterations=4),A)
        A=np.where(Ks&STN,1.0,A)
    Q=A.copy()
    if C0<=i<=C1:   # remove the second craft: the plate shows through where it was
        R=gaussian_filter(grey_dilation(smooth(dif,8,25),size=(9,9)),3)*xl
        A=A*(1-xl); Q=np.maximum(A,R)
    if 169<=i<=192:   # the second craft after it leaves the old station area: track its engine glow
        Fi=F.astype(np.int16)
        org=(Fi[...,0]>170)&(Fi[...,0]-Fi[...,2]>80); org[:,:600]=False
        lo,no=label(binary_dilation(org,iterations=2))
        if no:
            so=np.bincount(lo.ravel()); so[0]=0; j=np.argmax(so)
            if so[j]>=250:
                ysj,xsj=np.nonzero(lo==j); x0,x1,y0,y1=xsj.min(),xsj.max(),ysj.min(),ysj.max()
                others=[np.nonzero(lo==q)[1].min() for q in range(1,no+1) if q!=j and so[q]>=20 and np.nonzero(lo==q)[1].min()>x1]
                xr=min(x1+0.9*(x1-x0), (min(others)-4) if others else x1+0.9*(x1-x0))
                hh=y1-y0
                box=np.zeros((H,W),np.float32)
                box[max(0,int(y0-0.35*hh-6)):int(y1+0.35*hh+6), max(0,int(x0-10)):int(xr)]=1
                box=gaussian_filter(box,3)
                R=gaussian_filter(grey_dilation(smooth(dif,6,20),size=(11,11)),2)*box
                wt=float(np.clip((192-i)/6,0,1))
                A=A*(1-R*wt); Q=np.maximum(Q,R*wt)
    A=np.clip(gaussian_filter(A,1.0),0,1); Q=np.clip(gaussian_filter(Q,1.0),0,1)
    A3=A[...,None]; Q3=Q[...,None]
    g=gaussian_filter(rng.standard_normal((H,W,3)).astype(np.float32),(0.6,0.6,0)); g*=sig/np.std(g,axis=(0,1))
    Qh=np.clip(Q3*20,0,1)
    bg=F*(1-Qh)+Pw*Qh
    bg=bg*(1-mf)+(Cw+g)*mf
    fg=np.clip(np.minimum((F-(1-A3)*Pw)/np.maximum(A3,0.05),255),0,None)*A3
    A_all[i]=np.round(A*255); FG_all[i]=np.clip(fg,0,255).round(); BG_all[i]=np.clip(bg,0,255).round()
    if i%24==0: print('frame',i,flush=True)
np.save(f'{D}/A_all.npy',A_all[S2:]); np.save(f'{D}/FG_all.npy',FG_all[S2:]); np.save(f'{D}/BG_all.npy',BG_all[S2:])
print('saved')
