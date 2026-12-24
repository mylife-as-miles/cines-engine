#!/bin/bash
# shots_b.sh ID ID ... : a second line beside shots_auto2.sh, for these shots only (they stand in hold_shots, so the first line leaves them alone)
R=/home/user/cines-engine/claude-youtube/521-days-missing; cd $R; S=$WORK; P=$S/gfxenv/bin/python
export NODE_PATH=$(npm root -g) NUMBA_NUM_THREADS=2; echo ${PRI:--6} > /proc/self/autogroup; left=("$@")
while [ ${#left[@]} -gt 0 ] && [ ! -e $S/col/stop_shots_b ]; do
  todo=$($P $S/col/ready.py todo 2>/dev/null | tr , '\n'); id=""
  for x in "${left[@]}"; do echo "$todo" | grep -qxF "$x" && { id=$x; break; }; done
  [ -z "$id" ] && { sleep 20; continue; }
  while [ $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) -lt 4300 ]; do sleep 5; done
  $P $S/col/before_shot.py $id >> $S/col/before_shot.log 2>&1
  out=$($P tools/assemble.py render --cut design/edit/cut_v2.json --only $id --jobs 1 2>&1 | grep -E "FAILED|Error|Traceback| f\)" | cut -c1-300)
  echo "$(date +%H:%M) $id: $out"; n=(); for x in "${left[@]}"; do [ "$x" = "$id" ] || n+=("$x"); done; left=("${n[@]}")
done; echo "$(date +%H:%M) second line ended, left: ${left[*]}"
