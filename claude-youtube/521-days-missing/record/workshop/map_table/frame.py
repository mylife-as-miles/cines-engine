import math
def norm(v):
    l = math.sqrt(sum(c*c for c in v)); return tuple(c/l for c in v)
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def add(a,b): return tuple(x+y for x,y in zip(a,b))
def mul(a,k): return tuple(x*k for x in a)
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def proj(loc, aim, lens, p, W=16, H=9):
    f = norm(sub(aim, loc)); r = norm(cross(f, (0,0,1))); u = cross(r, f)
    d = sub(p, loc); zc = dot(d, f)
    return (0.5 + dot(d, r)/zc*lens/36, 0.5 - dot(d, u)/zc*lens/36*W/H, zc)
TOP=0.76; PZ=TOP+0.0101
turn=math.radians(-3.5); C=(-0.05,0.0)
def w(lx,ly,z=PZ):
    c,s=math.cos(turn),math.sin(turn); return (C[0]+c*lx-s*ly, C[1]+s*lx+c*ly, z)
U=(0.144,-0.096); O=(-0.384,0.160)
head=PZ+0.0105
Uh=w(*U,head); Oh=w(*O,head)
dv=norm(sub(Uh,Oh)); dv=(dv[0],dv[1],0); dv=norm(dv); perp=(-dv[1],dv[0],0)
print("utah",Uh,"oregon",Oh,"len",math.dist(Uh,Oh))
for D in (0.20,0.25,0.30):
  for L in (-0.03,-0.015,0.015,0.03):
    loc=add(add(Uh,mul(dv,D)),mul(perp,L)); loc=(loc[0],loc[1],PZ+0.03)
    # aim: point on string 0.35 m beyond Utah, lifted
    aimp=add(Uh,mul(dv,-0.30)); aimp=(aimp[0],aimp[1],PZ+0.018)
    pu=proj(loc,aimp,85,Uh); po=proj(loc,aimp,85,Oh); pk=proj(loc,aimp,85,w(*U,PZ+0.0055))
    hor=proj(loc,aimp,85,add(loc,mul(sub(aimp,loc),50)))
    print(f"D{D} L{L:+.3f} utah({pu[0]:.2f},{pu[1]:.2f}) d{pu[2]:.3f}  oregon({po[0]:.2f},{po[1]:.2f}) d{po[2]:.3f}  frameW@utah {pu[2]*36/85:.3f}")
print("--- search")
best=[]
for D in (0.22,0.25,0.28):
  for L in [x*0.005 for x in range(-12,1)]:
    loc=add(add(Uh,mul(dv,D)),mul(perp,L)); loc=(loc[0],loc[1],PZ+0.03)
    for A in [x*0.01 for x in range(-12,13)]:
      for Z in (0.0,0.006,0.012,0.018,0.024):
        aimp=add(add(Uh,mul(dv,-0.45)),mul(perp,A)); aimp=(aimp[0],aimp[1],PZ+Z)
        pu=proj(loc,aimp,85,Uh); po=proj(loc,aimp,85,Oh)
        e=(pu[0]-0.66)**2+(pu[1]-0.70)**2+(po[0]-0.36)**2+(po[1]-0.47)**2
        best.append((e,D,L,A,Z,pu,po,loc,aimp))
best.sort(key=lambda t:t[0])
for b in best[:6]:
    e,D,L,A,Z,pu,po,loc,aimp=b
    print(f"e{e:.4f} D{D} L{L:+.3f} A{A:+.2f} Z{Z} utah({pu[0]:.2f},{pu[1]:.2f}) oregon({po[0]:.2f},{po[1]:.2f}) loc{tuple(round(c,4) for c in loc)} aim{tuple(round(c,4) for c in aimp)}")
