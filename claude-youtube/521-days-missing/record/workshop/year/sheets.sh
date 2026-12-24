#!/bin/bash
# sheets.sh SHOT t,t,t,t,t,t : six frames at the shot's own final sampling -> out/gfx3/sheet_SHOT.png
cd $WORK/year/work; S=$WORK
nice -n 10 $S/gfxenv/bin/python gfx3/render.py $1 --still $2 --size 960x540 --sub 4 2>&1 | grep --line-buffered -vi fontconfig | sed -u 's/.*still_//'
f=(); for t in ${2//,/ }; do f+=(out/gfx3/still_$1_$t.png); done; for x in "${f[@]}"; do [ -s $x ] || { echo "missing $x"; exit 1; }; done
$S/gfxenv/bin/python $S/year/sheet.py /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx3/sheet_$1.png 2 "${f[@]}" && rm -f "${f[@]}" && echo "sheet $1 made $(date +%T)"
