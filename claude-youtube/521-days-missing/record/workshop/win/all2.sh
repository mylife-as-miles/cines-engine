cd /home/user/cines-engine/claude-youtube/521-days-missing
run() { date +%T; bash $WORK/gate.sh $WORK/bpyenv/bin/python -I scenes/stages/window_tiles.py -- "$@" 2>&1 | grep "WINDOW\|Error\|error\|Traceback\|line "; }
run 12-16 --size 384 --spp 8; run 9,8,10 --size 512 --spp 8; run 17-20 --size 384 --spp 8; run 7,11 --size 512 --spp 8
date +%T
