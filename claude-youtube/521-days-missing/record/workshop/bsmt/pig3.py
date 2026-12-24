import sys; sys.path.insert(0,"$WORK/bsmt/")
from pig import *
z=lambda a:np.zeros_like(a); on_=mt._noise
res=[]
for k in range(14):
    of=(3.7+k*1.37,8.1+k*.83,0.)
    mt._noise=lambda nt,v,s,*a,**kw: on_(nt,v,s,*a,**{**kw,"offset":of}) if s==0.62 and kw.get("offset")==(3.7,8.1,0.0) else on_(nt,v,s,*a,**kw)
    h,w,P=grid(-2.9,-1.9,-1.45,-0.75,200,lambda a,b:np.stack([a,b,z(a)],1)); c=ev(mt.floor_concrete,P).reshape(h,w,3)
    m=np.concatenate([c[-50:, 40:].reshape(-1,3),c[:,-40:].reshape(-1,3)]).mean(0)
    h,w,P=grid(-1.5,1.5,-1.,2.,200,lambda a,b:np.stack([a,b,z(a)],1)); g=ev(mt.floor_concrete,P); warm=(g[:,0]>g[:,2]*1.3).mean()
    print(k,[round(q,3) for q in of],m.round(3),"warm share mid-floor %.2f"%warm)
