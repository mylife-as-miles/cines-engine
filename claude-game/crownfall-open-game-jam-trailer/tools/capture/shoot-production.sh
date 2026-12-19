#!/bin/bash
# The production shoot with the battlefield look, in the coordinator's order, each run under the shared WebGL lock and
# under 20 minutes; each clip is encoded (24 fps, H.264 CRF 16, yuv420p) and each still copied to stills-look/ as soon
# as its run ends. Usage: bash tools/capture/shoot-production.sh [step ...]  (steps: stills-b wyvern-encode wyvern knight midwar mate violet)
cd "$(dirname "$0")/../.." || exit 1
L=/tmp/claude-0/s/367461839752/scratchpad/webgl.lock
OUT=out/capture/chess
RIG="node tools/capture/rig.mjs --quality high --fps 24"   # High, as the November takes
encode() { # <frames dir> <name>
  [ -f "$1/f0000.png" ] || { echo "no frames in $1"; return 1; }
  ffmpeg -v error -y -framerate 24 -i "$1/f%04d.png" -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart "$OUT/clips/$2.mp4" &&
    echo "clip $OUT/clips/$2.mp4 $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT/clips/$2.mp4") s"
}
frame() { # <frames dir> <index> <still name>: a clip frame as a still
  local f; f=$(printf "%s/f%04d.png" "$1" "$2"); [ -f "$f" ] && cp "$f" "$OUT/stills-look/$3.png" && echo "still $OUT/stills-look/$3.png"; }
stills() { for f in "$@"; do [ -f "$f" ] && cp "$f" "$OUT/stills-look/" && echo "still $OUT/stills-look/$(basename "$f")"; done; }
run() { # <log> <args...>
  local log=$1; shift
  (time flock $L timeout 1150 $RIG "$@") > "$OUT/$log.log" 2>&1; echo "exit $?" >> "$OUT/$log.log"
}
for step in "${@:-wyvern knight midwar mate violet}"; do for s in $step; do case $s in
  stills-b) stills $OUT/stills-look/run-b/*.png ;;
  wyvern-encode) encode $OUT/clip-look/clip-wyvern clip-wyvern ;;
  wyvern) run clip-wyvern --plan tools/capture/plans/clip-look.json --out $OUT/clip-look; encode $OUT/clip-look/clip-wyvern clip-wyvern; stills $OUT/clip-look/08-hero-shoulder.png; frame $OUT/clip-look/clip-wyvern 10 04b-summon-wyvern-close; frame $OUT/clip-look/clip-wyvern 58 04-summon-wyvern ;;
  knight) run clip-knight --plan tools/capture/plans/clip-knight.json --out $OUT/clip-knight; encode $OUT/clip-knight/clip-knight clip-knight; frame $OUT/clip-knight/clip-knight 19 02d-duel-knight-wings; frame $OUT/clip-knight/clip-knight 24 02-duel-knight ;;
  midwar) run clip-midwar --plan tools/capture/plans/clip-midwar.json --out $OUT/clip-midwar; encode $OUT/clip-midwar/clip-midwar clip-midwar; frame $OUT/clip-midwar/clip-midwar 0 05-midwar-wide; frame $OUT/clip-midwar/clip-midwar 59 05e-midwar-pushed-in; stills $OUT/clip-midwar/05d-midwar-master.png ;;
  mate) run clip-mate --plan tools/capture/plans/clip-mate.json --out $OUT/clip-mate; encode $OUT/clip-mate/clip-mate clip-mate; frame $OUT/clip-mate/clip-mate 5 06-mate-ring; frame $OUT/clip-mate/clip-mate 17 06b-mate-finisher; stills $OUT/clip-mate/06c-downfall-kneel.png $OUT/clip-mate/06c2-downfall-kneel.png ;;
  violet) run violet-look --plan tools/capture/plans/violet-night.json --setting 2 --out $OUT/violet-look; stills $OUT/violet-look/*.png ;;
esac; done; done
