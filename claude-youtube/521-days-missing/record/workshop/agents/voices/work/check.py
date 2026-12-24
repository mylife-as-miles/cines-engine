import sys; sys.path.insert(0,sys.path[0])
from meas import *
import os,wave
D=sys.argv[1]; N='audio/vo/scratch/v2'
def raw(p):
    w=wave.open(p); assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(24000,1,2); return np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768
LEN={'02_07r':258,'06_05r':212,'08_02r':143,'08_04r':88}
PH={'02_07r':[(0,2.1,'She knows..find her'),(2.58,4.21,'I havent..yet'),(4.83,5.65,'I really do think'),(5.65,6.55,'she was co-'),(6.6,7.75,'-erced into this'),(8.05,9.0,'Someone manip-'),(9.0,9.75,'-ulated her into'),(9.75,10.70,'doing this')],
    '06_05r':[(0,1.17,'She told..held'),(1.17,2.52,'against..now'),(2.66,4.42,'with a man..than her'),(4.42,5.24,'and he was hurting her'),(5.38,6.45,'And that sentence'),(6.45,7.5,'absolutely grabbed me'),(7.5,8.83,'in every way..mother')],
    '08_02r':[(0,.69,'I told her to face'),(.69,1.94,'those basement stairs'),(1.94,2.56,'and run up them'),(3.04,4.2,'and down..grab'),(4.2,4.93,'that front door'),(4.93,5.96,'because..freedom')],
    '08_04r':[(0,1.0,'Im so happy that'),(1.0,2.32,'she was..trust me'),(2.32,3.67,'and put..into me')]}
GAP={'02_07r':[(2.25,2.55),(4.25,4.80),(6.45,6.60),(7.85,7.99)],'06_05r':[(2.56,2.65),(5.27,5.36),(7.49,7.58)],'08_02r':[(2.44,2.54)],'08_04r':[(2.36,2.40)]}
ED={'02_07r':[('start',0),('piece1 out',2.435),('piece2 in',2.578),('yet out',4.193),('piece3 in',4.823),('end',10.75)],'06_05r':[('start',0),('3-frame join',5.25),('end',8.8333)],'08_02r':[('start',0),('1-frame join',4.224),('end',5.9583)],'08_04r':[('start',0),('end',3.6667)]}
nar=np.concatenate([raw(f'{N}/{t}.wav') for t in ('02_07','02_08','06_04','06_05','08_01','08_02','08_04','08_05')])
nb,_=bands(resample_poly(nar,2,1))
def phr(x,ps): return [speech(x[int(s*FS):int(e*FS)])[0] for s,e,_ in ps]
for n,fr in LEN.items():
    r=raw(f'{D}/{n}.wav'); assert len(r)==fr*1000,(n,len(r)); x=resample_poly(r,2,1)
    s,ac=speech(x); print(f'\n== {n}: {len(r)} samples = {fr} frames | speech {s:.2f} LUFS-I {lufs_i(x):.2f} TP {tp(x):.2f} peak {db(np.abs(r).max()):.2f} DC {r.mean():.1e}')
    p=phr(x,PH[n]); print('   phrases '+'  '.join(f'{q[2]} {v:.1f}' for q,v in zip(PH[n],p))+f'   (sd {np.std(p):.2f})')
    print('   pauses  '+'  '.join(f'{u:.2f}-{v:.2f}: {rmsdb(r[int(u*24000):int(v*24000)]):.1f}' for u,v in GAP[n]))
    v,_=bands(x); print('   tone minus narrator (1/3 oct, 200 Hz..10k): '+' '.join(f'{B[i]}:{v[i]-nb[i]:+.0f}' for i in range(B.index(200),len(B))))
    d=np.abs(np.diff(r)); 
    for t,q in ED[n]:
        k=int(q*24000); lo,hi=max(k-240,0),min(k+240,len(r)); z=r[lo:hi]; dz=np.abs(np.diff(z)).max(); 
        print(f'   edit {t:13s} {q:7.3f}s  largest step {db(dz):6.1f} dB  peak {db(np.abs(z).max()):6.1f} dB   4 ms levels '+' '.join(f'{rmsdb(r[j:j+96]):.0f}' for j in range(max(0,k-480),min(k+480,len(r)-95),96)))
    print(f'   first sample {db(r[0]):.0f} dB, last sample {db(r[-1]):.0f} dB; largest step in the whole file {db(d.max()):.1f} dB at {d.argmax()/24000:.3f}s')
