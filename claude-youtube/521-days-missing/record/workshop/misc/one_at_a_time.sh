#!/bin/bash
# Runs a still job with my own page final render paused, so only one render of mine runs at a time; resumes it however the job ends.
pids=$(pgrep -f "gfx3/render.py v2-(04-08|04-09|06-05|06-06|09-01|09-02|09-03|09-04|09-05) .*--out out/gfx3/\.part_")
for p in $pids; do kill -STOP $p; done; echo "paused: $pids"
trap 'for p in $pids; do kill -CONT $p 2>/dev/null; done; echo "resumed: $pids"' EXIT
trap 'exit 1' INT TERM HUP
"$@"
