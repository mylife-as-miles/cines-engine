#!/usr/bin/env bash
# How version 2 was finished without rendering the whole film again (4 December 2026).
#
# export.js splits the frames into contiguous segments (one per worker), each starting on a keyframe, so a change
# after a segment start can be re-rendered from there and joined to the untouched head by stream copy:
#   1. find a keyframe before the first change:
#        ffprobe -v error -select_streams v -skip_frame nokey -show_entries frame=pts_time -of csv=p=0 out/v2/making_picture.mp4
#      (frame 26528 = 1105.333 s was one: the start of the third worker's segment)
#   2. the head, by stream copy:  ffmpeg -i out/v2/making_picture.mp4 -frames:v 26528 -c copy out/v2b/head.mp4
#   3. the tail, re-rendered:     node tools/export.js out/v2b/tail.mp4 --from 1105.3333333 --workers 3 --crf 18 --maxrate 12M --no-audio
#      (into its own folder: export.js keeps its temporary files in <outdir>/export_tmp)
#   4. this script: join, lay in the clips, mux the mix, measure.
# The send copy (the master was 473 MiB, over the 400 MiB send limit): two-pass x264 at the bitrate that fits, sound copied:
#   ffmpeg -y -i V2.mp4 -c:v libx264 -b:v 1580k -pass 1 -an -f null /dev/null &&
#   ffmpeg -i V2.mp4 -c:v libx264 -b:v 1580k -pass 2 -c:a copy -movflags +faststart V2_send.mp4
set -euo pipefail
cd "$(dirname "$0")/.."
printf "file '%s'\nfile '%s'\n" "$PWD/out/v2b/head.mp4" "$PWD/out/v2b/tail.mp4" > out/v2b/join.txt
ffmpeg -v error -y -f concat -safe 0 -i out/v2b/join.txt -c copy out/v2/making_picture_fixed.mp4
ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of default=nw=1 out/v2/making_picture_fixed.mp4
python3 tools/inserts.py out/v2/making_picture_fixed.mp4 out/v2/making_picture_inserts.mp4 --crf 18 --maxrate 12M > out/v2/inserts.log 2>&1
tail -3 out/v2/inserts.log
ffmpeg -v error -y -i out/v2/making_picture_inserts.mp4 -i out/mix/making_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart out/v2/How_We_Make_Films_with_Claude_v2.mp4
ffprobe -v error -show_entries format=duration,size -of default=nw=1 out/v2/How_We_Make_Films_with_Claude_v2.mp4
ffmpeg -nostats -i out/v2/How_We_Make_Films_with_Claude_v2.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -A12 "Summary" | grep -E "I:|Peak:|LRA:"
