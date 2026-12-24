import numpy as np, json
from PIL import Image
R='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/raw/evidence_table/'
a=np.asarray(Image.open(R+'screen.png').convert('RGB')).astype(float)/255
def s2l(x): return np.where(x<=0.04045,x/12.92,((x+0.055)/1.055)**2.4)
L=s2l(a)@np.array([0.2126,0.7152,0.0722])
cj=json.load(open(R+'screen.corners.json'))['corners']; P={k:np.array(v) for k,v in cj.items()}
def bil(img,x,y):
    x=x-0.5;y=y-0.5;x0=np.floor(x).astype(int);y0=np.floor(y).astype(int);fx=x-x0;fy=y-y0
    return img[y0,x0]*(1-fx)*(1-fy)+img[y0,x0+1]*fx*(1-fy)+img[y0+1,x0]*(1-fx)*fy+img[y0+1,x0+1]*fx*fy
c=np.mean(list(P.values()),axis=0)
for name,a_,b_ in [('top','top_left','top_right'),('right','top_right','bottom_right'),('bottom','bottom_right','bottom_left'),('left','bottom_left','top_left')]:
    A,B=P[a_],P[b_]; d=(B-A)/np.linalg.norm(B-A); n=np.array([-d[1],d[0]])
    if np.dot(c-A,n)<0: n=-n
    out=[]
    for t in (0.04,0.25,0.5,0.75,0.96):
        ws=[]
        for dt in np.linspace(-0.01,0.01,9):
            p=A+(B-A)*(t+dt); s=np.arange(-8,8.001,0.02)
            prof=bil(L,p[0]+n[0]*s,p[1]+n[1]*s)
            lo,hi=np.median(prof[:50]),np.median(prof[-50:])
            q=(prof-lo)/(hi-lo)
            s10=s[np.argmax(q>0.1)]; s90=s[np.argmax(q>0.9)]
            ws.append(s90-s10)
        out.append('%.2f'%np.median(ws))
    print(name,a_,'->',b_,' 10-90 width px:',out)
