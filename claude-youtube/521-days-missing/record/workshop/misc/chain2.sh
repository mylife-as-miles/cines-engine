#!/bin/bash
# after chain1: the dive measured again (page dimmed more), the exposure written, the transients checked with the real grade, the 16-frame night sheet,
# then 06-06's six frames and its tempo clip
P=$WORK/gfxenv/bin/python; cd $WORK
while kill -0 7214 2>/dev/null; do sleep 5; done
echo "== measure $(date +%T)"; nice -n 10 $WORK/one_at_a_time.sh $P -u $WORK/night_measure2.py $WORK/night_ae.json v2-09-04:1.25:1.75:0.0625 2>&1 | cut -c1-100
echo "== build $(date +%T)"; $P $WORK/build_ae.py --write 2>&1 | grep "OUT\|written"
echo "== transients $(date +%T)"; nice -n 10 $WORK/one_at_a_time.sh $P -u $WORK/night_still.py --sub 1 --tag _v v2-09-04:1.375,1.4375,1.5,1.5625,1.75 v2-09-05:0.75,0.8333,1.0,1.0833 2>&1
echo "== sheet $(date +%T)"; nice -n 10 $WORK/one_at_a_time.sh $P -u $WORK/night_still.py --sub 3 --tag _s3 v2-09-02:0.95,1.40,2.00,3.40 v2-09-03:0.45,1.10,1.70,2.95 v2-09-04:1.40,2.00,3.60,5.45 v2-09-05:0.70,1.30,2.40,3.30 2>&1
echo "== 06-06 six $(date +%T)"; cd $WORK/night_ws && nice -n 10 $WORK/one_at_a_time.sh $P -u gfx3/render.py v2-06-06 --still 0,0.7,1.5,2.1,2.7,4.6 --size 960x540 --sub 3 2>&1 | grep -v Fontc
echo "== 06-06 tempo clip $(date +%T)"; nice -n 10 $WORK/one_at_a_time.sh $P -u gfx3/render.py v2-06-06 --size 480x270 --sub 1 --to 137 --out $WORK/tempo/06-06_v4.mp4 2>&1 | grep -v Fontc | tail -2
echo "== END $(date +%T)"
