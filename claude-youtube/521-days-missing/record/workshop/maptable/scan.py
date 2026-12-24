exec(open("solve.py").read().split("for a in [")[0].split('print("=========== solve aim")')[0])
exec('print("=========== solve aim")'+open("solve.py").read().split('print("=========== solve aim")')[1].split("for a in [")[0])
import io,contextlib
rows=[]
for back in (0.22,0.26,0.30,0.34):
  for off in (0.06,0.08,0.10,0.12,0.14):
    for lens in (50,55,60,65):
      for tx in (0.74,):
        head=np.array([bu[0],bu[1],PAPER_TOP+HEAD_H])
        loc=head-g*back+side*off; loc[2]=PAPER_TOP+0.055
        aim=aim_for(loc,(tx,0.62),shaft(bu,au,HEAD_H),lens)
        ox,oy,oz=proj(shaft(bo,ao,HEAD_H),loc,aim,lens)
        ux,uy,uz=proj(shaft(bu,au,HEAD_H),loc,aim,lens)
        rows.append((back,off,lens,round(ox/1280,3),round(oy/720,3),round(uz,3),round(oz,3)))
for r in rows:
    if 0.2<=r[3]<=0.36: print(r)
