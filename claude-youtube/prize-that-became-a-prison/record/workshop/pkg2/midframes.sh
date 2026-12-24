#!/usr/bin/env bash
# midframes.sh FILM EDL CHAPTERS OUTDIR : one labelled frame from the middle of every shot of the chapters, as sheets
FILM=$1; EDL=$2; CH=$3; OUT=$4; mkdir -p $OUT; rm -f $OUT/*.png
cd /home/user/cines-engine/claude-youtube/prize-that-became-a-prison
python3 - "$EDL" "$CH" > $OUT/times.txt <<'PY'
import json,sys
e=json.load(open(sys.argv[1])); chs=sys.argv[2].split(',')
for s in e['shots']:
    if s['chapter'] in chs:
        src=s['source']; what=src.get('plate') or src.get('clip') or src.get('photo') or src.get('name') or src['kind']
        what=str(what).split('/')[-1].replace('.png','').replace('.jpg','')[:22].replace("'","").replace(':',' ')
        print(s['id'], round(s['start']+s['duration']/2,3), what)
PY
i=0; while read id t what; do ffmpeg -nostdin -v error -y -ss $t -i $FILM -frames:v 1 -vf "scale=384:216,drawtext=text='$id $what':x=4:y=4:fontsize=15:fontcolor=yellow:box=1:boxcolor=black@0.6" $OUT/$(printf %03d $i).png; i=$((i+1)); done < $OUT/times.txt
n=$(ls $OUT/*.png | wc -l); per=20; s=0
for start in $(seq 0 $per $((n-1))); do ins=""; c=0; for f in $(ls $OUT/*.png | sed -n "$((start+1)),$((start+per))p"); do ins="$ins -i $f"; c=$((c+1)); done
  while [ $c -lt $per ]; do ins="$ins -f lavfi -i color=black:s=384x216:d=1"; c=$((c+1)); done
  ffmpeg -nostdin -v error -y $ins -filter_complex "xstack=inputs=$per:grid=5x4" -frames:v 1 $OUT/sheet_$s.jpg; s=$((s+1)); done
ls $OUT/sheet_*.jpg
