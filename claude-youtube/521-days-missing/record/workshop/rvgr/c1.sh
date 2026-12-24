. $WORK/env.sh
$BPY -I scenes/shoot.py -- girl_room wide_dusk,doorway_dawn_packed,window_dawn,console_dawn,cable out/stages/girl_room/c1.png --res 960x540 --spp 24 > $WORK/rvgr/c1.log 2>&1
grep "RENDER\|LAYERS\|SHOOT\|Error" $WORK/rvgr/c1.log | tail -40
