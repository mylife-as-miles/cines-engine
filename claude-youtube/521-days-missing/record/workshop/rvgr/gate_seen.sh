#!/bin/bash
# Two Blender tests at a time on the whole machine:  bash gate.sh <command...>   (waits for a free place and for 4 GB of free memory, then runs it)
exec 8>/tmp/cines_test1.lock 9>/tmp/cines_test2.lock
while :; do flock -n 8 && break; flock -n 9 && break; sleep 2; done
while [ "$(awk '/MemAvailable/{print int($2/1000)}' /proc/meminfo)" -lt 4000 ]; do sleep $((3 + RANDOM % 5)); done
echo 3 > /proc/self/autogroup 2>/dev/null           # after the final renders
echo 600 > /proc/self/oom_score_adj 2>/dev/null     # if memory runs out, a test goes before a final
exec "$@"
