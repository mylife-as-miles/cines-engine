"""Run feat.feats over the whole master v2 -> feats.csv + tiles.npz"""
import sys, av, numpy as np, csv
sys.path.insert(0, '/dev/shm/mw/smear'); sys.path.insert(0, '/dev/shm/mw/lib')
import feat, frames, cv2
cv2.setNumThreads(1)
c = av.open(frames.MASTER); s = c.streams.video[0]
s.codec_context.thread_count = 1
keys = None; rows = []; T = {}
for i, f in enumerate(c.decode(s)):
    rgb = f.to_ndarray(format='rgb24')
    o, t = feat.feats(rgb)
    if keys is None:
        keys = list(o); T = {k: [] for k in t}
    rows.append([i] + [round(o[k], 5) for k in keys])
    for k in t: T[k].append(t[k].astype(np.float32))
    if i % 200 == 0: print(i, flush=True)
with open('/dev/shm/mw/smear/feats.csv', 'w') as fh:
    w = csv.writer(fh); w.writerow(['frame'] + keys); w.writerows(rows)
np.savez_compressed('/dev/shm/mw/smear/tiles.npz', **{k: np.stack(v) for k, v in T.items()})
print('done', len(rows))
