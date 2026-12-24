#!/bin/bash
S=$WORK
cd $S/hairwork; touch jobs.txt; n=0
while :; do n=$((n+1)); l=$(sed -n ${n}p jobs.txt); [ -z "$l" ] && { n=$((n-1)); sleep 5; continue; }
[ "$l" = STOP ] && exit; ./t.sh $l; echo "DONE $l" >> q.log; done
