"""G4: hang the FIRST ship (the iron airship of reference R07) high in the night sky over the burning city,
take frames 144-309 of out/takes/G/G4_t1.mp4 (cut 0:20.9-0:27.8). Free local edit: numpy/scipy/PIL + ffmpeg pipes.

  build_g4_ship.py sprite                     key the R07 hero view off its grey sheet -> ship_r07_hero.png
  build_g4_ship.py mock 170,205,280           stills of single take frames -> mock_<f>.png
  build_g4_ship.py render                     whole take -> out/takes/G/G4_t1_ship.mp4 (G4 audio copied)

A fleet of seven R07 ships (FLEET): the lead ~296 px wide (20% of frame) in the open sky upper-left, bow toward
the city, and six smaller, farther ones behind it (more haze, softness, fainter hatches, less drift). All are
locked to the moon (the camera only drifts in 144-192, shakes with the guns in 193-220, holds in 221-309),
plus a slow 0.02 px/frame drift. Ship = sheet greyscale graded to dark iron, cold moon rim from the upper
right, warm firelight on the underside from the city (flickers with the city's fire), lit hatches, hazed to
the local sky, softened, plate grain passed through. Depth: everything brighter than (or much darker than)
the local sky model occludes it (smoke, trails, arcs, burst, city, hand, head); thin smoke partly.
Only pixels inside the ship's box (plus 6 px) can change; every other frame is copied through.
"""
import numpy as np, sys, subprocess, os
from PIL import Image
from scipy import ndimage as ndi

R = '/home/user/cines-engine/ai-film/crownfall-runtime'
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = f'{R}/out/takes/G/G4_t1.mp4'
DST = f'{R}/out/takes/G/G4_t1_ship.mp4'
SHEET = f'{R}/out/refs/R07.png'
SPRITE = f'{R}/out/refs/crop/ship_r07_hero.png'   # derived from R07; out/ is not committed
SPRITE_SIDE = f'{R}/out/refs/crop/ship_r07_side.png'
W, H = 1470, 630
F0, F1 = 144, 309                       # frames that get the ship
SHOTS = [(144, 192, 'A'), (193, 220, 'B'), (221, 309, 'C')]
MOON_REF = np.array([554.4, 117.7])     # moon centroid in shot C (locked-off)
P0 = np.array([262.0, 92.0])            # ship centre (in shot-C coordinates)
SHIP_W = 296.0                          # px, incl. propellers
DRIFT = np.array([0.02, 0.004])         # px per frame (slow drift toward the city)
HAZE = 0.33
PLATE_H = 300                           # rows of the clean-sky ceiling (ships live above this)
PLATE = None
CEIL_MARGIN = 14.0
BLUR = {'A': 0.75, 'B': 0.85, 'C': 0.8}
# lit hatches/ports on the UNMIRRORED full-res crop (x, y)
PORTS = [(820, 582), (1062, 626), (1262, 662), (1432, 698), (1570, 726), (560, 520), (1180, 470)]
PORTS_SIDE = [(410, 348), (595, 348), (770, 348), (950, 348), (1130, 348)]   # on the side-view crop
# The fleet ("Can you make it multiple"): the lead (unchanged) and six farther R07 ships behind it.
# x, y = centre in shot-C coordinates; w = width px; bow 'R' = pointing right (like the lead), 'L' = mirrored
# the other way; rot = degrees, counter-clockwise on screen. Kept out of x 900-1350 (the hand), 30+ px off the moon.
FLEET = [
    dict(name='lead', x=262, y=92, w=296, view='hero', bow='R', rot=0),
    dict(name='M1', x=700, y=53, w=176, view='hero', bow='R', rot=3),
    dict(name='M2', x=292, y=214, w=172, view='side', bow='L', rot=-2),
    dict(name='S1', x=505, y=40, w=112, view='hero', bow='R', rot=-4),
    dict(name='S2', x=1420, y=44, w=112, view='hero', bow='L', rot=-3),
    dict(name='T1', x=450, y=206, w=70, view='hero', bow='R', rot=5),
    dict(name='T2', x=852, y=26, w=76, view='side', bow='R', rot=-1),
]


def shot_of(f):
    for a, b, n in SHOTS:
        if a <= f <= b:
            return n
    return None


