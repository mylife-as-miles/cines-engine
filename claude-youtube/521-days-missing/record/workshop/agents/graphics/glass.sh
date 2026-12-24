echo -16 > /proc/self/autogroup; export NUMBA_NUM_THREADS=3 OMP_NUM_THREADS=3 PYTHONUNBUFFERED=1
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK; G=$S/agents/graphics
$S/gfxenv/bin/python gfx3/glass.py $G/old/v2-07-11_0203.mp4 $G/new/v2-07-11.mp4 2>&1 | grep --line-buffered -v Fontc; echo "READY v2-07-11 $(date -u +%H:%M:%S)"
