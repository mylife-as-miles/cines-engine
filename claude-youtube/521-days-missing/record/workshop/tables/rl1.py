from relight import *
from PIL import ImageFilter
EDGE={'shadow':None,'top':(128.0,.62,.26,11.0)}
import re
def edge_of(name):
    if name=='top': return (128.0,.62,.26,11.0)
    P,N,I,cam,_=load(name); return (np.degrees(np.arctan2(cam[1],cam[0]))+128.0,.62,.22,7.0)
for name in ('top','shadow'):
    P,N,I,cam,nm=load(name); v=cam-P; v/=np.linalg.norm(v,axis=-1,keepdims=True)
    im=Image.open(f'/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/game_table/c2_{name}.png').convert('RGB')
    lin=invert(np.asarray(im.resize((480,270),Image.LANCZOS)).astype(float))*2**1.5
    T=I==nm.index('table_top'); up=np.zeros_like(N); up[...,2]=1
    ld,lg=lamp(P,up,v); fd,_=area(P,up,v,np.array([0,0,TOP+1.45]),(0,0,0),1.8,1.8,160,gloss=False)
    az,di,he,w=edge_of(name); ed,eg=area(P,up,v,polar(di,az,TOP+he),(0,0,TOP+.02),.50,.22,130)
    dif=(10*ld[...,None]*LAMP+11*fd[...,None]*FILL+w*ed[...,None]*KICK)/np.pi
    spec=10*lg[...,None]*LAMP+w*eg[...,None]*KICK
    alb=(lin-spec)/np.maximum(dif,1e-5)
    print(name,'albedo median by zone')
    X=P[...,:2]; r=np.linalg.norm(X,axis=-1)
    for a,b in ((0,.04),(.04,.08),(.08,.14),(.14,.2),(.2,.28),(.28,.36),(.36,.43)):
        k=T&(r>=a)&(r<b)
        if k.sum()>50: print(f' r {a:.2f}-{b:.2f}', 'lin',np.median(lin[k],0).round(3),'dif',np.median(dif[k]*np.pi,0).round(2),'spec',np.median(spec[k],0).round(3),'alb',np.median(alb[k],0).round(3))
