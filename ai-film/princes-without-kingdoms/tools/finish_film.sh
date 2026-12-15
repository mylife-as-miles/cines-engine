#!/bin/bash
# Lay the score under the cut's own sound, master, mux. Usage: finish_film.sh cut.mov score.wav out.mp4 [music_gain_db] [target_lufs]
set -e
CUT="$1"; MUSIC="$2"; OUT="$3"; MG="${4:--16}"; TARGET="${5:--14}"; W=$(mktemp -d)
ffmpeg -v error -y -i "$CUT" -vn -ar 48000 -ac 2 -af "highpass=f=40,apad=whole_dur=120" -t 120 "$W/dx.wav"
ffmpeg -v error -y -i "$MUSIC" -t 120 -ar 48000 -ac 2 -af "volume=${MG}dB" "$W/mu.wav"
ffmpeg -v error -y -i "$W/dx.wav" -i "$W/mu.wav" -filter_complex "[0:a][1:a]amix=inputs=2:normalize=0:duration=first[m]" -map "[m]" "$W/pre.wav"
L=$(ffmpeg -hide_banner -nostats -i "$W/pre.wav" -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
for TRY in 0 1 2; do
  G=$(python3 -c "print(round($TARGET-($L)-$TRY,2))")
  ffmpeg -v error -y -i "$W/pre.wav" -af "volume=${G}dB,aresample=192000,alimiter=limit=0.794:attack=5:release=150:level=false,aresample=48000" "$W/master.wav"
  ffmpeg -v error -y -i "$CUT" -i "$W/master.wav" -map 0:v -map 1:a -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -shortest "$OUT"
  R=$(ffmpeg -hide_banner -nostats -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | tail -12)
  I=$(echo "$R" | grep -E "^\s+I:" | awk '{print $2}'); TP=$(echo "$R" | grep -E "Peak:" | awk '{print $2}')
  echo "pre $L LUFS, gain $G dB -> encoded: I $I LUFS, true peak $TP dBTP"
  python3 -c "import sys; sys.exit(0 if float('$TP')<=-1.0 else 1)" && break
done
rm -rf "$W"
