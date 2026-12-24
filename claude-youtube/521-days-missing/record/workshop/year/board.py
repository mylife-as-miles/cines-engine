# board.py SHOT "cell:time,..." "frame,frame,..." : approval board. Top: final-sampling stills already made (cells of the last sheet). Below: frames of the small motion proof.
import cv2,numpy as np,sys
S='$WORK/year/'; O='/home/user/cines-engine/claude-youtube/521-days-missing/out/gfx3/'
s=sys.argv[1]; A=cv2.imread(S+f'{s}.png'); cols=A.shape[1]//960
def tag(x,t,k):
    x=x.copy(); cv2.putText(x,t,(12,int(34*k)),cv2.FONT_HERSHEY_SIMPLEX,.9*k,(0,0,0),int(5*k)+1,cv2.LINE_AA); cv2.putText(x,t,(12,int(34*k)),cv2.FONT_HERSHEY_SIMPLEX,.9*k,(255,255,255),max(1,int(2*k)),cv2.LINE_AA); return x
top=[]
for c in sys.argv[2].split(','): i,t=c.split(':'); i=int(i); y,x=i//cols*540,i%cols*960; top.append(tag(A[y:y+540,x:x+960],t+' s',1.))
rows=[np.hstack(top[i:i+2]) for i in range(0,len(top),2)]
c=cv2.VideoCapture(S+f'p_{s}.mp4'); F=[]
while True:
    ok,f=c.read()
    if not ok: break
    F.append(f)
im=[tag(cv2.resize(F[int(n)],(480,270),interpolation=cv2.INTER_AREA),f"{int(n)/24:.2f} proof",.6) for n in sys.argv[3].split(',')]
rows+=[np.hstack(im[i:i+4]) for i in range(0,len(im),4)]; B=np.vstack(rows); cv2.imwrite(O+f'sheet_{s}.png',B); print(O+f'sheet_{s}.png',B.shape[1::-1])
