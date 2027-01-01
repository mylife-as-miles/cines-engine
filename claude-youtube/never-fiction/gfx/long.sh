#!/bin/bash
# long.sh CMD... : a long clip in turns of twenty minutes, so the other helpers get the slot in between. Needs HEAVY (the queue's wrapper).
HEAVY=${HEAVY:-/tmp/claude-0/s/649034347245/scratchpad/bin/heavy}
while :; do GFX_BUDGET=${GFX_BUDGET:-1200} HEAVY_NAME=${HEAVY_NAME:-gfx} "$HEAVY" "$@"; r=$?; [ $r -eq 3 ] || exit $r; sleep 4; done
