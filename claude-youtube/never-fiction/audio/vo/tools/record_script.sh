#!/bin/bash
# The whole narration with one command: record what is new or changed, join it, make a copy to listen to, listen back to it twice.
#
#   bash audio/vo/tools/record_script.sh --dry                record nothing: every name and number, and how it will be said
#   bash audio/vo/tools/record_script.sh                      every narrator row of script/script.json
#   bash audio/vo/tools/record_script.sh --rows 3.02,3.04     only these rows (the file to listen to is then only these rows)
#   bash audio/vo/tools/record_script.sh --also 2.11,3.08     and these real-voice rows, read by the narrator
#
# ONLY ONCE THE AUTHOR HAS SAID YES TO THE WORDS. On the shared machine put the queue in front: heavy bash audio/vo/tools/record_script.sh
# Takes: out/vo/lines/<chapter>_<nn>.wav (a changed row's old take is kept in out/vo/lines/old). To listen to: out/vo/narration.mp3.
# Every LOOK line is a place for a person's ear. First time on a machine: bash audio/vo/tools/setup_voice.sh
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
case "${1:-}" in -h|--help) sed -n '2,11p' "$0"; exit;; esac
cd "$(dirname "$0")/../../.."
V=${VOICE_VENV:-$HOME/venv-voice}/bin/python; C=${CHECKS_VENV:-$HOME/venv-checks}/bin/python
T=audio/vo/tools; D=out/vo/lines; name=narration; rec=(); rows=()
while [ $# -gt 0 ]; do case "$1" in
  --rows) rows=(--rows "$2"); name=narration_rows; rec+=("$1" "$2"); shift 2;;
  --out) D=$2; shift 2;;
  *) rec+=("$1"); shift;;
esac; done
# once the three models are on this machine, do not ask the internet about them again: a slow or closed door there must not stop a recording
H=${HF_HOME:-$HOME/.cache/huggingface}/hub
if ls $H/models--hexgrad--Kokoro-82M/snapshots/*/voices/am_michael.pt $H/models--Systran--faster-whisper-small.en/snapshots/*/model.bin \
      $H/models--facebook--wav2vec2-lv-60-espeak-cv-ft/snapshots/*/pytorch_model.bin >/dev/null 2>&1; then export HF_HUB_OFFLINE=1; fi
quiet() { "$@" 2> >(grep -v -i -E "warning|warn\(|huggingface|unauthenticated|it/s\]|^\s*$" >&2); }
t() { echo "   ($((SECONDS / 60)) min $((SECONDS % 60)) s so far)"; }
echo "== record"; quiet "$V" $T/vo_kokoro.py --out "$D" "${rec[@]}" --join "$name"
case " ${rec[*]} " in *" --dry "*) exit;; esac; t
echo "== a copy to listen to"; quiet "$V" $T/listen_copy.py "$D/$name.wav" "$(dirname "$D")/$name" --title "The Murder That Was Never Fiction"; t
echo "== by sound: names, swallowed words"; quiet "$V" $T/ear_check.py "$D" "${rows[@]}"; t
echo "== by word: words, clicks, pauses, pace"; quiet "$C" $T/asr_check.py "$D" "${rows[@]}"; t
