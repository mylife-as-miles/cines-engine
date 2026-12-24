echo -8 > /proc/self/autogroup
export NUMBA_NUM_THREADS=2 FOOTAGE_SRC=$WORK/footage/in1:$WORK/footage/in2
$WORK/gfxenv/bin/python tools/three_way.py make out/footage/v2-07-03s.mp4
bash $WORK/title/clips/make.sh v2-06-07c_hold
echo done
