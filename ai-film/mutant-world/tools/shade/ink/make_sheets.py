"""make_sheets.py : pass over every inked frame in playback order (timing, determinism, hold checks)
and the review sheets: picks.jpg, sheets/<a>_<b>.jpg, overview.jpg, motion_2555.jpg."""
import os, sys, time, hashlib, json, cv2, numpy as np
sys.path.insert(0, '/dev/shm/mw/ink'); sys.path.insert(0, '/dev/shm/mw/lib')
import frames as F, ink_frames as IF
cv2.setNumThreads(1)
OUT = '/dev/shm/mw/ink'
ST = sorted({(c['a'], c['b']) for c in IF.S})
# the most chaotic inked frame of each stretch (overview, and the middle row of each stretch sheet)
CHAOS = {2336: 2340, 2370: 2371, 2426: 2432, 2470: 2473, 2489: 2493, 2557: 2559, 2693: 2694, 2714: 2718,
         2750: 2751, 2850: 2850, 2874: 2878, 2890: 2890, 2894: 2894, 2908: 2910, 2950: 2952}
T = 640; TH = T * 9 // 16
thumbs = {}; times = {}; hashes = {}; shash = {}


def lab(img, s, col=(255, 255, 255)):
    cv2.putText(img, s, (8, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 0, 0), 4)
    cv2.putText(img, s, (8, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.75, col, 2)
    return img


def runs(ids):
    out = []
    for i in sorted(ids):
        if out and i == out[-1][-1] + 1:
            out[-1].append(i)
        else:
            out.append([i])
    return out


# ---- the pass, in playback order, run by run
for a, b in ST:
    for run in runs(IF.IMPACT[a][0]):
        src = F.read(run[0], len(run))
        for i, x in zip(run, src):
            t = time.time(); y = IF.apply(i, x); times[i] = time.time() - t
            assert y.shape == (1080, 1920, 3) and y.dtype == np.uint8
            hashes[i] = hashlib.md5(y.tobytes()).hexdigest(); shash[i] = hashlib.md5(x.tobytes()).hexdigest()
            thumbs[i] = (cv2.resize(x, (T, TH), interpolation=cv2.INTER_AREA), cv2.resize(y, (T, TH), interpolation=cv2.INTER_AREA))
        del src
    print(a, b, IF.IMPACT[a][0], 'max %.2fs' % max(times[i] for i in IF.IMPACT[a][0]), flush=True)
assert set(times) == IF.FRAMES
# a grade-3 frame left to the main look comes back untouched
x = F.read(2576, 1)[0]
print('2576 untouched', IF.apply(2576, x) is x)
# determinism: three frames again out of order, one of them held
for i in (2339, 2562, 2952):
    y = IF.apply(i, F.read(i, 1)[0])
    print('determinism', i, hashlib.md5(y.tobytes()).hexdigest() == hashes[i])
for i in sorted(IF.FRAMES):
    k = IF.key_of(i)
    if k != i:
        print('hold %d on %d: source same %s, ink same %s' % (i, k, shash[i] == shash[k], hashes[i] == hashes[k]))
print('frames %d  time mean %.2f max %.2f (frame %d)' % (len(times), np.mean(list(times.values())), max(times.values()),
                                                         max(times, key=times.get)))
json.dump({str(k): round(v, 3) for k, v in times.items()}, open(OUT + '/work/times.json', 'w'))
gap = lambda h, w, v=18: np.full((h, w, 3), v, np.uint8)

# ---- per stretch: first, most chaotic, last inked frame, before | after
for a, b in ST:
    pick = IF.IMPACT[a][0]; w = CHAOS[a]
    rows = []
    for i in dict.fromkeys((pick[0], w, pick[-1])):
        bx, ax = thumbs[i]
        fl = ' flash' if IF.key_of(i) in IF._BY[i]['flash'] else ''
        rows.append(np.hstack([lab(bx.copy(), '%d before' % i), gap(TH, 6),
                               lab(ax.copy(), '%d after%s%s' % (i, fl, ' (most chaotic)' if i == w else ''))]))
        rows.append(gap(6, rows[-1].shape[1]))
    cv2.imwrite(OUT + '/sheets/%d_%d.jpg' % (a, b), cv2.cvtColor(np.vstack(rows[:-1]), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])

# ---- overview: one per stretch, the most chaotic
tiles = [lab(thumbs[CHAOS[a]][1].copy(), '%d' % CHAOS[a]) for a, b in ST]
grid = [np.hstack(sum([[t, gap(TH, 6)] for t in tiles[r:r + 5]], [])[:-1]) for r in range(0, 15, 5)]
cv2.imwrite(OUT + '/overview.jpg', cv2.cvtColor(np.vstack(sum([[g, gap(6, g.shape[1])] for g in grid], [])[:-1]), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])

# ---- picks: every grade-3 frame of each stretch (source), the inked ones framed in red
TW, TT, COLS = 190, 107, 10
blocks = []
for a, b in ST:
    pick, flash, why = IF.IMPACT[a]
    head = gap(30, COLS * (TW + 4), 30)
    cv2.putText(head, '%d-%d  ink %s : %s' % (a, b, ', '.join('%d-%d' % (r[0], r[-1]) for r in runs(pick)), why),
                (6, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (235, 235, 235), 1)
    tl = []
    for i in range(a, b + 1):
        s = cv2.cvtColor(cv2.imread(OUT + '/work/half/%d.jpg' % i), cv2.COLOR_BGR2RGB)
        s = cv2.resize(s, (TW, TT), interpolation=cv2.INTER_AREA)
        if i in IF.FRAMES:
            fl = IF.key_of(i) in IF._BY[i]['flash']
            s = cv2.copyMakeBorder(s[4:-4, 4:-4], 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=(230, 30, 40))
            lab(s, '%d INK%s' % (i, ' flash' if fl else ''), (255, 220, 220))
        else:
            s = (s * 0.55).astype(np.uint8)
            lab(s, '%d' % i, (170, 170, 170))
        tl.append(np.pad(s, ((2, 2), (2, 2), (0, 0))))
    while len(tl) % COLS:
        tl.append(gap(TT + 4, TW + 4, 0))
    blocks.append(head)
    blocks += [np.hstack(tl[r:r + COLS]) for r in range(0, len(tl), COLS)]
    blocks.append(gap(8, COLS * (TW + 4), 0))
cv2.imwrite(OUT + '/picks.jpg', cv2.cvtColor(np.vstack(blocks), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])

# ---- motion 2555-2568: the cut from the main look into ink and back (master frames stand in for the main look)
src = F.read(2555, 14)
mt = []
for i, x in zip(range(2555, 2569), src):
    y = IF.apply(i, x)
    k = IF.key_of(i) if i in IF.FRAMES else None
    tag = ('%d ink%s' % (i, '' if k == i else ' = %d' % k)) if i in IF.FRAMES else '%d master' % i
    if k is not None and k in IF._BY[i]['flash']:
        tag += ' flash'
    mt.append(lab(cv2.resize(y, (480, 270), interpolation=cv2.INTER_AREA), tag))
while len(mt) % 4:
    mt.append(gap(270, 480))
grid = [np.hstack(sum([[t, gap(270, 4)] for t in mt[r:r + 4]], [])[:-1]) for r in range(0, len(mt), 4)]
cv2.imwrite(OUT + '/motion_2555.jpg', cv2.cvtColor(np.vstack(sum([[g, gap(4, g.shape[1])] for g in grid], [])[:-1]), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
if os.path.exists(OUT + '/motion_2557.jpg'):
    os.remove(OUT + '/motion_2557.jpg')   # the old tram sheet (2580-2591, frames no longer inked)

# ---- all inked frames, small
al = [lab(cv2.resize(thumbs[i][1], (320, 180), interpolation=cv2.INTER_AREA), str(i)) for i in sorted(thumbs)]
while len(al) % 8:
    al.append(gap(180, 320))
cv2.imwrite(OUT + '/work/all_after.jpg', cv2.cvtColor(np.vstack([np.hstack(al[r:r + 8]) for r in range(0, len(al), 8)]), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
