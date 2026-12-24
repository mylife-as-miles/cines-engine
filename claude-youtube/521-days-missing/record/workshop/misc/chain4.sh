#!/bin/bash
# after chain3: the dive and the climb measured again (page dimmer, her line carrying the dark moments), the exposure, the transients with the real grade,
# and the sheet frames they touch
P=$WORK/gfxenv/bin/python; cd $WORK
while kill -0 11852 2>/dev/null; do sleep 5; done
echo "== measure $(date +%T)"; nice -n 10 $WORK/one_at_a_time.sh $P -u $WORK/night_measure2.py $WORK/night_ae.json v2-09-04:1.25:1.875:0.0625 v2-09-05:0.625:1.25:0.0625 2>&1 | cut -c1-100
echo "== build $(date +%T)"; $P $WORK/build_ae.py --write 2>&1 | grep "OUT\|written"
echo "== transients $(date +%T)"; nice -n 10 $WORK/one_at_a_time.sh $P -u $WORK/night_still.py --sub 1 --tag _w v2-09-04:1.375,1.4375,1.5,1.5625,1.625,1.75 v2-09-05:0.75,0.8333,0.9167,1.0,1.0833 2>&1
echo "== sheet frames $(date +%T)"; nice -n 10 $WORK/one_at_a_time.sh $P -u $WORK/night_still.py --sub 3 --tag _s3 v2-09-04:1.40,2.00 v2-09-05:0.70,1.30 2>&1
echo "== END $(date +%T)"
