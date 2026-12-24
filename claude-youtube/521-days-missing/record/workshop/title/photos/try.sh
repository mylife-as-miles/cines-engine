#!/bin/bash
# try.sh <what> <layers> <frames>  -> t/<what>_try_NNN.png and t/<what>_try.png (side by side, half size)
S=$WORK
cd /home/user/cines-engine/claude-youtube/521-days-missing; echo -8 > /proc/self/autogroup 2>/dev/null
rm -f $S/title/photos/t/$1_try*.png
NUMBA_NUM_THREADS=3 $S/gfxenv/bin/python tools/photo_clips.py $1 $S/title/photos/t/$1_try.mp4 --layers $2 --news $S/footage/in2/d.mp4 --only $3 ${@:4} 2>&1 | tail -4
$S/gfxenv/bin/python -I - $1 <<'P'
import sys,glob,cv2,numpy as np
d="$WORK/title/photos/t/"
f=sorted(glob.glob(d+sys.argv[1]+"_try_*.png")); a=[cv2.resize(cv2.imread(x),(960,540),interpolation=cv2.INTER_AREA) for x in f]
if len(a)%2: a.append(a[0]*0)
if a: cv2.imwrite(d+sys.argv[1]+"_try.png",np.vstack([np.hstack(a[i:i+2]) for i in range(0,len(a),2)]))
P
