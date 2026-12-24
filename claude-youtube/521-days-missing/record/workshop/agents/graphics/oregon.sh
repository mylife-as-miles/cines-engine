echo -16 > /proc/self/autogroup; export GFX_AG=-16 NUMBA_NUM_THREADS=2 PYTHONUNBUFFERED=1
cd /home/user/cines-engine/claude-youtube/521-days-missing; S=$WORK; G=$S/agents/graphics
$S/gfxenv/bin/python $G/oregon.py all $1 $2 2>&1 | grep --line-buffered -v "Fontc\|Warning\|pk = "; echo "READY v2-03-04 $1 $2 $(date -u +%H:%M:%S)"
