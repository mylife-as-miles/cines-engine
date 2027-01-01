#!/bin/bash
# Make the two Python environments the narrator needs, on a new machine. Free and local; about one minute.
#
#   bash audio/vo/tools/setup_voice.sh                 (from claude-youtube/never-fiction)
#
# VOICE_VENV  (default ~/venv-voice)   Kokoro, the voice itself
# CHECKS_VENV (default ~/venv-checks)  faster-whisper, which listens back to the takes
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
req=$(cd "$here/../../../../521-days-missing/requirements" && pwd)
voice=${VOICE_VENV:-$HOME/venv-voice}
checks=${CHECKS_VENV:-$HOME/venv-checks}
model=https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.7.1/en_core_web_sm-3.7.1-py3-none-any.whl

python3.12 -m venv --clear "$voice"
"$voice/bin/python" -m pip install -q --upgrade pip
"$voice/bin/python" -m pip install -q "$(grep '^torch==' "$req/voice.txt")" --index-url https://download.pytorch.org/whl/cpu
"$voice/bin/python" -m pip install -q -r "$req/voice.txt"
# --no-deps matters: the model's own list asks for spaCy below 3.8, and pip would quietly swap spaCy and numpy for
# older ones. The model loads and tags correctly under the pinned spaCy (checked 1 January 2027).
"$voice/bin/python" -m pip install -q --no-deps "$model"

python3.12 -m venv --clear "$checks"
"$checks/bin/python" -m pip install -q --upgrade pip
"$checks/bin/python" -m pip install -q -r "$req/checks.txt"

"$voice/bin/python" - <<'PY'
import importlib.metadata as m
print('voice :', ', '.join(f'{p} {m.version(p)}' for p in ('kokoro', 'misaki', 'torch', 'spacy', 'en_core_web_sm', 'numpy')))
PY
"$checks/bin/python" - <<'PY'
import importlib.metadata as m
print('checks:', ', '.join(f'{p} {m.version(p)}' for p in ('faster-whisper', 'ctranslate2', 'numpy')))
PY
