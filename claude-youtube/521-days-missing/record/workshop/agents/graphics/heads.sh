echo -16 > /proc/self/autogroup; export GFX_AG=-16 NUMBA_NUM_THREADS=2 PYTHONUNBUFFERED=1
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK; G=$S/agents/graphics
for s in v2-06-05 v2-06-06; do $S/gfxenv/bin/python gfx3/render.py $s --sub 6 --out $G/new/$s.mp4 2>&1 | grep --line-buffered -v Fontc; echo "READY $s $(date -u +%H:%M:%S)"; done
$S/gfxenv/bin/python $G/oregon.py all 2>&1 | grep --line-buffered -v "Fontc\|Warning\|pk = "; echo "READY v2-03-04 $(date -u +%H:%M:%S)"
