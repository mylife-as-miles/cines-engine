#!/bin/bash
# after_b.sh PID ID ID ...: a further line of shots once the line with this process id has ended
S=$WORK; p=$1; shift
while kill -0 $p 2>/dev/null; do sleep 2; done
exec bash $S/col/shots_b.sh "$@"
