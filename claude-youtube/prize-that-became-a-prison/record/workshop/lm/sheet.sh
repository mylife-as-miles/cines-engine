#!/bin/bash
# sheet.sh <prefix> : stacks <prefix>_{wide,stall,purchase}_graded.png into one board (scratch)
d=/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/leather_market
p=$1
ffmpeg -loglevel error -y -i $d/${p}_wide_graded.png -i $d/${p}_stall_graded.png -i $d/${p}_purchase_graded.png \
  -filter_complex "[0]scale=960:-1[a];[1]scale=960:-1[b];[2]scale=960:-1[c];[a][b][c]vstack=3" \
  $WORK/lm/${p}_board.jpg
