import numpy as np, math, itertools
exec(open('proj.py').read().split("for spec in")[0])
best=[]
for a in np.arange(0.6,2.6,0.1):
  for b in np.arange(0.2,1.6,0.1):
    for h in (0.22,0.26,0.30,0.35,0.40):
      for lens in (40,45,50,55,60):
        for ax in (1.6,1.9,2.2,2.5):
          for ay in (0.0,0.15,0.3):
            for az in (-0.15,-0.05,0.05):
              loc=(-a,-b,h); aim=(ax,ay,az)
              P=cam_proj(loc,aim,lens)
              ph=P((0,0,0.004)); hs=P((1.2,0,0.11)); hn=P((2.4,0,0.03)); lp=P((3.63,0,0.12))
              if min(ph[2],hs[2],hn[2],lp[2])<0.3: continue
              d1=math.dist(loc,(0,0,0))
              size=0.15*lens/36*1280/d1
              cost=((ph[0]-360)/100)**2+((ph[1]-585)/60)**2+((lp[0]-860)/80)**2+((lp[1]-250)/50)**2
              # spacing: x gaps
              g=[hs[0]-ph[0],hn[0]-hs[0],lp[0]-hn[0]]
              if min(g)<60: continue
              cost+= (max(g)/min(g)-1)*0.6
              cost+= max(0,(120-size)/30)**2
              best.append((cost,loc,aim,lens,[round(v) for v in (ph[0],ph[1],hs[0],hs[1],hn[0],hn[1],lp[0],lp[1])],round(size)))
best.sort(key=lambda t:t[0])
for b_ in best[:15]: print(b_)
