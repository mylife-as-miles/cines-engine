import numpy as np, math
def basis(C,A):
    f=np.array(A,float)-C; f/=np.linalg.norm(f); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); return f,r,np.cross(r,f)
class Cam:
    def __init__(s,loc,aim,lens,sx=0,sy=0): s.C=np.array(loc,float); s.f,s.r,s.u=basis(s.C,aim); s.l=lens; s.sx,s.sy=sx,sy
    def p(s,X):
        d=np.atleast_2d(np.asarray(X,float))-s.C; z=d@s.f; z=np.where(z<.02,np.nan,z)
        return np.stack([.5-s.sx+(d@s.r)/z*s.l/36,.5+s.sy*16/9-(d@s.u)/z*s.l/20.25],1)
def rotz(P,deg):
    a=math.radians(deg); c,s=math.cos(a),math.sin(a); return P@np.array([[c,s,0],[-s,c,0],[0,0,1]])
