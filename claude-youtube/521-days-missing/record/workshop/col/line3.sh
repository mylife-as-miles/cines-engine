#!/bin/bash
S=$WORK
while pgrep -f '[c]ol/shots_auto2.sh' > /dev/null; do sleep 2; done
exec bash $S/col/shots_auto3.sh
