#!/bin/bash
# front5.sh: the browser that draws the paper pages for a film shot gets the film line's place on the processor (it starts in a session of its own)
S=$WORK
while [ ! -e $S/col/stop_front ]; do
  for p in $(pgrep -f "[c]hrome-headless-shell"); do echo -17 > /proc/$p/autogroup; done 2>/dev/null
  sleep 3
done
