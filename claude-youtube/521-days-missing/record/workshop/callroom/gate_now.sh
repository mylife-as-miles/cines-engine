#!/bin/bash
# Two Blender tests at a time on the whole machine:  bash gate.sh <command...>
# It waits for a free place and for enough free memory (2.8 GB for the test, and what the running final picture may still grow to), then runs the command.
exec 8>/tmp/cines_test1.lock 9>/tmp/cines_test2.lock
while :; do flock -n 8 && break; flock -n 9 && break; sleep 2; done
roomy() {
  [ -e /tmp/cines_queue_waits ] && return 1
  local free final; free=$(awk '/MemAvailable/{print int($2/1000)}' /proc/meminfo)
  final=$(ps -eo rss,args | awk '/bpyenv\/bin\/python -I scenes\/shoot.py/ && !/awk/ {s+=$1} END{print int(s/1000)}')
  [ $((free - (final < 4000 ? 4000 - final : 0))) -ge 2800 ]
}
n=0; until roomy || [ $n -gt 240 ]; do sleep $((3 + RANDOM % 5)); n=$((n + 1)); done
echo ${GATE_NICE:--7} > /proc/self/autogroup 2>/dev/null          # design time: the tests go before the final renders
echo 600 > /proc/self/oom_score_adj 2>/dev/null     # if memory runs out, a test goes before a final
exec "$@"
