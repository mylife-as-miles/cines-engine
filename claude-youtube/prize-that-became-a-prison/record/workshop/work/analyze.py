import json, re, math, sys
import numpy as np
base = sys.argv[1]
def load_series(path, key):
    t=[];v=[]
    cur=None
    for line in open(path):
        m=re.search(r'pts_time:([\d.]+)',line)
        if m: cur=float(m.group(1)); continue
        m=re.search(key+r'=(-?[\d.]+)',line)
        if m and cur is not None: t.append(cur); v.append(float(m.group(1)))
    return np.array(t),np.array(v)
for n in ['cia','darkweb']:
    d=json.load(open(f'{base}/analysis/{n}_transcript.json'))
    dur=d['duration']
    words=[w for s in d['segments'] for w in s.get('words',[])]
    cuts=[float(x) for x in open(f'{base}/analysis/{n}_cuts.txt').read().split()]
    tM,M=load_series(f'{base}/work/{n}_M.txt','lavfi.r128.M')
    tS,S=load_series(f'{base}/work/{n}_S.txt','lavfi.r128.S')
    nmin=int(math.ceil(dur/60))
    print(f'=== {n} dur {dur:.1f} words {len(words)} cuts {len(cuts)}')
    print('min | cuts | words | LUFS(1-min, from M) | speech-sec')
    for m in range(nmin):
        a,b=60*m,60*(m+1)
        c=sum(1 for x in cuts if a<=x<b)
        w=sum(1 for x in words if a<=x[0]<b)
        sel=(tM>=a)&(tM<b)&(M>-70)
        L=10*np.log10(np.mean(10**(M[sel]/10))) if sel.any() else -99
        sp=sum(max(0,min(b,x[1])-max(a,x[0])) for x in words)
        span=min(b,dur)-a
        print(f'{m:2d} | {c:3d} | {w:4d} ({w/span*60:5.0f}/min) | {L:6.1f} | {sp:4.0f}')
    # 10-s loudness
    print('10s blocks LUFS (energy mean of M):')
    out=[]
    for k in range(int(dur//10)+1):
        a,b=10*k,10*(k+1)
        sel=(tM>=a)&(tM<b)&(M>-70)
        L=10*np.log10(np.mean(10**(M[sel]/10))) if sel.any() else -99
        out.append(L)
    for i in range(0,len(out),6):
        print(f'{i//6:2d}:00 '+' '.join(f'{x:6.1f}' for x in out[i:i+6]))
    np.save(f'{base}/work/{n}_10s.npy',np.array(out))
    # narration gaps >= 1.5 s
    print('narration gaps >=2.0s:')
    ws=sorted(words)
    for i in range(1,len(ws)):
        g=ws[i][0]-ws[i-1][1]
        if g>=2.0:
            prev=' '.join(x[2].strip() for x in ws[max(0,i-8):i])
            nxt=' '.join(x[2].strip() for x in ws[i:i+6])
            print(f'  {ws[i-1][1]:7.1f}->{ws[i][0]:7.1f} gap {g:4.1f}s | ...{prev} || {nxt}')
