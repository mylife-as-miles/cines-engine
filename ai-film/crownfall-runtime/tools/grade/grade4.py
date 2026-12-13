"""Grade 2 for Crownfall Runtime: one clean film grade for the whole cut, fog only on chosen fight shots.

usage:  python3 grade2.py IN.mp4 OUT_video.mp4 [START_S DUR_S]
        IN must be the whole cut (shots are measured on it).  Video only.  START_S/DUR_S grade only a
        piece, keeping the film's frame numbers.  KEEP frames (G3 264-358, and 1932 to the end:
        the black and the title card) are passed through untouched.

Replaces grade.py (v8) after the author found v8 "too foggy" with too much grain.

SHOTS   the cut's shots in film frames.  Each shot gets constant corrections (no change inside a shot).
FOG     the shots that get the fog look (whole shots only; checked at start).  To fog the people running
        out through the arch as well, add (788, 907).

At start every graded shot is measured on 3 frames (at 20/50/80 % of it, quarter size): luma black
(0.5th percentile), mid (median), white (99.5th percentile), chroma, and the colour of its grey mid tones.

A. CLEAN GRADE (every graded frame), all per channel, built into a 256-entry table per shot:
   1. balance   per-channel gains pull the shot's grey mid tones toward the section's colour
                (night T['night_grey'], dawn T['dawn_grey']) at strength K['balance'], gains kept within
                1 +- K['gain_max']; saturated pixels (fire, flags) are not used to measure it.
   2. levels    the shot's black / mid / white are pulled toward the section targets T[...] at
                strengths K['black'], K['mid'], K['white']: x -> (x - b)/(w - b), a gamma places the mid,
                output from a tinted black (cool blue-grey at night, after the bible's charcoal #101A20;
                blue-grey at dawn) to the white.
   3. S-curve   gentle filmic S (logistic, slope C['slope'], pivot C['pivot_*'], mixed C['mix']) and,
                above the shot's white, a smooth exponential roll-off to C['peak'] (no hard clip on fire).
   4. warm highs at dawn a low-sun warmth is added to the highlights (C['dawn_warm']); at night the
                highlights stay as the fire makes them.
   Per shot the saturation is then pulled toward the section's chroma (K['sat'], within K['sat_range'],
   which barely allows a boost, so the environment stays desaturated).  SHOT_K overrides K for one shot:
   the 0:57 space shot is only partly lifted toward the dawn mid tones (it is space, not desert).
B. PALETTE SATURATION (VISUAL_BIBLE.md): hue-selective.  Blood red #791E17 (hue ~4 deg) and sacred green
   #2A7A50 (hue ~148 deg) keep S['keep'] of their saturation; fire/skin orange (~25 deg) keeps S['warm'];
   everything else (sandstone, muted sky, earth brown, steel) is muted to S['rest'].
C. FOG (FOG shots only, after A and B): soften (F['soft_sigma']), mist (F['mist']), diffusion
   (F['diffuse']), fog veil to F['black'] / F['white'], glow round lights (F['bloom_*']).  The v8 look,
   a touch lighter.
D. GRAIN (every graded frame, the same everywhere): fine organic luminance grain, two sizes
   (1 px, G['fine']; ~2 px, G['medium']) plus faint per-channel grain (G['chroma']), strongest in the
   mid tones (G['floor'] in blacks and whites).  No slow mottle, so flat skies do not boil.  Seeded by
   the frame number: a re-render is identical.  About 0.4 of v8's grain amplitude.
E. SUBTITLE: in SUB, the burned-in "Burn the sky!" letters are found in the source and laid back over.

Encode as v8: libx264 preset slow, tune grain, crf 16, yuv420p, BT.709, accurate_rnd scaling.
"""
import numpy as np, os, sys, subprocess
from scipy.ndimage import gaussian_filter
from PIL import Image

W, H, FPS = 1920, 816, 24
KEEP = [(264, 358), (2088, 10 ** 6)]
DAWN = 1056
# v10: the city with green banners (1063-1158) now opens the dawn, before they turn (1159-1302);
# v9 had (1063, 1206), (1207, 1302).
# v12: the wyvern edit (502-662, 161 frames for G4's 168, cut at its own shot changes) moves everything
# after it 7 frames earlier; the fleet coming down (1440-1602, 163 frames) follows the space shot
# (1296-1439), so from the face (1603) on the frames are v11's plus 156.
SHOTS = [(0, 119), (120, 263), (264, 358), (359, 501), (502, 559), (560, 602), (603, 618), (619, 662),
         (663, 780), (781, 900), (901, 1055), (1056, 1151), (1152, 1295), (1296, 1439), (1440, 1602),
         (1603, 1698), (1699, 1817), (1818, 1875), (1876, 1916), (1917, 2087)]
