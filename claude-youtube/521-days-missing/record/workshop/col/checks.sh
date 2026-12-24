#!/bin/bash
# checks.sh stage:cam,cam stage:cam ... : ends.sh for each, one after another
echo -4 > /proc/self/autogroup
S=$WORK
for x in "$@"; do bash $S/col/ends.sh ${x%%:*} ${x#*:}; done; echo "CHECKS END"
