#!/bin/bash
# in.sh LETTER FILE : copy, probe, a sheet of about 40 frames, and the words with times
echo -10 > /proc/self/autogroup
S=$WORK
cp "$2" $S/footage/in1/$1.mp4; cd $S/footage/look
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 ../in1/$1.mp4)
ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate,sample_rate -of csv=p=0 ../in1/$1.mp4 | tr '\n' ' '; echo "dur $D"
ST=$(python3 -c "import sys; print(round(max(0.5,float(sys.argv[1])/40),2))" $D); echo "every $ST s"
bash $S/footage/tools/sheet.sh ../in1/$1.mp4 sheet_$1.jpg $ST 5 8 480
ffmpeg -loglevel error -y -i ../in1/$1.mp4 -ac 1 -ar 16000 $1.wav
echo SHEET
timeout 900 $S/voice/.venv-asr/bin/python -I $S/footage/tools/hear.py $1.wav $1.json > $1.txt 2>&1
echo WORDS
