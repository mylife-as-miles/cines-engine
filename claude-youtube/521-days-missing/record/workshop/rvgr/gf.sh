. $WORK/env.sh
$BPY -I scenes/shoot.py -- girl_room wide_dusk,doorway_dawn_packed,console_dawn,window_dawn,cable out/stages/girl_room/color.png --res 1600x900 --spp 24 --noise-threshold 0.03 --deliver 1920x1080 > $WORK/rvgr/gf.log 2>&1
grep "RENDER\|LAYERS\|SHOOT\|Error" $WORK/rvgr/gf.log | tail -40
