import numpy as np, json
from scipy.ndimage import gaussian_filter, gaussian_filter1d, label, center_of_mass
from scipy.ndimage import map_coordinates
G=np.load('sky/track/G.npy'); OFF=409
def blob_row(f):
    g=gaussian_filter(G[f-OFF].astype(np.float32),2)
    band=g[150:300,840:1460]; sky=np.median(g[60:120,1200:1460])
    m=band<sky-35
    ys=np.nonzero(m)[0]+150
    yc=np.median(ys)
    prof=g[int(yc)-8:int(yc)+9,:].mean(0)
    return yc, gaussian_filter1d(prof,1.5)
def hand_track(f0,f1):
    y0,P0=blob_row(f0); xs=np.arange(860,1440,dtype=float); c=735.
    res={}; s=1.0; tx=0.
    for f in range(f0,f1+1):
        yt,Pt=blob_row(f)
        best=None
        for ss in np.arange(max(0.95,s-0.02),s+0.02,0.0005):
            for tt in np.arange(tx-6,tx+6.01,0.25):
                src=(xs-c-tt)/ss+c
                e=np.mean((np.interp(xs,np.arange(1470),Pt)-np.interp(src,np.arange(1470),P0))**2)
                if best is None or e<best[0]: best=(e,ss,tt)
        _,s,tx=best
        ty=yt-(s*(y0-315)+315)
        res[f]=[round(s,4),round(tx,2),round(float(ty),2)]
    return res
def horizon_y(f, cols):
    g=gaussian_filter(G[f-OFF].astype(np.float32),1.5)
    ys=[]
    for x in cols:
        col=g[40:260,x]; sky=np.median(col[:40])
        idx=np.nonzero(col<sky-12)[0]
        if len(idx): ys.append(idx[0]+40)
    return np.array(ys)
out={'hand':hand_track(409,527),'closed':hand_track(589,636)}
# banners: horizon line between the poles at many columns, median shift vs the first frame
cols=list(range(5,1465,6))
h0=horizon_y(637,cols)
ban={}
for f in range(637,841):
    h=horizon_y(f,cols)
    n=min(len(h),len(h0)); d=h[:n]-h0[:n]
    ban[f]=[1.0,0.0,round(float(np.median(d)),2)]
out['banners']=ban
out['captain']={f:[1.0,0.0,0.0] for f in range(528,589)}
for k in out:
    ks=sorted(out[k]); print(k,[(f,)+tuple(out[k][f]) for f in ks[::max(1,len(ks)//6)]])
json.dump({k:{str(f):v for f,v in r.items()} for k,r in out.items()},open('sky/track/motion.json','w'))
