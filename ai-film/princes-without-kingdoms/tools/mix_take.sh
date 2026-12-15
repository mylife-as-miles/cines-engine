#!/bin/bash
# Lay a score under one take's own effects, master it and mux it. Usage: mix_take.sh take.mp4 music.(wav|mp3) out.mp4 [music_gain_db] [target_lufs]
# The take's hum (a steady series near 98, 196, 222, 294 and 392 Hz in the KWIND-15 test) is notched out so it does not fight the score's key;
# its clicks and room air stay. Effects are held under a ceiling so one click is not far louder than everything else.
set -e
TAKE="$1"; MUSIC="$2"; OUT="$3"; MG="${4:--4}"; TARGET="${5:--14}"
W=$(mktemp -d); D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$TAKE")
FO=$(python3 -c "print(max(0,$D-3.0))")
ffmpeg -v error -y -i "$TAKE" -vn -ar 48000 -ac 2 -af "highpass=f=70,bandreject=f=98:width_type=h:w=10,bandreject=f=196:width_type=h:w=10,bandreject=f=222:width_type=h:w=10,bandreject=f=294:width_type=h:w=10,bandreject=f=392:width_type=h:w=12,alimiter=limit=0.35:attack=2:release=80:level=false" "$W/fx.wav"
ffmpeg -v error -y -i "$MUSIC" -t "$D" -ar 48000 -ac 2 -af "afade=t=in:st=0:d=2.5,afade=t=out:st=$FO:d=3.0,volume=${MG}dB" "$W/mu.wav"
ffmpeg -v error -y -i "$W/fx.wav" -i "$W/mu.wav" -filter_complex "[0:a][1:a]amix=inputs=2:normalize=0:duration=first[m]" -map "[m]" "$W/pre.wav"
L=$(ffmpeg -hide_banner -nostats -i "$W/pre.wav" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round($TARGET-($L),2))")
for TRY in 0 1 2; do
  GG=$(python3 -c "print(round($G-$TRY*1.0,2))")
  ffmpeg -v error -y -i "$W/pre.wav" -af "volume=${GG}dB,aresample=192000,alimiter=limit=0.794:attack=5:release=150:level=false,aresample=48000" "$W/master.wav"
  ffmpeg -v error -y -i "$TAKE" -i "$W/master.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart -shortest "$OUT"
  R=$(ffmpeg -hide_banner -nostats -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | tail -12)
  I=$(echo "$R" | grep -E "^\s+I:" | awk '{print $2}'); TP=$(echo "$R" | grep -E "Peak:" | awk '{print $2}')
  echo "pre-master $L LUFS, gain $GG dB -> encoded: I $I LUFS, true peak $TP dBTP"
  python3 -c "import sys; sys.exit(0 if float('$TP')<=-1.0 else 1)" && break
done
cp "$W/fx.wav" "${OUT%.mp4}_fx.wav"; rm -rf "$W"