# ------------------------------------------------------------------ sprite
def make_sprite():
    im = np.array(Image.open(SHEET).convert('RGB')).astype(np.float32)
    key_view(im[0:885, 0:1948], SPRITE)          # hero 3/4 view only (front view starts at x~1955)
    key_view(im[935:1465, 0:1640], SPRITE_SIDE, gap=(200, 240))  # side view (rear view starts at x~1660)


def key_view(C, path, gap=None):
    h, w = C.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    band = np.zeros((h, w), bool); band[:8] = 1; band[-8:] = 1; band[:, :8] = 1; band[:, -8:] = 1
    med = np.median(C[band], 0)
    ok = band & (np.abs(C - med).max(2) < 10)
    X, Y = xx / w, yy / h
    basis = lambda X, Y: np.stack([np.ones_like(X), X, Y, X * X, X * Y, Y * Y], -1)
    Bk = basis(X[ok], Y[ok]); Ba = basis(X, Y)
    bg = np.stack([Ba @ np.linalg.lstsq(Bk, C[..., c][ok], rcond=None)[0] for c in range(3)], -1)
    d = np.abs(C - bg).max(2)
    Lc = C.mean(2)
    var = ndi.uniform_filter(Lc ** 2, 5) - ndi.uniform_filter(Lc, 5) ** 2
    # colour difference catches hull, chains, cables; variance only where it survives a 2px erosion
    # (so thin cables do not drag a grey band of background with them)
    m = (d > 9) | ndi.binary_erosion(var > 30, np.ones((5, 5)))
    if gap is not None:
        # rigging gap between bags and hull: the sheet's soft shadow there is grey ground, not ship.
        # keep only what is clearly darker than the ground (cables, rails) or strongly textured
        bl = bg.mean(2); y0, y1 = gap
        grey = Lc > bl - 25                    # only dark cables/rails survive here
        rows = np.zeros_like(m); rows[y0:y1] = True
        m &= ~(grey & rows)
    m = ndi.binary_closing(m, np.ones((3, 3)))
    if gap is not None:
        m &= ~(grey & rows)
    holes = ndi.binary_fill_holes(m) & ~m
    hl, _ = ndi.label(holes); hs = np.bincount(hl.ravel())
    m |= np.isin(hl, np.nonzero(hs < 60)[0]) & (hl > 0)      # only pinholes; chain loops stay open
    m = ndi.binary_opening(m, np.ones((3, 3)))
    lab, _ = ndi.label(m); sz = np.bincount(lab.ravel()); sz[0] = 0
    keep = np.isin(lab, np.nonzero(sz >= 0.002 * sz.max())[0]) & (lab > 0)
    alpha = ndi.gaussian_filter(keep.astype(np.float32), 1.0)
    # defringe: edge colour comes from the interior, never from the grey ground
    inner = ndi.binary_erosion(keep, np.ones((5, 5)))
    num = ndi.gaussian_filter(C * inner[..., None], (3, 3, 0)); den = ndi.gaussian_filter(inner.astype(np.float32), 3)[..., None]
    ext = num / np.maximum(den, 1e-4)
    a3 = alpha[..., None]
    un = np.clip((C - (1 - a3) * bg) / np.maximum(a3, 0.05), 0, 255)
    fg = np.where(inner[..., None], C, np.where(den > 0.05, ext, un))
    out = np.dstack([fg, alpha * 255]).clip(0, 255).astype(np.uint8)
    Image.fromarray(out, 'RGBA').save(path)
    print('sprite', path, out.shape, 'coverage', round(float(alpha.mean()), 3))


# ------------------------------------------------------------------ ship look (once, at target size)
def resize_f(a, w, h):
    return np.array(Image.fromarray(a.astype(np.float32), 'F').resize((w, h), Image.LANCZOS))


_SPR = {}


