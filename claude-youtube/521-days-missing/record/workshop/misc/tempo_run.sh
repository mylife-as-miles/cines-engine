#!/bin/bash
# tempo_run.sh CLIP: the Cinetic tempo check on a clip, every comparison listed, and how many until 2.5 s reach 8 %
S=$WORK; P=$S/gfxenv/bin/python; T=/home/user/leonxlnx/cinetic/skills/cinetic-studio/scripts/tempo.py
j=${1%.mp4}.json; rm -f $j; nice -n 10 $P $T $1 --tail 0 --out $j > ${1%.mp4}.txt; head -2 ${1%.mp4}.txt
$P - $j <<'PY'
import json, sys; d = json.load(open(sys.argv[1]))[0]
print("  " + " ".join(f"{r['t']:.1f}:{100*r['area']:.0f}" for r in d["samples"]))
b = [r for r in d["samples"] if r["t"] <= 2.5]; print(f"  until 2.5 s: {sum(r['area'] >= .08 for r in b)} of {len(b)} comparisons at 8 % or more")
PY
