"""Foggy, grainy grade after the look of film 0:11-0:14 (shot G3), for the whole cut.

usage:  python3 grade.py IN.mp4 OUT_video.mp4 [START_S DUR_S]
        (video only; G3's own frames and the black + title card are passed through untouched.
         START_S/DUR_S grade only a piece of IN, keeping the film's frame numbers for KEEP, DAWN and grain)

The look of G3 (measured on its frames): a lifted, blue-grey black (fog veil), low contrast,
soft picture, light spread round the fires, colour muted but not gone, and a soft mottled texture.
Each graded frame goes through, in this order (all in float RGB 0..1):

 1. soften      - gaussian blur, sigma P['soft_sigma'] px, takes off the crisp AI edge;
                  plus a 'mist' mix of a sigma P['mist_sigma'] blur at P['mist'] (lowers micro contrast).
 2. diffuse     - mix of a wide blur (sigma P['diffuse_sigma']) at P['diffuse_night'] / P['diffuse_dawn']: light
                  spread by the fog.
 3. lift mids   - gamma P['gamma_night'] (0.90: fog brightens the mid tones as in G3); P['gamma_dawn'] 1.0.
 4. fog veil    - black is lifted to a tinted fog colour, white pulled down to P['white_night'] / P['white_dawn']:
                  x = black + (white - black) * x.  Night black P['night_black'] (blue-grey, as G3's
                  shadows); dawn black P['dawn_black'] (warm grey haze, so dawn stays dawn).
 5. mute colour - saturation cut by P['desat_night'] / P['desat_dawn'] (green banners, red cloaks stay).
 6. glow        - highlights above P['bloom_thr'] (from the source frame) blurred at P['bloom_sigma']
                  and added at P['bloom_gain'], warm-tinted: the halo round fires and lamps.
 7. grain       - luminance grain made of three sizes, seeded by the frame number so a re-render is
                  identical:  fine (1 px, P['grain_fine']), coarse (clumps ~2-3 px made at half size,
                  P['grain_coarse'], the part that reads on a phone) and a slow mottle (~1/12 size,
                  P['mottle']) like G3's fog texture, plus a faint coarse chroma mottle P['grain_chroma'].
                  Strength follows the tone: full in the mids, P['grain_floor'] of it in the blacks.
 8. subtitle    - in frames SUB (the burned-in "Burn the sky!", 78.05-79.55 s) the white letters are
                  found in the source (bright, grey, brighter than the ground round them) and laid
                  back over the grade, so the subtitle stays as crisp and white as before.

Frames in KEEP are not touched.  DAWN is the first frame of the dawn section (44.29 s).
Encode: libx264 preset slow, tune grain, crf CRF (16: ~23 Mbit/s, ~240 MB for 83 s), yuv420p, BT.709 in and
out as the source, scaler flags accurate_rnd+full_chroma_int (without them the RGB round trip darkens every
frame, kept ones too, by ~1.2 levels; with them G3's frames come out equal to the source but for compression).
Speed: ~0.4 s per graded frame for the grade itself, ~0.45-0.5 s per frame with the encode.
"""
import numpy as np, sys, subprocess
from scipy.ndimage import gaussian_filter
from PIL import Image

W, H, FPS = 1920, 816, 24
KEEP = [(264, 358), (1932, 10 ** 6)]   # G3 itself (11.0-14.96 s); the black and the title card
DAWN = 1063                             # 44.29 s: the dawn section begins
SUB = (1866, 1915)                      # window holding the burned-in subtitle "Burn the sky!"
SUB_BOX = (660, 790, 700, 1220)         # y0, y1, x0, x1 of the subtitle area
SEED = 2026
CRF = 16                                # ~23 Mbit/s on grained frames: ~240 MB for 83 s
P = dict(soft_sigma=1.3, mist_sigma=6.0, mist=0.18,
         diffuse_sigma=30.0, diffuse_night=0.20, diffuse_dawn=0.18,
         gamma_night=0.90, gamma_dawn=1.0,
         night_black=(22, 29, 39), dawn_black=(37, 34, 32), white_night=0.86, white_dawn=0.90,
         desat_night=0.10, desat_dawn=0.04,
         bloom_thr=0.68, bloom_gain=0.38, bloom_sigma=16.0,
         grain_fine=1.2, grain_coarse=2.7, mottle=1.3, grain_chroma=1.0, grain_floor=0.55)


def _up(q, shape=(H, W)):
    """Bilinear resize of a 2-D float32 array (PIL, fast)."""
    return np.asarray(Image.fromarray(q, 'F').resize((shape[1], shape[0]), Image.BILINEAR))


def blur_small(x, s, k=4):
    """Wide gaussian blur done on a 1/k size copy for speed, then scaled back up."""
    q = gaussian_filter(x[::k, ::k], (s / k, s / k, 0)[:x.ndim])
    if x.ndim == 2:
        return _up(q)
    return np.stack([_up(np.ascontiguousarray(q[..., c])) for c in range(q.shape[2])], 2)