def build_ship(sp):
    """Graded layers for one fleet ship, at its size. The lead (w 296, hero, bow R, rot 0) is built exactly
    as the single ship was."""
    path = SPRITE if sp['view'] == 'hero' else SPRITE_SIDE
    if path not in _SPR:
        _SPR[path] = np.array(Image.open(path)).astype(np.float32) / 255
    S = _SPR[path]
    mirror = sp['bow'] == 'R'                                # sheet views have the bow on the left
    if mirror:
        S = S[:, ::-1]
    sh, sw = S.shape[:2]
    w = int(round(sp['w'])); h = int(round(sh * w / sw))
    kf = sp['w'] / SHIP_W                                    # 1 for the lead, smaller = farther
    a = np.clip(resize_f(S[..., 3], w, h), 0, 1)
    prem = np.stack([resize_f(S[..., c] * S[..., 3], w, h) for c in range(3)], -1)
    # lit hatches (before rotation, so they turn with the ship)
    ports = np.zeros((h, w), np.float32)
    k = w / sw
    ps = 1.0 if kf >= 1 else max(0.55, kf ** 0.5)
    for (px, py) in (PORTS if sp['view'] == 'hero' else PORTS_SIDE):
        cx = ((sw - 1 - px) if mirror else px) * k; cy = py * k
        ports += np.exp(-(((np.arange(w)[None] - cx) / (1.1 * ps)) ** 2 + ((np.arange(h)[:, None] - cy) / (0.8 * ps)) ** 2))
    if sp['rot']:
        rot = lambda arr: ndi.rotate(arr, sp['rot'], reshape=True, order=1)
        a = np.clip(rot(a), 0, 1); prem = rot(prem); ports = rot(ports)
        h, w = a.shape
    rgb = np.clip(prem / np.maximum(a[..., None], 1e-3), 0, 1) * (a[..., None] > 1e-3)
    lum = rgb @ np.array([0.30, 0.59, 0.11])                 # greyscale: the violet disc goes neutral
    yy, xx = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]
    base = (lum ** 1.3)[..., None] * 0.70 * 255 * np.array([0.80, 0.90, 1.0])
    upper = np.clip(1 - yy / 0.55, 0, 1)                     # moon from above / upper right
    base *= (0.75 + 0.45 * upper[..., None])
    sft = lambda arr, dy, dx: ndi.shift(arr, (dy, dx), order=1)
    rim_moon = np.clip(a - sft(a, 1.6, -1.2), 0, 1)           # edges facing up / right
    rim_moon = ndi.gaussian_filter(rim_moon, 0.6) * (0.45 + 0.55 * lum)
    rim_fire = np.clip(a - sft(a, -1.6, -1.0), 0, 1)          # edges facing down / right (city side)
    lowg = np.clip((yy - 0.50) / 0.50, 0, 1) * (0.45 + 0.55 * xx)
    moon = rim_moon[..., None] * np.array([115, 135, 165]) * 1.0
    fire = (lowg * (0.25 + 0.75 * lum) * 0.50 + ndi.gaussian_filter(rim_fire, 0.8) * 0.18)[..., None] * np.array([95, 48, 16])
    ports = np.clip(ports, 0, 1) * a
    far = 1 - min(kf, 1.0)
    return dict(a=a, base=base, moon=moon, fire=fire * (0.6 + 0.4 * min(kf, 1.0)), ports=ports, w=w, h=h,
                haze=HAZE + 0.36 * far, blur_add=0.55 * far, port_gain=0.85 * (0.35 + 0.65 * min(kf, 1.0)),
                kf=min(kf, 1.0), name=sp['name'], c0=np.array([sp['x'], sp['y']], float))


# ------------------------------------------------------------------ per-frame pieces
def moon_centroid(F):
    win = F[70:150, 510:610]
    L = win.mean(2); sat = win.max(2) - win.min(2)
    m = (L > 150) & (sat < 60)
    lab, n = ndi.label(m)
    if not n:
        return None
    sz = np.bincount(lab.ravel())[1:]; mm = lab == (np.argmax(sz) + 1)
    ys, xs = np.nonzero(mm); wt = L[mm] - 150
    return np.array([(xs * wt).sum() / wt.sum() + 510, (ys * wt).sum() / wt.sum() + 70])


def fire_level(F):
    reg = F[100:330, 450:1000]
    return float(np.clip(reg[..., 0] - reg[..., 2], 0, None).mean())


def track(frames_moon):
    """frames_moon: dict f -> centroid. Smooth A and C (drift / locked), keep B raw (gun shake)."""
    pos = {}
    for a, b, n in SHOTS:
        fs = list(range(a, b + 1))
        arr = np.array([frames_moon[f] for f in fs])
        if n != 'B':
            arr = ndi.gaussian_filter1d(arr, 2.0 if n == 'A' else 3.0, axis=0, mode='nearest')
        for f, p in zip(fs, arr):
            pos[f] = p
    return pos


