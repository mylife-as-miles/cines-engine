#!/bin/bash
# prog.sh SHOT: how far the full-size render is, without touching it
o=$(ls -t /tmp/claude-0/-home-user-cines-engine/[id]/tasks/*.output | head -50 | xargs grep -l "^$1 \|^start" 2>/dev/null | head -1)
p=$(pgrep -f "gfxenv/bin/python gfx3/render.py $1" | tail -1); [ -z "$p" ] && { echo "$1: no render running"; exit; }
f=$(pgrep -P $p ffmpeg | head -1)
python3 - $p "$f" <<'P'
import sys
p,f=sys.argv[1:3]; s=open(f'/proc/{p}/stat').read().rsplit(')',1)[1].split(); cpu=(int(s[11])+int(s[12]))/100; el=float(open('/proc/uptime').read().split()[0])-int(s[19])/100
try: n=[int(l.split(':')[1]) for l in open(f'/proc/{f}/io') if l.startswith('rchar')][0]/(1920*1080*3)
except Exception: n=float('nan')
print(f"in this piece {n:.0f} frames; cpu {cpu:.0f} s in {el/60:.0f} min = {cpu/el:.3f} cores on average")
P
ls /home/user/cines-engine/claude-youtube/521-days-missing/out/gfx3/.parts/$1/*/ 2>/dev/null | tr '\n' ' '; echo; date +%T
