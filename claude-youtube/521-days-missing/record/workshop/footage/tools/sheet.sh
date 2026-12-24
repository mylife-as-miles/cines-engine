#!/bin/bash
# sheet.sh FILE OUT.jpg SECONDS_BETWEEN COLS ROWS [WIDTH]
ffmpeg -loglevel error -y -i "$1" -vf "fps=1/$3,scale=${6:-480}:-2,tile=$4x$5" -frames:v 1 -q:v 3 "$2"