def grain(rng, x):
    l = np.clip(x @ np.array([0.2126, 0.7152, 0.0722], np.float32), 0, 1)
    n1 = gaussian_filter(rng.standard_normal((H, W), dtype=np.float32), 0.55)
    n1 /= n1.std()
    n2 = gaussian_filter(rng.standard_normal((H // 2, W // 2), dtype=np.float32), 0.75)
    n2 = _up(n2 / n2.std())
    n3 = gaussian_filter(rng.standard_normal((H // 12, W // 12), dtype=np.float32), 0.8)
    n3 = _up(n3 / n3.std())
    amp = P['grain_floor'] + (1 - P['grain_floor']) * np.clip(4 * l * (1 - l), 0, 1)
    g = (n1 * P['grain_fine'] + n2 * P['grain_coarse'] + n3 * P['mottle']) * amp / 255
    c = gaussian_filter(rng.standard_normal((H // 4, W // 4, 2), dtype=np.float32), (0.9, 0.9, 0))
    c /= c.std()
    cr, cb = _up(np.ascontiguousarray(c[..., 0])), _up(np.ascontiguousarray(c[..., 1]))
    ch = np.stack([cr, -0.5 * (cr + cb), cb], 2) * (P['grain_chroma'] / 255) * amp[..., None]
    return g[..., None] + ch


def subtitle_mask(F):
    """Mask of the burned-in subtitle letters in source frame F (0..1), inside SUB_BOX."""
    y0, y1, x0, x1 = SUB_BOX
    s = F[y0:y1, x0:x1].astype(np.float32)
    l = s.mean(2)
    sat = (s.max(2) - s.min(2)) / np.maximum(s.max(2), 1)
    bg = gaussian_filter(l, 7)
    m = ((l > 175) & (l - bg > 14) & (sat < 0.22)).astype(np.float32)
    if m.sum() < 150:                     # no subtitle in this frame
        return None
    m = np.clip(gaussian_filter(m, 0.9) * 2.2, 0, 1)
    M = np.zeros((H, W), np.float32)
    M[y0:y1, x0:x1] = m
    return M


def grade(F, f, rng):
    night = f < DAWN
    src = F.astype(np.float32) / 255
    # 1. soften + mist
    x = gaussian_filter(src, (P['soft_sigma'], P['soft_sigma'], 0))
    x = x * (1 - P['mist']) + blur_small(x, P['mist_sigma'], 2) * P['mist']
    # 2. light spread by the fog
    d = P['diffuse_night'] if night else P['diffuse_dawn']
    x = x * (1 - d) + blur_small(x, P['diffuse_sigma']) * d
    # 3. fog lifts the mid tones (night)
    gm = P['gamma_night'] if night else P['gamma_dawn']
    if gm != 1.0:
        x = np.power(np.clip(x, 0, 1), gm)
    # 4. fog veil: lifted, tinted black and lowered white
    b = np.array(P['night_black'] if night else P['dawn_black'], np.float32) / 255
    w = P['white_night'] if night else P['white_dawn']
    x = b + (w - b) * x
    # 5. muted colour
    l = x.mean(2, keepdims=True)
    x = l + (x - l) * (1 - (P['desat_night'] if night else P['desat_dawn']))
    # 6. glow round lights, from the source highlights
    hi = np.clip(src - P['bloom_thr'], 0, None)
    x = x + blur_small(hi, P['bloom_sigma']) * P['bloom_gain'] * np.array([1.0, 0.92, 0.80], np.float32)
    # 7. grain
    x = x + grain(rng, x)
    out = x * 255
    # 8. subtitle laid back over the grade
    if SUB[0] <= f <= SUB[1]:
        M = subtitle_mask(F)
        if M is not None:
            out = out * (1 - M[..., None]) + F.astype(np.float32) * M[..., None]
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


def kept(f):
    return any(a <= f <= b for a, b in KEEP)


def frame_rng(f):
    return np.random.default_rng([SEED, f])


if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    cut = ['-ss', sys.argv[3], '-t', sys.argv[4]] if len(sys.argv) > 4 else []
    f0 = round(float(sys.argv[3]) * FPS) if cut else 0
    rd = subprocess.Popen(['ffmpeg', '-v', 'error'] + cut[:2] + ['-i', src] + cut[2:] + ['-an', '-vf', 'scale=in_color_matrix=bt709:in_range=tv:flags=accurate_rnd+full_chroma_int',
                           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int',
                           '-c:v', 'libx264', '-crf', str(CRF), '-preset', 'slow', '-tune', 'grain',
                           '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709',
                           '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart', dst],
                          stdin=subprocess.PIPE)
    f = f0
    while True:
        buf = rd.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        F = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        wr.stdin.write((F if kept(f) else grade(F, f, frame_rng(f))).tobytes())
        f += 1
    wr.stdin.close(); wr.wait(); rd.wait()
    print('frames', f - f0)
