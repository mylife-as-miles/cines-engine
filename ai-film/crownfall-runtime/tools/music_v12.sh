#!/usr/bin/env bash
# v12 music: v11's, with 6.5 s more of the song where the fleet comes down (film 1:00.00 to 1:06.79).
#   tools/music_v12.sh <song.mp3>   ->  out/music/music_edit_v12.wav (89.75 s)
# music_edit_v5 is the song to its drop at film 1:09.25. The new shot goes in at T = 1440/24 = 60.0 s (the
# wyvern edit made the picture before it 7 frames shorter, and the new shot 7 frames longer, 163), so the
# song plays 6.5 s longer: v5[0:T] then v5 from T-6.5 on (the 6.5 s before T heard again), joined
# with a 60 ms crossfade at the picture cut. The song there is a sustained texture with no clear beat
# (its spectral self-similarity is flat, 0.81 +-0.005, for every repeat length from 6.1 to 6.75 s), so
# the join is masked by the cut. The drop moves to 1:15.75, on the captain as before. Then v11's ending,
# 6.5 s later: song 2:21.78 at film 1:21.50, +6.35 dB, ridden +9 dB from 1:27.0, its end on the last frame.
set -euo pipefail
SONG="$1"; cd "$(dirname "$0")/.."
T=60.0; L=6.5; D=0.06
ffmpeg -v error -y -i out/music/music_edit_v5.wav -i out/music/music_edit_v5.wav -ss 141.78 -i "$SONG" -filter_complex \
"[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=0:$T,asetpts=PTS-STARTPTS[p1];\
[1:a]aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=start=$(python3 -c "print($T-$L-$D)"),asetpts=PTS-STARTPTS[p2];\
[p1][p2]acrossfade=d=$D:c1=tri:c2=tri[base];\
[2:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=0:8.25,asetpts=PTS-STARTPTS,volume=6.35dB,\
volume='if(lt(t,5.5),1,if(lt(t,6.4),1+(2.818-1)*(t-5.5)/0.9,2.818))':eval=frame,afade=t=in:d=0.12,\
afade=t=out:st=7.95:d=0.3,adelay=81500|81500[o];\
[base][o]amix=inputs=2:normalize=0:duration=first,atrim=0:89.75[m]" -map "[m]" -c:a pcm_s24le -ar 48000 out/music/music_edit_v12.wav
