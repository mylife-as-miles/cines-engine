import json, subprocess, cv2, numpy as np, sys, os
S="$WORK"
E=json.load(open("design/edit/EDL_v2.json")); sh={s["id"]:s for s in E["shots"]}
ids=sys.argv[2].split(","); W=int(sys.argv[3]) if len(sys.argv)>3 else 620; cols=int(sys.argv[4]) if len(sys.argv)>4 else 4
H=W*9//16; ims=[]
for i in ids:
    k,_,pos=i.partition(":"); f=f"out/film/shots/{k}.mp4"
    n=sh[k]["frames"] if k in sh else 48; pos=float(pos) if pos else .5
    c=cv2.VideoCapture(f); c.set(cv2.CAP_PROP_POS_FRAMES,int(n*pos)); ok,im=c.read()
    if not ok: im=np.zeros((1080,1920,3),np.uint8)
    im=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA); cv2.putText(im,f"{k[3:]} {sh[k]['start']:.1f}",(8,18),0,.5,(255,255,255),1,cv2.LINE_AA); ims.append(im)
while len(ims)%cols: ims.append(np.zeros((H,W,3),np.uint8))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(ims[i:i+cols]) for i in range(0,len(ims),cols)]),[1,86])
