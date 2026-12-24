#!/bin/bash
# after chain2: tempo clips of the night shots' openings (09-02 now opens travelling; 09-03 orbits)
P=$WORK/gfxenv/bin/python; cd $WORK/night_ws
while kill -0 10920 2>/dev/null; do sleep 5; done
for s in v2-09-02 v2-09-03; do echo "== $s tempo clip $(date +%T)"; nice -n 10 $WORK/one_at_a_time.sh $P -u gfx3/render.py $s --size 480x270 --sub 1 --to 60 --out $WORK/tempo/${s#v2-}_first60.mp4 2>&1 | grep -v Fontc | tail -2; done
echo "== END $(date +%T)"
