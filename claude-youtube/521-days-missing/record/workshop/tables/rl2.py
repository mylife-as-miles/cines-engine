from relight import *
from PIL import ImageFilter
OUTD='/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/game_table/'
C={}
def fields(name,az,W=10.,blend=.72,size=1.,fill=11.,edge=7.,gloss=1.,dist=.62,he=.22):
    P,N,I,cam,nm=load(name); v=cam-P; v/=np.linalg.norm(v,axis=-1,keepdims=True)
    T=(I==nm.index('table_top'))[...,None]; n=np.where(T,np.array([0,0,1.]),N)
    ld,lg=lamp(P,n,v,blend,size); fd,_=area(P,n,v,np.array([0,0,TOP+1.45]),(0,0,0),1.8,1.8,160,gloss=False)
    ed,eg=area(P,n,v,polar(dist,az,TOP+he),(0,0,TOP+.02),.50,.22,130)
    base=.03 # a little bounce light everywhere so that no ratio blows up
    dif=W*ld[...,None]*LAMP+fill*fd[...,None]*FILL+edge*ed[...,None]*KICK+base
    spec=W*gloss*lg[...,None]*LAMP+edge*eg[...,None]*KICK
    return dif/np.pi, np.where(T,spec,0), T
def sim(name,out,ev,ev0=-1.5,**new):
    P,N,I,cam,nm=load(name)
    if name=='top': az,old=128.0,dict(edge=11.,he=.26)
    elif name=='shadow': az,old=np.degrees(np.arctan2(cam[1],cam[0]))+128.0,dict(edge=7.,he=.22)
    if name not in C:
        im=np.asarray(Image.open(OUTD+f'c2_{name}.png').convert('RGB')).astype(float); C[name]=invert(im)*2**-ev0
    lin=C[name]; d0,s0,T=fields(name,az,**old); d1,s1,_=fields(name,az,**{**old,**new})
    R=d1/d0; A=s1-s0*R
    bg=(I==0)|np.isin(I,[nm.index(k) for k in nm if k=='floor']); R[bg]=1; A[bg]=0
    big=lambda f: np.stack([np.asarray(Image.fromarray(f[...,c].astype(np.float32)).resize((960,540),Image.BILINEAR)) for c in range(3)],-1)
    x=np.maximum(lin*big(R)+big(A),1e-4)
    return show(x*2**ev,S+out)
if __name__=='__main__':
    sim('shadow','sh0.png',-1.5)
    sim('shadow','sh1.png',-1.5,W=14.,blend=1.,fill=8.,edge=4.)
    sim('shadow','sh2.png',-1.4,W=15.,blend=1.,fill=8.,edge=5.)
    sim('top','tp0.png',-1.5)
    sim('top','tp1.png',-1.5,gloss=.5)
    sim('top','tp2.png',-1.4,gloss=.4)
