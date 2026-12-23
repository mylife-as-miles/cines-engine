#!/bin/bash
# The score (two parts at once), the mix, and the check that the mix fits the edit. "bash tools/build/sound.sh mix" skips the score.
source "$(dirname "$0")/env.sh"
if [ "$1" != mix ]; then
  "$GFXPY" audio/tools/score_v2.py --only one > "$WORK/score1.log" 2>&1 & "$GFXPY" audio/tools/score_v2.py --only two > "$WORK/score2.log" 2>&1 & wait
  tail -3 "$WORK/score1.log" "$WORK/score2.log"
fi
"$GFXPY" audio/tools/mix.py --edl design/edit/EDL_v2.json --cues audio/cues_v2.json --place audio/score/placements_v2.json \
  --out out/audio/mix_v2.wav --m4a out/audio/mix_v2.m4a --stems > "$WORK/mix.log" 2>&1; echo "mix exit $?"; tail -25 "$WORK/mix.log"
"$GFXPY" tools/build/mix_check.py
