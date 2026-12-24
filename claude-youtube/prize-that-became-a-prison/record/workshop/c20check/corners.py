import numpy as np, json
from PIL import Image
R='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/raw/evidence_table/'
a=np.asarray(Image.open(R+'screen.png').convert('RGB')).astype(float)/255
L=0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
def s2l(x): return np.where(x<=0.04045,x/12.92,((x+0.055)/1.055)**2.4)
Llin=s2l(a)@np.array([0.2126,0.7152,0.0722])
cj=json.load(open(R+'screen.corners.json'))['corners']
P={k:np.array(v) for k,v in cj.items()}
def bil(img,x,y):
    # pixel centres at i+0.5 (top-left pixel edge origin)
    x=x-0.5;y=y-0.5
    x0=np.floor(x).astype(int);y0=np.floor(y).astype(int);fx=x-x0;fy=y-y0
    return (img[y0,x0]*(1-fx)*(1-fy)+img[y0,x0+1]*fx*(1-fy)+img[y0+1,x0]*(1-fx)*fy+img[y0+1,x0+1]*fx*fy)
edges=[('top','top_left','top_right'),('right','top_right','bottom_right'),('bottom','bottom_right','bottom_left'),('left','bottom_left','top_left')]
def run(img,tag):
    lines={}
    for name,a_,b_ in edges:
        A,B=P[a_],P[b_]; d=(B-A)/np.linalg.norm(B-A)
        # inward normal: panel interior centroid
        c=np.mean(list(P.values()),axis=0)
        n=np.array([-d[1],d[0]]);
        if np.dot(c-A,n)<0: n=-n
        pts=[];offs=[]
        for t in np.linspace(0.08,0.92,140):
            p=A+(B-A)*t
            s=np.arange(-30,30.01,0.05)
            prof=bil(img,p[0]+n[0]*s,p[1]+n[1]*s)
            inside=np.median(bil(img,p[0]+n[0]*np.arange(12,22.1,0.5),p[1]+n[1]*np.arange(12,22.1,0.5)))
            outside=np.median(bil(img,p[0]-n[0]*np.arange(12,22.1,0.5),p[1]-n[1]*np.arange(12,22.1,0.5)))
            half=(inside+outside)/2
            # crossing nearest 0 going from outside(neg s) to inside
            idx=np.where((prof[:-1]<half)&(prof[1:]>=half))[0]
            if len(idx)==0: continue
            i=idx[np.argmin(np.abs(s[idx]))]
            f=(half-prof[i])/(prof[i+1]-prof[i]); sc=s[i]+f*0.05
            pts.append(p+n*sc); offs.append(-sc)  # positive = outward of pinned line
        pts=np.array(pts)
        # fit line via PCA
        m=pts.mean(0); u,sv,vt=np.linalg.svd(pts-m); dirv=vt[0]; nn=np.array([-dirv[1],dirv[0]])
        res=(pts-m)@nn
        lines[name]=(m,dirv)
        print(tag,name,'n',len(pts),'mean outward offset %.2f'%np.mean(offs),'rms %.3f max %.3f'%(np.sqrt(np.mean(res**2)),np.abs(res).max()))
    def inter(l1,l2):
        (p,d),(q,e)=l1,l2
        M=np.array([d,-e]).T; t=np.linalg.solve(M,q-p); return p+d*t[0]
    for k,(e1,e2) in {'top_left':('left','top'),'top_right':('top','right'),'bottom_right':('right','bottom'),'bottom_left':('bottom','left')}.items():
        c=inter(lines[e1],lines[e2]); print(tag,k,c.round(2),'pin',P[k],'dist %.2f'%np.linalg.norm(c-P[k]))
run(L,'gamma'); run(Llin,'linear')
