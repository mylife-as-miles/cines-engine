import cv2, numpy as np, glob, os
R="/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/gfx/r7"
files=sorted(glob.glob(R+"/*.mp4"))
tw,th=400,225; fr=[0.05,0.35,0.65,0.95]
rows=[]
for f in files:
    cap=cv2.VideoCapture(f); n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); row=[]
    for p in fr:
        cap.set(cv2.CAP_PROP_POS_FRAMES,int(p*(n-1))); ok,im=cap.read()
        im=cv2.resize(im,(tw,th)); row.append(im)
    r=np.hstack(row); lab=np.zeros((20,r.shape[1],3),np.uint8)
    cv2.putText(lab,os.path.basename(f)+f" {n}f",(4,15),cv2.FONT_HERSHEY_SIMPLEX,0.5,(255,255,255),1)
    rows.append(np.vstack([lab,r]))
half=(len(rows)+1)//2
cv2.imwrite("r7_a.jpg",np.vstack(rows[:half]),[cv2.IMWRITE_JPEG_QUALITY,80])
cv2.imwrite("r7_b.jpg",np.vstack(rows[half:]),[cv2.IMWRITE_JPEG_QUALITY,80])
