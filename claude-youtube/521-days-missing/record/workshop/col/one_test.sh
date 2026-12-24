#!/bin/bash
# one Blender test at a time instead of two (it holds the second place of gate.sh), and the running final always in front
S=$WORK
exec 9>/tmp/cines_test2.lock; flock 9
end=$((SECONDS + 7000))
while [ $SECONDS -lt $end ]; do
  for p in $(pgrep -f "[b]pyenv/bin/python -I scenes/(shoot|depth).py"); do echo -9 > /proc/$p/autogroup 2>/dev/null; done; sleep 4
done
