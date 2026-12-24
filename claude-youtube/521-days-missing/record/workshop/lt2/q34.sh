. $WORK/lt2/env.sh
$GATE $BPY -I $S/qtest.py drone_only $S/q5.png 48 > $S/q5.log 2>&1
$GATE $BPY -I $S/qtest.py drone_only_dark $S/q6.png 48 > $S/q6.log 2>&1
