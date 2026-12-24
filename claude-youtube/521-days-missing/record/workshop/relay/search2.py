import numpy as np, math
exec(open('proj.py').read().split("for spec in")[0])
best=[]
for a in np.arange(0.8,3.2,0.1):
  for b in np.arange(0.4,2.4,0.1):
    for h in (0.26,0.30,0.35,0.40,0.45,0.5):
      for lens in (45,50,55,60,65,70):
        for ax in (1.6,1.9,2.2,2.5):
          for ay in (0.0,0.15,0.3,0.45,0.6):
            for az in (-0.15,-0.08,0.0,0.05):
              loc=(-a,-b,h); aim=(ax,ay,az)
              P=cam_proj(loc,aim,lens)
              ph=P((0,0,0.004)); hs=P((1.2,0,0.11)); hn=P((2.4,0.08,0.03)); lp=P((3.63,0,0.12))
              if min(ph[2],hs[2],hn[2],lp[2])<0.3: continue
              d1=math.dist(loc,(0,0,0)); size=0.15*lens/36*1280/d1
              g=[hs[0]-ph[0],hn[0]-hs[0],lp[0]-hn[0]]
              if min(g)<110: continue
              cost=((ph[0]-400)/80)**2+((ph[1]-530)/50)**2+((lp[0]-860)/70)**2+((lp[1]-245)/40)**2
              cost+=(max(g)/min(g)-1)*0.5 + max(0,(130-size)/25)**2
              # pool1 near rim should not go far below frame
              best.append((round(cost,2),tuple(round(x,2) for x in loc),aim,lens,[round(v) for v in (ph[0],ph[1],hs[0],hs[1],hn[0],hn[1],lp[0],lp[1])],round(size)))
best.sort(key=lambda t:t[0])
for b_ in best[:12]: print(b_)
