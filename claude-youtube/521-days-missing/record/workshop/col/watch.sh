#!/bin/bash
# watch.sh QUEUE_TASK_ID : one line for every event that needs a look (new pictures of the new shots, finished sets and clips, failures, disk, memory)
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK
T=/tmp/claude-0/-home-user-cines-engine/[id]/tasks/$1.output; N=$S/night_queue.log; n=$(wc -l < $T); k=$(wc -l < $N)
stat_() { ls -l --time-style=+%s out/gfx3/v2-*.mp4 | awk '{print $6,$7}' | sort; }; old=$(stat_)
while true; do
  m=$(wc -l < $T); if [ $m -gt $n ]; then sed -n "$((n+1)),${m}p" $T | grep -E "^SET|^FAIL|^TIME|^AGAIN|^DONE 0?[0-3] |DONE.*lake_town|word|Traceback" | cut -c1-200; n=$m; fi
  m=$(wc -l < $N); if [ $m -gt $k ]; then sed -n "$((k+1)),${m}p" $N | grep -E "FAIL|STOP|GATE|PREP built|ALLDONE|Traceback|SHORT" | cut -c1-200 | sed 's/^/NIGHT: /'; k=$m; fi
  new=$(stat_); comm -13 <(echo "$old") <(echo "$new") | awk '{print "CLIP finished:",$2}'; old=$new
  if ! pgrep -f "[t]ools/room_queue.py run" >/dev/null; then echo "QUEUE: the room line is not running any more"; exit 0; fi
  f=$(df --output=avail -m /home/user | tail -1); if [ $f -lt 1900 ]; then echo "DISK low: $f MB"; sleep 300; fi
  sleep 10
done
