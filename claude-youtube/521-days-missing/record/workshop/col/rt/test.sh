cd /home/user/cines-engine/claude-youtube/521-days-missing
$WORK/gfxenv/bin/python gfx3/render.py v2-06-11 --size 320x180 --sub 1 --out $WORK/col/rt/a.mp4 > $WORK/col/rt/a.log 2>&1 & p=$!
until [ $(ls out/gfx3/.parts/v2-06-11/320x180_*/0*.mp4 2>/dev/null | grep -vc tmp) -ge 2 ]; do sleep 1; done; sleep 2; kill -9 $p; echo "killed with pieces:"; ls out/gfx3/.parts/v2-06-11/*/
$WORK/gfxenv/bin/python gfx3/render.py v2-06-11 --size 320x180 --sub 1 --out $WORK/col/rt/a.mp4 2>&1 | grep -v Fontc
$WORK/gfxenv/bin/python gfx3/render.py v2-06-11 --size 320x180 --sub 1 --from 0 --to 71 --out $WORK/col/rt/b.mp4 2>&1 | grep -v Fontc
$WORK/gfxenv/bin/python -c "
import cv2,numpy as np
a,b=(cv2.VideoCapture('$WORK/col/rt/'+x) for x in ('a.mp4','b.mp4')); q=[]
while True:
    r,x=a.read(); s,y=b.read()
    if not(r and s): break
    q.append(cv2.PSNR(x,y))
print('frames both',len(q),'lowest match dB',round(min(q),1),'at frame',int(np.argmin(q)), 'left over',r,s)"
ls out/gfx3/.parts/v2-06-11 2>/dev/null; echo TESTDONE
