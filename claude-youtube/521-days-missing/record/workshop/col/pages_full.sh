# the article pages at full size, after the night maps and the flight
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK
while [ ! -f out/gfx3/v2-08-01.mp4 ] && ! grep -q "QUEUE END" $S/col/flight_full.log 2>/dev/null; do sleep 20; done
bash $S/col/queue.sh v2-06-05:6 v2-06-06:6 v2-09-05:6
