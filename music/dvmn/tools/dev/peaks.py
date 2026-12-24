import sys; sys.path.insert(0,'/home/user/cines-engine/music/dvmn/tools')
import render as R, numpy as np
from scipy.signal import fftconvolve
ev=R.events(); end_t=R.at(R.N.NBARS*4)+7.0; L=int(end_t*R.SR); ir=R.hall_ir(); SR=R.SR
g=np.load('/home/user/cines-engine/music/dvmn/out/gr.npy'); t=np.arange(len(g))*480/SR
# top limiter moments, at least 0.3 s apart
idx=[]; 
for i in np.argsort(-g):
    if g[i]<2.5 or len(idx)>=8: break
    if all(abs(t[i]-t[j])>0.3 for j in idx): idx.append(i)
win=[(t[i], g[i]) for i in sorted(idx)]
rows={}
for name, parts in R.STEM.items():
    song=R.build(set(parts),ev)
    x=R.fluid(song,name,end_t) if song.msgs else np.zeros((L,2),np.float32)
    x=np.pad(x,((0,max(0,L-len(x))),(0,0)))[:L]+R.rec(set(parts),ev,L)
    lvl,send,hpf,pts,w=R.BUS[name]
    x=R.hp(x,hpf,2)
    if name in R.SOFTEN: x=R.lp(x,R.SOFTEN[name],2)
    x=R.eq(x,pts)*10**(lvl/20)
    if name in R.TAME:
        pk=20*np.log10(R.tp_env(x).max()+1e-12); x=x*R.limit(x,pk-R.TAME[name],rel=0.08)[:,None]
    x=R.width(x,w)
    rows[name]=[20*np.log10(np.abs(x[int((tt-0.02)*SR):int((tt+0.02)*SR)]).max()+1e-9) for tt,_ in win]
print('time   bar  GR  | '+' '.join(f'{k[:7]:>7s}' for k in rows))
for j,(tt,gg) in enumerate(win):
    print(f'{tt:6.2f} {(tt-0.5)/R.SPB/4+1:5.2f} {gg:4.1f} | '+' '.join(f'{rows[k][j]:7.1f}' for k in rows))
