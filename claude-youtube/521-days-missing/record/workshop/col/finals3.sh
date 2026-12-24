S=$WORK
until grep -q ALLDONE $S/col/finals2.log; do sleep 10; done
cd /home/user/cines-engine/claude-youtube/521-days-missing
nice -n 5 $S/gfxenv/bin/python gfx3/render.py v2-03-06 --sub 9 --out out/gfx3/.part_v2-03-06.mp4 2>&1 | grep -v Fontc && mv out/gfx3/.part_v2-03-06.mp4 out/gfx3/v2-03-06.mp4; echo ALLDONE
