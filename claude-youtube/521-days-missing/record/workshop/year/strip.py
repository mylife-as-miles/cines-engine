import cv2,numpy as np,sys
S='$WORK/year/'
s,a,b,st,cols=sys.argv[1],*map(int,sys.argv[2:6]); c=cv2.VideoCapture(S+f'p_{s}.mp4'); F=[]
while True:
    ok,f=c.read()
    if not ok: break
    F.append(f)
im=[]
for i in range(a,min(b,len(F)),st): x=cv2.resize(F[i],(480,270),interpolation=cv2.INTER_AREA); cv2.putText(x,f"{i}  {i/24:.2f}",(8,24),0,.6,(255,255,255),2); im.append(x)
while len(im)%cols: im.append(np.zeros_like(im[0]))
cv2.imwrite(S+f'strip_{s}.png',np.vstack([np.hstack(im[k:k+cols]) for k in range(0,len(im),cols)])); print(len(F),'frames')
