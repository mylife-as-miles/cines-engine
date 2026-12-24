#!/bin/bash
# usage: dvmn_check.sh "b 118.3 30" ...   (name start dur) — cuts excerpts of the master, splits them, prints proportions and bands
S=/tmp/claude-0/-home-user-cines-engine/7b4ce7dc-5a75-55b7-bc06-62a57fcd6546/scratchpad/dvmn_sa; W=/home/user/cines-engine/music/dvmn-style/out/dvmn_style.wav
PY=/root/leonxlnx/earshot/.venv/bin/python; ES=/root/leonxlnx/earshot/.venv/bin/earshot
rm -rf $S/sep $S/ex_*.wav; names=""
for r in "$@"; do set -- $r; ffmpeg -y -loglevel error -ss $2 -t $3 -i $W -ar 44100 $S/ex_$1.wav; names="$names $S/ex_$1.wav"; done
cd $S && /root/leonxlnx/earshot/.venv/bin/demucs -n htdemucs_ft -o sep $names >/dev/null 2>&1
$PY -I -c "
import numpy as np, soundfile as sf, glob, os
db=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-12)
for P in sorted(glob.glob('$S/sep/htdemucs_ft/ex_*')):
    x={s:db(sf.read(f'{P}/{s}.wav')[0]) for s in ('drums','bass','other','vocals')}
    print(os.path.basename(P), f'drums {x[\"drums\"]:.1f}  bass {x[\"bass\"]-x[\"drums\"]:+.1f}  other {x[\"other\"]-x[\"drums\"]:+.1f}  vocals {x[\"vocals\"]-x[\"drums\"]:+.1f}   (ref: bass +2.6, other +5.7, vocals -0.2 where sung)')
"
for f in $S/ex_*.wav; do echo -n "$(basename $f) mix: "; $ES measure $f 2>&1 | grep -o 'brightness.*'; done
for s in drums bass; do for P in $S/sep/htdemucs_ft/ex_*; do echo -n "$(basename $P) $s: "; $ES measure $P/$s.wav 2>&1 | grep -o 'bands.*'; done; done
echo "ref mix: brightness 1966 Hz; bands sub -10.1 low -3.8 lowmid -5.0 mid -8.0 presence -20.1 air -26.5 top -39.6"
echo "ref drums: bands sub -9.3 low -1.4 lowmid -11.5 mid -14.8 presence -14.6 air -18.5 top -30.8 | ref bass: sub -5.5 low -1.8 lowmid -13.1 mid -28.7"
