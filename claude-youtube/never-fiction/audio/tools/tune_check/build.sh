#!/usr/bin/env bash
# Fetches the collections that Maria's two tunes were compared with and builds the search files: about 4.5 GB on disk while it runs, 2.5 GB after it.
#   GFXPY=/root/venv-gfx/bin/python TUNES=/some/empty/folder audio/tools/tune_check/build.sh
# then, with a tune as a line "name: D1 C1 E1 F2 | G1 F1 ..." in a text file (letter and length in eighths, ' an octave up, , an octave down, | a bar line):
#   $GFXPY -I tunes_idx.py tune.txt 6      the melodies that share the most notes in a row
#   $GFXPY -I pdmx_scan.py tune.txt 8      the same in the scores
# Only for searching: nothing of these collections is in the film or in this repository. Origin and licence of each: audio/SOUND_PLAN.md, "Are the tunes ours?"
set -euo pipefail
H=$(cd "$(dirname "$0")" && pwd); PY=${GFXPY:-/root/venv-gfx/bin/python}; export TUNES=${TUNES:?a folder for the collections}; mkdir -p "$TUNES"/{tunes/mh,tdb,pdb}; cd "$TUNES/tunes"
get() { git init -q "$1"; git -C "$1" remote add origin "https://github.com/$2"; git -C "$1" sparse-checkout set "${@:4}"; git -C "$1" fetch -q --depth 1 --filter=blob:none origin "$3"; git -C "$1" checkout -q FETCH_HEAD; }      # only the folders with melodies
[ -d jc ] || get jc syntithenai/abc2book 962838a1ea292019bb8ab220d6da372333a51c77 abcresources scrape
[ -d essen ] || get essen ccarh/essen-folksong-collection 2d0ca75e87dc7a725556c8090e3681c1fa3a0452 /
[ -d xmas ] || get xmas AlexKetelaars/SMT-project-C-Christmasify 5b919c7ac944959403e2bdd51a49055351e4c48b datasets_original
[ -d m21 ] || { "$PY" -m pip download -q --no-deps music21==10.5.3; mkdir m21; unzip -q music21-10.5.3-py3-none-any.whl 'music21/corpus/*' -d m21; rm music21-10.5.3-py3-none-any.whl; }
hf() { [ -s "$1" ] || curl -fsSL --retry 3 -o "$1" "https://huggingface.co/datasets/$2"; }
MH=sander-wood/melodyhub/resolve/fd08ed8494c328a5e7139c6db106d574ba8f92bb
hf mh/mh_train.jsonl $MH/train.jsonl; hf mh/mh_val.jsonl $MH/validation.jsonl
echo "a5fc7ba5d1c711dc1e4357b6f933881904e36f06d3528b792c1ca75c52c0ce56  mh/mh_train.jsonl" | sha256sum -c -
"$PY" -I - "$H" <<'PY'
import os, pickle, sys
sys.path.insert(0, sys.argv[1]); import tunes_cmp as T
db, seen, out = [], set(), []
for d in ("jc/abcresources", "jc/scrape", "essen", "m21/music21/corpus", "xmas/datasets_original", "mh"): x = T.load(d); print(d, len(x)); db += x
for n, s, t in db:                                                    # the same first 40 notes in another key count once
    k = [(a[0] or 0, round(a[2], 2)) for a in t[:40]]; k = tuple((a - k[0][0], d) for a, d in k)
    if k not in seen: seen.add(k); out.append((n, s, t))
pickle.dump(out, open("db_all.pkl", "wb"), 4); print(len(db), "melodies,", len(out), "without copies (it was 267,998 and 206,988)")
PY
"$PY" -I "$H/tunes_idx.py" build
hf ../PDMX.tar.gz openmusic/pdmx/resolve/1abcc48116c3c67c048fffbd5aee435c3498dcf8/PDMX.tar.gz
gzip -dc ../PDMX.tar.gz | "$PY" -I "$H/pdmx_lines.py"; rm ../PDMX.tar.gz
