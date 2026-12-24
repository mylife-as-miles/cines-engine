#!/bin/bash
# proof.sh SHOT  -> year/p_SHOT.mp4 (640x360, 3 moments) and the strips
cd $WORK/year/work; S=$WORK
nice -n 10 $S/gfxenv/bin/python gfx3/render.py $1 --size 640x360 --sub 3 --out $S/year/p_$1.mp4 2>&1 | grep -vi fontconfig | tail -1
$S/gfxenv/bin/python - $S/year/p_$1.mp4 <<'P'
import cv2,sys,numpy as np
c=cv2.VideoCapture(sys.argv[1]); F=[]
while True:
    ok,f=c.read()
    if not ok: break
    F.append(f)
d=[float(np.abs(cv2.GaussianBlur(a,(0,0),3).astype(int)-cv2.GaussianBlur(b,(0,0),3)).mean()) for a,b in zip(F[:-1],F[1:])]; m=[float(f.mean()) for f in F]
print(len(F),"frames; change per frame:"," ".join(f"{x:.1f}" for x in d)); j=[abs(m[i]-(m[i-1]+m[i+1])/2) for i in range(1,len(m)-1)]; print("largest one-frame brightness blip %.2f at frame %d"%(max(j),1+int(np.argmax(j))))
P
