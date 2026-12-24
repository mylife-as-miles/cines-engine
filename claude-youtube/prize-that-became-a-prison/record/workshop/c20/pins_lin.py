import json, numpy as np
from PIL import Image
im=np.asarray(Image.open('frames/raw/evidence_table/screen.png').convert('RGB')).astype(float)
im=im/255.0; im=np.where(im<=0.04045,im/12.92,((im+0.055)/1.055)**2.4)
L=0.2126*im[...,0]+0.7152*im[...,1]+0.0722*im[...,2]
J=json.load(open('frames/raw/evidence_table/screen.corners.json'))['corners']
P={k:np.array(v) for k,v in J.items()}
# pixel centre convention: pixel i covers [i,i+1]; sample coords = pos-0.5
def samp(x,y):
    x=np.atleast_1d(x)-0.5; y=np.atleast_1d(y)-0.5
    x0=np.floor(x).astype(int); y0=np.floor(y).astype(int); fx=x-x0; fy=y-y0
    return (L[y0,x0]*(1-fx)*(1-fy)+L[y0,x0+1]*fx*(1-fy)+L[y0+1,x0]*(1-fx)*fy+L[y0+1,x0+1]*fx*fy)
edges={'top':('top_left','top_right'),'right':('top_right','bottom_right'),'bottom':('bottom_right','bottom_left'),'left':('bottom_left','top_left')}
cent=np.mean(list(P.values()),axis=0)
lines={}
for e,(a,b) in edges.items():
    A,B=P[a],P[b]; d=(B-A)/np.linalg.norm(B-A); n=np.array([-d[1],d[0]])
    if np.dot(cent-(A+B)/2,n)<0: n=-n   # n points inward
    pts=[]
    for t in np.linspace(0.06,0.94,140):
        p0=A+(B-A)*t
        s=np.arange(-25,25,0.1)
        xy=p0[None,:]+s[:,None]*n[None,:]
        prof=samp(xy[:,0],xy[:,1])
        inside=prof[(s>12)&(s<22)].mean(); outside=prof[(s<-12)&(s>-22)].mean()
        half=(inside+outside)/2
        idx=np.where((prof[:-1]<half)&(prof[1:]>=half))[0]
        if len(idx)==0: continue
        i=idx[np.argmin(abs(s[idx]))]
        f=(half-prof[i])/(prof[i+1]-prof[i]); sc=s[i]+f*0.1
        pts.append(p0+sc*n)
        # width 10-90
    pts=np.array(pts)
    # fit line via PCA
    m=pts.mean(0); u,sv,vt=np.linalg.svd(pts-m); dirv=vt[0]; nn=np.array([-dirv[1],dirv[0]])
    res=(pts-m)@nn
    lines[e]=(m,dirv,n)
    # signed offset of measured edge from pinned line (positive = outside pinned quad)
    off=((pts-A)@n)
    print(f"{e}: n={len(pts)} rms {res.std():.3f} max {abs(res).max():.3f}; measured edge vs pin line: mean {-off.mean():+.2f} px (+ = outside), range {-off.max():+.2f}..{-off.min():+.2f}")
def inter(l1,l2):
    m1,d1,_=l1; m2,d2,_=l2
    M=np.array([d1,-d2]).T; t=np.linalg.solve(M,m2-m1); return m1+t[0]*d1
C={'top_left':inter(lines['top'],lines['left']),'top_right':inter(lines['top'],lines['right']),
   'bottom_right':inter(lines['bottom'],lines['right']),'bottom_left':inter(lines['bottom'],lines['left'])}
for k in C: print(k, np.round(C[k],2), P[k], f"{np.linalg.norm(C[k]-P[k]):.2f} px")
