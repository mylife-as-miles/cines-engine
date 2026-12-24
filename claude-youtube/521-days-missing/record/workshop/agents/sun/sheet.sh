#!/bin/bash
# sheet.sh OUT.jpg COLS W FILES...
out=$1; cols=$2; w=$3; shift 3
n=$#; rows=$(( (n + cols - 1) / cols ))
args=(); f=""
for i in "$@"; do args+=(-i "$i"); done
for ((k=0;k<n;k++)); do f+="[$k:v]scale=$w:-2:flags=lanczos,setsar=1,format=rgb24[v$k];"; done
for ((k=0;k<n;k++)); do f+="[v$k]"; done
lay=""; h=$((w*9/16)); h=$((h - h%2))
for ((k=0;k<n;k++)); do lay+="$(( (k%cols)*(w+6) ))_$(( (k/cols)*(h+6) ))|"; done
if [ $n -gt 1 ]; then f+="xstack=inputs=$n:layout=${lay%|}:fill=gray[o]"; else f="${f%;[v0]}"; f="[0:v]scale=$w:-2[o]"; fi
ffmpeg -loglevel error -y "${args[@]}" -filter_complex "$f" -map "[o]" -frames:v 1 -q:v 2 "$out"
