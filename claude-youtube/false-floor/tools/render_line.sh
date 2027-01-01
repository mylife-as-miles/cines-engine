#!/bin/bash
# render_line.sh CMD... : several helpers share one small machine, so every heavy job (a render, a cloth simulation, a browser with 3D) stands in one line.
#
#   LINE_NAME=kitchen LINE_PRIO=2 tools/render_line.sh blender-python render.py ...
#
# LINE_PRIO   1 is soonest, 5 if not set, 9 last; within one number first come, first served.
# LINE_DIR    where the line lives (default /tmp/render_line); all helpers use the same one. Renaming a ticket in LINE_DIR/queue changes its place.
# LINE_GB     no job starts with less memory free than this (default 3). A third job runs beside the two only for priority 1 and 2 with 2 GB more.
# LINE_PEAK   memory in GB this job will need at its highest (default 4). A 3D picture starts small and grows for a minute or two; the line keeps what the
#             running jobs will still take, so that two jobs cannot start into the same free memory.
# LINE_WAIT   seconds a job may wait (default 5700). Background jobs are often cut off a fixed time after they were handed in, WAITING INCLUDED, so a job
#             that has waited this long ends by itself before it starts, with code 75, and prints the LINE_TICKET that keeps its place.
L=${LINE_DIR:-/tmp/render_line}; Q=$L/queue; mkdir -p "$Q"; need=${LINE_GB:-3}; max=${LINE_WAIT:-5700}; born=$(date +%s)
[[ "$LINE_TICKET" =~ ^[0-9]-[0-9]+$ ]] && LINE_PRIO=${LINE_TICKET%%-*} || LINE_TICKET=${LINE_PRIO:-5}-$(date +%s%N)
name=${LINE_NAME:-$1}; prio=${LINE_PRIO:-5}
free_gb() { # the memory this container may still take, or the machine's if it has no limit of its own
  local m; m=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
  if [ -r /sys/fs/cgroup/memory.max ] && [ "$(cat /sys/fs/cgroup/memory.max)" != max ]; then
    local c=$(( ($(cat /sys/fs/cgroup/memory.max) - $(cat /sys/fs/cgroup/memory.current)) / 1073741824 )); [ "$c" -lt "$m" ] && m=$c; fi
  echo $(( m - $(still_to_come) )); }
tree_kb() { # memory of a process and everything it started
  ps -eo pid,ppid,rss | awk -v r="$1" '{p[$1]=$2; m[$1]=$3} END{for(x in p){y=x; while(y in p){if(y==r){s+=m[x]; break} y=p[y]}} print s+0}'; }
still_to_come() { # GB the running jobs have announced and not taken yet
  local sum=0 f pid peak have; for f in "$L"/peak?; do [ -r "$f" ] || continue; read -r pid peak < "$f"; kill -0 "$pid" 2>/dev/null || continue
    have=$(( $(tree_kb "$pid") / 1048576 )); [ "$peak" -gt "$have" ] && sum=$(( sum + peak - have )); done; echo "$sum"; }
printf '%s | %s\n' "$name" "$*" > "$Q/$LINE_TICKET-$$"; trap 'rm -f "$Q"/*-$$' EXIT
while :; do
  if [ $(( $(date +%s) - born )) -ge "$max" ]; then
    mine=$(ls "$Q" | grep -- "-$$\$" | head -1); mine=${mine%-*}
    echo "LINE: waited $(( max / 60 )) minutes, not started. Hand the same job in again with LINE_TICKET=$mine and it keeps its place."
    echo "$(date -u +%H:%M:%S) waited too long, not started: $name LINE_TICKET=$mine" >> "$L/log"; exit 75
  fi
  for t in $(ls "$Q" | sort -t- -k1,1n -k2,2n); do kill -0 "${t##*-}" 2>/dev/null && break; rm -f "$Q/$t"; done
  if [ "${t##*-}" = "$$" ]; then
    M=$(free_gb); S=""; [ "$M" -ge "$need" ] && S="1 2"; [ "$prio" -le 2 ] && [ "$M" -ge $((need + 2)) ] && S="1 2 3"
    for s in $S; do
      exec 9>"$L/slot$s"
      if flock -n 9; then
        rm -f "$Q"/*-$$; echo "$$ ${LINE_PEAK:-4}" > "$L/peak$s"; go=$(date +%s); echo "$(date -u +%H:%M:%S) slot $s: $name" >> "$L/log"
        OMP_NUM_THREADS=${OMP_NUM_THREADS:-2} nice -n 10 "$@"; rc=$?
        echo "$(date -u +%H:%M:%S) slot $s: $name ended, code $rc, $(( $(date +%s) - go )) s" >> "$L/log"; rm -f "$L/peak$s"; exit $rc
      fi
      exec 9>&-
    done
  fi
  sleep 1
done
