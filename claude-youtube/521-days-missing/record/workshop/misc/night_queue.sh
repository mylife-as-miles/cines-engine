#!/bin/bash
# The rest of my graphics queue, one render at a time, never pausing one:
#   04-08 (already rendering, started by page_finals3.sh) to its name, then 09-01 and 06-05;
#   in the gap: the night prep (every frame of 09-02 .. 09-05 measured at 480x270, the exposure and curve built, nine stills),
#   a gate (go/night, or 30 min unless go/hold), the night shots installed in gfx3 and rendered; 06-06 v4 last.
# Finals as finals1.sh does: .part_ name first, nice -n 5, frame count checked, then renamed; a render that stops short is run
# again (render.py resumes after its last whole piece). Each finished shot gets its gfx3/events file at once and a DONE line here
# with its frame stats. Stops if the disk drops under 2.2 GB.
R=/home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK
P=$S/gfxenv/bin/python; cd $R
frames(){ ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$1" 2>/dev/null; }
want(){ $P -c "import json;print({s['id']:s for s in json.load(open('design/edit/EDL_v2.json'))['shots']}['$1']['frames'])"; }
disk(){ free=$(df --output=avail -B1M / | tail -1); if [ "$free" -lt 2253 ]; then echo "STOP disk ${free}M before $1"; exit 1; fi; }
land(){ # shot, frames made, [the brief: mean top, from, to]
  if [ "$2" = "$(want $1)" ]; then
    mv out/gfx3/.part_$1.mp4 out/gfx3/$1.mp4 && cp $S/events_out/$1.json gfx3/events/$1.json
    echo "DONE $1 $(date +%T) $(nice -n 19 $P $S/final_stats.py out/gfx3/$1.mp4 ${@:3} | tr '\n' ' ')"
  else echo "FAIL $1 ($2 frames)"; fi; }
fin(){ # shot, [the brief]
  local n=""; for try in 1 2 3; do disk $1; echo "START $1 $(date +%T) try $try"
    nice -n 5 $P gfx3/render.py $1 --sub 6 --out out/gfx3/.part_$1.mp4 2>&1 | grep -v Fontc | tail -2
    n=$(frames out/gfx3/.part_$1.mp4); [ "$n" = "$(want $1)" ] && break; done
  land $1 "$n" "${@:2}"; }

echo "QUEUE $(date +%T): 04-08, 09-01, 06-05, night prep and gate, 09-02 .. 09-05, 06-06 v4"
pid=$(pgrep -f "gfx3/render.py v2-04-08 .*--out out/gfx3/\.part_v2-04-08\.mp4" | head -1)
if [ -n "$pid" ]; then echo "WAIT v2-04-08 render $pid"; while kill -0 $pid 2>/dev/null; do sleep 15; done; sleep 3
  n=$(frames out/gfx3/.part_v2-04-08.mp4); if [ "$n" = "$(want v2-04-08)" ]; then land v2-04-08 $n; else fin v2-04-08; fi
elif [ ! -e out/gfx3/v2-04-08.mp4 ]; then fin v2-04-08; fi
fin v2-09-01
fin v2-06-05

echo "PREP measure $(date +%T)"
( cd $S/night_ws && nice -n 10 $P -u $S/night_measure3.py $S/night_ae3.json v2-09-02:38:94 v2-09-03:0:72 v2-09-04:0:132 v2-09-05:0:36 > $S/night_measure3.log 2>&1 ); ms=$?
if [ $ms = 0 ] && $P $S/build_ae3.py --write > $S/build_ae3.log 2>&1; then echo "PREP built $(date +%T): $(grep '^WORST' $S/build_ae3.log | tr '\n' ';')"
else echo "PREP FAIL $(date +%T): measure exit $ms, see night_measure3.log, build_ae3.log; the night shots keep the sampled exposure"; fi
( cd $S/night_ws && nice -n 10 $P -u $S/night_still.py --sub 1 --tag _g v2-09-02:1.40,2.10,3.40 v2-09-03:0.45,1.70,2.95 v2-09-04:2.00 v2-09-05:0.79,1.30 > $S/night_gate.log 2>&1 )
D=$S/night_ws/out/gfx3/page/test/night
$P $S/page_grid.py $S/night_gate.jpg 3 $(for x in v2-09-02_1.40 v2-09-02_2.10 v2-09-02_3.40 v2-09-03_0.45 v2-09-03_1.70 v2-09-03_2.95 v2-09-04_2.00 v2-09-05_0.79 v2-09-05_1.30; do echo $D/${x}_g.png; done) > /dev/null 2>&1
echo "GATE $(date +%T): night_gate.jpg, night_gate.log; waiting for go/night (30 min unless go/hold)"
i=0; while [ ! -e $S/go/night ]; do sleep 10; i=$((i + 1)); if [ $i -ge 180 ] && [ ! -e $S/go/hold ]; then echo "GO night by timeout $(date +%T)"; break; fi; done
[ -e $S/go/night ] && echo "GO night $(date +%T)"

cp $S/night_ws/gfx3/shots_night.py gfx3/shots_night.py && cp $S/night_ws/gfx3/shaders/page_land.glsl gfx3/shaders/page_land.glsl && $P $S/modules_night.py \
  && echo "INSTALL $(date +%T): shots_night.py, shaders/page_land.glsl, MODULES" || { echo "FAIL install $(date +%T)"; exit 1; }
fin v2-09-02 60 2.0 9
fin v2-09-03 60 0 9
fin v2-09-04 55 0 9
fin v2-09-05 55 0 1.3

if $P $S/p06_apply_v4.py; then fin v2-06-06; else echo "FAIL v2-06-06 apply $(date +%T)"; fi
echo "ALLDONE $(date +%T)"
