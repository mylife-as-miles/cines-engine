import sys, numpy as np, soundfile as sf
sys.path.insert(0,'/home/user/cines-engine/music/dvmn/tools')
import render as R
from scipy.signal import butter, sosfilt
ev=R.events(); end_t=R.at(R.N.NBARS*4)+7
for name in sys.argv[1:]:
    x=R.fluid(R.build(set(R.STEM[name]),ev),name,end_t); m=x.mean(1); sr=R.SR
    np.save(f'stem_{name}.npy', x.astype(np.float32))
    h=sosfilt(butter(4,7000,'highpass',fs=sr,output='sos'),m)
    f=48; n=len(h)//f; e=np.sqrt((h[:n*f].reshape(n,f)**2).mean(1))+1e-9
    db=20*np.log10(e); nb=np.maximum(np.roll(db,2),np.roll(db,-2))
    spk=np.where((db-nb>12)&(db>db.max()-50))[0]*f/sr
    bars=((spk-R.LEAD)/R.SPB/4+1).astype(int)
    u,c=np.unique(bars,return_counts=True)
    print(name,'spikes per bar:',dict(zip(u.tolist(),c.tolist())))
