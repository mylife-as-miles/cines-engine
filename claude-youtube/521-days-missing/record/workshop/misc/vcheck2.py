import json, wave, numpy as np
root='/home/user/cines-engine/claude-youtube/521-days-missing/audio/vo/'
L=json.load(open(root+'scratch/lines.json')); T=json.load(open(root+'timing_scratch.json'))
def rd(p):
    w=wave.open(p); return np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(np.int32)
N=rd(root+'scratch/narration.wav'); sr=24000
mism=0; edges=[]; clip=[]; zr=[]
for l,e in zip(L,T):
    a=rd(root+'scratch/'+l['file']); s0=int(round(e['t0']*sr))
    seg=N[s0:s0+len(a)]
    if len(seg)!=len(a) or not np.array_equal(seg,a):
        # try offset +-2
        ok=any(np.array_equal(N[s0+o:s0+o+len(a)],a) for o in (-2,-1,1,2))
        mism+=1; print('MISMATCH',l['file'],'offset-fix' if ok else '')
    pz=N[s0+len(a):s0+len(a)+int(0.45*sr)-1]
    if np.any(pz!=0): print('pause not zero',l['file'],np.abs(pz).max())
    pk=np.abs(a).max()
    if pk>=32700: clip.append(l['file'])
    # edge: first/last sample magnitudes, and RMS of first/last 5ms
    f=np.abs(a[:3]).max(); g=np.abs(a[-3:]).max()
    edges.append((l['file'],int(a[0]),int(a[-1]),int(f),int(g), round(20*np.log10(pk/32768),1)))
    # internal digital zero runs > 50ms
    z=(a==0).astype(np.int8); d=np.diff(np.concatenate([[0],z,[0]])); st=np.where(d==1)[0]; en=np.where(d==-1)[0]
    runs=[(s/sr,(t-s)/sr) for s,t in zip(st,en) if t-s>sr*0.05]
    if runs: zr.append((l['file'],runs[:3]))
print('mismatches',mism,'clipped',clip)
print('internal zero runs>50ms',zr)
bad=[e for e in edges if e[3]>300 or e[4]>300]
print('lines with abrupt edges (>300 within 3 samples of start/end):',len(bad))
for b in bad: print(' ',b)
print('peaks dBFS min/max',min(e[5] for e in edges),max(e[5] for e in edges))
