import sys, numpy as np
sys.path.insert(0,'/home/user/cines-engine/music/dvmn/tools')
import render as R
from scipy.signal import butter, sosfilt
ev=R.events(); end_t=R.at(R.N.NBARS*4)+7; sr=R.SR
for name in (sys.argv[1:] or list(R.STEM)):
    x=R.fluid(R.build(set(R.STEM[name]),ev),name,end_t)
    lvl,send,hpf,pts,w=R.BUS[name]
    x=R.hp(x,hpf,2)
    if name in R.SOFTEN: x=R.lp(x,R.SOFTEN[name],2)
    x=R.eq(x,pts)*10**(lvl/20); m=x.mean(1)
    h=sosfilt(butter(4,7000,'highpass',fs=sr,output='sos'),m)
    W=int(0.02*sr); r=np.sqrt(np.convolve(h**2,np.ones(W)/W,'same'))+1e-7
    idx=np.where(np.abs(h)/r>9)[0]; evs=[]; last=-1e9
    for i in idx:
        if i-last>sr*0.05: evs.append(i)
        last=i
    pk=20*np.log10(np.abs(h).max()+1e-12)
    print(f'{name:11s} cand {len(evs):4d} hp>7k peak {pk:6.1f} dBFS', ' '.join(f'{i/sr:.2f}' for i in evs[:10]), flush=True)
