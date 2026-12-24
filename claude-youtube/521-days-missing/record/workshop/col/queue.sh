# queue.sh SHOT:SUB ...   full-size shots one after another; run the same line again and it goes on where it stopped
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK
for a in "$@"; do s=${a%%:*}; n=${a##*:}; [ -f out/gfx3/.done_$s ] && [ out/gfx3/.done_$s -nt gfx3/shots_map.py ] && [ -f out/gfx3/$s.mp4 ] && { echo "$s already done"; continue; }
  $S/gfxenv/bin/python gfx3/render.py $s --sub $n --out out/gfx3/.part_$s.mp4 2>&1 | grep -v Fontc && [ -f out/gfx3/.part_$s.mp4 ] && mv out/gfx3/.part_$s.mp4 out/gfx3/$s.mp4 && touch out/gfx3/.done_$s && echo "DONE $s $(date +%H:%M)"; done; echo QUEUE END
