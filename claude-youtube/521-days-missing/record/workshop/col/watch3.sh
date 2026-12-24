#!/bin/bash
# watch3.sh: one line for every event of the lines that needs a look (every stage of the pipe writes line by line)
S=$WORK
tail -n 0 -q -F $S/col/rooms_auto.log $S/col/shots_auto.log $S/col/maps_full.log $S/col/flight_full.log $S/col/pages_full.log $S/win/both.log 2>/dev/null | grep --line-buffered -E "^DONE|^FAIL|^TIME|^AGAIN|STOP|FAILED|Traceback|Error|QUEUE END|f\) [0-9.]+ s|CUT FAILED| DONE: |INCOMPLETE|HELD|stopped before the end|BOTH ENDED" | grep --line-buffered -v "Error opening output" | stdbuf -oL cut -c1-150
