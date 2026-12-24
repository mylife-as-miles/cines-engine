import numpy as np, itertools
exec(open('$WORK/trainchk/bp.py').read().split('# measured')[0])
case={'handle':(-1.11,SY+0.09,2.19),'nt':(-1.11,SY+0.02,2.16),'ft':(-1.11,SY+0.40,2.15),'nb':(-1.11,SY+0.02,1.83),
      'fb':(-1.11,SY+0.41,1.83),'ont':(-1.36,SY+0.01,2.18),'onb':(-1.36,SY+0.01,1.83)}
crown=(-1.19,SY+0.19,1.33); brow=(-1.19,SY+0.16,1.24)
res=[]
for loc in ((0.35,SY-1.40,1.98),(0.35,SY-1.40,1.90),(0.30,SY-1.60,1.85),(0.40,SY-1.80,1.80)):
  for lens in (40,45,50):
    for ax in np.arange(-1.4,-0.6,0.05):
      for ay in np.arange(SY+0.2,SY+2.0,0.1):
        for az in np.arange(1.55,2.05,0.025):
          P={k:proj(v,loc,(ax,ay,az),lens) for k,v in case.items()}
          xs=[p[0] for p in P.values()]; ys=[p[1] for p in P.values()]
          left,right,top=min(xs),max(xs),P['handle'][1]
          cy=proj(crown,loc,(ax,ay,az),lens)[1]; by=proj(brow,loc,(ax,ay,az),lens)[1]
          dawn_ok = (cy<690 and by>725)
          if not dawn_ok: continue
          e=(left-110)**2+((right-left)-520)**2+(top-90)**2
          res.append((e,loc,lens,round(ax,2),round(ay-SY,2),round(az,3),round(left),round(right),round(top),round(max(ys)),round(cy),round(by)))
res.sort(key=lambda r:r[0])
for r in res[:8]:
    print('err %.0f loc %s lens %d aim (%.2f, SY%+.2f, %.3f) case x %d-%d top %d bottom %d | crown y %d brow y %d'%(r[0],tuple(round(v-(SY if i==1 else 0),2) for i,v in enumerate(r[1])),*r[2:]))
