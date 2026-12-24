#!/bin/bash
S=$WORK/beyond
for pair in head:ue59-v2-head-6395bc29752faf17d07647008e53eb4f16dc635bf6afeb3cf454fb03409b1788 rig:ue59-v2-rig-202ebf02bd5caf728fb9c764e3c3bc8cdbc29f4f52009cdefba0adada7b7e7af dna:ue59-v2-dna-cb7c35340029cfcf4fe42cdb8105bbed3b468a2282bcba96751f3c8005d17269 maps:ue59-v2-maps-a21eda1d2c67dc640713b6241f929d2d77b84dc5de1b66fdd1e6bb96a28e0671; do
  id=${pair%%:*}; rev=${pair#*:}
  start=$(date +%s)
  curl -sN -X POST -H 'Origin: http://127.0.0.1:5848' -H "X-Beyond-Engine: $rev" -H 'Content-Length: 0' http://127.0.0.1:5848/api/beyond-engine/packages/character/$id > $S/install-$id.ndjson
  echo "$id $(( $(date +%s)-start ))s $(tail -1 $S/install-$id.ndjson)" >> $S/install-summary.txt
  df -h /home/user | tail -1 >> $S/install-summary.txt
done
echo DONE >> $S/install-summary.txt
