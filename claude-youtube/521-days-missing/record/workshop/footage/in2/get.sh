#!/bin/bash
# get.sh LETTER LINE: one station file, by its line number in urls.txt
cd "$(dirname "$0")"; u=$(sed -n "$2p" urls.txt | awk '{print $1}'); curl -sS --retry 3 -m 900 -o "$1.part" "$u" && mv "$1.part" "$1.mp4" && echo "$1 $(stat -c %s "$1.mp4")"
