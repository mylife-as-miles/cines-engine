import numpy as np, math
exec(open('proj.py').read().split("for spec in")[0])
def phone_corners(turn):
    t=math.radians(turn); out=[]
    for dx,dy in ((-0.032,-0.065),(0.032,-0.065),(0.032,0.071),(-0.032,0.071)):
        out.append((dx*math.cos(t)-dy*math.sin(t), dx*math.sin(t)+dy*math.cos(t), 0.008))
    return out
def ev(loc,aim,lens):
    P=cam_proj(loc,aim,lens)
    pc=[P(p) for p in phone_corners(-30)]
    xs=[q[0] for q in pc]; ys=[q[1] for q in pc]
    ph=P((0,0,0.004)); hs=P((1.2,0,0.11)); hn=P((2.4,0.08,0.03)); lp=P((3.63,0,0.12))
    return (round(np.mean(xs)),round(np.mean(ys))), round(max(xs)-min(xs)), round(max(ys)-min(ys)), [round(v) for v in (hs[0],hs[1],hn[0],hn[1],lp[0],lp[1])]
print('current', ev((-1.75,-0.85,0.50),(2.4,0.4,-0.1),55))
res=[]
for k in np.arange(0.70,0.92,0.02):
  for h in (0.34,0.38,0.42,0.46):
    loc=(-1.75*k,-0.85*k,h)
    for ax in np.arange(2.0,2.8,0.1):
      for ay in np.arange(0.2,0.7,0.05):
        for az in (-0.2,-0.15,-0.1,-0.05):
          for lens in (50,52,55,58):
            c,w,hh,o=ev(loc,(ax,ay,az),lens)
            if min(c[0]-w/2, c[1]-hh)<60 or c[1]+hh>690: continue
            if min(o[0]-c[0], o[2]-o[0], o[4]-o[2])<110: continue
            cost=((o[4]-880)/30)**2+((o[5]-225)/25)**2+((c[0]-360)/60)**2+((c[1]-560)/40)**2+max(0,(175-w)/15)**2
            res.append((round(cost,2),tuple(round(x,3) for x in loc),(round(ax,2),round(ay,2),az),lens,c,w,hh,o))
res.sort(key=lambda t:t[0])
for r in res[:12]: print(r)
