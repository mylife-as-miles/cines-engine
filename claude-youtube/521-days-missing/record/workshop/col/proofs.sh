cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK
for s in v2-03-03 v2-03-04 v2-06-11; do nice -n 5 $S/gfxenv/bin/python gfx3/render.py $s --size 960x540 --sub 4 --out out/gfx3/proof_$s.mp4 2>&1 | grep -v Fontc; done; echo done
