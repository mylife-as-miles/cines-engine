cd /home/user/cines-engine/claude-youtube/521-days-missing; P=$WORK/gfxenv/bin/python
r(){ nice -n 5 $P gfx3/render.py $1 --sub $2 --out out/gfx3/.part_$1.mp4 2>&1 | grep -v Fontc && mv out/gfx3/.part_$1.mp4 out/gfx3/$1.mp4; }
r v2-03-06 12; r v2-03-03 6; r v2-03-04 6; r v2-06-11 6; echo ALLDONE
