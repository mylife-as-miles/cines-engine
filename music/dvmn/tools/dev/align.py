import numpy as np, librosa, sys
y,sr=librosa.load('/home/user/cines-engine/music/dvmn/out/dvmn.wav',sr=22050,mono=True)
p,_=librosa.load('dvmn_preview.wav',sr=22050,mono=True)
hop=2205
C=librosa.feature.chroma_cqt(y=y,sr=sr,hop_length=hop); Q=librosa.feature.chroma_cqt(y=p,sr=sr,hop_length=hop)
C=C/(np.linalg.norm(C,axis=0)+1e-9); Q=Q/(np.linalg.norm(Q,axis=0)+1e-9)
n=Q.shape[1]; best=[]
for sh in range(-3,4):   # also allow transposition
    Qs=np.roll(Q,sh,axis=0)
    sc=[np.mean(np.sum(C[:,i:i+n]*Qs,axis=0)) for i in range(C.shape[1]-n)]
    i=int(np.argmax(sc)); best.append((sc[i],sh,i*hop/sr))
for b in sorted(best)[::-1][:4]: print('score %.3f shift %+d at %.1f s'%b)
# preview's own key profile
prof=Q.mean(1); names='C C# D D# E F F# G G# A A# B'.split()
print('preview chroma:',' '.join(f'{names[k]}:{prof[k]:.2f}' for k in np.argsort(prof)[::-1][:7]))
prof=C.mean(1); print('render chroma :',' '.join(f'{names[k]}:{prof[k]:.2f}' for k in np.argsort(prof)[::-1][:7]))
