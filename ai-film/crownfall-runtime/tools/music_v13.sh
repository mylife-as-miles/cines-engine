#!/usr/bin/env bash
# v13 music: no part of the song heard twice. On the author's notes on v12 ("the song got repeated ...
# I need you to fix that"; the city with the green banners cut out):
#   tools/music_v13.sh <song.mp3> <uncut.wav>  ->  out/music/music_edit_v13.wav (84.9167 s)
# <uncut.wav> is the song cut to the film without v5's cut (tools/make_music.py <song> <dir> --film 90
# --name uncut): the French line "Saurez-vous aimer un miroir friné" is back, and nothing repeats.
# The picture loses 116 frames at frame 1036 (film 43.17: the night city's last 20 frames and the city
# with the green banners), so the song loses exactly three bars there (3 x 1.6875 = 5.0625 s, the drums'
# measured period): a jump by whole bars keeps the beat where it was, joined with a 60 ms crossfade on
# the picture cut. The drop then comes at film 70.82, on the captain's cut (70.92) as in v11 and v12.
# Then v12's ending, 4.83 s earlier: song 2:21.78 at film 1:16.67, +6.35 dB, ridden +9 dB, its end on
# the last frame.
set -euo pipefail
SONG="$1"; UNCUT="$2"; cd "$(dirname "$0")/.."
T=43.166667; J=5.0625; D=0.06; E=76.666667; TOT=84.916667
ffmpeg -v error -y -i "$UNCUT" -i "$UNCUT" -ss 141.78 -i "$SONG" -filter_complex \
"[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=0:$T,asetpts=PTS-STARTPTS[p1];\
[1:a]aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=start=$(python3 -c "print($T+$J-$D)"),asetpts=PTS-STARTPTS[p2];\
[p1][p2]acrossfade=d=$D:c1=tri:c2=tri[base];\
[2:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=0:8.25,asetpts=PTS-STARTPTS,volume=6.35dB,\
volume='if(lt(t,5.5),1,if(lt(t,6.4),1+(2.818-1)*(t-5.5)/0.9,2.818))':eval=frame,afade=t=in:d=0.12,\
afade=t=out:st=7.95:d=0.3,adelay=$(python3 -c "print(int(round($E*1000)))")|$(python3 -c "print(int(round($E*1000)))")[o];\
[base][o]amix=inputs=2:normalize=0:duration=first,apad,atrim=0:$TOT[m]" -map "[m]" -c:a pcm_s24le -ar 48000 out/music/music_edit_v13.wav
