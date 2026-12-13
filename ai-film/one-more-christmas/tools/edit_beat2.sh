#!/usr/bin/env bash
# Edit of beat 2 "A place at the table": joins the author's two CapCut clips (hard cut at 22.08 s), mixes the score
# (tools/score_beat2.py, timed to these clips) about 5 LU under the natural sound, -16 LUFS. Then joins beat 1 + beat 2.
# Usage: tools/edit_beat2.sh B2CLIP1.mp4 B2CLIP2.mp4 BEAT1_FINAL.mp4 OUTDIR
set -euo pipefail
C1="$1"; C2="$2"; B1="$3"; O="$4"; mkdir -p "$O"
python3 -I "$(dirname "$0")/score_beat2.py" "$O/score2.wav"
SI=$(ffmpeg -nostats -hide_banner -i "$O/score2.wav" -af ebur128 -f null - 2>&1 | grep -A3 Summary | grep 'I:' | awk '{print $2}')
GS=$(python3 -c "print(-25-($SI))")
ffmpeg -v error -y -i "$C1" -i "$C2" -i "$O/score2.wav" -filter_complex "\
[0:v]setpts=PTS-STARTPTS[v0];[1:v]setpts=PTS-STARTPTS[v1];\
[0:a]aresample=48000,volume=5.7dB,apad,atrim=0:22.08,asetpts=PTS-STARTPTS,afade=t=out:st=22.07:d=0.01[a0];\
[1:a]aresample=48000,afade=t=in:st=0:d=0.01,volume=8dB,apad,atrim=0:23.072,asetpts=PTS-STARTPTS[a1];\
[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][nat];[v]format=yuv420p[vo];\
[2:a]volume=${GS}dB,apad[sc];[nat][sc]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5:LRA=14,aresample=48000[ao]" \
-map "[vo]" -map "[ao]" -r 24 -c:v libx264 -preset medium -crf 17 -c:a aac -b:a 256k -movflags +faststart "$O/pre2.mp4"
I=$(ffmpeg -nostats -hide_banner -i "$O/pre2.mp4" -af ebur128 -f null - 2>&1 | grep -A3 Summary | grep 'I:' | awk '{print $2}')
G=$(python3 -c "print(round(-16-($I),2))")
ffmpeg -v error -y -i "$O/pre2.mp4" -c:v copy -af "volume=${G}dB,alimiter=limit=0.79:attack=1:release=50:level=false" -c:a aac -b:a 256k -movflags +faststart "$O/One_More_Christmas_Beat2_final.mp4"
# the whole film: beat 1 then beat 2
ffmpeg -v error -y -i "$B1" -i "$O/One_More_Christmas_Beat2_final.mp4" -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -r 24 -c:v libx264 -preset medium -crf 17 -c:a aac -b:a 256k -movflags +faststart "$O/One_More_Christmas_90s.mp4"
ffmpeg -v error -y -i "$O/One_More_Christmas_90s.mp4" -vf "scale=3840:2160:flags=lanczos,format=yuv420p" -c:v libx264 -preset veryfast -crf 18 -c:a copy -movflags +faststart "$O/One_More_Christmas_90s_4K.mp4"
