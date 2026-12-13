#!/usr/bin/env bash
# The song's own ending from film 1:15 to the end (v11). The author, on v10: "add the final part of the
# music in 1:15 and downwards".
#   tools/music_ending_v11.sh <song.mp3>   ->  out/music/music_edit_v11.wav
# Takes out/music/music_edit_v5.wav (the song to its drop at film 1:09.25, then silence) and lays over it
# the song's last phrase and decay: song 2:21.78 (an onset found by spectral flux) placed at film 1:15.00,
# so the song's own end (about 2:30.0) lands on the film's last frame (1:23.25). Gain +6.35 dB puts its
# RMS 5 dB under the takes' sound over 1:15 to 1:20.5 (the banners and the cry); once the takes end it is
# ridden up a further 9 dB (from 1:20.5 to 1:21.4) so the decay can be heard under the title.
set -euo pipefail
SONG="$1"; cd "$(dirname "$0")/.."
ffmpeg -v error -y -i out/music/music_edit_v5.wav -ss 141.78 -i "$SONG" -filter_complex \
"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:8.25,asetpts=PTS-STARTPTS,volume=6.35dB,\
volume='if(lt(t,5.5),1,if(lt(t,6.4),1+(2.818-1)*(t-5.5)/0.9,2.818))':eval=frame,afade=t=in:d=0.12,\
afade=t=out:st=7.95:d=0.3,adelay=75000|75000[o];[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo[a];\
[a][o]amix=inputs=2:normalize=0:duration=first,atrim=0:83.25[m]" -map "[m]" -c:a pcm_s24le -ar 48000 out/music/music_edit_v11.wav
