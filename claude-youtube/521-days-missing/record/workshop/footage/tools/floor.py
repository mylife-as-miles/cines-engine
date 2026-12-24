import json, subprocess, sys, numpy as np
def rd(f, sr=48000):
    x = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","2","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout, np.float32).reshape(-1,2); return x, sr
db = lambda v: round(20*np.log10(max(1e-9, float(np.sqrt(np.mean(v**2))))),1)
for c in "abc":
    x, sr = rd(f"../in1/{c}.mp4"); W = [w for s in json.load(open(c+".json")) for w in s["words"]]
    m = x.mean(1); side = (x[:,0]-x[:,1])/2
    sp = np.concatenate([m[int(w[1]*sr):int(w[2]*sr)] for w in W])
    print("==", c, "speech", db(sp), "side/mid", db(side)-db(m), "len", round(len(m)/sr,2))
    g = [(a[2], b[1]) for a, b in zip(W[:-1], W[1:]) if b[1]-a[2] > 0.18]
    for t0, t1 in g:
        s = m[int((t0+.04)*sr):int((t1-.04)*sr)]
        if len(s) < 2000: continue
        F = np.abs(np.fft.rfft(s*np.hanning(len(s))))**2; f = np.fft.rfftfreq(len(s), 1/sr)
        b = [round(10*np.log10(F[(f>=lo)&(f<hi)].sum()/ (len(s)**2/8) + 1e-12),0) for lo,hi in ((40,150),(150,500),(500,2000),(2000,8000))]
        print(f"  gap {t0:6.2f}-{t1:6.2f} {db(s):6.1f} dB  bands {b}  min10ms {min(db(s[i:i+480]) for i in range(0,len(s)-480,480))}")
