#!/bin/bash
# shots_auto.sh: every film shot whose pictures are all final is rendered at full size as soon as it can be; up-to-date shots are left alone
R=/home/user/cines-engine/claude-youtube/521-days-missing; cd $R; S=$WORK; P=$S/gfxenv/bin/python
export NODE_PATH=$(npm root -g) NUMBA_NUM_THREADS=2; echo ${PRI:--15} > /proc/self/autogroup; bad="none"; hold=$S/col/hold_shots
while pgrep -f "[c]ol/shots_line.sh" >/dev/null; do sleep 5; done
while [ ! -e $S/col/stop_shots3 ]; do
  [ "$(df --output=avail -m /home/user | tail -1)" -ge 1000 ] || { echo "STOP: little disk"; exit 3; }
  new=$(find out/stages out/gfx3 out/film/clips design/edit/moves.json design/edit/tones.json design/edit/overrides_v2.json design/shotplan_v2.json -maxdepth 2 \( -name 'color_*.png' -o -name '*.depth.npz' -o -name 'v2-*.mp4' -o -name '*.json' \) ! -name '*_graded.png' -newer design/edit/EDL_v2.json ! -newermt "-40 seconds" 2>/dev/null | grep -v "/.parts/" | head -1)
  if [ -n "$new" ]; then
    $P tools/make_cut.py --plan design/shotplan_v2.json --overrides design/edit/overrides_v2.json --out design/edit/cut_v2.json --slates > $S/col/auto_cut.log 2>&1 && $P tools/assemble.py time --cut design/edit/cut_v2.json >> $S/col/auto_cut.log 2>&1 || { echo "CUT FAILED, see auto_cut.log"; sleep 120; }
  fi
  id=$($P $S/col/ready.py todo 2>/dev/null | tr , '\n' | grep -vxF "$bad" | grep -vxFf <(cat $hold 2>/dev/null; echo none) | grep "^v2-" | head -1)
  [ -z "$id" ] && { sleep 25; continue; }
  $P $S/col/before_shot.py $id >> $S/col/before_shot.log 2>&1
  out=$($P tools/assemble.py render --cut design/edit/cut_v2.json --only $id --jobs 1 2>&1 | grep -E "FAILED|Error|Traceback| f\)" | cut -c1-300)
  echo "$(date +%H:%M) $id: $out"; echo "$out" | grep -qE "FAILED|Error|Traceback" && bad="$bad"$'\n'"$id"
done
