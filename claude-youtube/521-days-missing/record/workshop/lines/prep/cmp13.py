import cv2,numpy as np
S='$WORK/lines/'
A,B=cv2.VideoCapture(S+'v2-05-13_before.mp4'),cv2.VideoCapture(S+'join13/joined.mp4'); n=0; same=[]; out=[]
while 1:
    a,x=A.read(); b,y=B.read()
    if not (a and b): print('frames',n,'both ended together' if a==b else 'NOT the same length'); break
    d=np.abs(x.astype(int)-y).max(-1); 
    if d.max()==0: same.append(n)
    else: ys,xs=np.nonzero(d>12); out.append((n,round(float(d.mean()),3),len(xs),(int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())) if len(xs) else None))
    n+=1
print('pixel for pixel the same:',same); print('changed (frame, mean, pixels off by more than 12, box):'); [print(' ',q) for q in out]
