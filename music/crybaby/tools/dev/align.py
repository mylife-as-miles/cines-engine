import sys, numpy as np, librosa, soundfile as sf
sys.path.insert(0,'/home/user/cines-engine/music/crybaby/tools')
import score
NS=score.notes()
HOP=0.1
y,sr=librosa.load('preview.wav',sr=22050,mono=True)
C=librosa.feature.chroma_cqt(y=y,sr=sr,hop_length=int(sr*HOP),bins_per_octave=36)
C=C/(np.linalg.norm(C,axis=0,keepdims=True)+1e-9)
print('preview frames',C.shape)
def roll(bpm,n):
    spb=60/bpm; X=np.zeros((12,n))
    for e in NS:
        t0=e['beat']*spb; f0=int(t0/HOP)
        if f0>=n: continue
        L=int((e['beats']*spb+0.6)/HOP)+1
        w=0.6 if e['hand']=='L' else 1.0
        for k in range(L):
            if f0+k<n: X[e['midi']%12,f0+k]+=w*np.exp(-k*HOP/1.5)
    return X/(np.linalg.norm(X,axis=0,keepdims=True)+1e-9)
best=[]
for bpm in np.arange(68,76.01,0.5):
    X=roll(bpm,int(260/HOP))
    m=C.shape[1]
    sc=[(np.mean(np.sum(X[:,o:o+m]*C,axis=0)),o*HOP) for o in range(0,X.shape[1]-m)]
    s,o=max(sc); best.append((s,bpm,o))
best.sort(reverse=True)
for s,b,o in best[:6]: print(f'bpm {b:.1f} offset {o:.1f}s score {s:.3f}  bar {o/(240/b)+1:.2f}')
# also show score profile for the best bpm
s,b,o=best[0]; X=roll(b,int(260/HOP)); m=C.shape[1]
sc=np.array([np.mean(np.sum(X[:,k:k+m]*C,axis=0)) for k in range(0,X.shape[1]-m)])
print('median score',np.median(sc).round(3),'p95',np.percentile(sc,95).round(3))
top=np.argsort(sc)[::-1]
seen=[]
for k in top:
    if all(abs(k-j)>50 for j in seen): seen.append(k)
    if len(seen)==6: break
print('peaks', [(round(k*HOP,1), round(sc[k],3)) for k in seen])
