#!/bin/bash
# old cameras: does the dev stage build the same things as the one in the repository?
. $WORK/lt2/env.sh
cd $S; rm -f fp_*.json
for t in night dawn; do
  [ $t = night ] && c=porch_night,street_night,street_night_word,window_night,vigil_night || c=${DAWNCAMS:-driveway_dawn_car0,driveway_dawn_car1,drone_dawn}
  TIME=$t $GATE nice -n 10 timeout 600 $BPY $S/fp.py $ROOT/scenes/stages $c $S/fp_old_$t.json 2>&1 | grep "FP\|Error"
  TIME=$t $GATE nice -n 10 timeout 600 $BPY $S/fp.py $S/dev/scenes/stages $c $S/fp_new_$t.json 2>&1 | grep "FP\|Error"
  echo "== $t"; python3 $S/fpd.py fp_old_$t.json fp_new_$t.json
done
echo ALLDONE
