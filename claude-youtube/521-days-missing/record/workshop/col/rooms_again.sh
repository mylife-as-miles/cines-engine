#!/bin/bash
# rooms_again.sh: the rooms of chapters 3 and 4 go back in line (they wait while the last film shots of chapters 1 and 2 have the processor)
cd /home/user/cines-engine/claude-youtube/521-days-missing/out/stages/.queue; for f in *.later; do [ -e "$f" ] && mv -n "$f" "${f%.later}.wait"; done; ls | grep -c "wait$"
