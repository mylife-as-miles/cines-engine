#!/bin/bash
# waits for the score and the two new rooms, sets the two pieces' fixed gains, then mixes (through the lock)
cd /home/user/cines-engine/claude-youtube/521-days-missing
P=$S/gfxenv/bin/python
echo -13 > /proc/self/autogroup
echo "wait for the lock $(date -u +%H:%M:%S)"
flock $S/agents/heavy.lock bash -c "echo start \$(date -u +%H:%M:%S); nice -n 5 $P audio/tools/mix.py --edl design/edit/EDL_v2.json --cues audio/cues_v2.json --place audio/score/placements_v2.json --out out/audio/mix_v2.wav --m4a out/audio/mix_v2.m4a --stems --keep-wav; echo done \$? \$(date -u +%H:%M:%S)"
