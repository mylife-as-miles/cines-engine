#!/bin/bash
# try.sh <layers> <name> <frames>
cd /home/user/cines-engine/claude-youtube/521-days-missing
$WORK/gfxenv/bin/python tools/title_valley.py --layers $WORK/title/valley/$1.npz --stills $3 $WORK/title/valley/$2 --jobs 3 > $WORK/title/valley/$2.log 2>&1 || tail -5 $WORK/title/valley/$2.log
fs=""; for f in $(echo $3 | tr , ' '); do fs="$fs $WORK/title/valley/$2/f$(printf %03d $f).png"; done
$WORK/gfxenv/bin/python $WORK/title/valley/sheet.py $WORK/title/valley/$2.png 2 960 $fs
$WORK/gfxenv/bin/python - $fs <<PY
import sys, cv2, numpy as np
for p in sys.argv[1:]:
    b = cv2.imread(p)[..., ::-1].astype(float)
    r = lambda y0, y1, x0, x1: tuple(b[y0:y1, x0:x1].mean((0, 1)).round().astype(int))
    print(p[-8:-4], "top", r(20, 60, 200, 800), "words", r(180, 290, 255, 1665), "gap", r(415, 435, 940, 970), "mount", r(450, 500, 500, 800), "town", r(700, 1080, 0, 1920), "luma", (b @ np.array([.2126, .7152, .0722])).mean().round(1))
PY