def sky_model(Fr):
    L = Fr.mean(2)
    def nconv(wgt, s):
        num = ndi.gaussian_filter(Fr * wgt[..., None], (s, s, 0)); den = ndi.gaussian_filter(wgt, s)
        return num / np.maximum(den[..., None], 1e-4), den
    w0 = (L < 70).astype(np.float32)
    S0, d0 = nconv(w0, 24)
    S0w, _ = nconv(np.ones_like(w0) * (L < 110), 70)
    S0 = np.where(d0[..., None] > 0.08, S0, S0w)
    L0 = S0.mean(2)
    w1 = ((L < L0 + 10) & (L > L0 - 22)).astype(np.float32)
    S1, d1 = nconv(w1, 16)
    S = np.where(d1[..., None] > 0.10, S1, S0)
    return S


def composite(F, cur, f, P, ship, fire, mc):
    """F: the original frame (sky model + occluders come from it). cur: the frame being built (ships already
    drawn). Returns the new frame, this ship's coverage A' (full frame) and its box."""
    n = shot_of(f)
    w, h = ship['w'], ship['h']
    x0 = P[0] - w / 2; y0 = P[1] - h / 2
    ix, iy = int(np.floor(x0)) - 6, int(np.floor(y0)) - 6
    fx, fy = x0 - (ix + 6), y0 - (iy + 6)
    bw, bh = w + 12, h + 12
    xa, ya, xb, yb = max(0, ix), max(0, iy), min(W, ix + bw), min(H, iy + bh)
    def place(arr):
        pad = np.zeros((bh, bw) + arr.shape[2:], np.float32)
        pad[6:6 + h, 6:6 + w] = arr
        sh = (fy, fx) + (0,) * (arr.ndim - 2)
        return ndi.shift(pad, sh, order=1)
    a = place(ship['a'])
    rx0, ry0, rx1, ry1 = max(0, ix - 80), max(0, iy - 80), min(W, ix + bw + 80), min(H, iy + bh + 80)
    Sroi = sky_model(F[ry0:ry1, rx0:rx1])
    S = Sroi[ya - ry0:yb - ry0, xa - rx0:xb - rx0]
    if PLATE is not None and yb <= PLATE_H:
        S = np.minimum(S, PLATE[ya:yb, xa:xb] + CEIL_MARGIN)
    Fo = F[ya:yb, xa:xb]
    Fb = cur[ya:yb, xa:xb]
    sl = (slice(ya - iy, yb - iy), slice(xa - ix, xb - ix))
    a = a[sl]
    col = (place(ship['base'])[sl] + place(ship['moon'])[sl] + place(ship['fire'])[sl] * fire)
    pt = place(ship['ports'])[sl]
    col = col * (1 - ship['haze']) + S * ship['haze']
    col = col + pt[..., None] * np.array([255, 165, 80]) * ship['port_gain']
    Lsky = Fo.mean(2)
    floor = np.percentile(Fo.reshape(-1, 3)[(Lsky < np.percentile(Lsky, 40)).ravel()], 1, axis=0)
    col = np.maximum(col, floor)
    b = BLUR[n] + ship['blur_add']
    pa = ndi.gaussian_filter(a, b)
    pc = ndi.gaussian_filter(col * a[..., None], (b, b, 0))
    col = pc / np.maximum(pa[..., None], 1e-4); a = pa
    L = Fo.mean(2); Ls = S.mean(2)
    occ_b = np.clip((L - Ls - 5) / 26, 0, 1)
    occ_d = np.clip((Ls - L - 18) / 12, 0, 1)
    occ = ndi.gaussian_filter(np.maximum(occ_b, occ_d), 0.8)
    A = a * (1 - occ)
    yy, xx = np.mgrid[ya:yb, xa:xb]
    A *= np.clip((np.hypot(xx - mc[0], yy - mc[1]) - 30) / 6, 0, 1)      # moon guard
    m = np.clip(2 * occ, 0, 1)[..., None]
    Bk = ndi.gaussian_filter(Fb, (1.0, 1.0, 0)) * (1 - m) + S * m
    out = cur.copy()
    out[ya:yb, xa:xb] = Fb + A[..., None] * (col - Bk)
    Afull = np.zeros((H, W), np.float32); Afull[ya:yb, xa:xb] = A
    return out, Afull, (xa, ya, xb, yb)


