#!/bin/bash
# which places the moves of these cameras uncover
S=$WORK; cd /home/user/cines-engine/claude-youtube/521-days-missing
echo 12 > /proc/self/autogroup
for k in "$@"; do mv=$(python3 -c "import json,sys; print(json.dumps(json.load(open('design/edit/moves.json')).get(sys.argv[1])))" $k); st=${k%/*}; cam=${k#*/}
echo "$k $(ls out/stages/$st/$cam.back.json 2>/dev/null | wc -l) back file; $(NUMBA_NUM_THREADS=1 $S/gfxenv/bin/python tools/dolly.py strips out/stages/$st $cam "$mv" 2>&1 | grep -E "STRIPS|Error" | tail -1 | cut -c1-300)"; done
echo END
