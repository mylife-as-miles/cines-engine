import math, sys
def norm(v):
    l=math.sqrt(sum(c*c for c in v)); return tuple(c/l for c in v)
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def cross(a,b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def proj(cam, aim, lens, p, W=1280, H=720):
    f = norm(sub(aim,cam)); r = norm(cross(f,(0,0,1))); u = cross(r,f)
    d = sub(p,cam); z = dot(d,f); x = dot(d,r); y = dot(d,u)
    s = lens/36.0*W
    return (W/2 + s*x/z, H/2 - s*y/z, z)
SP=1.2
def run(cam, aim, lens, ang=0.0, rw=0.40):
    P=[(SP*i*math.cos(math.radians(ang)), SP*i*math.sin(math.radians(ang)), 0) for i in range(4)]
    out=[]
    for i,p in enumerate(P):
        c=proj(cam,aim,lens,p)
        # near rim toward camera on floor
        t=norm((cam[0]-p[0], cam[1]-p[1], 0))
        w=(p[0]+t[0]*rw, p[1]+t[1]*rw, 0)
        wp=proj(cam,aim,lens,w)
        top=proj(cam,aim,lens,(p[0],p[1],0.22))
        out.append((i, [round(v) for v in c[:2]], round(c[2],2), 'word', [round(v) for v in wp[:2]], 'top', [round(v) for v in top[:2]]))
    for o in out: print(o)
    a=proj(cam,aim,lens,P[0]); b=proj(cam,aim,lens,P[3])
    print('slope px', round((a[1]-b[1])/(b[0]-a[0]),3))
if __name__=="__main__":
  for args in eval(sys.argv[1]):
    print(args); run(*args)
