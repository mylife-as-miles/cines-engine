. $WORK/env.sh
for c in phones_00,phones_01 phone_one_on,phone_one_off line_1101,line_1110,line_1111; do
  $BPY -I scenes/shoot.py -- relay_void $c out/stages/relay_void/final.png --res 1920x1080 --spp 96 2>&1 | grep -E --line-buffered "LAYERS|SHOOT|RELAY|RENDER|Error|error:|Trace" | grep -v EGL >> $SP/rvgr/rf.log
done
