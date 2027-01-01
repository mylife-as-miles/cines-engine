#!/usr/bin/env bash
# The opening, and the title card on its own: 1920x1080, each with a copy for the phone (720p, AAC). One command, as often as you like.
#     edit/opening.sh           0:00 to the end of the title
#     edit/opening.sh title     the title card (0.07a) with its music, from just before the last word of 0.06 if that shot is final, and one still
# It films every shot whose final picture is there and keeps it. As long as one is missing it joins nothing and says what it waits for
# (edit/waiting.json: pictures older than the time there are old versions). In out/film/:
#     opening.mp4, opening_phone.mp4                      silent at 0.06: the detective's own recording belongs there
#     opening_narrator.mp4, opening_narrator_phone.mp4    the narrator says what the officer said
#     title.mp4, title_phone.mp4, title.png
# On the shared machine: HEAVY=<the queue's program> edit/opening.sh
set -uo pipefail
cd "$(dirname "$0")/.."
PY=${GFXPY:-/root/venv-gfx/bin/python}; O=$PWD/out/film
run() { if [ -n "${HEAVY:-}" ]; then HEAVY_PRIO=${HEAVY_PRIO:-3} HEAVY_NAME=edit GFX_BUDGET=${GFX_BUDGET:-420} "$HEAVY" "$@"; else "$@"; fi; }
film() { local e; while :; do run $PY edit/film.py --final --phone "$@"; e=$?; [ $e = 3 ] || return $e; done; }       # 3: it gave the machine back and goes on in its next turn
if [ "${1:-}" = title ]; then
  python3 edit/cut.py --quiet
  lead=$(python3 -c 'import json; r = {x["id"]: x for x in json.load(open("edit/cut.json"))["rows"]}; print(round(r["0.07"]["t"] - r["0.06"]["said"] + .5, 2))')      # the last word is the last half second of the line
  film --from 0.07 --to 0.07 --without 0.06 --lead-in "${lead:-1}" --out "$O/title.mp4" || exit
  end=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$O/title.mp4"); ffmpeg -loglevel error -y -ss "$(python3 -c "print($end - ${TITLE_BACK:-2.5})")" -i "$O/title.mp4" -frames:v 1 "$O/title.png"; echo "$O/title.png"
else
  film --from 0.01 --to 0.07 --without 0.06 --out "$O/opening.mp4" || exit
  film --from 0.01 --to 0.07 --out "$O/opening_narrator.mp4" || exit
  for f in opening opening_narrator; do run $PY edit/check.py "$O/$f.mp4" --from 0.01 --to 0.07; done
fi
