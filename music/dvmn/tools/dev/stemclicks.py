import sys, numpy as np
sys.path.insert(0,'/home/user/cines-engine/music/dvmn/tools')
import render as R
from scipy.signal import butter, sosfilt
ev=R.events(); end_t=R.at(R.N.NBARS*4)+7
only=sys.argv[1:] or list(R.STEM)
for name in only:
    x=R.fluid(R.build(set(R.STEM[name]),ev),name,end_t); m=x.mean(1); sr=R.SR
    h=sosfilt(butter(4,7000,'highpass',fs=sr,output='sos'),m)
    # spike test: a 1 ms frame well above both neighbours' 3 ms
    f=48; n=len(h)//f; e=np.sqrt((h[:n*f].reshape(n,f)**2).mean(1))+1e-9
    db=20*np.log10(e); nb=np.maximum(np.roll(db,2),np.roll(db,-2))
    spk=np.where((db-nb>12)&(db>db.max()-50))[0]
    print(f'{name:11s} spikes {len(spk):4d}', ' '.join(f'{i*f/sr:.2f}' for i in spk[:8]))
