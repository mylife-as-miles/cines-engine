import cv2,sys,numpy as np
# sheet.py OUT clip [clip...] : six even frames a clip, one clip a row pair, 640 wide
out,*clips=sys.argv[1:]; rows=[]
for c in clips:
    v=cv2.VideoCapture(c); n=int(v.get(7)); fr=[]
    for k in [int(round(i*(n-1)/5)) for i in range(6)]:
        v.set(1,k); ok,f=v.read(); fr.append(cv2.resize(f,(640,360),interpolation=cv2.INTER_AREA) if ok else np.zeros((360,640,3),np.uint8))
    print(c,n,v.get(5),int(v.get(3)),int(v.get(4)))
    rows+=[np.hstack(fr[:3]),np.hstack(fr[3:])]
cv2.imwrite(out,np.vstack(rows),[1,92])
