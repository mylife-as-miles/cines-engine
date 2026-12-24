#!/bin/bash
# after chain5: the slow dips checked with the real grade, and the 09-04 / 09-05 sheet frames with the final exposure
P=$WORK/gfxenv/bin/python; cd $WORK
while kill -0 31157 2>/dev/null; do sleep 5; done
echo "== transients $(date +%T)"; nice -n 10 $WORK/one_at_a_time.sh $P -u $WORK/night_still.py --sub 1 --tag _x v2-09-04:1.625,1.75,1.8333,1.875,1.9583 v2-09-05:0.75,0.7917,0.8333,0.875 2>&1
echo "== sheet frames $(date +%T)"; nice -n 10 $WORK/one_at_a_time.sh $P -u $WORK/night_still.py --sub 3 --tag _s3 v2-09-04:1.40,2.00 v2-09-05:0.70,1.30 2>&1
echo "== END $(date +%T)"
