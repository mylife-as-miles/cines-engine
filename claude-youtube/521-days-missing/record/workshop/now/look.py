# first, middle and last frame of finished shots side by side: look.py OUT.jpg WIDTH shot shot ...
import sys,cv2,numpy as np
o,w=sys.argv[1],int(sys.argv[2]); rows=[]
for x in sys.argv[3:]:
    c=cv2.VideoCapture(f"out/film/shots/{x}.mp4"); n=int(c.get(7)); im=[]; want=[1,n//2,n-2]; i=0
    while True:
        k,f=c.read()
        if not k: break
        if i in want: im.append(cv2.resize(f,(w,w*9//16),interpolation=cv2.INTER_AREA))
        i+=1
    rows.append(np.hstack(im))
cv2.imwrite(o,np.vstack(rows),[1,92]); print(len(rows),"shots")
