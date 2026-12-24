"""Per-range check sheets + smear_final.jpg.
python3 -I mk_sheets.py cand.json [start-filter ...]
For each grade-2/3 range: left 3 frames at 640x360 (first, worst, last), right two
full-resolution 960x540 crops (worst frame, and a second frame), all labelled."""
import sys, json, cv2, numpy as np
sys.path.insert(0, '/dev/shm/mw/lib')
import frames

sm = np.load('/dev/shm/mw/smear/score2.npy')
T = np.load('/dev/shm/mw/smear/tiles.npz')
L = frames.log()

def put(im, txt, org=(0, 0), scale=0.6, th=1):
    (tw, tht), _ = cv2.getTextSize(txt, cv2.FONT_HERSHEY_SIMPLEX, scale, th)
    x, y = org
    cv2.rectangle(im, (x, y), (x + tw + 10, y + tht + 10), (0, 0, 0), -1)
    cv2.putText(im, txt, (x + 5, y + tht + 5), cv2.FONT_HERSHEY_SIMPLEX, scale, (255, 255, 255), th, cv2.LINE_AA)

def worst(d):
    if 'worst' in d: return d['worst']
    a, b = d['start'], d['end']
    return a + int(np.argmax(sm[a:b + 1]))

def centre(d, f):
    if d.get('crop'): return d['crop']
    if d.get('where'):
        x0, y0, x1, y1 = d['where']; return ((x0 + x1) // 2, (y0 + y1) // 2)
    t = T['unl'][f] + T['streak'][f]
    r, c = np.unravel_index(np.argmax(t), t.shape)
    return (int((c + 0.5) * 320), int((r + 0.5) * 270))

def crop(rgb, cx, cy, w=960, h=540):
    x0 = int(np.clip(cx - w // 2, 0, 1920 - w)); y0 = int(np.clip(cy - h // 2, 0, 1080 - h))
    return rgb[y0:y0 + h, x0:x0 + w], (x0, y0)

def bgr(a): return cv2.cvtColor(a, cv2.COLOR_RGB2BGR).copy()

def sheet(d, out):
    a, b = d['start'], d['end']; wf = worst(d)
    show = d.get('show') or sorted(set([a, wf, b]))
    while len(show) < 3: show.append(show[-1])
    hdr = 34
    S = np.full((hdr + 1088, 640 + 6 + 960, 3), 25, np.uint8)
    head = '%d-%d  grade %d  %s' % (a, b, d['grade'], d['what'])
    cv2.putText(S, head[:118], (6, 23), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (255, 255, 255), 1, cv2.LINE_AA)
    cache = {}
    def get(f):
        if f not in cache: cache[f] = frames.read(f, 1)[0]
        return cache[f]
    for k, f in enumerate(show[:3]):
        im = bgr(cv2.resize(get(f), (640, 360), interpolation=cv2.INTER_AREA))
        put(im, '%d%s  %s' % (f, ' worst' if f == wf else '', L[f]['moment'][:30]), scale=0.5)
        S[hdr + k * 364:hdr + k * 364 + 360, :640] = im
    second = d.get('second') or (show[0] if show[0] != wf else show[-1])
    for k, f in enumerate([wf, second]):
        cx, cy = centre(d, f)
        c, (x0, y0) = crop(get(f), cx, cy)
        c = bgr(c)
        put(c, '%d full-size crop x%d-%d y%d-%d' % (f, x0, x0 + 960, y0, y0 + 540), scale=0.55)
        S[hdr + k * 548:hdr + k * 548 + 540, 646:] = c
    cv2.imwrite(out, S, [cv2.IMWRITE_JPEG_QUALITY, 85])
    return wf

if __name__ == '__main__':
    C = json.load(open(sys.argv[1]))
    only = set(int(x) for x in sys.argv[2:])
    for d in C:
        if d['grade'] < 2: continue
        if only and d['start'] not in only: continue
        out = '/dev/shm/mw/smear/sheets/g%d_%04d-%04d.jpg' % (d['grade'], d['start'], d['end'])
        wf = sheet(d, out)
        print(out, wf, flush=True)
