import sys; sys.path.insert(0,'$WORK/year'); from landings import *
UP=1-1.35/2.35        # back(): the letter first stands upright here, swings a little past it and settles at 1
for sh in ("v2-04-01","v2-04-03","v2-04-04","v2-08-05"):
    dur,at,g=load(sh); T=np.arange(0,dur-1/240,1/240); E=[]; F=[]; sg=[]
    for t in T: r=at(t); E.append(r["cam"].eye.copy()); sg.append([(d["w"],d["p"],d.get("p2",0.),d.get("split")) for d in r["signs"]])
    E=np.array(E); v=np.linalg.norm(np.diff(E,axis=0),axis=1)*240; k=np.ones(9)/9; vs=np.convolve(v,k,'same'); a=np.gradient(vs)*240; i=int(np.argmin(a[8:-8]))+8; pk=int(np.argmax(vs[4:-4]))+4; low=[j for j in range(pk,len(vs)-5) if vs[j]<.15*vs[pk]]
    print(f"== {sh}: camera speed peak {vs[pk]:.1f} units/s at {T[pk]:.3f}; hardest braking at {T[i]:.3f}; under 15 % of the peak from {T[low[0]] if low else float('nan'):.3f};  speed every 0.1 s:",' '.join(f"{vs[min(int(x*240),len(vs)-5)]:.0f}" for x in np.arange(0.02,dur,.1)))
    names=list(dict.fromkeys(w for s in sg for w,*_ in s))
    for w in names:
        n=len(w); rows={}
        for t,s in zip(T,sg):
            for ww,p,p2,sp in s:
                if ww!=w: continue
                sp=n if sp is None else sp
                for i,ch in enumerate(w):
                    if ch==' ': continue
                    q=(p*1.7-.7*i/max(1,min(sp,n)-1)) if i<sp else (p2*1.7-.7*(i-sp)/max(1,n-sp-1))
                    if q>=UP and i not in rows: rows[i]=[t,None]
                    if q>=1 and i in rows and rows[i][1] is None: rows[i][1]=t
        print("  ",w,' '.join(f"{w[i]} {a:.3f}/{b if b is None else round(b,3)}" for i,(a,b) in sorted(rows.items())),"(stands / settled)")
