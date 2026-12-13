#!/usr/bin/env bash
# Edit of beat 1 "Wanted" (45 s): joins the author's two CapCut clips, fixes the pink glow, mixes in the score.
# Usage: tools/edit_beat1.sh CLIP1.mp4 CLIP2.mp4 OUTDIR
# Source clips are never committed (client footage). Loudness of the clips measured 13 Dec: -22.1 and -25.8 LUFS.
set -euo pipefail
C1="$1"; C2="$2"; O="$3"; mkdir -p "$O"
python3 -I "$(dirname "$0")/score_beat1.py" "$O/score.wav"
SI=$(ffmpeg -nostats -hide_banner -i "$O/score.wav" -af ebur128 -f null - 2>&1 | grep -A3 Summary | grep 'I:' | awk '{print $2}')
GS=$(python3 -c "print(-25-($SI))")   # score sits at about -25 LUFS under the natural sound at -20
ffmpeg -v error -y -i "$C1" -i "$C2" -i "$O/score.wav" -filter_complex "\
[0:v]setpts=PTS-STARTPTS[v0];[1:v]setpts=PTS-STARTPTS[v1];\
[0:a]aresample=48000,volume=2.1dB,apad,atrim=0:24.064,asetpts=PTS-STARTPTS[a0];\
[1:a]aresample=48000,afade=t=in:st=0:d=0.01,volume=5.8dB,apad,atrim=0:21.0417,asetpts=PTS-STARTPTS[a1];\
[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][nat];\
[v]selectivecolor=correction_method=absolute:magentas=0 -0.25 0.6 0:blues=0 -0.15 0 0,format=yuv420p[vo];\
[2:a]volume=${GS}dB[sc];[nat][sc]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5:LRA=14,aresample=48000[ao]" \
-map "[vo]" -map "[ao]" -c:v libx264 -preset fast -crf 18 -r 24 -c:a aac -b:a 192k -movflags +faststart "$O/One_More_Christmas_Wanted_45s.mp4"
# loudnorm lands about 1 LU low on this mix: measure, then make up the gain under a limiter (target -16 LUFS, peak about -2 dBFS)
I=$(ffmpeg -nostats -hide_banner -i "$O/One_More_Christmas_Wanted_45s.mp4" -af ebur128 -f null - 2>&1 | grep -A3 Summary | grep 'I:' | awk '{print $2}')
G=$(python3 -c "print(round(-16-($I),2))")
ffmpeg -v error -y -i "$O/One_More_Christmas_Wanted_45s.mp4" -c:v copy -af "volume=${G}dB,alimiter=limit=0.79:attack=1:release=50:level=false" -c:a aac -b:a 256k -movflags +faststart "$O/One_More_Christmas_Wanted_45s_final.mp4"
