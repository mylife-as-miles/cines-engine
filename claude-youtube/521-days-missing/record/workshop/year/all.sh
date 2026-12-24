#!/bin/bash
# all.sh: the four year shots at full size, one at a time: 04-03, then 08-05, 04-04, 04-01. Stopped? Run the same line again: finished shots
# and finished pieces are kept. My changes to 08-05 and 04-04 go into the project only when 04-03 is finished.
R=/home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK; W=$S/year/work; P=$S/gfxenv/bin/python; o=$R/out/gfx3; cd $R
say() { echo "$(date +%T)  $*"; }
frames() { ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 $1 2>/dev/null | tr -d ,; }
want() { $P -c "import json;print({s['id']:s['frames'] for s in json.load(open('design/edit/EDL_v2.json'))['shots']}['$1'])"; }
ready() { [ -s $o/$1.mp4 ] && [ $o/$1.mp4 -nt $S/year/began ] && [ "$(frames $o/$1.mp4)" = "$(want $1)" ]; }
[ -e $S/year/began ] || touch -d '2026-12-22 10:20' $S/year/began
say "waiting for any year render that is already running"
while pgrep -f "year/final\.sh|gfxenv/bin/python gfx3/render\.py v2-(04-0[134]|08-05)" >/dev/null; do sleep 10; done
for s in v2-04-03 v2-08-05 v2-04-04 v2-04-01; do
  if ready $s; then say "$s is already finished"; continue; fi
  md5sum -c --quiet $S/year/frozen3.md5 >/dev/null 2>&1 || { say "STOPPED: the year files or gl.py are not the ones I tested"; md5sum -c $S/year/frozen3.md5 2>/dev/null | grep FAILED; exit 3; }
  [ $(df --output=avail -k $R | tail -1) -lt 2097152 ] && { say "STOPPED: less than 2 GB of disk free"; exit 2; }
  case $s in v2-08-05) c=0.75,2.33,2.42,2.54,2.67,4.55;; v2-04-04) c=0.83,0.92,1.04,2.0;; *) c=;; esac      # the changed moments, small, for my eyes, before the long render
  if [ -n "$c" ] && [ ! -s $S/year/check_$s.png ]; then
    nice -n 5 $P gfx3/render.py $s --still $c --size 960x540 --sub 4 2>&1 | grep -vi "fontconfig\|^ready" | sed 's/.*still_//'; f=(); for t in ${c//,/ }; do f+=($o/still_${s}_$t.png); done
    $P $S/year/sheet.py $S/year/check_$s.png 2 "${f[@]}" && rm -f "${f[@]}" && say "check picture of $s made"
  fi
  say "$s starts"; $S/year/final.sh $s; r=$?
  if ! ready $s; then [ -s $o/.part_$s.mp4 ] && say "$s is held for a look, going on" || { say "STOPPED at $s (code $r)"; exit 1; }; fi
done; say "ALL FOUR DONE"
