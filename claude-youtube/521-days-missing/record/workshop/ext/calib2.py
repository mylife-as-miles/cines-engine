import sys,math,numpy as np; sys.path.insert(0,'$WORK/ext')
from look import fwd,inv
from PIL import Image
R='/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/house_exterior/'; L=np.array([.2126,.7152,.0722])
el=math.radians(18); md=np.array((-.8*math.cos(el),-.6*math.cos(el),math.sin(el))); LC=np.array((1.0,.79,.52)); dome=np.array((.022,.070,.124))*math.pi*.45
def meas(f,box):
    a=np.asarray(Image.open(R+f).convert('RGB')).astype(float); x,y,w,h=box; p=a[y:y+h,x:x+w].reshape(-1,3); return np.median(p,0)
def pool(P,lp,p,n,aim=None,cone=158,blend=.45):
    v=np.array(lp,float)-np.array(p,float); d=np.linalg.norm(v); v/=d
    ax=np.array((0,0,-1.)) if aim is None else (np.array(aim,float)-np.array(lp,float)); ax/=np.linalg.norm(ax)
    cs=-v@ax; ch=math.cos(math.radians(cone/2)); b=(1-ch)*blend; s=min(1,max(0,(cs-ch)/b)); s=s*s*(3-2*s)
    return P/(4*math.pi)/d**2*max(0,v@np.array(n,float))*s
B=(21,2.72,7.1); A=(-36,-2.92,7.4)
cases=dict(gable=("c1_wide_amber0_graded.png",None,(-2.9,9,1.6),(-1,0,0)), front=("c1_wide_amber0_graded.png",None,(4,7.75,1.6),(0,-1,0)),
 door_trim=("c1_door_night_graded.png",(212,200,18,150),(-3.2,6.4,1.5),(0,-1,0)), door_wall=("c1_door_night_graded.png",(250,260,100,100),(-3,7.75,1.4),(0,-1,0)))
for n,(f,box,p,nn) in cases.items():
    nn=np.array(nn,float); E0=1.30*np.array((.9,.95,1.))*max(0,nn@md)
    E1=2.30*np.array((.65,.81,1.))*max(0,nn@md); eb=pool(8600,B,p,nn,(0,13,1.4),58,1.0)+pool(16000,B,p,nn); ea=pool(30000,A,p,nn,None,170,.3)
    print(n,'moon old',E0.round(2),'new',E1.round(2),'lamp east %.2f west %.2f'%(eb,ea),end=' ')
    if box:
        m=meas(f,box); r,_=inv(m); k=(E1+(ea if 'wide' in f else 0)*LC+eb*LC+dome)/(E0+dome); g=fwd(r*k); print('| measured',m,'luma %.0f'%(m@L),'-> new',g.round(),'luma %.0f'%(g@L))
    else: print()
