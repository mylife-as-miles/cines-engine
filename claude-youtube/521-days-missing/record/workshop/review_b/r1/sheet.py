"""sheet.py OUT.jpg COLS W  id_frame[@x,y,w,h] ... : puts pulled frames (or crops of them, in full-size pixels) into a grid, each W px wide"""
import sys, cv2, numpy as np
D="$WORK/review_b/r1/"
out,c,W=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); T=[]
for a in sys.argv[4:]:
    p,_,r=a.partition("@"); im=cv2.imread(D+"f/"+p+".jpg")
    if im is None: print("missing",p); im=np.zeros((1080,1920,3),np.uint8)
    if r:
        x,y,w,h=[int(v) for v in r.split(",")]; im=im[y:y+h,x:x+w]
    H=round(im.shape[0]*W/im.shape[1]); im=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA if W<im.shape[1] else cv2.INTER_CUBIC)
    cv2.putText(im,p,(6,H-8),0,.5,(0,0,0),3,cv2.LINE_AA); cv2.putText(im,p,(6,H-8),0,.5,(255,255,255),1,cv2.LINE_AA); T.append(im)
R=[]
for i in range(0,len(T),c):
    row=T[i:i+c]; H=max(t.shape[0] for t in row); row=[np.pad(t,((0,H-t.shape[0]),(0,4),(0,0))) for t in row]
    row=np.concatenate(row,1); R.append(row)
M=max(r.shape[1] for r in R); R=[np.pad(r,((0,4),(0,M-r.shape[1]),(0,0))) for r in R]
cv2.imwrite(D+out,np.concatenate(R,0),[1,92]); print(out,np.concatenate(R,0).shape)
