#!/bin/bash
# finals.sh ID... : finished clips for the edit, in this order: out/clips/<shot id>.mp4, 1920x1080, as long as design/shotplan.json says and one
# second more. A clip that is already there is left alone; AGAIN=1 makes it anew, and the old one stays until the new one is whole.
# Each goes through the queue in turns (long.sh). The pieces of a finished clip (12 pictures each) stay in out/gfx/parts/done_clips_<id> until it is
# approved. PIECES=58-100 draws only the pieces with these pictures anew and leaves the others as they are, grain and all.
cd "$(dirname "$0")/.." || exit 1; PY=${GFXPY:-/root/venv-gfx/bin/python}
for i in "$@"; do
  [ -z "$AGAIN" ] && [ -f "out/clips/$i.mp4" ] && [ -z "$PIECES" ] && { echo "$i is there"; continue; }
  p=out/gfx/parts/clips_$i; [ -n "$AGAIN$PIECES" ] && rm -rf "$p"
  if [ -n "$PIECES" ]; then [ -d "${p/clips_/done_clips_}" ] || { echo "$i: no pieces kept"; continue; }; cp -r "${p/clips_/done_clips_}" "$p"; for ((k = ${PIECES%-*} / 12 * 12; k <= ${PIECES#*-}; k += 12)); do rm -f "$p/p$(printf %05d $k).mp4"; done; fi
  case $i in 0.03a|1.01a|4.17a|4.22a) f=gfx/photo/photo.py;; 0.07a) f=gfx/title.py;; 4.05b|4.07a|4.08a|4.08b|4.10a) f=gfx/court.py;; 2.07a|3.05b|3.12a|3.17b|4.01a|4.07b|4.10b) f=gfx/table/acts.py;; *) f=gfx/table/record.py;; esac
  bash gfx/long.sh $PY $f final "$i" || { echo "$i failed"; continue; }
  LIGHT_NAME=gfx_check ${LIGHT:-/tmp/claude-0/s/649034347245/scratchpad/bin/light} $PY edit/clip_check.py "out/clips/$i.mp4" 2>&1 | grep -v -i fontconfig      # length, brightness, grain, pictures laid over each other
done