FOG = [(120, 263), (359, 501)]          # add (788, 907) for the arch shot
SUB = (2022, 2071)
SUB_BOX = (660, 790, 700, 1220)
SEED = 2026
# v11: the cut is made with --no-subtitle and the subtitle (yellow, from make_cut's subtitle_png) is laid
# on here after the grade, on the frames make_cut's overlay would use (between(t, 78.05, 79.55)).
SUB_PNG = os.environ.get('SUB_PNG')
SUB_T = (84.55, 86.05)
CRF = 16

# section targets, luma 0..255 (0.5th pct / median / 99.5th pct), grey mid-tone colour ratio, chroma
T = dict(night_black=(5, 8, 11), night_mid=40, night_white=180, night_grey=(0.95, 1.0, 1.06), night_chroma=22,
         dawn_black=(6, 7, 9), dawn_mid=86, dawn_white=216, dawn_grey=(1.06, 1.0, 0.92), dawn_chroma=34)
K = dict(balance=0.6, gain_max=0.12, black=0.85, mid=0.5, white=0.5, sat=0.6, sat_range=(0.82, 1.05))
# per-shot overrides of K (keyed by the shot's first frame): the space shot keeps most of its own darkness
SHOT_K = {1296: dict(mid=0.25, white=0.6)}
C = dict(slope=5.0, pivot_night=0.42, pivot_dawn=0.46, mix=0.45, peak=246, dawn_warm=(0.020, 0.006, -0.018))
S = dict(keep=1.0, warm=0.92, rest=0.80, red_hue=4.0, green_hue=148.0, warm_hue=26.0,
         red_w=20.0, green_w=24.0, warm_w=14.0)
# v11: the author asked for lighter fog; about half of v9/v10's (which was soft 1.0, mist 0.14,
# diffuse 0.16, black (20, 26, 34), white 0.90, glow 0.30).
F = dict(soft_sigma=0.6, mist_sigma=6.0, mist=0.07, diffuse_sigma=30.0, diffuse=0.08,
         black=(12, 16, 22), white=0.94, bloom_thr=0.68, bloom_gain=0.20, bloom_sigma=16.0)
G = dict(fine=1.0, medium=0.8, chroma=0.35, floor=0.45)

LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)
DEC = 'scale=in_color_matrix=bt709:in_range=tv:flags=accurate_rnd+full_chroma_int'


def kept(f):
    return any(a <= f <= b for a, b in KEEP)


def shot_of(f):
    for s in SHOTS:
        if s[0] <= f <= s[1]:
            return s
    return None


def in_fog(f):
    return any(a <= f <= b for a, b in FOG)


def check_fog():
    starts, ends = {s[0] for s in SHOTS}, {s[1] for s in SHOTS}
    for a, b in FOG:
        assert a in starts and b in ends, f'FOG range {a}-{b} does not cover whole shots'


def frame_rng(f):
    return np.random.default_rng([SEED, f])


# ---------------------------------------------------------------- measuring the shots
def grab(src, f, w=480, h=204):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{f / FPS:.4f}', '-i', src, '-frames:v', '1',
                        '-vf', DEC + f',scale={w}:{h}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                       capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(h, w, 3)


def stats(frames):
    x = np.concatenate([fr.reshape(-1, 3) for fr in frames]).astype(np.float32)
    L = x @ LUMA
    b, m, w = np.percentile(L, [0.5, 50, 99.5])
    mx, mn = x.max(1), x.min(1)
    chroma = (mx - mn).mean()
    lo, hi = np.percentile(L, [20, 90])
    sel = (L >= lo) & (L <= hi) & ((mx - mn) < 0.35 * np.maximum(mx, 1))
    grey = x[sel].mean(0) if sel.sum() > 100 else x.mean(0)
    return dict(b=float(b), m=float(m), w=float(w), chroma=float(chroma), grey=grey / grey.mean())


def measure(src):
    out = {}
    for s in SHOTS:
        if kept(s[0]):
            continue
        n = s[1] - s[0]
        out[s] = stats([grab(src, s[0] + int(n * q)) for q in (0.2, 0.5, 0.8)])
    return out


# ---------------------------------------------------------------- per-shot tone tables
def _logistic(u, a, p):
    return 1 / (1 + np.exp(-a * (u - p)))


def s_curve(u, night):
    p = C['pivot_night'] if night else C['pivot_dawn']
    a = C['slope']
    lo, hi = _logistic(0.0, a, p), _logistic(1.0, a, p)
    s = (_logistic(u, a, p) - lo) / (hi - lo)
    return (1 - C['mix']) * u + C['mix'] * s


