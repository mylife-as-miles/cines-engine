"""clip_check.py a.mp4 [b.mp4 used_frames_of_a] out.png : looks at clips one frame at a time (never more than two in memory). Prints length, brightness and movement; with two clips also how the cut joins."""
import sys, cv2, numpy as np
def frames(f):
    c = cv2.VideoCapture(f)
    while True:
        k, x = c.read()
        if not k: return
        yield x
small = lambda x: cv2.resize(x, (960, 540), interpolation=cv2.INTER_AREA)
grey = lambda x: cv2.cvtColor(x, cv2.COLOR_BGR2GRAY).astype(np.int16)
def walk(f, want):
    n = 0; last = None; ch = []; mean = []; keep = {}
    for x in frames(f):
        s = small(x); g = grey(s)
        if last is not None: ch.append(float(np.abs(g - last).mean()))
        mean.append(float(g.mean())); last = g
        if n in want: keep[n] = s
        n += 1
    print(f.split('/')[-1], n, 'frames; mean', round(min(mean), 1), '-', round(max(mean), 1), '; change per frame', round(min(ch), 2), round(float(np.median(ch)), 2), round(max(ch), 2), 'largest at', int(np.argmax(ch)) + 1)
    return n, keep
if len(sys.argv) == 3:
    n = int(cv2.VideoCapture(sys.argv[1]).get(7)); w = [round(i * (n - 1) / 5) for i in range(6)]; n, k = walk(sys.argv[1], set(w)); p = [k[i] for i in w]
    cv2.imwrite(sys.argv[2], np.vstack([np.hstack(p[i:i + 2]) for i in (0, 2, 4)]))
else:
    u = int(sys.argv[3]); _, a = walk(sys.argv[1], {u - 1, u - 2}); _, b = walk(sys.argv[2], {0}); print('across the cut', round(float(np.abs(grey(a[u - 1]) - grey(b[0])).mean()), 2), 'before it', round(float(np.abs(grey(a[u - 1]) - grey(a[u - 2])).mean()), 2)); cv2.imwrite(sys.argv[4], np.hstack([a[u - 1], b[0]]))
