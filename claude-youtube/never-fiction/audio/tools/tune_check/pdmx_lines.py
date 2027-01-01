"""PDMX (254,000 public-domain and CC0 scores from MuseScore) -> the top line of every part, as steps and lengths: pdb/{S.i1,L.f4,off.npy,names.json}
reads the tar from stdin; nothing is unpacked to disk"""
import os, sys, json, time
import numpy as np
f = sys.stdin.buffer; B = os.environ.get('TUNES', 'out/tunes') + '/pdb/'
STEP = dict(C=0, D=1, E=2, F=3, G=4, A=5, B=6); ACC = {'#': 1, 'b': -1, '-': -1, 'x': 2}
SHARP = [0, 0, 1, 1, 2, 3, 3, 4, 4, 5, 6, 6]


def step(p, s):
    if s and s[0] in STEP:
        k = STEP[s[0]]; base = [0, 2, 4, 5, 7, 9, 11][k]; o = round((p - base) / 12)
        if abs(p - base - 12 * o) <= 2: return k + 7 * o
    return SHARP[p % 12] + 7 * (p // 12)


def line(notes):
    ev = sorted((n['time'], -n['pitch'], n['duration'], n.get('pitch_str')) for n in notes if not n.get('is_grace') and n['duration'] > 0)
    S, T = [], []; end, top, last = -1, -1, -1
    for t, mp, d, s in ev:
        p = -mp
        if t == last or (t < end and p < top): continue                                       # a lower voice under a sounding note
        last = t; v = step(p, s); end, top = t + d, p
        if S and S[-1] == v: continue                                                          # repeated notes are joined
        S.append(v); T.append(t)
    if len(S) < 8: return None
    T.append(max(end, T[-1] + 1)); return np.array(S), np.maximum(np.diff(T), 1)


fs, fl = open(B + 'S.i1', 'wb'), open(B + 'L.f4', 'wb'); off, names, n, t0, bad = [0], [], 0, time.time(), 0
while True:
    h = f.read(512)
    if len(h) < 512 or h == b'\0' * 512: break
    name = h[:100].split(b'\0')[0].decode('utf8', 'replace'); size = int(h[124:136].split(b'\0')[0].strip() or b'0', 8); left = size + (512 - size % 512) % 512
    if h[257:262] == b'ustar' and h[345]: name = h[345:500].split(b'\0')[0].decode('utf8', 'replace') + '/' + name
    if name.startswith('PDMX/data') and size:
        b = f.read(left); n += 1
        try:
            d = json.loads(b[:size]); q = d.get('resolution') or 480
            for k, tr in enumerate(d['tracks'][:12]):
                if tr.get('is_drum'): continue
                r = line(tr['notes'])
                if r is None: continue
                fs.write(r[0].clip(-127, 127).astype(np.int8).tobytes()); fl.write(np.log2(r[1] / q).astype(np.float32).tobytes()); off.append(off[-1] + len(r[0]))
                names.append([(d['metadata'].get('title') or '')[:90], name[10:], k])
        except Exception as e: bad += 1
        if n % 20000 == 0: print(n, len(names), off[-1], round(time.time() - t0), 's', flush=True)
        continue
    while left > 0:
        c = f.read(min(left, 1 << 20))
        if not c: break
        left -= len(c)
    if name.startswith('PDMX/mxl') or name.startswith('PDMX/pdf') or name.startswith('PDMX/mid'): break
fs.close(); fl.close(); np.save(B + 'off.npy', np.array(off)); json.dump(names, open(B + 'names.json', 'w')); print('done', n, 'scores', len(names), 'lines', off[-1], 'notes', bad, 'bad', round(time.time() - t0), 's', flush=True)
