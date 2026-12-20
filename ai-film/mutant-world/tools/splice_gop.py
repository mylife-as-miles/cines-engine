"""Replace one closed GOP of an H.264 .mov by packet copy, leaving every other
frame and the audio bit-identical.

Used on 20 December to fix the grip at frames 450-455 of the FOOTHOLD master:
frame 452 (a morphing in-between with two hands) was replaced by a hold of 451,
and only the GOP that holds it (frames 420-467, between the keyframes at 420 and
468) was re-encoded.

1. Find the GOP: the keyframes around the frame to fix.
     ffprobe -v error -select_streams v:0 -show_entries packet=pts_time,flags \
       -of csv=p=0 MASTER.mov | awk -F, '$2 ~ /K/ {print int($1*24+0.5)}'
2. Re-encode only that GOP with the master's own x264 settings (read them with
   the "x264 - core" string in its first frame). For the FOOTHOLD master
   (x264 core 164, ffmpeg's -preset fast -tune animation -crf 14.5):
     ffmpeg -i MASTER.mov -filter_complex "[0:v]select='between(n\\,420\\,467)',
       setpts=N/(24*TB),split[a][b];[a][b]freezeframes=first=32:last=32:replace=31[v]"
       -map "[v]" -r 24 -c:v libx264 -preset fast -tune animation -crf 14.5
       -profile:v high -level:v 4.1 -g 48 -pix_fmt yuv420p -x264-params threads=7
       -an seg.mp4
   (first/last/replace count from the GOP's first frame: 452 is 32, 451 is 31.)
3. Splice (this script; it refuses if the avcC or time base differ, if the GOP
   does not start and end on keyframes, or if decode times stop increasing):
     python3 -I splice_gop.py MASTER.mov seg.mp4 420 OUT.mov
4. Check: framemd5 of OUT against MASTER differs only inside the GOP; the
   audio md5 is the same; a decode with -xerror -err_detect explode is clean.

Needs PyAV (the system python3 has it). The output needs its own disk room;
/dev/shm works when the disk is full.
"""
import sys

import av

src, segp, first, outp = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
seg = av.open(segp)
sv = seg.streams.video[0]
segpk = [p for p in seg.demux(sv) if p.size]
n = len(segpk)
inp = av.open(src)
iv = inp.streams.video[0]
ia = inp.streams.audio[0]
assert iv.codec_context.extradata == sv.codec_context.extradata, 'avcC differs'
assert iv.time_base == sv.time_base, (iv.time_base, sv.time_base)
dur = round(1 / (iv.time_base * iv.average_rate))
out = av.open(outp, 'w', format='mov', options={'movflags': 'faststart'})
ov = out.add_stream_from_template(iv)
oa = out.add_stream_from_template(ia)
k = 0
last_dts = None
orig_pts = []
replaced = 0
for p in inp.demux(iv, ia):
    if not p.size:
        continue
    if p.stream is ia:
        p.stream = oa
        out.mux(p)
        continue
    if k == first:
        assert p.is_keyframe, 'GOP start is not a keyframe'
    if k == first + n:
        assert p.is_keyframe, 'next GOP start is not a keyframe'
    if first <= k < first + n:
        orig_pts.append(p.pts // dur)
        q = segpk[k - first]
        q.pts = q.pts + first * dur
        q.dts = q.dts + first * dur
        q.stream = ov
        p = q
        replaced += 1
    else:
        p.stream = ov
    assert last_dts is None or p.dts > last_dts, ('dts not increasing', k, p.dts, last_dts)
    last_dts = p.dts
    out.mux(p)
    k += 1
out.close()
print('video packets', k, 'replaced', replaced, 'frame duration', dur)
print('original GOP shows frames', min(orig_pts), '..', max(orig_pts), 'count', len(set(orig_pts)))
