"""Hang a light, far-off fleet (ships from the R15 sheet) in the sky of G6's shots after the face:
the shaking hand (409-527), the captain (528-588), the closed hand (589-636) and the banners (637-840).
Ships follow the tracked camera and sink slowly. usage: build_g6_ships.py G6_in.mp4 video_out.mp4 motion.json skydir"""
import numpy as np, sys, json, subprocess
from PIL import Image
from scipy.ndimage import gaussian_filter, shift as ndshift
src, dst, mot, skydir = sys.argv[1:5]
W, H = 1470, 630
M = json.load(open(mot))
SPR = {n: np.array(Image.open(f'{skydir}/ship_{n}.png')).astype(np.float32) / 255 for n in ('hero', 'side')}

def fleet(seed, rows):
    """rows: (n, x0, x1, ylo, yhi, wlo, whi, haze). Deterministic."""
    r = np.random.default_rng(seed); out = []
    for n, x0, x1, ylo, yhi, wlo, whi, hz in rows:
        xs = np.linspace(x0, x1, n) + r.uniform(-0.35, 0.35, n) * (x1 - x0) / max(n - 1, 1)
        for x in xs:
            out.append(dict(sprite='side' if r.uniform() < 0.35 else 'hero', x=float(x),
                            y=float(r.uniform(ylo, yhi)), w=float(r.uniform(wlo, whi)), haze=hz))
    return out

# layouts, far rows first (drawn first, so nearer ships cover them)
HAND = fleet(11, [(9, 830, 1450, 188, 206, 26, 40, .74), (4, 860, 1420, 138, 168, 55, 80, .64), (2, 900, 1350, 82, 108, 95, 118, .56)])
CAPT = [dict(sprite='hero', x=70, y=150, w=58, haze=.68), dict(sprite='side', x=235, y=178, w=44, haze=.72),
        dict(sprite='hero', x=330, y=105, w=78, haze=.62), dict(sprite='side', x=690, y=160, w=50, haze=.70),
        dict(sprite='hero', x=770, y=92, w=68, haze=.64)]
BAN = fleet(23, [(12, 60, 1440, 116, 133, 16, 26, .74), (5, 150, 1350, 78, 104, 34, 50, .64), (3, 300, 1200, 34, 58, 60, 80, .56)])
SINK = 0.08                       # each ship sinks 8% of its width over its shot

def shot_of(f):
    if 409 <= f <= 527: return 'hand'
    if 528 <= f <= 588: return 'captain'
    if 589 <= f <= 636: return 'closed'
    if 637 <= f <= 840: return 'banners'
    return None

def xform(p, s, tx, ty):
    c = np.array([735., 315.])
    q = s * (np.array(p) - c) + c + np.array([tx, ty])
    return q[0], q[1], s

def ships_at(f):
    sh = shot_of(f)
    if sh == 'hand':
        s, tx, ty = M['hand'][str(f)]; L = HAND; t = (f - 409) / 119; base = 'hand'
    elif sh == 'closed':
        s, tx, ty = M['closed_from_hand']; L = HAND; t = (f - 409) / 119; base = 'hand'
    elif sh == 'captain':
        s, tx, ty = 1.0, 0.0, 0.0; L = CAPT; t = (f - 528) / 119
    else:
        s, tx, ty = 1.0, 0.0, 0.0; L = BAN; t = (f - 637) / 204
    out = []
    for d in L:
        x, y, k = xform((d['x'], d['y'] + SINK * d['w'] * t), s, tx, ty)
        out.append(dict(d, cx=x, cy=y, ww=d['w'] * k))
    return sh, out

BLUR = {'hand': 3.5, 'closed': 3.5, 'captain': 6.0, 'banners': 1.0}
HORIZON = {'hand': None, 'closed': None, 'captain': 260, 'banners': 150}

def sky_model(F):
    L = F.mean(2)
    wgt = (L > 150).astype(np.float32)
    num = gaussian_filter(F * wgt[..., None], (20, 20, 0)); den = gaussian_filter(wgt, 20)[..., None]
    S = num / np.maximum(den, 1e-3)
    d = np.abs(F - S).max(2)
    sky = np.clip((30 - d) / 16, 0, 1) * (den[..., 0] > 0.15)
    return S, gaussian_filter(sky, 0.7)

def render(F, sh, ships):
    S, sky = sky_model(F)
    hz = HORIZON[sh]
    if hz is not None:
        yy = np.arange(H)[:, None]
        sky = sky * np.clip((hz - yy) / 4, 0, 1)
    acc_c = np.zeros_like(F); acc_a = np.zeros((H, W), np.float32)
    for d in ships:
        sp = SPR[d['sprite']]
        w = max(4, int(round(d['ww'])) + 2); h = max(2, int(round(sp.shape[0] * w / sp.shape[1])))
        img = np.array(Image.fromarray((sp * 255).astype(np.uint8), 'RGBA').resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
        x0 = d['cx'] - w / 2; y0 = d['cy'] - h / 2
        ix, iy = int(np.floor(x0)), int(np.floor(y0))
        pad = np.zeros((h + 2, w + 2, 4), np.float32); pad[1:-1, 1:-1] = img
        pad = ndshift(pad, (y0 - iy, x0 - ix, 0), order=1)
        X0, Y0 = ix - 1, iy - 1
        xa, ya, xb, yb = max(0, X0), max(0, Y0), min(W, X0 + w + 2), min(H, Y0 + h + 2)
        if xb <= xa or yb <= ya: continue
        P = pad[ya - Y0:yb - Y0, xa - X0:xb - X0]
        a = P[..., 3:4]
        col = P[..., :3] * 0.40 * 255
        col = col * (1 - d['haze']) + S[ya:yb, xa:xb] * d['haze']
        acc_c[ya:yb, xa:xb] = col * a + acc_c[ya:yb, xa:xb] * (1 - a)
        acc_a[ya:yb, xa:xb] = a[..., 0] + acc_a[ya:yb, xa:xb] * (1 - a[..., 0])
    b = BLUR[sh]
    acc_c = gaussian_filter(acc_c, (b, b, 0)); acc_a = gaussian_filter(acc_a, b)
    A = acc_a * sky
    return F * (1 - A[..., None]) + acc_c * sky[..., None], A

if __name__ == '__main__':
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-',
                           '-c:v', 'libx264', '-crf', '12', '-preset', 'slow', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
    f = 0; cover = {}
    while True:
        buf = rd.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        F = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        sh = shot_of(f)
        if sh:
            _, ships = ships_at(f)
            O, A = render(F.astype(np.float32), sh, ships)
            cover.setdefault(sh, []).append(float((A > 0.3).mean()))
            F = np.clip(O + 0.5, 0, 255).astype(np.uint8)
        wr.stdin.write(F.tobytes()); f += 1
    wr.stdin.close(); wr.wait(); rd.wait()
    print('frames', f, {k: round(float(np.mean(v)) * 100, 2) for k, v in cover.items()}, '% of frame covered by ships')
