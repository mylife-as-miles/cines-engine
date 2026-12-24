"""Camera motion of a G6 shot relative to its first frame: zoom s about the frame centre plus a shift.
Maps a point p in the first frame to s*(p-c)+c+(tx,ty) in frame t."""
import numpy as np, sys, json
from scipy.ndimage import affine_transform, gaussian_filter
G=np.load('sky/track/G.npy')          # frames 409..840, gray
OFF=409
def region_corr(a,b):
    a=a-a.mean(); b=b-b.mean()
    A=np.fft.rfft2(a); B=np.fft.rfft2(b)
    R=A*np.conj(B); R/=np.abs(R)+1e-6
    r=np.fft.irfft2(R,a.shape)
    i=np.unravel_index(np.argmax(r),r.shape)
    def sub(k,n):
        v=[r[(i[0]+(d if k==0 else 0))%r.shape[0],(i[1]+(d if k==1 else 0))%r.shape[1]] for d in (-1,0,1)]
        den=v[0]-2*v[1]+v[2]; o=0.5*(v[0]-v[2])/den if den!=0 else 0
        x=i[k]+o; return x-n if x>n/2 else x
    return r.max(), sub(0,r.shape[0]), sub(1,r.shape[1])
def track(f0,f1,box,srange):
    y0,y1,x0,x1=box
    c=np.array([315.,735.])
    ref=gaussian_filter(G[f0-OFF].astype(np.float32),1.0)
    res={}; s=1.0
    for f in range(f0,f1+1):
        cur=gaussian_filter(G[f-OFF].astype(np.float32),1.0)[y0:y1,x0:x1]
        best=None
        for ss in np.arange(s-srange,s+srange+1e-9,0.001):
            # frame-t pixel q comes from reference pixel (q-c)/ss+c
            M=np.eye(2)/ss; o=c-c/ss
            w=affine_transform(ref,M,offset=o,order=1)[y0:y1,x0:x1]
            pk,dy,dx=region_corr(cur,w)
            if best is None or pk>best[0]: best=(pk,ss,dy,dx)
        s=best[1]; res[f]=(round(s,4),round(best[3],2),round(best[2],2),round(float(best[0]),3))
    return res
shots={'hand':(409,527,(110,440,840,1460),0.004),'closed':(589,636,(110,440,840,1460),0.004),
       'banners':(637,840,(60,190,0,1470),0.002),'captain':(528,588,(0,260,0,420),0.002)}
out={}
for k,(f0,f1,box,sr) in shots.items():
    r=track(f0,f1,box,sr); out[k]=r
    ks=sorted(r); print(k,[ (f,)+r[f] for f in ks[::max(1,len(ks)//6)]]+[(ks[-1],)+r[ks[-1]]])
json.dump({k:{str(f):v for f,v in r.items()} for k,r in out.items()},open('sky/track/motion.json','w'))
