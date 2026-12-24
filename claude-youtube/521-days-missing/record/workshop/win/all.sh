cd /home/user/cines-engine/claude-youtube/521-days-missing
run() { date +%T; bash $WORK/gate.sh $WORK/bpyenv/bin/python -I scenes/stages/window_tiles.py -- "$@" 2>&1 | grep "WINDOW\|Error\|error\|Traceback\|line "; }
run 4-6 --size 768 --spp 12; run 28 --size 1024 --spp 16; run 0,12-15 --size 448 --spp 12; run 7-9 --size 768 --spp 12; run 16-21 --size 448 --spp 12; run 10,11 --size 768 --spp 12; run 22-27 --size 448 --spp 12
date +%T
