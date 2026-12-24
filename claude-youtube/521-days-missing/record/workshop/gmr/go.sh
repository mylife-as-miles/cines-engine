#!/bin/bash
S=$WORK; cd $S/gmr
timeout 1500 $S/bpyenv/bin/python -I $S/gmr/rc.py -- $S/gmr $1 ${2:-320} "${@:3}" 2>\&1 | grep -E "frame|Error|error|Trace|line|top:"
l=(); for c in ${1//,/ }; do l+=(rc_$c.png); done; ./sheet.sh rc_sheet.png "${l[@]}"
$S/gfxenv/bin/python - ${1//,/ } <<'P'
import sys,subprocess
P
i=0; for c in ${1//,/ }; do $S/gfxenv/bin/python stats.py $S/gmr/_t$i.png | sed "s/^[^ ]*/$c/"; i=$((i+1)); done