def plan_shot(st, night, k=None):
    """Constant corrections for one shot from its measurements st (k: overrides of K)."""
    K_ = dict(K, **(k or {}))
    sec = 'night' if night else 'dawn'
    tg = np.array(T[sec + '_grey'], np.float32)
    gains = np.clip((tg / st['grey']) ** K_['balance'], 1 - K_['gain_max'], 1 + K_['gain_max'])
    gains /= gains @ LUMA                            # balance must not change the brightness
    Bt = np.array(T[sec + '_black'], np.float32)
    bt = float(Bt @ LUMA)
    b = st['b']
    B = Bt * K_['black'] + (b * (1 - K_['black'])) * (Bt / max(bt, 1e-3))   # tinted black
    Wo = st['w'] + K_['white'] * (T[sec + '_white'] - st['w'])
    Mo = st['m'] + K_['mid'] * (T[sec + '_mid'] - st['m'])
    Bl = float(B @ LUMA)
    # gamma so that the shot's median lands on Mo after the S-curve
    us = np.linspace(0, 1, 2049)
    Ss = s_curve(us, night)
    target = np.clip((Mo - Bl) / max(Wo - Bl, 1), 0.02, 0.95)
    u_needed = np.interp(target, Ss, us)
    um = np.clip((st['m'] - b) / max(st['w'] - b, 1), 0.02, 0.98)
    g = float(np.clip(np.log(u_needed) / np.log(um), 0.55, 1.7))
    sec_chroma = T[sec + '_chroma']
    satk = float(np.clip((sec_chroma / max(st['chroma'], 1)) ** K_['sat'], *K_['sat_range']))
    return dict(gains=gains, b=b, w=st['w'], B=B, W=Wo, g=g, satk=satk, night=night)


def tone_lut(pl):
    """256 x 3 table: source code value -> graded value 0..1, per channel."""
    v = np.arange(256, dtype=np.float32)
    out = np.zeros((256, 3), np.float32)
    night = pl['night']
    us = np.linspace(0, 1, 2049)
    Ss = s_curve(us, night)
    slope1 = (Ss[-1] - Ss[-2]) / (us[-1] - us[-2])
    for c in range(3):
        x = v * pl['gains'][c]
        u = np.clip((x - pl['b']) / max(pl['w'] - pl['b'], 1), 0, None)
        ug = u ** pl['g']
        B, Wo, Pk = pl['B'][c], pl['W'], C['peak']
        y = np.where(ug <= 1, B + (Wo - B) * np.interp(np.minimum(ug, 1), us, Ss), 0)
        # roll-off above the white: continuous value and slope, approaching the peak
        k = slope1 * (Wo - B) / max(Pk - Wo, 1)
        y = np.where(ug > 1, Wo + (Pk - Wo) * (1 - np.exp(-k * (ug - 1))), y)
        out[:, c] = y / 255
    if not night:
        # low-sun warmth in the highlights
        l = out @ LUMA
        wgt = np.clip((l - 0.45) / 0.5, 0, 1)[:, None] ** 1.5
        out = out + wgt * np.array(C['dawn_warm'], np.float32)
    return np.clip(out, 0, 1)


# ---------------------------------------------------------------- per-frame steps
def palette_sat(x, satk):
    l = (x @ LUMA)[..., None]
    a = x[..., 0] - 0.5 * (x[..., 1] + x[..., 2])
    bb = 0.8660254 * (x[..., 1] - x[..., 2])
    hue = np.degrees(np.arctan2(bb, a))

    def near(h0, wd):
        d = np.abs((hue - h0 + 180) % 360 - 180)
        return np.exp(-(d / wd) ** 2)
    keep = np.maximum(near(S['red_hue'], S['red_w']), near(S['green_hue'], S['green_w']))
    warm = near(S['warm_hue'], S['warm_w'])
    fac = S['rest'] + (S['warm'] - S['rest']) * warm
    fac = fac + (S['keep'] - fac) * keep
    fac = np.minimum(fac * satk, 1.15)
    return l + (x - l) * fac[..., None]


def _up(q):
    return np.asarray(Image.fromarray(q, 'F').resize((W, H), Image.BILINEAR))


def blur_small(x, s, k=4):
    q = gaussian_filter(x[::k, ::k], (s / k, s / k, 0)[:x.ndim])
    return np.stack([_up(np.ascontiguousarray(q[..., c])) for c in range(q.shape[2])], 2)


def fog(x):
    src = x
    x = gaussian_filter(x, (F['soft_sigma'], F['soft_sigma'], 0))
    x = x * (1 - F['mist']) + blur_small(x, F['mist_sigma'], 2) * F['mist']
    x = x * (1 - F['diffuse']) + blur_small(x, F['diffuse_sigma']) * F['diffuse']
    b = np.array(F['black'], np.float32) / 255
    x = b + (F['white'] - b) * x
    hi = np.clip(src - F['bloom_thr'], 0, None)
    return x + blur_small(hi, F['bloom_sigma']) * F['bloom_gain'] * np.array([1.0, 0.92, 0.80], np.float32)


