#!/bin/bash
# the whole edit list again: plan -> cut -> captions -> times
cd /home/user/cines-engine/claude-youtube/521-days-missing
S=$WORK
python3 $S/title/replan3.py && bash $S/col/relist.sh > /tmp/relist.txt 2>&1; grep -h "WARNING" /tmp/relist.txt
python3 tools/voice_cards.py --apply design/edit/cut_v2.json 2>&1 | grep -E "LOOK|wrote|Error"
$S/gfxenv/bin/python tools/assemble.py time --cut design/edit/cut_v2.json 2>&1 | grep -E "WARN|rror|shots" | head
$S/gfxenv/bin/python $S/col/ready.py todo
