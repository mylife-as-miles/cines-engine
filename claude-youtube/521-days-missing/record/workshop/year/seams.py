# seams.py SHOT: does anything jump where two 12-frame pieces meet? compares each border with its neighbours; then builds the sheet from the final's own frames
import cv2,sys,numpy as np
s=sys.argv[1]; pick=[int(x) for x in sys.argv[2].split(',')]; R='/home/user/cines-engine/claude-youtube/521-days-missing/out/gfx3/'
c=cv2.VideoCapture(R+s+'.mp4'); D=[]; M=[]; keep={}; prev=None; n=0
while True:
    ok,f=c.read()
    if not ok: break
    g=cv2.resize(f,(480,270),interpolation=cv2.INTER_AREA).astype(np.float32); M.append(g.mean())
    if prev is not None: D.append(np.abs(g-prev).mean())
    if n in pick: keep[n]=f
    prev=g; n+=1
D=np.array(D); worst=[]
for b in range(12,n,12):
    i=b-1; near=[D[j] for j in (i-2,i-1,i+1,i+2) if 0<=j<len(D)]; worst.append((D[i]/max(np.median(near),1e-3),b,D[i],np.median(near)))
print(s,'borders: change there / change of the neighbours:',' '.join(f"{b}:{r:.2f}" for r,b,_,_ in worst))
d2=np.abs(np.diff(D)); k=np.argsort(-d2)[:4]; print('largest jumps in motion:',[(int(i)+1,round(float(D[i]),1),round(float(D[i+1]),1)) for i in k]); print('smallest change between frames %.2f (frame %d)'%(D.min(),int(D.argmin())+1))
im=[]
for k in pick:
    x=cv2.resize(keep[k],(960,540),interpolation=cv2.INTER_AREA); t=f"{k/24:.2f}"
    cv2.putText(x,t,(14,34),0,.9,(0,0,0),6,cv2.LINE_AA); cv2.putText(x,t,(14,34),0,.9,(255,255,255),2,cv2.LINE_AA); im.append(x)
cv2.imwrite(R+f'sheet_{s}.png',np.vstack([np.hstack(im[i:i+2]) for i in range(0,len(im),2)]))
