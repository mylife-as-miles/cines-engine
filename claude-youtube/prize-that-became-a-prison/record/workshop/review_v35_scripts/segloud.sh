#!/bin/bash
cd $WORK/review_v35
while read s e lab; do
 L=$(nice ffmpeg -nostdin -hide_banner -ss $s -to $e -i audio48k.wav -af ebur128 -f null - 2>&1 | grep -A1 "Integrated loudness" | grep "I:" | awk '{print $2}')
 echo "$lab $s-$e I=$L"
done
