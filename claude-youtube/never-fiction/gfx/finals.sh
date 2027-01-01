#!/bin/bash
# finals.sh ID... : finished clips for the edit, in this order: out/clips/<shot id>.mp4, 1920x1080, as long as design/shotplan.json says and one
# second more. A clip that is already there is left alone; AGAIN=1 makes it anew, and the old one stays until the new one is whole.
# Each goes through the queue in turns (long.sh).
cd "$(dirname "$0")/.." || exit 1; PY=${GFXPY:-/root/venv-gfx/bin/python}
for i in "$@"; do
  [ -z "$AGAIN" ] && [ -f "out/clips/$i.mp4" ] && { echo "$i is there"; continue; }
  [ -n "$AGAIN" ] && rm -rf "out/gfx/parts/clips_$i"
  case $i in 0.03a|1.01a|4.17a|4.22a) f=gfx/photo/photo.py;; 0.07a) f=gfx/title.py;; 2.00a|3.00a) f=gfx/chapter.py;; 4.05b|4.07a|4.08a|4.08b|4.10a) f=gfx/court.py;; 2.07a|3.05b|3.12a|3.17b|4.01a|4.07b|4.10b) f=gfx/table/acts.py;; *) f=gfx/table/record.py;; esac
  bash gfx/long.sh $PY $f final "$i" || echo "$i failed"
done
