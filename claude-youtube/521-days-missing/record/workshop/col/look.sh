#!/bin/bash
# look.sh STAGE CAM 'MOVE' "x,y,size x,y,size ..." : both ends and the middle, cut out at the given places, 780 px each
S=$WORK
NUMBA_NUM_THREADS=2 timeout 110 $S/gfxenv/bin/python $S/col/dcam.py $1 $2 "$3" 0,0.5,1 2>&1 | grep -v Fontc | cut -c1-700
$S/gfxenv/bin/python - $2 $4 <<'P'
import sys, cv2, numpy as np
S="$WORK/col/"
im=[cv2.imread(S+f"cam_{sys.argv[1]}_{u}.png") for u in ("0","0.5","1")]; rows=[]
for q in sys.argv[2:]:
    x,y,n=(int(v) for v in q.split(","))
    rows.append(np.hstack([cv2.resize(i[y:y+n,x:x+n],(780,780),interpolation=cv2.INTER_CUBIC) for i in im]))
cv2.imwrite(S+"crop.jpg",np.vstack(rows),[1,93])
P
