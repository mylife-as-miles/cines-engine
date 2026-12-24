#!/bin/bash
# ends.sh STAGE cam,cam,... : each picture's own move from design/edit/moves.json at both ends -> col/ends_<cam>.jpg (left start, right end)
S=$WORK; cd /home/user/cines-engine/claude-youtube/521-days-missing
for c in ${2//,/ }; do
  mv=$(python3 -c "import json,sys;print(json.dumps(json.load(open('design/edit/moves.json'))[sys.argv[1]]))" $1/$c) || continue
  NUMBA_NUM_THREADS=2 timeout 400 $S/gfxenv/bin/python $S/col/dcam.py $1 $c "$mv" 0,1 2>&1 | grep -v Fontc | cut -c1-500
  $S/gfxenv/bin/python - $c <<'P'
import sys,cv2,numpy as np
O="$WORK/col/"; c=sys.argv[1]
cv2.imwrite(O+f"ends_{c}.jpg",np.vstack([cv2.imread(O+f"cam_{c}_{u}.png") for u in (0,1)]),[1,92])
P
  echo "== $1/$c done $(date -u +%H:%M:%S)"
done
