#!/bin/bash
# resumable: every step skips work already done
S=$WORK/sound
P=/home/user/leonxlnx/earshot/.venv/bin/python
CLI=/home/user/0xshug0/audio.cpp/build/linux-cpu-release/bin/audiocpp_cli
PROJ=/home/user/cines-engine/claude-youtube/prize-that-became-a-prison
while pgrep -f build_audiocpp.sh >/dev/null || pgrep -f "ninja -j 2 audiocpp_cli" >/dev/null; do sleep 30; done
if [ ! -x "$CLI" ]; then echo "NO BINARY: build failed"; exit 1; fi
echo "binary ready $(date)"
"$CLI" --help 2>&1 | head -5
cd $S
$P -I tools/sa_gen.py $S "$@"
nice $P -I tools/finish.py $S
EARSHOT_THREADS=2 nice -n 5 $P -I tools/check.py $S
nice $P -I tools/make_index.py $S $PROJ
python3 -I tools/index_md.py $S $PROJ
echo "PIPELINE DONE $(date)"
