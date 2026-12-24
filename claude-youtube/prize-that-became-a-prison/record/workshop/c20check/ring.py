import numpy as np, json
from PIL import Image
R='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/raw/evidence_table/'
a=np.asarray(Image.open(R+'screen.png').convert('RGB')).astype(float)
L=a@np.array([0.2126,0.7152,0.0722])
cj=json.load(open(R+'screen.corners.json'))['corners']; P={k:np.array(v) for k,v in cj.items()}
c=np.mean(list(P.values()),axis=0)
def bil(img,x,y):
    x=x-0.5;y=y-0.5;x0=np.floor(x).astype(int);y0=np.floor(y).astype(int);fx=x-x0;fy=y-y0
    return img[y0,x0]*(1-fx)*(1-fy)+img[y0,x0+1]*fx*(1-fy)+img[y0+1,x0]*(1-fx)*fy+img[y0+1,x0+1]*fx*fy
for name,a_,b_ in [('top','top_left','top_right'),('right','top_right','bottom_right'),('bottom','bottom_right','bottom_left'),('left','bottom_left','top_left')]:
    A,B=P[a_],P[b_]; d=(B-A)/np.linalg.norm(B-A); n=np.array([-d[1],d[0]])
    if np.dot(c-A,n)<0: n=-n
    for lo,hi in ((2,14),(14,24),(24,40)):
        vals=[]
        for t in np.linspace(0.05,0.95,300):
            p=A+(B-A)*t; s=np.arange(lo,hi,0.5)
            vals.append(bil(L,p[0]-n[0]*s,p[1]-n[1]*s))
        v=np.concatenate(vals)
        print(name,f'{lo}-{hi}px out: med {np.median(v):.1f} p95 {np.percentile(v,95):.1f} max {v.max():.1f}')
# brightest regions outside panel
mask=np.ones_like(L,bool); mask[95:990,640:1955]=False
print('outside-panel pixels >60: %.2f%%'%(100*(L[mask]>60).mean()))
ys,xs=np.where((L>60)&mask); print('y range of >60', np.percentile(ys,[1,50,99]))
for y0 in range(0,1440,80):
    r=L[y0:y0+80]; m=mask[y0:y0+80]
    print(y0, 'max outside panel %.0f'%r[m].max(), 'p99 %.0f'%np.percentile(r[m],99))
