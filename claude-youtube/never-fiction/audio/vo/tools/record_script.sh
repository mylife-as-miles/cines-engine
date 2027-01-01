#!/bin/bash
# The whole narration with one command: record what is new or changed, join it, make a copy to listen to, listen back to it twice.
#
#   bash audio/vo/tools/record_script.sh                      every narrator row of script/script.json
#   bash audio/vo/tools/record_script.sh --rows 3.02,3.04     only these rows (the file to listen to is then only these rows)
#   bash audio/vo/tools/record_script.sh --also 2.11,3.08     and these real-voice rows, read by the narrator
#
# Run it once the author has said yes to the words. On the shared machine put the queue in front of it:  $HEAVY bash audio/vo/tools/record_script.sh
# Takes: out/vo/lines/<chapter>_<nn>.wav (a changed row's old take is kept in out/vo/lines/old). To listen to: out/vo/narration.mp3.
# Every LOOK line is a place for a person's ear. First time on a machine: bash audio/vo/tools/setup_voice.sh
set -euo pipefail
cd "$(dirname "$0")/../../.."
V=${VOICE_VENV:-$HOME/venv-voice}/bin/python; C=${CHECKS_VENV:-$HOME/venv-checks}/bin/python; T=audio/vo/tools; rows=()
name=narration
while [ $# -gt 0 ]; do case "$1" in --rows) rows=(--rows "$2"); name=narration_rows; rec+=(--rows "$2"); shift 2;; *) rec+=("$1"); shift;; esac; done
quiet() { "$@" 2> >(grep -v -i -E "warning|warn\(|huggingface|unauthenticated|it/s\]|^\s*$" >&2); }
echo "== record"; quiet "$V" $T/vo_kokoro.py "${rec[@]+"${rec[@]}"}" --join "$name"
echo "== a copy to listen to"; quiet "$V" $T/listen_copy.py "out/vo/lines/$name.wav" "out/vo/$name" --title "False Floor narration"
echo "== by sound (names)"; quiet "$V" $T/ear_check.py "${rows[@]+"${rows[@]}"}"
echo "== by word, clicks, pauses, pace"; quiet "$C" $T/asr_check.py "${rows[@]+"${rows[@]}"}"
