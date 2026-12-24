#!/bin/bash
# third.sh: when her night room and its depth are there, a third line films 04-06 and 03-09 beside the other two
S=$WORK; Q=/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/.queue
while [ -e $Q/03_1797967628584250_girl_room_depth.wait ] || [ -e $Q/03_1797967628584250_girl_room_depth.run ]; do sleep 8; done
PRI=-6 exec bash $S/col/shots_b.sh v2-04-06 v2-03-09 >> $S/col/shots_auto.log 2>&1
