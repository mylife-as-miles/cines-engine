#!/bin/bash
# dep.sh STAGE cam,cam   depth of finished pictures (waits for a free test place)
S=$WORK; cd /home/user/cines-engine/claude-youtube/521-days-missing
bash $S/gate.sh $S/bpyenv/bin/python -I scenes/depth.py -- "$1" "$2" 2>&1 | grep -E "DEPTH|Error|error|Traceback" 
