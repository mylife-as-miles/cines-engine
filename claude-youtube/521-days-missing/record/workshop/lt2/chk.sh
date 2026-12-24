. $WORK/lt2/env.sh
rm -f $S/chk_*.log $S/fpa.json $S/fpb.json
$GATE $BPY -I $S/names.py drone_dawn,drone_only,drone_only_dark,drone > $S/chk_1.log 2>&1
CAR=0 $GATE $BPY -I $S/names.py driveway_dawn_car1 > $S/chk_2.log 2>&1
CAR=1 $GATE $BPY -I $S/names.py driveway_dawn_car0 > $S/chk_3.log 2>&1
TIME=night $GATE $BPY -I $S/fp.py $ROOT/scenes/stages porch_night,street_night,street_night_word,window_night,vigil_night $S/fpa.json > $S/chk_4.log 2>&1
TIME=night $GATE $BPY -I $S/fp.py $S/dev/scenes/stages porch_night,street_night,street_night_word,window_night,vigil_night $S/fpb.json > $S/chk_5.log 2>&1
echo ALLDONE > $S/chk_6.log
