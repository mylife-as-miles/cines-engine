#!/bin/bash
# design time: while $S/.design exists the final pictures and depth passes of the room line run behind the small tests
S=$WORK
echo -10 > /proc/self/autogroup
while [ -e $S/.design ]; do
  for p in $(pgrep -f "[b]pyenv/bin/python -I scenes/(shoot|depth).py"); do
    c=$(tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null); case "$c" in *"--deliver 1920x1080"*|*scenes/depth.py*) echo 4 > /proc/$p/autogroup 2>/dev/null;; esac
  done; sleep 4
done
