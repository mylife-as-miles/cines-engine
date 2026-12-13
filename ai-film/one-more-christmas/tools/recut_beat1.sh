#!/usr/bin/env bash
# Recut of beat 1 after the picture review (13 Dec, about 07:35 UTC). Input: the joined, colour-fixed cut from edit_beat1.sh.
# 1 ending held on frame 1048 (he faces us, the officer gestures) instead of him turning to the gate;
# 2 push in on the bakery (frames 336-427); 3 the platter insert held 1 s longer, the static first second of the bakery shot dropped;
# 4 push in on the gate shot (frames 679-804). The CapCut AI mark is laid back over each push-in. The score is rebuilt on the new clock.
set -euo pipefail
C1="$1"; C2="$2"; J="$3"; O="$4"; mkdir -p "$O"   # J = One_More_Christmas_Wanted_45s.mp4 from edit_beat1.sh
python3 -I "$(dirname "$0")/score_beat1.py" "$O/score.wav"
SI=$(ffmpeg -nostats -hide_banner -i "$O/score.wav" -af ebur128 -f null - 2>&1 | grep -A3 Summary | grep 'I:' | awk '{print $2}')
GS=$(python3 -c "print(-25-($SI))")
ffmpeg -v error -y -i "$J" -i "$C1" -i "$C2" -i "$O/score.wav" -filter_complex "\
[0:v]split=8[v1][v2][v3][v4][v5][v6][vm1][vm2];\
[v1]trim=start_frame=0:end_frame=312,setpts=PTS-STARTPTS[A];\
[v2]trim=start_frame=336:end_frame=428,setpts=PTS-STARTPTS,crop=1200:675:380:160,scale=1920:1080:flags=lanczos,setsar=1[Bz];\
[vm1]trim=start_frame=336:end_frame=428,setpts=PTS-STARTPTS,crop=260:70:0:0[Bm];[Bz][Bm]overlay=0:0[B];\
[v3]trim=start_frame=428:end_frame=464,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop=24[C];\
[v4]trim=start_frame=464:end_frame=679,setpts=PTS-STARTPTS[D1];\
[v5]trim=start_frame=679:end_frame=805,setpts=PTS-STARTPTS,crop=1280:720:160:200,scale=1920:1080:flags=lanczos,setsar=1[Gz];\
[vm2]trim=start_frame=679:end_frame=805,setpts=PTS-STARTPTS,crop=260:70:0:0[Gm];[Gz][Gm]overlay=0:0[D2];\
[v6]trim=start_frame=805:end_frame=1049,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop=34[D3];\
[A][B][C][D1][D2][D3]concat=n=6:v=1:a=0,format=yuv420p[v];\
[1:a]aresample=48000,volume=2.1dB,apad,atrim=0:24.064,asetpts=PTS-STARTPTS[a0];\
[2:a]aresample=48000,afade=t=in:st=0:d=0.01,volume=5.8dB,apad,atrim=0:21.0417,asetpts=PTS-STARTPTS[a1];\
[a0][a1]concat=n=2:v=0:a=1,asplit=3[n1][n2][n3];\
[n1]atrim=0:13,asetpts=PTS-STARTPTS,afade=t=out:st=12.98:d=0.02[m1];\
[n2]atrim=14:19.3333,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=5.3133:d=0.02,apad=pad_dur=1[m2];\
[n3]atrim=start=19.3333,asetpts=PTS-STARTPTS,afade=t=in:d=0.02[m3];\
[m1][m2][m3]concat=n=3:v=0:a=1[nat];\
[3:a]volume=${GS}dB,apad[sc];[nat][sc]amix=inputs=2:normalize=0:duration=first,atrim=0:45.125,loudnorm=I=-16:TP=-1.5:LRA=14,aresample=48000[ao]" \
-map "[v]" -map "[ao]" -r 24 -c:v libx264 -preset medium -crf 17 -c:a aac -b:a 256k -movflags +faststart "$O/pre.mp4"
I=$(ffmpeg -nostats -hide_banner -i "$O/pre.mp4" -af ebur128 -f null - 2>&1 | grep -A3 Summary | grep 'I:' | awk '{print $2}')
G=$(python3 -c "print(round(-16-($I),2))")
ffmpeg -v error -y -i "$O/pre.mp4" -c:v copy -af "volume=${G}dB,alimiter=limit=0.79:attack=1:release=50:level=false" -c:a aac -b:a 256k -movflags +faststart "$O/One_More_Christmas_Wanted_final.mp4"
ffmpeg -v error -y -i "$O/One_More_Christmas_Wanted_final.mp4" -vf "scale=3840:2160:flags=lanczos,format=yuv420p" -c:v libx264 -preset veryfast -crf 18 -c:a copy -movflags +faststart "$O/One_More_Christmas_Wanted_final_4K.mp4"