def grain(rng, x):
    l = np.clip(x @ LUMA, 0, 1)
    n1 = gaussian_filter(rng.standard_normal((H, W), dtype=np.float32), 0.5)
    n1 /= n1.std()
    n2 = gaussian_filter(rng.standard_normal((H // 2, W // 2), dtype=np.float32), 0.6)
    n2 = _up(n2 / n2.std())
    amp = G['floor'] + (1 - G['floor']) * np.clip(4 * l * (1 - l), 0, 1)
    g = (n1 * G['fine'] + n2 * G['medium']) * amp / 255
    c = rng.standard_normal((H, W, 3), dtype=np.float32) * (G['chroma'] / 255)
    return g[..., None] + c * amp[..., None]


def subtitle_mask(F_):
    y0, y1, x0, x1 = SUB_BOX
    s = F_[y0:y1, x0:x1].astype(np.float32)
    l = s.mean(2)
    sat = (s.max(2) - s.min(2)) / np.maximum(s.max(2), 1)
    m = ((l > 175) & (l - gaussian_filter(l, 7) > 14) & (sat < 0.22)).astype(np.float32)
    if m.sum() < 150:
        return None
    M = np.zeros((H, W), np.float32)
    M[y0:y1, x0:x1] = np.clip(gaussian_filter(m, 0.9) * 2.2, 0, 1)
    return M


if SUB_PNG:
    from PIL import Image as _I
    _s = np.asarray(_I.open(SUB_PNG).convert('RGBA'), np.float32)
    SUB_RGB, SUB_A = _s[..., :3], _s[..., 3:] / 255
else:
    SUB_RGB = SUB_A = None


class Grader:
    def __init__(self, src, plans=None):
        check_fog()
        self.meas = measure(src) if plans is None else None
        self.plans = plans or {s: plan_shot(st, s[0] < DAWN, SHOT_K.get(s[0])) for s, st in self.meas.items()}
        self.luts = {s: tone_lut(p) for s, p in self.plans.items()}

    def grade(self, Fr, f, rng):
        s = shot_of(f)
        if s not in self.luts:                       # frame outside the shot map: section defaults
            night = f < DAWN
            st = dict(b=T['night_black' if night else 'dawn_black'][1], m=T['night_mid' if night else 'dawn_mid'],
                      w=T['night_white' if night else 'dawn_white'],
                      chroma=T['night_chroma' if night else 'dawn_chroma'],
                      grey=np.array(T['night_grey' if night else 'dawn_grey'], np.float32))
            self.plans[s] = plan_shot(st, night)
            self.luts[s] = tone_lut(self.plans[s])
        lut = self.luts[s]
        x = np.stack([lut[Fr[..., c], c] for c in range(3)], 2)
        x = palette_sat(x, self.plans[s]['satk'])
        if in_fog(f):
            x = fog(x)
        x = x + grain(rng, x)
        out = x * 255
        if SUB_PNG and SUB_T[0] <= f / FPS <= SUB_T[1]:     # the subtitle, laid on after the grade
            out = out * (1 - SUB_A) + SUB_RGB * SUB_A
        elif not SUB_PNG and SUB[0] <= f <= SUB[1]:
            M = subtitle_mask(Fr)
            if M is not None:
                out = out * (1 - M[..., None]) + Fr.astype(np.float32) * M[..., None]
        return np.clip(out + 0.5, 0, 255).astype(np.uint8)


if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    gr = Grader(src)
    for s, p in gr.plans.items():
        print(f'shot {s[0]:4d}-{s[1]:4d}  gains {np.round(p["gains"], 3)}  b {p["b"]:.0f} w {p["w"]:.0f} -> '
              f'B {np.round(p["B"], 1)} W {p["W"]:.0f}  gamma {p["g"]:.2f}  sat x{p["satk"]:.2f}'
              f'{"  FOG" if in_fog(s[0]) else ""}', file=sys.stderr)
    cut = ['-ss', sys.argv[3], '-t', sys.argv[4]] if len(sys.argv) > 4 else []
    f0 = round(float(sys.argv[3]) * FPS) if cut else 0
    rd = subprocess.Popen(['ffmpeg', '-v', 'error'] + cut[:2] + ['-i', src] + cut[2:] + ['-an', '-vf', DEC,
                           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-',
                           '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int',
                           '-c:v', 'libx264', '-crf', str(CRF), '-preset', 'slow', '-tune', 'grain',
                           '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709',
                           '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart', dst],
                          stdin=subprocess.PIPE)
    f = f0
    while True:
        buf = rd.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        Fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        wr.stdin.write((Fr if kept(f) else gr.grade(Fr, f, frame_rng(f))).tobytes())
        f += 1
    wr.stdin.close(); wr.wait(); rd.wait()
    print('frames', f - f0)
