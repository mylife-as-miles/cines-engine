. $WORK/lt2/env.sh
rm -f $S/dk_*.log $S/fpc?.json
TIME=dawn $GATE $BPY -I $S/names.py drone_dawn,drone_only,drone_only_dark > $S/dk_1.log 2>&1
TIME=dawn CAR=0 $GATE $BPY -I $S/fp.py $S/dev/scenes/stages driveway_dawn_car0 $S/fpc0.json > $S/dk_2.log 2>&1
TIME=dawn CAR=1 $GATE $BPY -I $S/fp.py $S/dev/scenes/stages driveway_dawn_car1 $S/fpc1.json > $S/dk_3.log 2>&1
TIME=dawn CAR=1 $GATE $BPY -I $S/fp.py $ROOT/scenes/stages driveway_dawn $S/fpc2.json > $S/dk_4.log 2>&1
echo ALLDONE > $S/dk_5.log
