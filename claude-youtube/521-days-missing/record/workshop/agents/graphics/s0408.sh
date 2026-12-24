echo -19 > /proc/self/autogroup; export NUMBA_NUM_THREADS=3 OMP_NUM_THREADS=3
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK; G=$S/agents/graphics
$S/gfxenv/bin/python gfx3/respace_clip.py v2-04-08 out/gfx3/v2-04-08.mp4 $G/new/v2-04-08.mp4 2>&1 | grep --line-buffered -v Fontc; echo "READY v2-04-08 $(date -u +%H:%M:%S)"
