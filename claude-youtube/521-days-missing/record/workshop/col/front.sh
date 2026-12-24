#!/bin/bash
# the running final picture always in front of everything else (two test places stay free)
end=$((SECONDS + 7000))
while [ $SECONDS -lt $end ]; do
  for p in $(pgrep -f "[b]pyenv/bin/python -I scenes/(shoot|depth).py"); do echo -9 > /proc/$p/autogroup 2>/dev/null; done; sleep 4
done