def draw_fleet(F, f, fleet, pos, fire):
    """Far ships first, the lead last."""
    cur = F
    A = np.zeros((H, W), np.float32); info = {}
    for sh in sorted(fleet, key=lambda s: s['kf']):
        P = sh['c0'] + (pos[f] - MOON_REF) + DRIFT * sh['kf'] * (f - F0)
        cur, a, box = composite(F, cur, f, P, sh, fire[f], pos[f])
        A = np.maximum(A, a); info[sh['name']] = (P, box)
    return cur, A, info


# ------------------------------------------------------------------ drivers
def read_frames(sel=None):
    vf = ['-vf', f'select=between(n\\,{sel[0]}\\,{sel[1]})', '-vsync', '0'] if sel else []
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC] + vf + ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    while True:
        buf = rd.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        yield np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    rd.wait()


def prepass():
    moon, fire = {}, {}
    stackA = []
    for i, F in enumerate(read_frames((F0, F1))):
        f = F0 + i
        if f <= 192:
            stackA.append(F[:PLATE_H].copy())
        Ff = F.astype(np.float32)
        c = moon_centroid(Ff)
        moon[f] = c if c is not None else moon.get(f - 1, MOON_REF)
        fire[f] = fire_level(Ff)
    pos = track(moon)
    # clean-sky ceiling: the darkest-quarter sky of shot A (no artillery smoke yet), smoothed. Where smoke fills
    # a ship's whole neighbourhood the local sky model would mistake the smoke for sky; it may never exceed this.
    global PLATE
    PLATE = ndi.gaussian_filter(np.percentile(np.stack(stackA), 25, axis=0).astype(np.float32), (12, 12, 0))
    del stackA
    # firelight: each shot relative to its own median, smoothed, clipped
    fl = {}
    for a, b, n in SHOTS:
        fs = list(range(a, b + 1)); v = np.array([fire[f] for f in fs])
        v = ndi.gaussian_filter1d(v / np.median(v), 1.5, mode='nearest')
        for f, x in zip(fs, np.clip(v, 0.8, 2.2)):
            fl[f] = float(x)
    return pos, fl, moon


def main():
    mode = sys.argv[1]
    if mode == 'sprite':
        make_sprite(); return
    if not os.path.exists(SPRITE):
        make_sprite()
    fleet = [build_ship(sp) for sp in FLEET]
    pos, fl, moon = prepass()
    if mode == 'mock':
        want = [int(x) for x in sys.argv[2].split(',')]
        for i, F in enumerate(read_frames((min(want), max(want)))):
            f = min(want) + i
            if f in want:
                O, A, info = draw_fleet(F.astype(np.float32), f, fleet, pos, fl)
                Image.fromarray(np.clip(O + 0.5, 0, 255).astype(np.uint8)).save(f'{HERE}/mock_{f}.png')
                print(f, 'fire', round(fl[f], 2), {k: (v[0].round(1).tolist(), v[1]) for k, v in info.items()})
        return
    tmpv = f'{HERE}/_g4_video.mp4'
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-',
                           '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', tmpv], stdin=subprocess.PIPE)
    n = 0; boxes = {}
    for f, F in enumerate(read_frames()):
        if F0 <= f <= F1:
            O, A, info = draw_fleet(F.astype(np.float32), f, fleet, pos, fl)
            boxes[f] = info
            F = np.clip(O + 0.5, 0, 255).astype(np.uint8)
        wr.stdin.write(F.tobytes()); n += 1
    wr.stdin.close(); wr.wait()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmpv, '-i', SRC, '-map', '0:v', '-map', '1:a', '-c', 'copy', DST], check=True)
    os.remove(tmpv)
    print('frames written', n, '->', DST)
    for f in (F0, 192, 193, 220, 221, F1):
        print(f, {k: (v[0].round(1).tolist(), v[1]) for k, v in boxes[f].items()})


if __name__ == '__main__':
    main()
