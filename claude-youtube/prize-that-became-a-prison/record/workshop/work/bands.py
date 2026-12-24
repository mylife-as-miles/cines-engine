import sys, subprocess, json, numpy as np, re
base=sys.argv[1]
for n,T in [('cia',125),('darkweb',125)]:
    raw=subprocess.run(['ffmpeg','-v','error','-i',f'{base}/refs/{n}.mp4','-t',str(T),'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(raw,dtype=np.float32)
    sr=16000; hop=sr//2
    # momentary from file
    tM=[];M=[];cur=None
    for line in open(f'{base}/work/{n}_M.txt'):
        m=re.search(r'pts_time:([\d.]+)',line)
        if m: cur=float(m.group(1)); continue
        m=re.search(r'M=(-?[\d.]+)',line)
        if m: tM.append(cur); M.append(float(m.group(1)))
    tM=np.array(tM);M=np.array(M)
    d=json.load(open(f'{base}/analysis/{n}_transcript.json'))
    words=[w for s in d['segments'] for w in s['words']]
    cuts=[float(c) for c in open(f'{base}/analysis/{n}_cuts.txt').read().split()]
    print('=== ',n,' t | M(LUFS) | sub<120Hz dB | mid 300-3k dB | voice? | cut | words')
    for i in range(int(T*2)):
        seg=x[i*hop:(i+1)*hop]
        if len(seg)<hop: break
        S=np.abs(np.fft.rfft(seg*np.hanning(len(seg))))**2
        f=np.fft.rfftfreq(len(seg),1/sr)
        sub=10*np.log10(S[(f<120)].sum()+1e-12); mid=10*np.log10(S[(f>300)&(f<3000)].sum()+1e-12)
        t=i/2
        sel=(tM>=t)&(tM<t+0.5); m=M[sel].max() if sel.any() else -99
        v=any(w[0]<t+0.5 and w[1]>t for w in words)
        c=any(t<=cc<t+0.5 for cc in cuts)
        ws=' '.join(w[2].strip() for w in words if t<=w[0]<t+0.5)
        print(f'{t:6.1f} {m:6.1f} {sub:6.1f} {mid:6.1f} {"V" if v else "."} {"|" if c else " "} {ws}')
