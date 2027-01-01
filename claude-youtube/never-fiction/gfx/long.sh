#!/bin/bash
# long.sh CMD... : a long clip in turns of twenty minutes, so the other helpers get the slot in between. Needs HEAVY (the queue's wrapper).
# A program that ends with 3 wants another turn: it goes to the end of the line. A job that the line sent home after waiting too long (75) is handed in
# again with its old place.
HEAVY=${HEAVY:-/tmp/claude-0/s/649034347245/scratchpad/bin/heavy}; said=$(mktemp); trap 'rm -f "$said"' EXIT; export PYTHONUNBUFFERED=1
while :; do
  GFX_BUDGET=${GFX_BUDGET:-1200} HEAVY_NAME=${HEAVY_NAME:-gfx} "$HEAVY" "$@" 2>&1 | tee "$said"; r=${PIPESTATUS[0]}; place=$(grep -o 'HEAVY_TICKET=[0-9]-[0-9]*' "$said" | tail -1)
  if [ $r -eq 75 ] && [ -n "$place" ]; then export HEAVY_TICKET=${place#*=}; elif [ $r -eq 3 ]; then unset HEAVY_TICKET; else exit $r; fi
  sleep 4
done
