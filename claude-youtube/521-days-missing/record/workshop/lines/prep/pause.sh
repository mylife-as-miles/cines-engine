#!/bin/bash
# pause.sh CMD... : my own full-size render of v2-07-11 waits while CMD draws, and always goes on afterwards
p=$(pgrep -f "^[^ ]*python -u gfx3/render.py v2-07-11$"); [ -n "$p" ] && { kill -STOP $p; trap "kill -CONT $p" EXIT; echo "paused $p"; }
"$@"
