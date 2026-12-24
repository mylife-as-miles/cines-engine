import numpy as np, sys
sys.path.insert(0,'.')
from lab import FILES, FIRST, nm, TRE, BAS
from heads import detect
for f in FILES:
    a,st,heads=detect(f); systems=[(st[i],st[i+1]) for i in range(0,len(st)-1,2)]
    for (rh,lh),b in zip(systems,FIRST[f]):
        sp=(rh[4]-rh[0])/4; mid=(rh[4]+lh[0])/2
        # bar lines: columns dark through both staves
        ink=a<140; cols=[x for x in range(100,1060) if ink[int(rh[0]):int(lh[4])+1,x].mean()>0.97]
        bl=[]; 
        for x in cols:
            if not bl or x-bl[-1]>3: bl.append(x)
        ev=[]
        for cx,cy,w,h,area,sl in heads:
            if w>40 or area<40 or cx<95: continue
            stf,s=(rh,'R') if cy<mid else (lh,'L')
            k0=(stf[4]-cy)/(sp/2)
            if s=='R' and not (-4<=k0<=14): continue
            if s=='L' and not (-10<=k0<=12): continue
            nh=max(1,int(round(h/(sp*1.05))))
            ys=[cy] if nh==1 else list(np.linspace(sl[0].start+sp/2, sl[0].stop-sp/2, nh))
            for y in ys: ev.append((cx,s,round((stf[4]-y)/(sp/2)),w))
        ev.sort(); groups=[]
        for e in ev:
            if groups and e[0]-groups[-1][-1][0]<=5: groups[-1].append(e)
            else: groups.append([e])
        print(f'=== bar {b}: barlines at x {bl}')
        for g in groups:
            x=np.mean([e[0] for e in g])
            for s in 'RL':
                ks=sorted({e[2] for e in g if e[1]==s})
                if ks: print(f'  x{x:5.0f} {s}: bass[{" ".join(nm(BAS,k) for k in ks)}]  treble[{" ".join(nm(TRE,k) for k in ks)}]  w{max(e[3] for e in g if e[1]==s)}')
