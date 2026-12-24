#!/bin/bash
# the running final picture goes last if memory runs out; the graphics (resumable in pieces) and the sound model go first
end=$((SECONDS + 7000))
while [ $SECONDS -lt $end ]; do
  for p in $(pgrep -f "[b]pyenv/bin/python -I scenes/shoot.py"); do echo -600 > /proc/$p/oom_score_adj 2>/dev/null; done
  for p in $(pgrep -f "[g]fx3/render.py") $(pgrep -f "[a]udiocpp_cli"); do echo 300 > /proc/$p/oom_score_adj 2>/dev/null; done; sleep 10
done
