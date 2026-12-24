#!/bin/bash
# when the first line of shots is done, the extra line stops: the last step renders what is left, three at a time
S=$WORK
until grep -q "SHOTS END" $S/now/shots.log; do sleep 0.5; done
p=$(pgrep -f "[n]ow/shots2.sh" | head -1); [ -n "$p" ] && kill -- -$(ps -o pgid= $p | tr -d ' ') && echo "extra line stopped $(date +%T)"
