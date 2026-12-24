#!/bin/bash
# show.sh FILE [minlen]: print body lines with the girl's names masked
RAW=/home/user/cines-engine/claude-youtube/521-days-missing/archive/media/records/raw
min=${2:-70}
args=(); while read -r n; do [ -n "$n" ] && args+=(-e "s/$n/[X]/gI"); done < $RAW/.mask
awk -v m=$min 'length>m' "$1" | sed "${args[@]}"
