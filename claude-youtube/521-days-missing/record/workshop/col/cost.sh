#!/bin/bash
# cost.sh: processor seconds of every film shot process (log: cost.log)
S=$WORK; last=""; c=0; e=0
while [ ! -e $S/col/stop_cost ]; do
  p=$(pgrep -f "[a]ssemble.py _shot" | head -1); if [ -n "$p" ]; then id=$(tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | grep -o "v2-[0-9]*-[0-9a-z]*" | head -1); k="$p $id"
  if [ "$k" != "$last" ]; then [ -n "$last" ] && echo "$(date +%H:%M:%S) $last cpu ${c}s wall ${e}s"; last=$k; fi
  v=$(ps -o cputimes=,etimes= -p $p 2>/dev/null); [ -n "$v" ] && { c=$(echo $v | cut -d' ' -f1); e=$(echo $v | cut -d' ' -f2); }; fi; sleep 2; done
