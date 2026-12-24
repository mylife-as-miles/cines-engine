#!/bin/bash
S=$WORK
while pgrep -f "[c]ol/shots_auto.sh" > /dev/null; do sleep 3; done; rm -f $S/col/stop_shots; exec bash $S/col/shots_auto2.sh
