#!/bin/bash
# watch2.sh: one line for every event of the room line and the shot line that needs a look
S=$WORK; T=/tmp/claude-0/-home-user-cines-engine/[id]/tasks
tail -n 0 -q -F $T/b9clynrgj.output $S/col/rooms_auto.log $S/col/shots_auto.log $S/col/maps_full.log $S/col/flight_full.log 2>/dev/null | grep --line-buffered -E "^DONE|^FAIL|^TIME|^AGAIN|STOP|FAILED|Traceback|Error|QUEUE END" | cut -c1-170
