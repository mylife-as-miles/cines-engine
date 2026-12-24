import math
f=21.0; loc=(0.0,0.0,1.10); pitch=17.6; yaw=-7.0   # yaw<0: camera turned left
def P(x,y,z):
    dx,dy,dz=x-loc[0],y-loc[1],z-loc[2]
    a=math.radians(yaw); X=dx*math.cos(a)-dy*math.sin(a); Y=dx*math.sin(a)+dy*math.cos(a)
    p=math.radians(pitch); Zc=Y*math.cos(p)+dz*math.sin(p); Yc=-Y*math.sin(p)+dz*math.cos(p)
    return (0.5+X/Zc*f/36, 0.5-Yc/Zc*f/20.25, Zc)
T=(0.0,30.0,1.5); H=25.5
for n,q in dict(lamp=(T[0],T[1],T[2]+H),head=(T[0]-1.9,T[1],T[2]+22.6),head2=(T[0]+1.9,T[1],T[2]+22.6),base_l=(T[0]-1.75,T[1],T[2]),base_r=(T[0]+1.75,T[1],T[2]),hut_l=(-6.4,28,1.0),hut_r=(-3.6,28,1.0),hut_t=(-6.4,28,3.6),
     horizon=(0,1e5,1.1),fence1=(-1.55,1.4,1.75),fence2=(-1.0,3,1.75),fence3=(0.1,6,1.8),fence4=(2.2,12,2.2),fence5=(5,20,2.9),side=(-24,30,-1.2),valley=(0,1000,-60)).items():
    x,y,d=P(*q); print("%-8s x %.3f y %.3f  d %.2f"%(n,x,y,d))
