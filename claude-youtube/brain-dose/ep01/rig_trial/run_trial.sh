#!/usr/bin/env bash
# Rig trial: rebuild everything from source, in order. Run from anywhere:  bash run_trial.sh [--twice]
#   1  POPP reach_v2 joints (read-only from pop_people.js)      -> out/reach_v2_joints.json
#   2  the shared stage picture (reach_page.html, mode 'stage')  -> stage.png (imported by the .sif files)
#   3  the two Synfig files                                      -> sam_reach_stepped.sif, sam_reach_smooth.sif
#   4  rig v2, 72 frames (canvas_render.js stills)               -> out/frames_rigv2/fNN.png
#   5  Synfig, 72 frames each (synfig CLI), timed                -> out/frames_stepped/, out/frames_smooth/
#   6  the comparison and the contact strip                      -> out/reach_compare.mp4, out/reach_contact.png
#   --twice: render every sequence a second time into out/det/ and compare frame hashes (determinism)
# Synfig 1.5.1 sometimes aborts at exit ("corrupted size vs. prev_size in fastbins", status 134) after it has
# written every frame; the script checks the frame count instead of trusting the exit status.
set -uo pipefail
cd "$(dirname "$0")"
R=../../../../.claude/skills/cines-engine/scripts/canvas_render.js
N=72

node extract_pose.js || exit 1
node "$R" reach_page.html stills out/probe stage:0 >/dev/null && cp out/probe/stage_0.png stage.png || exit 1
python3 build_sam_sif.py || exit 1

rig_v2() {   # $1 out dir. Mid-frame times, so POPP's floor(t*24) lands on the intended frame
  rm -rf "$1"; node "$R" reach_page.html stills "$1" $(python3 -c "print(' '.join('reach:%.6f' % ((i + .5) / 24) for i in range($N)))") >/dev/null
  python3 -c "
import os, re, math, sys
d = sys.argv[1]
for f in os.listdir(d):
    m = re.match(r'reach_([\d.]+)\.png', f)
    if m: os.rename(os.path.join(d, f), os.path.join(d, 'f%02d.png' % math.floor(float(m.group(1)) * 24)))" "$1"
}
synfig_seq() {   # $1 sif, $2 out dir
  rm -rf "$2"; mkdir -p "$2"
  local s=$(date +%s.%N)
  synfig "$1" -t png -o "$2/f.png" --begin-time 0f --end-time $((N - 1))f >"$2.log" 2>&1
  local st=$? e=$(date +%s.%N) n=$(ls "$2" | wc -l)
  printf '%s: %d frames in %.1f s (exit %d)\n' "$1" "$n" "$(echo "$e - $s" | bc)" "$st"
  [ "$n" -eq "$N" ] || { echo "missing frames in $2"; exit 1; }
}

s=$(date +%s.%N); rig_v2 out/frames_rigv2; printf 'rig v2: %d frames in %.1f s (browser start included)\n' "$(ls out/frames_rigv2 | wc -l)" "$(echo "$(date +%s.%N) - $s" | bc)"
synfig_seq sam_reach_stepped.sif out/frames_stepped
synfig_seq sam_reach_smooth.sif out/frames_smooth
python3 make_compare.py || exit 1

if [ "${1:-}" = "--twice" ]; then
  mkdir -p out/det
  rig_v2 out/det/rigv2
  synfig_seq sam_reach_stepped.sif out/det/stepped
  synfig_seq sam_reach_smooth.sif out/det/smooth
  for p in "frames_rigv2 det/rigv2" "frames_stepped det/stepped" "frames_smooth det/smooth"; do
    set -- $p
    a=$(cd out/$1 && sha256sum * | sha256sum | cut -c1-16); b=$(cd out/$2 && sha256sum * | sha256sum | cut -c1-16)
    d=$(diff <(cd out/$1 && sha256sum *) <(cd out/$2 && sha256sum *) | grep -c '^<')
    echo "$1: run 1 $a, run 2 $b, frames that differ: $d"
  done
fi
