#!/usr/bin/env bash
# print the peak RSS of any AB_HK blender process while it runs
peak=0
while true; do
  for p in $(pgrep -f "AB_HK.blend"); do r=$(awk '/VmHWM/ {print $2}' /proc/$p/status 2>/dev/null); [ -n "$r" ] && [ "$r" -gt "$peak" ] && peak=$r; done
  echo "PEAKRSS ${peak} kB" > $WORK/beats/peakrss.txt
  sleep 3
done
