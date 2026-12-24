. $WORK/env.sh
$BPY -I scenes/shoot.py -- relay_void phones_00,phones_01,phone_one_on,phone_one_off,line_1111,line_1110,line_1101 out/stages/relay_void/c1.png --res 960x540 --spp 24 > $WORK/rvgr/v1.log 2>&1
grep "RENDER\|LAYERS\|SHOOT\|Error" $WORK/rvgr/v1.log | tail -40
