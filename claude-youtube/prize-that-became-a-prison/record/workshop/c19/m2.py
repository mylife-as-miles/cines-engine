import json, numpy as np
from PIL import Image
R='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/'
raw=np.asarray(Image.open(R+'raw/evidence_table/pair.png').convert('RGB')).astype(float)
gr=np.asarray(Image.open(R+'graded/evidence_table/pair.jpg').convert('RGB')).astype(float)
print('graded size',gr.shape)
def lum(a): return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
Lr=lum(raw); Lg=lum(gr)
J=json.load(open(R+'raw/evidence_table/pair.corners.json'))
order=['top_left','top_right','bottom_right','bottom_left']
def H(src,dst):
    A=[]
    for (x,y),(u,v) in zip(src,dst):
        A+= [[x,y,1,0,0,0,-u*x,-u*y,-u],[0,0,0,x,y,1,-v*x,-v*y,-v]]
    _,_,vt=np.linalg.svd(np.array(A)); return vt[-1].reshape(3,3)
def ap(Hm,p):
    q=Hm@np.array([p[0],p[1],1.0]); return q[:2]/q[2]
def bil(A,x,y):
    x-=0.5;y-=0.5;x0=int(np.floor(x));y0=int(np.floor(y));fx=x-x0;fy=y-y0
    return A[y0,x0]*(1-fx)*(1-fy)+A[y0,x0+1]*fx*(1-fy)+A[y0+1,x0]*(1-fx)*fy+A[y0+1,x0+1]*fx*fy
W,Hh=210.,297.
for pg in J['pages']:
    C=[pg['corners'][k] for k in order]
    Hm=H([(0,0),(W,0),(W,Hh),(0,Hh)],C)  # mm (u right, v down from top-left) -> px
    print('==',pg['sheet'])
    c=ap(Hm,(105,148.5)); xi,yi=int(c[0]),int(c[1])
    print(' centre px',c.round(1),'graded RGB', gr[yi-5:yi+5,xi-5:xi+5].reshape(-1,3).mean(0).round(1),'raw',raw[yi-5:yi+5,xi-5:xi+5].reshape(-1,3).mean(0).round(1))
    # sample grid over sheet (inset 5mm)
    us=np.linspace(5,205,41); vs=np.linspace(5,292,58)
    G=np.array([[ [bil(gr[...,ch],*ap(Hm,(u,v))) for ch in range(3)] for u in us] for v in vs])
    Rw=np.array([[ bil(Lr,*ap(Hm,(u,v))) for u in us] for v in vs])
    Lgs=lum(G)
    print(' graded luma p1/p50/p99 %.1f %.1f %.1f'%tuple(np.percentile(Lgs,[1,50,99])),' R-B mean %.1f G-B %.1f'%((G[...,0]-G[...,2]).mean(),(G[...,1]-G[...,2]).mean()))
    print(' R-B at bright 10%% %.1f, at dark 10%% %.1f'%((G[...,0]-G[...,2])[Lgs>np.percentile(Lgs,90)].mean(),(G[...,0]-G[...,2])[Lgs<np.percentile(Lgs,10)].mean()))
    # rows/cols profile
    print(' graded luma by column (left->right, 5 bins):',[round(Lgs[:,i:i+8].mean(),1) for i in range(0,41,8)])
    print(' graded luma by row (head->foot, 6 bins):',[round(Lgs[i:i+10].mean(),1) for i in range(0,58,10)])
    # chroma: hue/sat
    mx=G.max(-1);mn=G.min(-1); print(' graded sat mean %.3f'%((mx-mn)/mx).mean())
    # edge ratio 3mm/20mm raw at 9 stations per edge
    for e,(fn) in {'head':lambda t,d:(t,d),'right':lambda t,d:(W-d,t*Hh/W),'foot':lambda t,d:(t,Hh-d),'left':lambda t,d:(d,t*Hh/W)}.items():
        rs=[];r1=[]
        for t in np.linspace(0.1,0.9,9)*W:
            a=bil(Lr,*ap(Hm,fn(t,3))); b=bil(Lr,*ap(Hm,fn(t,20))); c1=bil(Lr,*ap(Hm,fn(t,1)))
            rs.append(a/b); r1.append(c1/b)
        print('  edge %-5s 3/20 range %.3f-%.3f mean %.3f | 1mm/20 min %.3f'%(e,min(rs),max(rs),np.mean(rs),min(r1)))
    # texture: high-pass std on raw in central patch
    x0,y0=int(c[0])-100,int(c[1])-100; P=Lr[y0:y0+200,x0:x0+200]
    from numpy.lib.stride_tricks import sliding_window_view
    k=7; bl=sliding_window_view(np.pad(P,3,mode='edge'),(k,k)).mean((-1,-2))
    print(' raw high-pass std %.2f'%(P-bl).std())
print('graded luma<8 frac %.4f; all ch<8 %.4f'%((Lg<8).mean(),(gr.max(-1)<8).mean()))
print('raw max',raw.max(), 'raw paper max luma', Lr.max())
