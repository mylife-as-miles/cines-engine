#!/bin/bash
# watch.sh: blocks until something new happens (a piece is finished, or the log of the chain moves) or 9 minutes pass; checks each new piece for black blocks
R=/home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK; T=/tmp/claude-0/-home-user-cines-engine/[id]/tasks
log=${LOG:-$T/b2bdymfue.output}; old=$T/b4wujn5k1.output; seen=$S/year/seen.txt; touch $seen
state() { ls $R/out/gfx3/.parts/v2-04-0[134]/*/*.mp4 $R/out/gfx3/.parts/v2-08-05/*/*.mp4 2>/dev/null | grep -v tmp; wc -l < $log; grep -c "done\|INCOMPLETE\|HELD" $old; }
a=$(state); b=$a; for i in $(seq 1 54); do sleep 10; b=$(state); [ "$a" != "$b" ] && break; done
for f in $(ls $R/out/gfx3/.parts/v2-04-0[134]/*/[0-9]*.mp4 $R/out/gfx3/.parts/v2-08-05/*/[0-9]*.mp4 2>/dev/null | grep -v tmp); do
  k="$f $(stat -c %s $f)"; grep -qxF "$k" $seen && continue
  echo "$(echo $f | sed 's#.*parts/##; s#/.*/# from frame #; s#.mp4##'): $($S/gfxenv/bin/python $S/year/black.py $f)"; echo "$k" >> $seen
done
tail -n 4 $log; for s in v2-04-03 v2-08-05 v2-04-04 v2-04-01; do pgrep -f "gfxenv/bin/python gfx3/render.py $s" >/dev/null && $S/year/prog.sh $s; done
echo "free disk $(df -BM --output=avail $R | tail -1)  load $(cut -d' ' -f1-3 /proc/loadavg)"
