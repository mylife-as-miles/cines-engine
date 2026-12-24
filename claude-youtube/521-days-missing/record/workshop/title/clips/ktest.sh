echo -8 > /proc/self/autogroup
export NUMBA_NUM_THREADS=2 FOOTAGE_SRC=$WORK/footage/in4
cd /home/user/cines-engine/claude-youtube/521-days-missing
$WORK/gfxenv/bin/python tools/footage.py try v2-08-09d 0,30,66 $WORK/title/clips/t_v2-08-09d.jpg
$WORK/gfxenv/bin/python tools/footage.py try v2-06-10m 0,40,82 $WORK/title/clips/t_v2-06-10m.jpg
$WORK/gfxenv/bin/python tools/footage.py try v2-05-08k 0,40,79 $WORK/title/clips/t_v2-05-08k.jpg
$WORK/gfxenv/bin/python tools/footage.py try v2-06-08f 0,61 $WORK/title/clips/t_v2-06-08f.jpg
$WORK/gfxenv/bin/python tools/footage.py try v2-06-10h 0,60 $WORK/title/clips/t_v2-06-10h.jpg
echo finished
