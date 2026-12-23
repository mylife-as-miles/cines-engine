#!/bin/bash
# Film the given shots one after another. "ID!" films it again although nothing changed. Waits for free memory.
# GFXPY=<gfx python> bash tools/build/shots.sh v2-01-01 v2-01-02 ...        (tools/build/ready.py todo lists what is left)
source "$(dirname "$0")/env.sh"
for i in "$@"; do
  f=""; case $i in *!) f="--force"; i=${i%!};; esac
  while [ $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) -lt 2500 ]; do sleep 3; done
  echo "$(date -u +%H:%M) $("$GFXPY" tools/assemble.py render --cut design/edit/cut_v2.json --only $i --jobs 1 $f 2>&1 | grep -E "$i|Error|error" | tail -1)"
done
