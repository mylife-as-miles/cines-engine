#!/usr/bin/env bash
# run on the GPU box: encode the lean calibration frames and upload them in one tar
exec > /workspace/collect.log 2>&1
set -x
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq && apt-get install -y -qq ffmpeg python3 > /dev/null
cd /workspace/prize_anim_test_gpu
rm -rf /root/out; mkdir -p /root/out/stills
cp /workspace/lean.log lean_wall.log /root/out/ 2>/dev/null
cp -r logs /root/out/logs 2>/dev/null
for d in frames/*; do
  n=$(basename "$d"); echo "== $n $(ls "$d" | wc -l) frames"
  python3 encode.py --frames "$d" --out "/root/out/$n.mp4" --grade grade_A.txt --first 35 --last 82 --crf 14
  f=$(ls "$d" | grep 0058 | head -1); [ -n "$f" ] && cp "$d/$f" "/root/out/stills/${n}_0058.png"
done
ls -la /root/out /root/out/stills
cd /root && tar cf prize_lean_results.tar out && ls -la prize_lean_results.tar
curl -sS -o /dev/null -w "PUT %{http_code}\n" -X PUT -H "Content-Type: application/octet-stream" -H "If-None-Match: *" \
  --data-binary @prize_lean_results.tar "$(cat /workspace/collect_url.txt)"
echo COLLECT_DONE
