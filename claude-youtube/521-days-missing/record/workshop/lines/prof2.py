import sys,time,resource
sys.path.insert(0,"gfx3")
from gl import GL
import moderngl, shots_lines as L
u=lambda:(lambda r:r.ru_utime+r.ru_stime)(resource.getrusage(resource.RUSAGE_SELF))
g=GL(1920,1080); shot,t=sys.argv[1],float(sys.argv[2]); f=L.make(shot,g,4.5); f(1.0,1); acc={}
class W:
    def __init__(s,v,n): s.v,s.n=v,n
    def render(s,*a,**k): g.c.finish(); b=u(); s.v.render(*a,**k); g.c.finish(); acc[s.n]=acc.get(s.n,0)+u()-b
    def __getattr__(s,k): return getattr(s.v,k)
R=[c.cell_contents for c in f.__closure__ if isinstance(c.cell_contents,L.Kit)][0]
inv={id(v):k for k,v in vars(R).items() if isinstance(v,moderngl.Program)}
R.V={k:W(v,inv.get(id(k),"?")) for k,v in R.V.items()}
for n in ("vph","vlamp","vp"):
    if hasattr(R,n): setattr(R,n,W(getattr(R,n),n))
a=u(); f(t,2); print("cpu for 2 moments %.1f"%(u()-a), {k:round(v,2) for k,v in acc.items()})
