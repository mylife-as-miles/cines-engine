import cv2, numpy as np, sys, glob, os
root="/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/graded"
files=sorted(glob.glob(root+"/*/*.jpg"))
tw,th=480,270; cols=6
chunks=[files[i:i+36] for i in range(0,len(files),36)]
for ci,ch in enumerate(chunks):
    rows=(len(ch)+cols-1)//cols
    sheet=np.zeros((rows*(th+22),cols*tw,3),np.uint8)
    for k,f in enumerate(ch):
        im=cv2.imread(f); im=cv2.resize(im,(tw,th),interpolation=cv2.INTER_AREA)
        r,c=divmod(k,cols); y=r*(th+22); x=c*tw
        sheet[y:y+th,x:x+tw]=im
        cv2.putText(sheet,os.path.relpath(f,root)[:-4],(x+4,y+th+16),cv2.FONT_HERSHEY_SIMPLEX,0.5,(255,255,255),1)
    cv2.imwrite(f"plates_{ci}.jpg",sheet,[cv2.IMWRITE_JPEG_QUALITY,85])
print(len(files))
