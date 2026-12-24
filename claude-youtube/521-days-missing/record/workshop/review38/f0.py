import sys, subprocess, numpy as np
src=sys.argv[1]
def load(t0,d):
    raw=subprocess.run(['ffmpeg','-v','error','-ss',str(t0),'-t',str(d),'-i',src,'-ac','1','-ar','16000','-af','highpass=f=70,lowpass=f=1000','-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.float32)
def f0s(x,sr=16000):
    out=[]; n=640; hop=160
    for i in range(0,len(x)-n,hop):
        f=x[i:i+n]; 
        if np.sqrt(np.mean(f**2))<0.02: continue
        f=f-f.mean(); ac=np.correlate(f,f,'full')[n-1:]
        lo,hi=int(sr/400),int(sr/70)
        k=lo+np.argmax(ac[lo:hi]); 
        if ac[k]/ac[0]>0.5: out.append(sr/k)
    return np.array(out)
for spec in sys.argv[2:]:
    name,t0,d=spec.split(':'); v=f0s(load(float(t0),float(d)))
    print(f"{name:12s} n={len(v):4d} median={np.median(v):6.1f} Hz  p25={np.percentile(v,25):6.1f} p75={np.percentile(v,75):6.1f}")
