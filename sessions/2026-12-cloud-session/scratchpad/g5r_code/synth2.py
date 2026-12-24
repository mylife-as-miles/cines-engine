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
XA,XB=362,945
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
PL=prof(300,360); PR=prof(947,1000)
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
hl=refl(XA); hr=refl(XB)
w=np.clip((xx-560)/(760-560),0,1); w=w*w*(3-2*w)
HFs=hl*(1-w[...,None])+hr*w[...,None]
S=LF+HFs
S=np.where(gap[...,None],S,P)
np.save(f'{D}/synth2.npy',S.astype(np.float32))
iio.imwrite(f'{D}/synth2.png',np.clip(S,0,255).round().astype(np.uint8))
# mask: station mask + space above the limb inside the gap (streak residue)
M=iio.imread(f'{D}/mask.png')>127
M|= gap & (xx>=380)&(xx<=930)&(d<-6)
M=binary_fill_holes(M)
mf=gaussian_filter(M.astype(np.float32),6)
# keep the original exactly outside the gap
mf*= np.clip(np.minimum(xx-XA+1,XB-xx+1)/6,0,1)
np.save(f'{D}/mf2.npy',mf.astype(np.float32))
C=P*(1-mf[...,None])+S*mf[...,None]
iio.imwrite(f'{D}/clean2.png',np.clip(C,0,255).round().astype(np.uint8))
print('ok')
