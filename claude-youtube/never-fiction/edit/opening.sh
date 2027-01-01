#!/usr/bin/env bash
# The opening, the title card on its own, and any finished clip on its own: 1920x1080, each with a copy for the phone (720p, AAC). One command, as often as you like.
#     edit/opening.sh                    0:00 to the end of the title
#     edit/opening.sh now                the opening with whatever is there today, stand-ins too, with the narrator at 0.06: out/film/opening_now.mp4. Only to
#                                        find faults early, never to send on
#     edit/opening.sh title              the title card (0.07a) with its music, from just before the last word of 0.06 if that shot is final, and one still
#     edit/opening.sh chapter            chapter one as a piece of its own, 1.01a to 1.08b: out/film/chapter_one.mp4 and _phone.mp4. It begins with the last second
#                                        of the title, if that is final, so that the music is not entered in the middle of a note
#     edit/opening.sh single 4.20a       one clip (4.20a the candle, 3.08c the car window, or any other), whole, with one unbroken stretch of Maria's tune and the room from there,
#                                        without narrator and effects, and one still
# It films every shot whose final picture is there and keeps it. As long as one is missing it joins nothing and says what it waits for
# (edit/waiting.json: pictures older than the time there are old versions). In out/film/:
#     opening.mp4, opening_phone.mp4                      silent at 0.06: the detective's own recording belongs there
#     opening_narrator.mp4, opening_narrator_phone.mp4    the narrator says what the officer said
# The single pieces go to out/send/: "The title", "The candle", "The car window", each as .mp4, " - phone.mp4" and .png
# On the shared machine: HEAVY=<the queue's program> edit/opening.sh
set -uo pipefail
cd "$(dirname "$0")/.."
PY=${GFXPY:-/root/venv-gfx/bin/python}; O=$PWD/out/film
case "${1:-}" in title|single) turn=420;; *) turn=900;; esac                   # seconds of one turn: the opening should need few of them
# One at a time: every step takes the lock that single.py takes too, and only when it has its turn on the machine.
locked="flock $PWD/out/score/stems_single.lock"
run() { if [ -n "${HEAVY:-}" ]; then HEAVY_PRIO=${HEAVY_PRIO:-1} HEAVY_NAME=edit GFX_BUDGET=${GFX_BUDGET:-$turn} "$HEAVY" "$@"; else "$@"; fi; }      # every turn at the same rank
final=--final
film() { local e; while :; do run $locked $PY edit/film.py $final --phone "$@"; e=$?; [ $e = 3 ] || return $e; done; }       # 3: it gave the machine back and goes on in its next turn
if [ "${1:-}" = single ]; then
  run $PY edit/single.py "${@:2}"
elif [ "${1:-}" = now ]; then
  final=; film --from 0.01 --to 0.07 --out "$O/opening_now.mp4" && run $locked $PY edit/check.py "$O/opening_now.mp4" --from 0.01 --to 0.07
elif [ "${1:-}" = chapter ]; then
  python3 edit/cut.py --quiet; run $locked $PY audio/tools/parts.py --out out/score/stems_voice --only effects || exit
  film --from 1.01 --to 1.08 --lead-in 1 --soft-start 0.5 --soft-end 0.8 --out "$O/chapter_one.mp4" || exit
  run $locked $PY edit/check.py "$O/chapter_one.mp4" --from 1.01 --to 1.08 --lead-in 1
elif [ "${1:-}" = title ]; then
  python3 edit/cut.py --quiet
  lead=$(python3 -c 'import json; r = {x["id"]: x for x in json.load(open("edit/cut.json"))["rows"]}; print(round(r["0.07"]["t"] - r["0.06"]["said"] + .5, 2))')      # the last word is the last half second of the line
  film --from 0.07 --to 0.07 --without 0.06 --lead-in "${lead:-1}" --soft-end 1.3 --out "$O/title.mp4" || exit
  end=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$O/title.mp4"); ffmpeg -loglevel error -y -ss "$(python3 -c "print($end - ${TITLE_BACK:-0.6})")" -i "$O/title.mp4" -frames:v 1 "$O/title.png"; 
  mkdir -p out/send; cp "$O/title.mp4" "out/send/The title.mp4"; cp "$O/title_phone.mp4" "out/send/The title - phone.mp4"; cp "$O/title.png" "out/send/The title.png"; ls -la out/send/The\ title*
else
  python3 edit/cut.py --quiet; run $locked $PY audio/tools/parts.py --out out/score/stems_voice --only effects || exit      # the effects lie where the pictures have them today
  # As a piece of its own it holds the whole title to the end of its clip and the music rings out; in the film the next sentence begins there.
  # The narrator's version first, with its check: that is the one to send.
  # --spare also leaves the music and the rooms at their own level in those last frames: in the film they make way for the next sentence, here none comes.
  film --from 0.01 --to 0.07 --spare --soft-end 0.8 --out "$O/opening_narrator.mp4" || exit
  run $locked $PY edit/check.py "$O/opening_narrator.mp4" --from 0.01 --to 0.07 --spare
  film --from 0.01 --to 0.07 --spare --soft-end 0.8 --without 0.06 --out "$O/opening.mp4" || exit
  run $locked $PY edit/check.py "$O/opening.mp4" --from 0.01 --to 0.07 --spare --without 0.06
fi
