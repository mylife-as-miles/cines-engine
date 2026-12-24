import json,numpy as np
from PIL import Image
R='frames/raw/evidence_table/page.png'
im=np.asarray(Image.open(R).convert('RGB')).astype(float)
L=0.2126*im[...,0]+0.7152*im[...,1]+0.0722*im[...,2]
J=json.load(open('frames/raw/evidence_table/page.corners.json'))['pages'][0]['corners']
names=['top_left','top_right','bottom_right','bottom_left']
P=np.array([J[n] for n in names])
print('raw max',im.max(), 'paper centre', im[700,1240])
def samp(img,x,y):
    # bilinear; pixel centres at i+0.5 (origin top-left pixel edge)
    x=x-0.5;y=y-0.5
    x0=np.floor(x).astype(int);y0=np.floor(y).astype(int);fx=x-x0;fy=y-y0
    x0=np.clip(x0,0,img.shape[1]-2);y0=np.clip(y0,0,img.shape[0]-2)
    return (img[y0,x0]*(1-fx)*(1-fy)+img[y0,x0+1]*fx*(1-fy)+img[y0+1,x0]*(1-fx)*fy+img[y0+1,x0+1]*fx*fy)
lines=[]
cen=P.mean(0)
for i in range(4):
    a,b=P[i],P[(i+1)%4]
    d=(b-a)/np.linalg.norm(b-a); n=np.array([-d[1],d[0]])
    if np.dot(cen-(a+b)/2,n)<0: n=-n   # n points inward
    pts=[]
    for t in np.linspace(0.06,0.94,120):
        p=a+(b-a)*t
        s=np.arange(-15,15.01,0.1)
        prof=samp(L,p[0]+n[0]*s,p[1]+n[1]*s)
        inside=np.median(samp(L,p[0]+n[0]*np.arange(20,40),p[1]+n[1]*np.arange(20,40)))
        outside=np.median(samp(L,p[0]-n[0]*np.arange(20,40),p[1]-n[1]*np.arange(20,40)))
        half=(inside+outside)/2
        # crossing nearest 0 going from out to in
        idx=np.where((prof[:-1]<half)&(prof[1:]>=half))[0]
        if len(idx)==0: continue
        k=idx[np.argmin(abs(s[idx]))]
        sc=s[k]+(half-prof[k])/(prof[k+1]-prof[k])*0.1
        pts.append(p+n*sc)
    pts=np.array(pts)
    # fit line via PCA
    m=pts.mean(0);u,sv,vt=np.linalg.svd(pts-m);dd=vt[0];nn=np.array([-dd[1],dd[0]])
    res=(pts-m)@nn
    print(names[i],'->',names[(i+1)%4],'n',len(pts),'mean offset from JSON edge %.2f'%np.mean((pts-a)@n),'resid rms %.2f max %.2f'%(res.std(),abs(res).max()))
    lines.append((m,dd))
def inter(l1,l2):
    (m1,d1),(m2,d2)=l1,l2
    A=np.array([d1,-d2]).T; t=np.linalg.solve(A,m2-m1); return m1+d1*t
for i in range(4):
    c=inter(lines[i-1],lines[i])
    print(names[i],'json',P[i],'found %.2f %.2f'%tuple(c),'dist %.2f'%np.linalg.norm(c-P[i]))
print('---')
def inter2(l1,l2):
    (m1,d1),(m2,d2)=l1,l2
    # solve m1 + a d1 = m2 + b d2
    A=np.column_stack([d1,-d2]); ab=np.linalg.solve(A,m2-m1); return m1+ab[0]*d1
for i in range(4):
    c=inter2(lines[i-1],lines[i])
    print(names[i],'json',P[i],'found %.3f %.3f'%tuple(c),'dist %.2f'%np.linalg.norm(c-P[i]))
for l in lines: print(l)
