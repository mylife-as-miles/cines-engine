#!/bin/bash
# usage: rename_finals.sh <prefix> <suffix> cam...   e.g. tmp_a0 amber0 wide approach
D=/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/house_exterior
p=$1; sfx=$2; shift 2
for c in "$@"; do
  for g in "" "_graded"; do
    src="$D/${p}_${c}${g}.png"
    if [ -f "$src" ]; then mv -f "$src" "$D/final_${c}_${sfx}${g}.png"; echo "final_${c}_${sfx}${g}.png"; else echo "MISSING $src"; fi
  done
done
