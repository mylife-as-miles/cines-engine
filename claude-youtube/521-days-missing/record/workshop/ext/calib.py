import sys,math,numpy as np; sys.path.insert(0,'$WORK/ext')
from look import fwd,inv
L=np.array([.2126,.7152,.0722]); A0=np.array((.82,.755,.62)); A1=np.array((.86,.80,.68))
def n(y): y=math.radians(y); return np.array((math.sin(y),-math.cos(y),0))
el=math.radians(18); md=np.array((-.8*math.cos(el),-.6*math.cos(el),math.sin(el)))
# c1: what the preview's faces measured
t=(137,133,118); r,e=inv(t); print('c1 faces measured -> linear',r.round(3),'err',round(float(e),1))
E0=1.30*np.array((.90,.95,1.0))*max(0,n(-40)@md)
dome=np.array((.022,.070,.124))*math.pi*.45
print('moon only', (A0*E0/math.pi).round(3),' + dome',(A0*(E0+dome)/math.pi).round(3))
k=r/(A0*(E0+dome)/math.pi); print('ratio measured/predicted',k.round(2)); k=k.mean()
w=np.array((-16.88,-7.3,.35)); 
def lamp(P,lp,yaw,cone=158,blend=.45):
    v=np.array(lp)-w; d=np.linalg.norm(v); v/=d; cs=v[2]; ch=math.cos(math.radians(cone/2)); b=(1-ch)*blend; s=min(1,max(0,(cs-ch)/b)); s=s*s*(3-2*s)
    return P/(4*math.pi)/d**2*max(0,v@n(yaw))*s, d, s, v@n(yaw)
LC=np.array((1.0,.79,.52)); Em=2.30*np.array((.65,.81,1.0))*(n(-50)@md)
for lp,P in (((-36,-2.92,7.4),24000),((-30,-2.92,7.4),24000),((-30,-2.92,7.4),30000),((-33,-2.92,7.4),40000),((-36,-2.92,7.4),60000)):
    e,d,s,c=lamp(P,lp,-50); 
    x=A1*(Em+e*LC+dome)/math.pi*k; g=fwd(x); print(lp,P,'E on faces %.2f  d %.1f spot %.2f cos %.2f'%(e,d,s,c),'-> rgb',g.round(),'luma %.0f'%(g@L))
for e in (0,.8,1.5,2,2.5,3,3.5,4,5,6): x=A1*(Em+e*LC+dome)/math.pi*k; g=fwd(x); print('lamp E',e,g.round(),'luma %.0f'%(g@L))
