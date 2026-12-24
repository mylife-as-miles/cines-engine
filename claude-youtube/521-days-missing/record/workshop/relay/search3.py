import numpy as np, math
exec(open('proj.py').read().split("for spec in")[0])
def phone_corners(turn):
    t=math.radians(turn); out=[]
    for dx,dy in ((-0.032,-0.065),(0.032,-0.065),(0.032,0.071),(-0.032,0.071)):
        out.append((dx*math.cos(t)-dy*math.sin(t), dx*math.sin(t)+dy*math.cos(t), 0.008))
    return out
best=[]
for a in np.arange(1.4,3.2,0.1):
  for b in np.arange(0.4,2.0,0.1):
    for h in (0.45,0.55,0.65,0.75,0.85):
      for lens in (50,55,60,65,70):
        for ax in (1.9,2.2,2.5):
          for ay in (0.0,0.15,0.3,0.45):
            for az in (-0.2,-0.1,0.0):
             for turn in (-30,-50,-70,25):
              loc=(-a,-b,h); aim=(ax,ay,az)
              P=cam_proj(loc,aim,lens)
              ph=P((0,0,0.004)); hs=P((1.2,0,0.11)); hn=P((2.4,0.08,0.03)); lp=P((3.63,0,0.12))
              if min(ph[2],hs[2],hn[2],lp[2])<0.3: continue
              pc=[P(p) for p in phone_corners(turn)]
              ys=[q[1] for q in pc]; xs=[q[0] for q in pc]
              ht=max(ys)-min(ys); wd=max(xs)-min(xs)
              g=[hs[0]-ph[0],hn[0]-hs[0],lp[0]-hn[0]]
              if min(g)<110: continue
              cost=((ph[0]-380)/80)**2+((ph[1]-540)/50)**2+((lp[0]-860)/70)**2+((lp[1]-245)/40)**2
              cost+=(max(g)/min(g)-1)*0.5 + max(0,(40-ht)/8)**2 + max(0,(120-wd)/25)**2 + (h-0.45)*2
              best.append((round(cost,2),tuple(round(x,2) for x in loc),aim,lens,turn,round(ht),round(wd),[round(v) for v in (ph[0],ph[1],hs[0],hs[1],hn[0],hn[1],lp[0],lp[1])]))
best.sort(key=lambda t:t[0])
for b_ in best[:14]: print(b_)
