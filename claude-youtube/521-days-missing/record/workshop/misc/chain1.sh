#!/bin/bash
# finer exposure samples where the night shots change fast, the exposure curves, the night sheet; then 06-06's new opening and the page openings' tempo
P=$WORK/gfxenv/bin/python; cd $WORK
echo "== measure $(date +%T)"; nice -n 10 $WORK/one_at_a_time.sh $P -u $WORK/night_measure2.py $WORK/night_ae.json v2-09-02:1.875:2.125:0.25 v2-09-04:1.3125:1.4375:0.0625 v2-09-04:1.5625:1.6875:0.0625 v2-09-05:0.5625:1.1875:0.125 2>&1 | cut -c1-100
echo "== build $(date +%T)"; $P $WORK/build_ae.py --write 2>&1 | tail -6
echo "== sheet $(date +%T)"; nice -n 10 $WORK/one_at_a_time.sh $P -u $WORK/night_still.py --sub 3 --tag _s2 v2-09-02:0.95,1.40,2.00,3.40 v2-09-03:0.45,1.10,1.70,2.95 v2-09-04:1.40,2.00,3.60,5.45 v2-09-05:0.70,1.30,2.40,3.30 2>&1
echo "== 06-06 stills $(date +%T)"; cd $WORK/night_ws && nice -n 10 $WORK/one_at_a_time.sh $P -u gfx3/render.py v2-06-06 --still 0,0.35,0.7,1.2,1.8,2.4,3.4,5.6 --size 960x540 --sub 1 2>&1 | grep -v Fontc
echo "== 06-06 tempo clip $(date +%T)"; nice -n 10 $WORK/one_at_a_time.sh $P -u gfx3/render.py v2-06-06 --size 480x270 --sub 1 --to 137 --out $WORK/tempo/06-06_v3.mp4 2>&1 | grep -v Fontc | tail -2
for s in v2-04-08 v2-09-01 v2-06-05; do echo "== $s tempo clip $(date +%T)"; nice -n 10 $WORK/one_at_a_time.sh $P -u gfx3/render.py $s --size 480x270 --sub 1 --to 84 --out $WORK/tempo/${s#v2-}_first84.mp4 2>&1 | grep -v Fontc | tail -2; done
echo "== END $(date +%T)"
