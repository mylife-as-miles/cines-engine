#!/usr/bin/env bash
# Download every finished GPU shot not yet here: try the newest upload link's address first, then the older ones.
S=$WORK/pkg2
R=/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/gpu_pkg2_results
mkdir -p "$R/mp4"; cd "$R" || exit 1
for id in M5 M6 M2 B7 B4 B1 M4 M7 M8 B5a B5b B2 M1 B3 B6 M3; do
  [ -s "mp4/$id.mp4" ] && continue
  for m in media4.json media3.json media2.json; do
    [ -f "$S/$m" ] || continue
    url=$(python3 -c "import json,sys; d=json.load(open('$S/$m')); print(d.get('$id',{}).get('dl',''))")
    [ -n "$url" ] || continue
    if curl -sS -f -m 900 -o "$id.tar" "$url" 2>/dev/null; then
      tar xf "$id.tar" && rm -f "$id.tar"
      echo "$id <- $m: $(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,nb_frames,color_space -of csv=p=0 mp4/$id.mp4)"
      break
    fi
    rm -f "$id.tar"
  done
done
ls mp4 | tr '\n' ' '; echo; df -h /home/user | tail -1
