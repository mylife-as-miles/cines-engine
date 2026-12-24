cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK; Z=${1:-640x360}
($S/gfxenv/bin/python gfx3/render.py v2-05-03 --size $Z --sub 4 --still 0.35,0.75 2>&1 | grep -v "Fontc\|still_") & ($S/gfxenv/bin/python gfx3/render.py v2-05-04 --size $Z --sub 4 --still 0.45,1.7 2>&1 | grep -v "Fontc\|still_") & wait
$S/gfxenv/bin/python - <<'P'
import cv2,numpy as np
R="/home/user/cines-engine/claude-youtube/521-days-missing/out/gfx3/still_"
I=[cv2.imread(R+n+".png") for n in ["v2-05-03_"+t for t in ("0.35","0.75")]+["v2-05-04_"+t for t in ("0.45","1.7")]]
I=[cv2.resize(i,(640,360),interpolation=cv2.INTER_AREA) for i in I]
for i in I: y=cv2.cvtColor(i,6); print(round(float(y.mean())),int(np.percentile(y,90)),int(np.percentile(y,99)),end=" | ")
I+= [I[0]*0]*((3-len(I)%3)%3); cv2.imwrite("$WORK/col/ph.jpg",np.vstack([np.hstack(I[i:i+3]) for i in range(0,len(I),3)]),[1,93])
P
