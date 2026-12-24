"""where things fall in the frame of a low camera: phone, blanket edges, the moon's shaft and its pool, crate, post, far walls"""
import math, numpy as np, sys
def cam(loc, az, pitch, lens):
    a,p=math.radians(az),math.radians(pitch); f=np.array([math.sin(a)*math.cos(p),math.cos(a)*math.cos(p),math.sin(p)]); r=np.array([math.cos(a),-math.sin(a),0.]); u=np.cross(r,f); loc=np.array(loc)
    def q(P):
        d=np.array(P,float)-loc; z=d@f
        return (round(.5+d@r/z*lens/36,3), round(.5-d@u/z*lens/36*16/9,3), round(z,2)) if z>0.02 else None
    return q
W=(-1.55,-2.1,1.98); ph=(-2.430,-1.059,.0935)
def bl(lx,ly,z=.09):
    a=math.radians(4); x,y=lx-.35,ly-.236; return (-2.505+x*math.cos(a)-y*math.sin(a),-1.06+x*math.sin(a)+y*math.cos(a),z)
for loc,az,pitch,lens,maz,mel in [((-2.80,-1.62,.19),38,-2.5,35,10,35),((-2.80,-1.66,.20),36,-3,35,12,38),((-2.82,-1.72,.20),36,-3,40,12,38),((-2.60,-1.75,.20),20,-3,35,8,38)]:
    q=cam(loc,az,pitch,lens); L=W[2]/math.tan(math.radians(mel)); pool=(W[0]+L*math.sin(math.radians(maz)),W[1]+L*math.cos(math.radians(maz)),0)
    print("cam",loc,az,pitch,lens,"moon",maz,mel); print("  phone",q(ph),"dist %.2f"%np.linalg.norm(np.array(ph)-loc),"elev %.1f"%math.degrees(math.asin((loc[2]-ph[2])/np.linalg.norm(np.array(ph)-loc))))
    print("  blanket corners",[q(bl(*c)) for c in ((0,0),(.7,0),(.7,.472),(0,.472))])
    print("  shaft from the pool up",[(round(z,1),q([W[i]+(pool[i]-W[i])*(1-z/1.98) for i in range(2)]+[z])) for z in (0,.2,.4,.6,.8,1.0,1.4)],"pool",np.round(pool,2))
    print("  crate",q((-1.42,-.72,.25)),q((-1.42,-.72,0)),"post",q((-.35,3.3,0)),q((-.35,3.3,1)),"far wall corner",q((3,6.4,0)),"left far corner",q((-2.9,6.4,0)))
