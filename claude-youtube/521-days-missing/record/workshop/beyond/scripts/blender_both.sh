#!/bin/sh
# Runs inside one render-lock acquisition: animation GLB import check (no render);
# then, only if the hair re-export is finished, its import check + the one remaining preview render.
P=$WORK/bpyenv/bin/python
S=$WORK/beyond
nice -n 10 $P -I $S/scripts/blender_check.py $S/out/test-hoodie-animation.glb > $S/out/blender-animation.log 2>&1
if [ -f $S/out/hair-ready ]; then
  nice -n 10 $P -I $S/scripts/blender_check.py $S/out/test-teen-hair-rigged.glb $S/out/test-teen-hair-preview.png > $S/out/blender-hair.log 2>&1
  echo HAIR_DONE
else
  echo HAIR_NOT_READY
fi
