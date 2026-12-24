#!/bin/bash
# usage: fetch.sh ID URL
RAW=/home/user/cines-engine/claude-youtube/521-days-missing/archive/media/records/raw
id=$1; url=$2; out=$RAW/$id.txt
curl -s -m 120 -H "X-Timeout: 90" -H "X-Return-Format: text" "https://r.jina.ai/$url" -o "$out"
if head -c 200 "$out" | grep -q '^{"' || [ $(wc -c <"$out") -lt 400 ]; then
  echo "$id first try failed: $(head -c 300 "$out")"
  curl -s -m 150 -H "X-Timeout: 120" -H "X-Return-Format: text" "https://r.jina.ai/$url" -o "$out"
fi
echo "$id $(wc -c <"$out") bytes; head: $(head -c 160 "$out" | tr '\n' ' ')"
