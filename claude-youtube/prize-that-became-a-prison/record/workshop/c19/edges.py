import json, numpy as np
from PIL import Image

def map_coordinates(A,yx,order=1,mode='nearest'):
    y=np.clip(yx[0],0,A.shape[0]-1.001); x=np.clip(yx[1],0,A.shape[1]-1.001)
    y0=np.floor(y).astype(int); x0=np.floor(x).astype(int); fy=y-y0; fx=x-x0
    return (A[y0,x0]*(1-fy)*(1-fx)+A[y0+1,x0]*fy*(1-fx)+A[y0,x0+1]*(1-fy)*fx+A[y0+1,x0+1]*fy*fx)
R='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/raw/evidence_table/'
im=np.asarray(Image.open(R+'pair.png').convert('RGB')).astype(float)
L=0.2126*im[...,0]+0.7152*im[...,1]+0.0722*im[...,2]
J=json.load(open(R+'pair.corners.json'))
order=['top_left','top_right','bottom_right','bottom_left']
def samp(pts):  # pts in pixel-edge coords -> centre coords
    return map_coordinates(L,[pts[:,1]-0.5,pts[:,0]-0.5],order=1,mode='nearest')
res={}
for pg in J['pages']:
    C=np.array([pg['corners'][k] for k in order])
    cen=C.mean(0)
    lines=[]
    print(pg['sheet'])
    for i in range(4):
        a,b=C[i],C[(i+1)%4]
        d=(b-a)/np.linalg.norm(b-a); n=np.array([-d[1],d[0]])
        if np.dot(cen-a,n)>0: n=-n   # n points outward
        ln=np.linalg.norm(b-a); pts=[];offs=[]
        for t in np.linspace(0.06,0.94,120):
            p=a+(b-a)*t
            s=np.arange(-40,40.01,0.1)
            P=p[None,:]+s[:,None]*n[None,:]
            v=samp(P)
            inside=v[(s>=-40)&(s<=-20)].mean(); out=v[(s>=20)&(s<=40)].mean()
            half=(inside+out)/2
            # crossing nearest 0
            idx=np.where(np.diff(np.sign(v-half))!=0)[0]
            if len(idx)==0: continue
            k=idx[np.argmin(abs(s[idx]))]
            f=(half-v[k])/(v[k+1]-v[k]); off=s[k]+f*0.1
            pts.append(p+off*n); offs.append(off)
        pts=np.array(pts)
        # fit line: PCA
        m=pts.mean(0); u,sv,vt=np.linalg.svd(pts-m); dd=vt[0]; nn=np.array([-dd[1],dd[0]])
        r=(pts-m)@nn
        lines.append((m,dd))
        print(f'  edge {order[i]}->{order[(i+1)%4]}: mean outward offset of visible edge from pin line {np.mean(offs):+.2f} px (min {np.min(offs):+.2f} max {np.max(offs):+.2f}); fit rms {r.std():.2f} max {abs(r).max():.2f}')
    for i in range(4):
        (m1,d1),(m2,d2)=lines[i-1],lines[i]
        A=np.array([d1,-d2]).T; t=np.linalg.solve(A,m2-m1); X=m1+t[0]*d1
        print(f'  {order[i]}: visible {X[0]:.2f},{X[1]:.2f}  pin {C[i][0]:.3f},{C[i][1]:.3f}  dist {np.linalg.norm(X-C[i]):.2f}')
