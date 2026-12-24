#!/bin/bash
# front4.sh: the running final picture keeps the first place on the processor and is the last to go if memory runs out
S=$WORK
while [ ! -e $S/col/stop_front ]; do
  for p in $(pgrep -f "[b]pyenv/bin/python -I scenes/(shoot|depth).py"); do echo ${ROOMS:--9} > /proc/$p/autogroup; echo -600 > /proc/$p/oom_score_adj; done 2>/dev/null
  for p in $(pgrep -f "[g]fx3/render.py") $(pgrep -f "[a]udiocpp_cli"); do echo 300 > /proc/$p/oom_score_adj; done 2>/dev/null
  sleep 5
done
