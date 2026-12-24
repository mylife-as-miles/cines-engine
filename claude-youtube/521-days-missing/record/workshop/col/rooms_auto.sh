#!/bin/bash
# rooms_auto.sh: goes on with the room line after the present run has ended, until the line is empty or stop_rooms exists
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK
while pgrep -f "[t]ools/room_queue.py run" >/dev/null; do sleep 5; done
export BPY=$S/bpyenv/bin/python
while [ ! -e $S/col/stop_rooms ]; do
  if ls out/stages/.queue/*.wait >/dev/null 2>&1; then python3 -u tools/room_queue.py run --minutes 95; else sleep 20; fi
done
