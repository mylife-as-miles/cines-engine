#!/bin/bash
# finals.sh ID... : finished clips for the edit, in this order: out/clips/<shot id>.mp4, 1920x1080, as long as design/shotplan.json says and one
# second more. A clip that is already there is left alone (delete it to make it again). Each goes through the queue in turns (long.sh).
cd "$(dirname "$0")/.." || exit 1; PY=${GFXPY:-/root/venv-gfx/bin/python}
for i in "$@"; do
  [ -f "out/clips/$i.mp4" ] && { echo "$i is there"; continue; }
  case $i in 0.03a|1.01a|4.17a|4.22a) f=gfx/photo/photo.py;; 0.07a) f=gfx/title.py;; 4.05b|4.07a|4.08a|4.08b|4.10a) f=gfx/court.py;; *) f=gfx/table/record.py;; esac
  bash gfx/long.sh $PY $f final "$i" || echo "$i failed"
done
