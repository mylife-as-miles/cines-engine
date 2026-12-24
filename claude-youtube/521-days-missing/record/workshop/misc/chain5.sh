#!/bin/bash
# after chain4: 09-03 with its quicker opening: the tempo clip and its four sheet frames
P=$WORK/gfxenv/bin/python; cd $WORK/night_ws
while kill -0 21381 2>/dev/null; do sleep 5; done
echo "== v2-09-03 tempo clip $(date +%T)"; nice -n 10 $WORK/one_at_a_time.sh $P -u gfx3/render.py v2-09-03 --size 480x270 --sub 1 --to 60 --out $WORK/tempo/09-03_first60b.mp4 2>&1 | grep -v Fontc | tail -2
echo "== sheet frames $(date +%T)"; cd $WORK && nice -n 10 $WORK/one_at_a_time.sh $P -u $WORK/night_still.py --sub 3 --tag _s3 v2-09-03:0.45,1.10,1.70,2.95 2>&1
echo "== END $(date +%T)"
