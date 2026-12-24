"""03_01 -> 03_01a 'She told investigators ... His name was Adam Hunter Harmel.' and 03_01t 'He lived in Huntington, ...': cut in the silent pause,
each trimmed by the voice tool's own rule (20 ms before, 80 ms after the sound above peak-48 dB, 10 ms edges). No word is changed."""
import wave, numpy as np, sys
Q='/home/user/cines-engine/claude-youtube/521-days-missing/audio/vo/scratch/v2'; SR=24000
w=wave.open(f'{Q}/03_01.wav'); assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(SR,1,2); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float64)
e=np.array([20*np.log10(np.sqrt(np.mean(x[i:i+240]**2))/32768+1e-9) for i in range(0,len(x)-240,240)])
print("level 5.6-6.8 s:",[round(v) for v in e[560:680:2]])
a,b=int(5.9*100),int(6.5*100); q=a+int(np.argmin(np.convolve(e[a:b],np.ones(8)/8,"same"))); c=int(q*240); print("cut at",c/SR)
if len(sys.argv)>1:
    c=int(float(sys.argv[1])*SR)
    def trim(a):
        p=np.abs(a).max(); i=np.where(np.abs(a)>p*10**(-48/20))[0]; k,l=max(0,i[0]-int(.02*SR)),min(len(a),i[-1]+int(.08*SR)); o=a[k:l].copy(); f=int(.01*SR); o[:f]*=np.linspace(0,1,f); o[-f:]*=np.linspace(1,0,f); return o,k,l
    for n,(o,k,l),off in (('03_01a',trim(x[:c]),0),('03_01t',trim(x[c:]),c)):
        o=np.round(o).astype(np.int16); s=wave.open(f'{Q}/{n}.wav','wb'); s.setparams((1,2,SR,0,'NONE','not compressed')); s.writeframes(o.tobytes()); s.close()
        print(n,f'from 03_01 {(k+off)/SR:.3f} to {(l+off)/SR:.3f} s, {len(o)/SR:.3f} s, untouched inside:',np.array_equal(o[240:-240],x[k+off+240:l+off-240].astype(np.int16)))
