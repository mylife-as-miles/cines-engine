import numpy as np, sys
from PIL import Image
class iio:
    imread=staticmethod(lambda p: np.array(Image.open(p)))
    imwrite=staticmethod(lambda p,a: Image.fromarray(a).save(p))
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates, binary_fill_holes, binary_dilation
D=sys.argv[1]
P=iio.imread(f'{D}/plate_median.png').astype(np.float32)
H,W=P.shape[:2]
L=P.mean(2)
# limb fit (max positive vertical gradient), columns outside the station
Ls=gaussian_filter(L,2); gy=Ls[1:]-Ls[:-1]
cols=np.r_[10:362,944:992,1116:1462]
ys=np.array([100+np.argmax(gy[100:420,x]) for x in cols],float)
c=np.polyfit(cols,ys,3)
for _ in range(2):
    r=ys-np.polyval(c,cols); k=np.abs(r)<3*np.std(r)+0.5; c=np.polyfit(cols[k],ys[k],3)
print('limb resid max',np.abs(ys[k]-np.polyval(c,cols[k])).max(),'at 370,650,930',np.polyval(c,[370,650,930]))
limb=lambda x: np.polyval(c,x)
XA,XB=345,945
# HF of plate (station-free sources only)
HF=P-gaussian_filter(P,(8,8,0))
LP=gaussian_filter(P,(2,2,0))
xs=np.arange(W); yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
d=yy-limb(xx)
gap=(xx>=XA)&(xx<=XB)
# LF target: robust profiles vs d at left/right windows
dgrid=np.arange(-400,630).astype(np.float32)
def prof(x0,x1):
    cs=np.arange(x0,x1)
    Y=limb(cs)[None,:]+dgrid[:,None]
    out=np.zeros((len(dgrid),3),np.float32)
    for ch in range(3):
        v=map_coordinates(LP[...,ch],[Y.ravel(),np.repeat(cs[None],len(dgrid),0).ravel()],order=1,mode='nearest').reshape(Y.shape)
        out[:,ch]=np.median(v,axis=1)
    # smooth along d: light near the limb, heavy away from it
    s1=gaussian_filter1d(out,3,axis=0); s2=gaussian_filter1d(out,16,axis=0)
    b=np.clip((np.abs(dgrid)-10)/30,0,1)[:,None]; b=b*b*(3-2*b)
    return s1*(1-b)+s2*b
PL=prof(285,344); PR=prof(947,1000)
t=np.clip((xx-XA)/(XB-XA),0,1); t=t*t*(3-2*t)
di=np.clip(d-dgrid[0],0,len(dgrid)-1)
LF=np.zeros_like(P)
for ch in range(3):
    fl=np.interp(di.ravel(),np.arange(len(dgrid)),PL[:,ch]).reshape(H,W)
    fr=np.interp(di.ravel(),np.arange(len(dgrid)),PR[:,ch]).reshape(H,W)
    LF[...,ch]=fl*(1-t)+fr*t
# HF: reflected copies from left and right, along the limb
def refl(xc):
    xsrc=2*xc-xx; ysrc=limb(xsrc)+d
    o=np.zeros_like(P)
    for ch in range(3):
        o[...,ch]=map_coordinates(HF[...,ch],[ysrc.ravel(),xsrc.ravel()],order=1,mode='reflect').reshape(H,W)
    return o
HF0=HF.copy()
pb=gaussian_filter(((xx>=980)&(xx<=1125)&(yy>=90)&(yy<=345)).astype(np.float32),14)
lim=np.exp(-(d/18.0)**2)  # near the limb, damp the borrowed detail

xsh=xx+150; ysh=limb(xsh)+d
for ch in range(3):
    alt=map_coordinates(HF0[...,ch],[ysh.ravel(),xsh.ravel()],order=1,mode='reflect').reshape(H,W)
    HF[...,ch]=pb*alt*(1-0.6*lim)+(1-pb)*HF0[...,ch]
hl=refl(XA); hr=refl(XB)
HF=HF0
w=np.clip((xx-560)/(760-560),0,1); w=w*w*(3-2*w)
HFs=hl*(1-w[...,None])+hr*w[...,None]
S=LF+HFs
S=np.where(gap[...,None],S,P)
# match the plate at both edges of the fill, row by row (no seam), ramping across the gap
M0=np.array(Image.open(f'{D}/mask.png'))>127
okL=~M0[:,333:345].any(1); okR=~M0[:,945:958].any(1)
cL=P[:,336:344].mean(1)-S[:,346:354].mean(1); cR=P[:,947:955].mean(1)-S[:,936:944].mean(1)
def fillbad(c,ok):
    idx=np.arange(len(c)); c=c.copy()
    for ch in range(3): c[:,ch]=np.interp(idx,idx[ok],c[ok,ch])
    return gaussian_filter1d(c,3,axis=0)
cL=np.clip(fillbad(cL,okL),-6,6); cR=np.clip(fillbad(cR,okR),-6,6)
u=np.clip((xx-XA)/(XB-XA),0,1)[...,None]
S=np.where(gap[...,None],S+cL[:,None,:]*(1-u)+cR[:,None,:]*u,S)
print('edge corr max L/R',np.abs(cL).max().round(1),np.abs(cR).max().round(1))
np.save(f'{D}/synth7.npy',S.astype(np.float32))
iio.imwrite(f'{D}/synth7.png',np.clip(S,0,255).round().astype(np.uint8))
# mask: station mask + space above the limb inside the gap (streak residue)
M=iio.imread(f'{D}/mask.png')>127
M|= gap & (xx>=380)&(xx<=930)&(d<-6)
M=binary_dilation(binary_fill_holes(M),iterations=9)
M|=(xx>=348)&(xx<=420)&(yy>=150)&(yy<=465)
low=(xx>=372)&(xx<=730)&(yy<450)&(yy>=300)
mf=np.maximum(gaussian_filter(M.astype(np.float32),6),gaussian_filter(low.astype(np.float32),10)*low.astype(np.float32)**0)
mf=np.clip(mf,0,1)
# keep the original exactly outside the gap
mf*= np.clip(np.minimum(xx-XA+1,XB-xx+1)/6,0,1)
np.save(f'{D}/mf7.npy',mf.astype(np.float32))
C=P*(1-mf[...,None])+S*mf[...,None]
iio.imwrite(f'{D}/clean7.png',np.clip(C,0,255).round().astype(np.uint8))
print('ok')
