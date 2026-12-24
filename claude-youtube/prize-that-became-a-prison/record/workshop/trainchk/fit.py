import numpy as np, itertools, sys
sys.path.insert(0,'$WORK/trainchk')
import importlib.util
spec=importlib.util.spec_from_file_location('p','$WORK/trainchk/proj.py')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    p=importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
SY=p.SEAT_Y; cur=p.cur; new=p.new
# measured in the current rack frame (pocket face corners and near-end wall edge)
target={'pnt':(205,62),'pft':(385,85),'pnb':(210,300),'pfb':(392,285),'wnt':(70,55)}
best=None
for xp in np.arange(-1.20,-0.95,0.01):
  for yn in np.arange(SY-0.40,SY+0.30,0.02):
    for L in np.arange(0.30,0.75,0.02):
      for zt in (2.10,2.13,2.16,2.19):
        for zb in (1.82,1.84,1.86):
          for D in (0.20,0.25,0.30):
            pts={'pnt':(xp,yn,zt),'pft':(xp,yn+L,zt),'pnb':(xp,yn,zb),'pfb':(xp,yn+L,zb),'wnt':(xp-D,yn,zt)}
            e=sum((np.array(p.proj(v,*cur)[:2])-np.array(target[k]))@(np.array(p.proj(v,*cur)[:2])-np.array(target[k])) for k,v in pts.items())
            if best is None or e<best[0]: best=(e,xp,yn,L,zt,zb,D)
e,xp,yn,L,zt,zb,D=best
print('fit rms px %.1f'%np.sqrt(e/5),'pocket x %.2f y %.2f..%.2f (SEAT_Y%+.2f..%+.2f) z %.2f..%.2f depth %.2f'%(xp,yn,yn+L,yn-SY,yn+L-SY,zb,zt,D))
pts={'pocket near top':(xp,yn,zt),'pocket far top':(xp,yn+L,zt),'pocket near bot':(xp,yn,zb),'pocket far bot':(xp,yn+L,zb),'wall near top':(xp-D,yn,zt),'wall near bot':(xp-D,yn,zb)}
for nm,cam in (('current',cur),('proposed',new)):
    print(nm)
    for k,v in pts.items():
        X,Y,Z=p.proj(v,*cam); print('   %-16s x %6.0f y %6.0f'%(k,X,Y))
