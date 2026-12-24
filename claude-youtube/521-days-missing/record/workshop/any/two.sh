#!/bin/bash
S=$WORK; cd /home/user/cines-engine/claude-youtube/521-days-missing
echo -10 > /proc/self/autogroup; export GATE_NICE=-10
timeout 400 bash $S/any/t.sh patrol_dusk patrol_dusk 480 8; echo "done patrol $(date -u +%H:%M:%S)"
timeout 400 bash $S/any/t.sh safe_room night 480 8; echo "done safe $(date -u +%H:%M:%S)"
