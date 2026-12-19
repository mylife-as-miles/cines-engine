#!/bin/sh
# Encodes a PNG sequence (f00000.png, f00001.png ...) to H.264 at 24 fps: libx264, crf 16, yuv420p.
#   sh tools/scout/encode.sh out/capture/chronicles/library-entrance            -> out/capture/chronicles/library-entrance.mp4
# Odd frame sizes (the phone's 2265x945) lose their last column or row: yuv420p needs even sizes. The PNGs are kept.
# Runs at low priority on two threads, so a capture holding the WebGL lock is not slowed much.
set -e
dir="${1%/}"
out="${2:-$dir.mp4}"
nice -n 19 ffmpeg -hide_banner -loglevel error -y -framerate 24 -start_number 0 -i "$dir/f%05d.png" \
  -vf "crop=trunc(iw/2)*2:trunc(ih/2)*2:0:0" -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -r 24 -threads 2 -movflags +faststart "$out"
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,nb_frames,r_frame_rate -of csv=p=0 "$out"
