#!/bin/bash
# kit/sheets/family/shoot.sh [n ...]: shoot the family sheets (default: all), each through the team's Chromium lock. Run from ep02/.
LOCK=/tmp/claude-0/-home-user/8a62f68b-8b0e-5610-a72d-0c00b1ecdab5/scratchpad/chromium_turn.sh
D=kit/sheets/family
for f in $D/0*.html; do
  n=$(basename "$f" .html); k=${n:1:1}
  if [ $# -gt 0 ] && [[ ! " $* " =~ " $k " ]]; then continue; fi
  if [ -x "$LOCK" ]; then "$LOCK" node ../../pop-test/tools/shoot.js "$f" "$D/$n.png" 2560 1440 600; else node ../../pop-test/tools/shoot.js "$f" "$D/$n.png" 2560 1440 600; fi
done
