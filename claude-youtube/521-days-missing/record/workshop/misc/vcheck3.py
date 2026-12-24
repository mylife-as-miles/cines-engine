import json, wave, numpy as np
root='/home/user/cines-engine/claude-youtube/521-days-missing/audio/vo/'
L=json.load(open(root+'scratch/lines.json')); T=json.load(open(root+'timing_scratch.json'))
def rd(p):
    w=wave.open(p); return np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(np.int32)
N=rd(root+'scratch/narration.wav'); sr=24000
pos=0; worst=0; nf=0; diffs=[]
for l,e in zip(L,T):
    a=rd(root+'scratch/'+l['file'])
    found=None
    for o in range(-40,41):
        s=pos+o
        if s>=0 and np.array_equal(N[s:s+len(a)],a): found=s;break
    if found is None:
        seg=N[pos:pos+len(a)]; 
        d=np.abs(seg-a[:len(seg)]).max() if len(seg) else -1
        print('NOT FOUND exact',l['file'],'maxdiff at pos',d, 'corr?'); nf+=1; found=pos
    worst=max(worst,abs(found-pos)); diffs.append((l['file'],found/sr-e['t0']))
    pause=N[found+len(a):found+len(a)+int(round(0.45*sr))]
    pos=found+len(a)+int(round(0.45*sr))
print('not found',nf,'worst offset samples',worst,'end pos',pos,len(N))
print('t0 err max s',max(abs(d) for _,d in diffs))
print('nonzero in narration gaps: unique small values', np.unique(N[np.abs(N)<3],return_counts=True))
