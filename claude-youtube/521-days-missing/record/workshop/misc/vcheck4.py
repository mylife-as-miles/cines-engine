import json, wave, numpy as np
root='/home/user/cines-engine/claude-youtube/521-days-missing/audio/vo/'
w=wave.open(root+'scratch/narration.wav'); N=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(np.int32); sr=24000
z=(N==0).astype(np.int8); d=np.diff(np.concatenate([[0],z,[0]])); st=np.where(d==1)[0]; en=np.where(d==-1)[0]
r=(en-st)/sr; print('digital-zero runs >=0.1s:',int((r>=0.1).sum()),'total s',round(r[r>=0.1].sum(),2),'max',r.max())
# quiet runs below -70 dBFS in 10ms windows
win=240; n=len(N)//win; e=np.sqrt((N[:n*win].reshape(n,win).astype(float)**2).mean(1))/32768
db=20*np.log10(e+1e-12)
q=db<-70; dq=np.diff(np.concatenate([[0],q.astype(np.int8),[0]])); s2=np.where(dq==1)[0]; e2=np.where(dq==-1)[0]
L=(e2-s2)*0.01; print('runs below -70dBFS >=0.3s:',int((L>=0.3).sum()),'longest',L.max())
# line file edges: leading/trailing silence and level of first/last 10ms
Ls=json.load(open(root+'scratch/lines.json'))
lead=[];trail=[]
for l in Ls:
    w=wave.open(root+'scratch/'+l['file']); a=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(float)/32768
    m=len(a)//240; ee=20*np.log10(np.sqrt((a[:m*240].reshape(m,240)**2).mean(1))+1e-12)
    i=np.argmax(ee>-40); j=len(ee)-1-np.argmax(ee[::-1]>-40)
    lead.append((round(i*0.01,2),l['file'])); trail.append((round((m-1-j)*0.01,2),l['file']))
    if ee[0]>-45 or ee[-1]>-45: print('edge level high',l['file'],round(ee[0],1),round(ee[-1],1))
print('lead min/max',min(lead),max(lead)); print('trail min/max',min(trail),max(trail))
