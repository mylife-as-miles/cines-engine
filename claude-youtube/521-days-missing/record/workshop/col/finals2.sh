until grep -q ALLDONE $WORK/col/finals1.log; do sleep 10; done
cd /home/user/cines-engine/claude-youtube/521-days-missing; P=$WORK/gfxenv/bin/python
nice -n 5 $P gfx3/render.py v2-01-01 --sub 6 --out out/gfx3/.part_v2-01-01.mp4 2>&1 | grep -v Fontc && mv out/gfx3/.part_v2-01-01.mp4 out/gfx3/v2-01-01.mp4; echo ALLDONE
