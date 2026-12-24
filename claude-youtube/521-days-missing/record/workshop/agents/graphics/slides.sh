echo -16 > /proc/self/autogroup; export NUMBA_NUM_THREADS=2 OMP_NUM_THREADS=2 PYTHONUNBUFFERED=1
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK; G=$S/agents/graphics
$S/gfxenv/bin/python gfx3/respace_clip.py v2-06-06 $G/old/v2-06-06.mp4 $G/new/v2-06-06.mp4 2>&1 | grep --line-buffered -v Fontc; echo "READY v2-06-06 $(date -u +%H:%M:%S)"
$S/gfxenv/bin/python gfx3/layers.py v2-03-03 $G/old/v2-03-03.mp4 $G/new/v2-03-03.mp4 2>&1 | grep --line-buffered -v Fontc; echo "READY v2-03-03 $(date -u +%H:%M:%S)"
