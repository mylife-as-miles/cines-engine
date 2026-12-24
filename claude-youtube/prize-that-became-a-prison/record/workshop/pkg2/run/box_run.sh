#!/usr/bin/env bash
# GPU package 2 on the box (approved 29 Nov 2026, ceiling 315 credits for the run).
# Set up, render one probe frame of every shot, then every shot in order.lst's order. Upload each shot as soon as it
# is encoded. Start no rendering after DEADLINE (epoch seconds, $1), then encode, upload and exit so the box goes idle.
# Files: /workspace/pkg2/{order.list,probe.lst,urls/<key>.url,urls/src_<beats|moves>.txt}
exec >> /workspace/pkg2/run.log 2>&1
DEADLINE=$1
W=/workspace/pkg2; U=$W/urls; P=$W/gpu_pkg2
export BLENDER=/workspace/blender/blender-5.3.0-linux-x64/blender
log() { echo "$(date -u +%H:%M:%S) $*"; }
put() {   # put <file> <key>: PUT to the presigned URL for <key>, at most 3 tries
  local url code i; url=$(cat "$U/$2.url")
  for i in 1 2 3; do
    code=$(curl -sS -m 900 -o /dev/null -w '%{http_code}' -X PUT -H 'Content-Type: application/octet-stream' \
      -H 'If-None-Match: *' --data-binary @"$1" "$url")
    log "PUT $2 $(stat -c %s "$1") bytes -> $code"
    case "$code" in 200|412) touch "$U/$2.done"; return 0 ;; esac
    sleep 10
  done
  return 1
}
upload_ready() {   # tar and upload every encoded shot not yet sent
  local id
  for id in $(sed 's/#.*//' "$P/00_order.list" | awk 'NF == 4 {print $1}'); do
    [ -s "$P/mp4/$id.mp4" ] && [ ! -e "$U/$id.done" ] || continue
    tar cf "$W/res_$id.tar" -C "$P" "mp4/$id.mp4" && put "$W/res_$id.tar" "$id" && rm -f "$W/res_$id.tar"
  done
}
log "START deadline $(date -u -d @"$DEADLINE" +%H:%M:%S) UTC"
# memory and disk every 15 s, so a crash of the box can be explained afterwards (the first box died without a log)
( while true; do
    echo "$(date -u +%H:%M:%S) cg_cur=$(cat /sys/fs/cgroup/memory.current 2>/dev/null) cg_max=$(cat /sys/fs/cgroup/memory.max 2>/dev/null)" \
      "cg_peak=$(cat /sys/fs/cgroup/memory.peak 2>/dev/null) avail_mb=$(free -m | awk '/Mem:/ {print $7}')" \
      "top=$(ps -eo rss,comm --sort=-rss | sed -n 2,4p | awk '{printf "%s:%dMB ", $2, $1/1024}')"
    sync; sleep 15
  done >> "$W/mem.log" 2>&1 ) &
MEMLOG=$!
trap 'kill $MEMLOG 2> /dev/null' EXIT   # the box only auto-pauses once nothing of ours is left running

# 1. system libraries and ffmpeg (only /workspace survives a box), in the background while the packages download
export DEBIAN_FRONTEND=noninteractive
( apt-get update -qq && apt-get install -y -qq --no-install-recommends xz-utils libxi6 libxrender1 libxkbcommon0 \
    libsm6 libice6 libgl1 libegl1 libxxf86vm1 libxfixes3 libxext6 libx11-6 libglu1-mesa ffmpeg python3 \
    > "$W/apt.log" 2>&1; echo "APT_DONE $?" >> "$W/apt.log" ) &
APT=$!

# 2. the two packages, checked
cd "$W"
for t in beats moves; do
  [ -s "prize_pkg2_$t.tar" ] || curl -fsSL -m 900 -o "prize_pkg2_$t.tar" "$(cat "$U/src_$t.txt")" || { log "DOWNLOAD FAILED $t"; exit 4; }
done
printf '%s  %s\n%s  %s\n' \
  7d2bea0a30d53aa9699b4f3272af406bbe4dc50640e5f5ee2e751116037888da prize_pkg2_beats.tar \
  91d7adb79ebcdd2280bb2bbb0db41a54de49574994be5642e8f44ce216071041 prize_pkg2_moves.tar | sha256sum -c \
  || { log "CHECKSUM FAILED"; exit 4; }
[ -d "$P/blend/moves" ] || { tar xf prize_pkg2_beats.tar && tar xf prize_pkg2_moves.tar; }
cd "$P"
if [ ! -d lists_off ]; then   # first start only: the manifests list beats.list and moves.list, set aside below
  { sha256sum -c --quiet MANIFEST.sha256 && sha256sum -c --quiet MANIFEST_beats.sha256; } || { log "MANIFEST FAILED"; exit 4; }
fi
mkdir -p lists_off && mv -f beats.list moves.list lists_off/ 2>/dev/null
cp "$W/order.list" 00_order.list && cp "$W/probe.lst" probe.lst
wait "$APT"; tail -1 "$W/apt.log"
command -v ffmpeg > /dev/null || { log "NO FFMPEG"; exit 2; }
"$BLENDER" -b --factory-startup -P check_gpu.py > "$W/check.log" 2>&1 || { log "NO OPTIX"; tail -5 "$W/check.log"; exit 3; }
nvidia-smi -L; df -h /workspace | tail -1
log "SETUP DONE"

# 3. probe: one frame of every shot, kept for the full run; uploaded for checking while the run goes on
pids=()
for i in 0 1; do
  CUDA_VISIBLE_DEVICES=0 "$BLENDER" -b --factory-startup -P render_queue.py -- --worker "$i" --device OPTIX \
    --lists probe.lst > "$W/probe_$i.log" 2>&1 &
  pids+=($!); sleep 20
done
for p in "${pids[@]}"; do wait "$p"; done
grep -h "^FRAME" "$W"/probe_*.log
mkdir -p "$W/probe_out"
while read -r id blend f _; do
  cp "frames/$id/$(printf %04d "$f").png" "$W/probe_out/${id}_$(printf %04d "$f").png" 2> /dev/null || log "PROBE MISSING $id"
done < probe.lst
log "PROBE DONE"
( cd "$W" && tar cf probe.tar probe_out probe_0.log probe_1.log check.log && put probe.tar probe ) &
PROBE_UP=$!

# 4. the full run, with the deadline watchdog and the uploads
./run_gpu.sh run > "$W/main.log" 2>&1 &
RUN=$!
log "RUN STARTED"
stopped=0
while kill -0 "$RUN" 2> /dev/null; do
  upload_ready
  if [ "$(date +%s)" -ge "$DEADLINE" ]; then
    log "DEADLINE: stopping the render workers"; stopped=1
    pkill -f render_queue.py; sleep 10; pkill -9 -f render_queue.py
    break
  fi
  sleep 30
done
wait "$RUN" 2> /dev/null
tail -3 "$W/main.log"
./run_gpu.sh encode >> "$W/main.log" 2>&1
upload_ready
./run_gpu.sh status > "$W/status.txt" 2>&1; cat "$W/status.txt"
wait "$PROBE_UP"   # the probe upload (a bare wait would also wait for the memory logger)
tar cf "$W/logs.tar" -C "$W" run.log main.log status.txt apt.log check.log probe_0.log probe_1.log mem.log -C "$P" logs
put "$W/logs.tar" logs
log "ALL_DONE stopped_at_deadline=$stopped"
