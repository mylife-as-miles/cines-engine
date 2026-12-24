"""Splice a re-encoded closed GOP into an H.264 .mov by packet copy.
usage: splice.py MASTER.mov SEG.mp4 FIRST_FRAME OUT.mov"""
import av, sys
src, segp, first, outp = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
seg = av.open(segp); sv = seg.streams.video[0]
segpk = [p for p in seg.demux(sv) if p.size]
n = len(segpk)
inp = av.open(src); iv = inp.streams.video[0]; ia = inp.streams.audio[0]
assert iv.codec_context.extradata == sv.codec_context.extradata, 'avcC differs'
assert iv.time_base == sv.time_base, (iv.time_base, sv.time_base)
dur = round(1 / (iv.time_base * iv.average_rate))
out = av.open(outp, 'w', format='mov', options={'movflags': 'faststart'})
ov = out.add_stream_from_template(iv); oa = out.add_stream_from_template(ia)
k = 0; last_dts = None; orig_pts = []; replaced = 0
for p in inp.demux(iv, ia):
    if not p.size: continue
    if p.stream is ia:
        p.stream = oa; out.mux(p); continue
    if k == first: assert p.is_keyframe, 'GOP start is not a keyframe'
    if k == first + n: assert p.is_keyframe, 'next GOP start is not a keyframe'
    if first <= k < first + n:
        orig_pts.append(p.pts // dur)
        q = segpk[k - first]
        q.pts = q.pts + first * dur; q.dts = q.dts + first * dur
        q.stream = ov; p = q; replaced += 1
    else:
        p.stream = ov
    assert last_dts is None or p.dts > last_dts, ('dts not increasing', k, p.dts, last_dts)
    last_dts = p.dts
    out.mux(p); k += 1
out.close()
print('video packets', k, 'replaced', replaced, 'frame duration', dur)
print('original GOP shows frames', min(orig_pts), '..', max(orig_pts), 'count', len(set(orig_pts)))
