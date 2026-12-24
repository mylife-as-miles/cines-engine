#!/bin/bash
echo -14 > /proc/self/autogroup
cd /home/user/cines-engine/claude-youtube/521-days-missing
S=$WORK; P=$S/gfxenv/bin/python
echo "start $(date -u +%T)"
if [ "$1" != mix ]; then $P audio/tools/score_v2.py --only one > $S/title/score1.log 2>&1 & $P audio/tools/score_v2.py --only two > $S/title/score2.log 2>&1 & wait; echo "score $(date -u +%T)"; tail -3 $S/title/score1.log $S/title/score2.log; fi
$P audio/tools/mix.py --edl design/edit/EDL_v2.json --cues audio/cues_v2.json --place audio/score/placements_v2.json --out out/audio/mix_v2.wav --m4a out/audio/mix_v2.m4a --stems > $S/title/mix.log 2>&1; echo "mix $? $(date -u +%T)"; tail -25 $S/title/mix.log
S=$S $P $S/agents/music/valid.py > $S/title/valid.log 2>&1; echo "valid $? $(date -u +%T)"; tail -20 $S/title/valid.log
