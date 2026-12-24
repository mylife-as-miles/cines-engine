"""python edge.py FILE.wav t1 t2 ... -> exact format, first/last samples, steps around the edits against the voice's own steps, DC"""
import sys; sys.path.insert(0,sys.path[0])
from meas import *
import wave
p=sys.argv[1]; w=wave.open(p); assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(24000,1,2); r=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768
print(f'{p.split("/")[-1]}: {len(r)} samples = {len(r)/1000:g} frames = {len(r)/24000:.4f} s; first {r[0]*32768:.0f}, last {r[-1]*32768:.0f} (of 32768); DC {r.mean():.1e}; largest step in the voice {db(np.abs(np.diff(r)).max()):.1f} dB; clipped {int((np.abs(r)>.99).sum())}')
hp=sosfiltfilt(butter(4,6000,'hp',fs=24000,output='sos'),r)
for t in [0,*map(float,sys.argv[2:]),len(r)/24000]:
    k=int(round(t*24000)); lo,hi=max(k-600,0),min(k+600,len(r)); z=r[lo:hi]; h=hp[lo:hi]
    print(f'   at {t:6.3f}: largest step {db(np.abs(np.diff(z)).max()):6.1f} dB, above 6 kHz peak {db(np.abs(h).max()):6.1f} dB (crest {db(np.abs(h).max())-rmsdb(h):4.1f}), 5 ms levels '+' '.join(f'{rmsdb(r[j:j+120]):.0f}' for j in range(max(0,k-600),min(k+600,len(r)-119),120)))
