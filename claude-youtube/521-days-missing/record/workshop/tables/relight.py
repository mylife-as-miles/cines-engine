"""Direct light on the game table, per light, diffuse and gloss apart, so that a light change can be seen without a render."""
import sys; sys.path.insert(0,'$WORK/tables')
from sim import *
TOP=.74; BULB=np.array([0,0,TOP+.27]); LAMP=np.array([1,.80,.54]); FILL=np.array([.26,.44,1.]); KICK=np.array([.24,.46,1.]); BNC=np.array([1,.84,.64])
HALF=np.arctan(.46/.27)
def ggx(p,n,v,l,a,F0):
    h=l+v; h/=np.linalg.norm(h,axis=-1,keepdims=True)
    nh=np.clip((n*h).sum(-1),1e-4,1); nv=np.clip((n*v).sum(-1),1e-3,1); nl=np.clip((n*l).sum(-1),0,1); vh=np.clip((v*h).sum(-1),1e-4,1)
    D=a*a/(np.pi*(nh*nh*(a*a-1)+1)**2)
    g=lambda c: 2*c/(c+np.sqrt(a*a+(1-a*a)*c*c)); F=F0+(1-F0)*(1-vh)**5
    return D*g(nv)*g(np.maximum(nl,1e-4))*F/(4*nv)          # f * cos_l
def wood_spec(p,n,v,l): return .22*ggx(p,n,v,l,.34**2,.04)+(1-.22*.06)*ggx(p,n,v,l,.47**2,.0336)
def lamp(p,n,v,blend=.72,size=1.0):
    d=BULB-p; r=np.linalg.norm(d,axis=-1); l=d/r[...,None]; ch=np.cos(np.arctan(np.tan(HALF)*size))
    t=np.clip((l[...,2]-ch)/((1-ch)*blend),0,1); s=t*t*(3-2*t); E=s/(4*np.pi*r*r)
    return E*np.clip((n*l).sum(-1),0,1), E*wood_spec(p,n,v,l)
def area(p,n,v,c,aim,sx,sy,spread,up=None,ns=(9,5),gloss=True):
    z=np.asarray(aim,float)-c; z/=np.linalg.norm(z)                       # emits along z; 'Y' track: local up
    upv=np.array([0,0,1.]); x=np.cross(upv,-z); x=x/np.linalg.norm(x) if np.linalg.norm(x)>1e-6 else np.array([1.,0,0]); y=np.cross(-z,x)
    h=np.radians(spread)/2; norm=1/(np.tan(h)-h); D=0;G=0
    for i in range(ns[0]):
        for j in range(ns[1]):
            q=c+x*sx*((i+.5)/ns[0]-.5)+y*sy*((j+.5)/ns[1]-.5); d=q-p; r=np.linalg.norm(d,axis=-1); l=d/r[...,None]
            ca=np.clip(-(l@z),1e-4,1); ta=np.sqrt(1-ca*ca)/ca; w=np.maximum(np.tan(h)-ta,0)*norm*ca/(np.pi*r*r)/(ns[0]*ns[1])
            D=D+w*np.clip((n*l).sum(-1),0,1)
            if gloss: G=G+w*wood_spec(p,n,v,l)
    return D,G
def polar(r,a,z=0): a=np.radians(a); return np.array([r*np.cos(a),r*np.sin(a),z])
def load(name):
    g=np.load(S+f'geo_{name}.npz'); return g['P'],g['N'],g['ID'],g['cam'],list(g['names'])
