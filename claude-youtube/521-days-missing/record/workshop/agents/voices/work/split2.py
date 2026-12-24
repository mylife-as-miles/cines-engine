"""06_05t -> 06_05t1 'She spoke with the teenager and contacted the FBI.' and 06_05w 'On November first, agents received a tip about where the girl
might be.' : cut in the silent pause, each trimmed by the voice tool's own rule (20 ms before, 80 ms after the sound above peak-48 dB, 10 ms edges)"""
import wave, numpy as np
Q='/home/user/cines-engine/claude-youtube/521-days-missing/audio/vo/scratch/v2'; SR=24000
w=wave.open(f'{Q}/06_05t.wav'); assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(SR,1,2); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float64)
def trim(a):
    p=np.abs(a).max(); i=np.where(np.abs(a)>p*10**(-48/20))[0]; k,l=max(0,i[0]-int(.02*SR)),min(len(a),i[-1]+int(.08*SR)); o=a[k:l].copy(); f=int(.01*SR); o[:f]*=np.linspace(0,1,f); o[-f:]*=np.linspace(1,0,f); return o,k,l
c=int(3.70*SR)                                                        # -80 dB there
for n,(o,k,l),off in (('06_05t1',trim(x[:c]),0),('06_05w',trim(x[c:]),c)):
    o=np.round(o).astype(np.int16); s=wave.open(f'{Q}/{n}.wav','wb'); s.setparams((1,2,SR,0,'NONE','not compressed')); s.writeframes(o.tobytes()); s.close()
    print(n,f'from 06_05t {(k+off)/SR:.3f} to {(l+off)/SR:.3f} s, {len(o)} samples = {len(o)/SR:.3f} s, untouched inside:',np.array_equal(o[240:-240],x[k+off+240:l+off-240].astype(np.int16)))
