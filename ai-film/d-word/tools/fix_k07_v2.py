"""Take 7's free fixes, second round (the author's CapCut take "Don't.", 2 December 2026): the music bed under cut 10,
the doubled peg in cuts 7 and 9, and the watermark's smudges on the merlons and the neon horn. Made on K07_cel.mp4
(fix_k07.py's cut-8 head fix, the watermark out, the cel pass), so that file is kept and this one is K07_cel_v2.mp4;
fix_k07.py is not changed.

1. The sound. A faint C-major music bed plays under cut 10 from 26.2 s to the end (131, 196, 262, 327, 392, 523 Hz and
   their harmonics up to about 5 kHz, G and D added from 28.8 s; about -31 to -36 dBFS), and the package says "no
   music". It is taken out where it is, in the take's own sound (the CapCut take's AAC, decoded at its 32 kHz; the cel
   pass's 256k re-encode is a second generation), and only from 26.24 s on:
   - Short-time spectra in two sizes: 4096 points (128 ms, 7.8 Hz bins) for the whole band and 16384 points (512 ms,
     2 Hz bins) below 420 Hz, where the bed's G (196.1 Hz) sits 4 Hz from the room's own 200.1 Hz hum line; the two
     are joined by a zero-phase low-pass at 420 Hz.
   - The bed is what is steady: per bin, the larger of the medians over the 0.3 s before and the 0.3 s after (0.5 s in
     the long spectra). Where that is more than 1.5 times the room (the median spectrum of the 0.53 s of room tone at
     25.55-26.08 s, just before the bed; in the long spectra, of the quietest 15 % of frames before 26 s) the bin is
     the bed's: its content is replaced by the room's level with a random phase (room-like noise, one noise for both
     channels, scaled 1.4 x the room's median so the room after the bed matches the room before it within about 1.5
     dB per band), keeping 0.35 x the room of its own coherent content; in the long spectra it is scaled down to 1.35 x
     the room. Between 1.15 and 1.5 times the room the steady part is subtracted.
   - Kept as the take has them: Gary's two-note hum through his nose (28.17-28.75 s, 195 gliding to 171 Hz, then about
     150 Hz): wherever its fundamental stands 15 times above the room, the bins within 16 Hz (or 2 %) of its first 16
     harmonics are not touched, and round it (28.05-28.87 s) the short spectra alone are used, since they follow its
     glide in time; the sharp taps (spectral flux 1.5-10 kHz more than 6 deviations above the room's: 26.45, 27.59,
     27.78 and 27.90 s, the last two the angel nudged) keep their own energy in the bed's bins; Stan's footsteps (low
     thuds at about 26.3, 26.95 and 27.6 s) lie mostly outside the bed's narrow bins and are not touched there; the
     room's own hum lines (100, 120, 200, 240 Hz) stay where the bed is not on them. A 100 Hz line that swells 7 dB
     with the bed's first chord (26.2-28.1 s) is brought back to the room's level.
   - Everything before 26.208 s is the take's own AAC, packet for packet, so it decodes bit for bit as the take: the
     new sound is encoded (AAC, 192k) and spliced in from the AAC frame whose sound starts at 26.208 s (frame 820 of
     941). That frame overlaps the take's last kept frame over 26.208-26.240 s, and the two cancel each other's
     aliasing only if both carry the same sound there, so the cleaned sound starts at 26.240 s with a 20 ms crossfade
     (begun at 26.208 s, the splice left an error up to -39 dBFS; now it is the codec's own, -70 to -80 dBFS). The
     bed's first 40 ms (26.20-26.24 s, its onset, under a scuff) stay. The take's 1024-sample priming and edit list
     are kept, so the sound is sample-aligned with the picture as before (0 samples' lag) and runs to the take's own
     end at 30.08 s (the cel pass's -shortest had cut its last 64 ms).
2. The doubled peg (cuts 7 and 9). While the angel is lifted away (frames 500-534 in cut 7 and 578-591 in cut 9; it
   sits on its peg in 464-499 and from 592), a brass peg stays standing on the base, with the angel's shadow beside
   it, though the angel carries its own peg. P02 shows an empty hole. Per cut, on a frame where nothing passes (520,
   580): the peg (its brass and its dark outline) and the shadow (darker than L 100 in the ellipse right of it, the
   base's front edge excluded) are filled from the base round them (a smooth, harmonic fill), and a small round hole
   is drawn where the peg stood (centre 673.5, 542; 31 x 7 px): the ink outline, a brass sleeve ring with a lighter
   near lip, the far inner wall dark brass and the depth near black, in the peg's own colours (as P02's hole), drawn
   at 8x and reduced. The plate is laid in over its own area wherever the frame still matches the cut's plate (within
   14 levels); the angel and the hands passing over it (the angel lowered onto the hole in 588-591) keep the frame's
   own drawing. Stan's and Gary's hands never reach the area.
3. The watermark's smudges. Where remove_watermark.py's fill crossed a drawn edge it left a blur: the tops of the left
   tower's merlons in cuts 7 and 9 (the left merlon's front and side faces bled up into the sky, the middle merlon's
   left edge and the corner block's front-to-side edge lost, its dark side face spread over the front as a wedge),
   and the left neon horn in cuts 1 and 10 (its inner line and its outer contour lost and the horn's colour spread out
   over the red glow). The edges' true places were read off the take itself, under the mark (fix_k05's un-blending,
   with the mark's strength measured on the flat ceilings of cuts 2, 5 and 8), and redrawn through from the lines
   either side: inside the fill's own footprint (the mask remove_watermark.py made on K07_fixed.mp4, 3,147 px,
   widened 2 px), within 3-18 px of each edge, every region (sky, front face, side face, middle merlon, corner block;
   wall, horn) is filled smoothly from its own unblurred pixels round it only, and the ink lines and the light edge
   lines are drawn over it, anti-aliased, in colours and widths taken from their own visible parts (the horn's inner
   line from 1.8 px at its top to 3 px where it runs out along the glow, as drawn). The layouts are held in these
   cuts (the crops repeat exactly), so one patch per cut, made on the cut's median crop, is laid over every frame of
   the cut (keyed in case anything passed; nothing does). The vending machine glass, the clouds and the ceiling seam
   are left as the clean pass left them.

Usage: fix_k07_v2.py CEL.mp4 TAKE.mp4 FIXED.mp4 OUT.mp4 [--check DIR]
  (CEL out/takes/K07_cel.mp4, TAKE out/takes/K07_capcut_take1.mp4, FIXED out/takes/K07_fixed.mp4 for the mark's mask)
"""
import os
import subprocess
import sys
import tempfile

os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")

import cv2
import numpy as np
import soundfile as sf
from scipy.ndimage import median_filter, uniform_filter1d
from scipy.signal import fftconvolve, firwin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import remove_watermark   # noqa: E402  the mark's mask, as the clean pass made it

cv2.setNumThreads(2)
SWS = ["-sws_flags", "bicubic+accurate_rnd+full_chroma_int"]
W, H = 1280, 720

# ---------------------------------------------------------------- 1. the sound
SR = 32000
SPLICE = 820                       # the first AAC frame replaced; its sound starts at 26.208 s
T0 = (SPLICE - 1) * 1024 / SR      # 838656 / 32000 = 26.208 s: where that frame's sound starts (after the priming)
CF0 = SPLICE * 1024 / SR           # 26.240 s: the cleaned sound starts here, after the frame's overlap with the take's
#                                    last frame (26.208-26.240 s), where both frames must carry the same sound or
#                                    their aliasing does not cancel (tried from 26.208 s: an error up to -39 dBFS)
ADJ = (25.55, 26.08)               # the room just before the bed
HUM = (28.05, 28.87)               # round Gary's hum: the short spectra alone
XO = 420.0                         # long spectra below, short above
RHO_SHORT, RHO_LONG = 1.4, 1.35    # the room's level put back in the bed's bins (x the room's median)
GAMMA = 0.35                       # the bed bin's own coherent content kept (x the room's median)
KAPPA = 1 / np.sqrt(0.1254)        # a random-phase 4096/512 STFT loses 1/8 of its power in the overlap-add


def stft(x, n, hop, win):
    pad = np.concatenate([np.zeros(n), x, np.zeros(n)])
    return np.fft.rfft(np.lib.stride_tricks.sliding_window_view(pad, n)[::hop] * win, axis=1)


def istft(z, length, n, hop, win):
    fr = np.fft.irfft(z, n=n, axis=1) * win
    total = (len(z) - 1) * hop + n
    y, ws = np.zeros(total), np.zeros(total)
    for i in range(len(z)):
        y[i * hop:i * hop + n] += fr[i]
        ws[i * hop:i * hop + n] += win ** 2
    return (y / np.maximum(ws, 1e-9))[n:n + length]


def taps(m, sigma=6.0):
    """Sharp onsets after T0: spectral flux 1.5-10 kHz in 2 ms steps against the quiet room at 24.1-24.6 s."""
    n, hop = 256, 64
    x = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(m, n)[::hop] * np.hanning(n), axis=1))
    f = np.fft.rfftfreq(n, 1 / SR)
    t = (np.arange(len(x)) * hop + n / 2) / SR
    lg = np.log10(x[:, (f > 1500) & (f < 10000)] ** 2 + 1e-14)
    fl = np.maximum(0, lg[1:] - lg[:-1]).mean(1)
    t = t[1:]
    q = (t > 24.1) & (t < 24.6)
    b, sd = np.median(fl[q]), np.std(fl[q])
    return [t[i] for i in range(3, len(fl) - 3) if t[i] > T0 and fl[i] == fl[i - 3:i + 4].max() and fl[i] > b + sigma * sd]


def bed_gains(m, n, hop, span, band, events, hum, noise, adj, rho):
    """Per bin and frame: a gain on the take's own content and, in the bed's bins, a level of room-like noise."""
    win = np.hanning(n + 1)[:n]
    a = np.abs(stft(m, n, hop, win))
    t = (np.arange(len(a)) * hop + n / 2 - n) / SR
    f = np.fft.rfftfreq(n, 1 / SR)
    if adj is not None:
        room = np.median(a[(t - n / SR / 2 >= adj[0]) & (t + n / SR / 2 <= adj[1])], 0)
    else:
        kb = (f >= band[0]) & (f < band[1])
        lv = 10 * np.log10((a[:, kb] ** 2).sum(1) + 1e-20)
        pre = (t > 0.3) & (t < 26.0)
        room = np.median(a[pre & (lv < np.percentile(lv[pre], 15))], 0)
    k = max(3, int(round(span * SR / hop))) | 1
    steady = np.maximum(median_filter(a, size=(k, 1), origin=(k // 2, 0), mode="nearest"),
                        median_filter(a, size=(k, 1), origin=(-(k // 2), 0), mode="nearest"))
    bed = steady > 1.5 * room
    soft = (steady > 1.15 * room) & ~bed
    floor = np.minimum(1, rho * room / np.maximum(a, 1e-12))
    near = np.zeros(len(a), bool)
    for te in events:
        near |= np.abs(t - te) <= n / SR / 2
    keep = near[:, None] & (a > 2 * steady)
    sub = np.sqrt(np.clip(1 - steady ** 2 / np.maximum(a ** 2, 1e-20), 0, 1))
    g = np.where(bed, np.where(keep, np.maximum(floor, sub), floor), 1.0)
    g = np.where(soft, np.maximum(floor, np.sqrt(np.clip(1 - (steady ** 2 - room ** 2) / np.maximum(a ** 2, 1e-20),
                                                         0, 1))), g)
    r = (bed & ~keep & (a > rho * room)).astype(float)
    f0 = np.zeros(len(a))
    if hum:
        kk = np.where((f > 135) & (f < 215))[0]
        for i in np.where((t > HUM[0]) & (t < HUM[1]))[0]:
            j = kk[np.argmax(a[i, kk])]
            if a[i, j] > 15 * room[j]:
                l0, l1, l2 = np.log(a[i, j - 1:j + 2] + 1e-12)
                f0[i] = f[j] + 0.5 * (l0 - l2) / (l0 - 2 * l1 + l2) * (f[1] - f[0])
                for h in range(1, 17):
                    hb = np.abs(f - h * f0[i]) <= max(16, 0.02 * h * f0[i])
                    g[i, hb] = 1.0
                    r[i, hb] = 0
    if not noise:
        r[:] = 0
    r = uniform_filter1d(r, 3, axis=0)
    g = np.exp(uniform_filter1d(np.log(np.maximum(g, 1e-4)), 3, axis=0))
    g = g * (1 - r) + np.minimum(1, GAMMA * room / np.maximum(a, 1e-12)) * r
    nm = r * KAPPA * np.sqrt(rho ** 2 - GAMMA ** 2) * room
    g[t < T0 - 0.3] = 1
    nm[t < T0 - 0.3] = 0
    return g, nm, win, (t, f0)


def remove_bed(a):
    m = a.mean(1)
    events = taps(m)
    gs, ns, ws, track = bed_gains(m, 4096, 512, 0.3, (0, 16000), events, True, True, ADJ, RHO_SHORT)
    gl, _, wl, _ = bed_gains(m, 16384, 1024, 0.5, (0, XO + 200), events, False, False, None, RHO_LONG)
    ph = np.exp(1j * np.random.default_rng(2026).uniform(0, 2 * np.pi, gs.shape))
    ys, yl = np.zeros_like(a), np.zeros_like(a)
    for c in range(a.shape[1]):
        ys[:, c] = istft(stft(a[:, c], 4096, 512, ws) * gs + ns * ph, len(a), 4096, 512, ws)
        yl[:, c] = istft(stft(a[:, c], 16384, 1024, wl) * gl, len(a), 16384, 1024, wl)
    lp = firwin(4001, XO, width=80, fs=SR)
    low = lambda x: np.stack([fftconvolve(x[:, c], lp, mode="same") for c in range(x.shape[1])], 1)
    y = low(yl) + (ys - low(ys))
    wgt = np.zeros(len(a))
    n0, n1, xf = int(HUM[0] * SR), int(HUM[1] * SR), int(0.04 * SR)
    wgt[n0:n1] = 1
    wgt[n0 - xf:n0] = np.linspace(0, 1, xf)
    wgt[n1:n1 + xf] = np.linspace(1, 0, xf)
    y = y * (1 - wgt[:, None]) + ys * wgt[:, None]
    i0, xf = int(round(CF0 * SR)), int(0.02 * SR)
    out = a.copy()
    ramp = np.linspace(0, 1, xf)[:, None]
    out[i0:i0 + xf] = a[i0:i0 + xf] * (1 - ramp) + y[i0:i0 + xf] * ramp
    out[i0 + xf:] = y[i0 + xf:]
    return out, events, track


def adts_frames(data):
    frames, i = [], 0
    while i < len(data):
        assert data[i] == 0xFF and (data[i + 1] & 0xF0) == 0xF0, f"not an ADTS frame at byte {i}"
        size = ((data[i + 3] & 3) << 11) | (data[i + 4] << 3) | (data[i + 5] >> 5)
        frames.append(data[i:i + size])
        i += size
    return frames


def fix_sound(take, tmp):
    """The take's sound with the bed taken out from 26.208 s, as an .m4a of the take's own AAC frames up to there."""
    run = lambda *c: subprocess.run(["ffmpeg", "-v", "error", "-y", *c], check=True)
    wav, adts = os.path.join(tmp, "take.wav"), os.path.join(tmp, "take.aac")
    run("-i", take, "-vn", "-c:a", "pcm_f32le", wav)
    run("-i", take, "-vn", "-c:a", "copy", "-f", "adts", adts)
    a, sr = sf.read(wav, always_2d=True, dtype="float64")
    assert sr == SR
    out, events, track = remove_bed(a)
    clean = os.path.join(tmp, "clean.wav")
    sf.write(clean, out.astype(np.float32), SR, subtype="FLOAT")
    new = os.path.join(tmp, "new.aac")
    run("-i", clean, "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2", "-f", "adts", new)
    old_f, new_f = adts_frames(open(adts, "rb").read()), adts_frames(open(new, "rb").read())
    spliced = os.path.join(tmp, "spliced.aac")
    with open(spliced, "wb") as fh:
        fh.write(b"".join(old_f[:SPLICE] + new_f[SPLICE:len(old_f)]))
    m4a = os.path.join(tmp, "sound.m4a")
    run("-itsoffset", str(-1024 / SR), "-i", spliced, "-c:a", "copy", m4a)   # the priming, as the take's edit list
    return m4a, clean, events, track


# ---------------------------------------------------------------- 2. the peg
PEG_BOX = (560, 440, 840, 600)                     # x0, y0, x1, y1 of the work crop
PEG_CUTS = [(500, 535, 520), (578, 592, 580)]      # (first lifted frame, end, plate frame): cut 7, cut 9
HOLE = (673.5, 542.0, 15.5, 3.4)                   # centre x, y and half-axes of the hole's outer ink ellipse
KEY = 14


def harmonic_fill(img, mask, iters=1500):
    out = img.astype(np.float32).copy()
    m = mask > 0
    known = (~m).astype(np.float32)
    num = cv2.blur(out * known[:, :, None], (41, 41))
    den = np.maximum(cv2.blur(known, (41, 41)), 1e-3)
    out[m] = (num / den[:, :, None])[m]
    for _ in range(iters):
        out[m] = cv2.blur(out, (3, 3))[m]
    return out


def peg_masks(p):
    """The standing peg (its brass and dark outline) and the angel's shadow beside it, on a crop of PEG_BOX."""
    hsv = cv2.cvtColor(p, cv2.COLOR_BGR2HSV).astype(int)
    lum = cv2.cvtColor(p, cv2.COLOR_BGR2LAB)[:, :, 0].astype(int)
    yy, xx = np.mgrid[0:p.shape[0], 0:p.shape[1]]
    x, y = xx + PEG_BOX[0], yy + PEG_BOX[1]
    brass = ((hsv[..., 1] > 90) & (hsv[..., 0] >= 8) & (hsv[..., 0] <= 30) & (hsv[..., 2] > 90)
             & (x >= 650) & (x <= 700) & (y >= 505) & (y <= 552)).astype(np.uint8)
    brass = cv2.morphologyEx(brass, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    near = cv2.dilate(brass, np.ones((9, 9), np.uint8)) > 0
    peg = cv2.dilate(((brass > 0) | (near & (lum < 95))).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    shadow = (x >= 618) & (x <= 800) & (y >= 512) & (y <= 551 - 0.1 * (x - 700)) & (lum < 100)
    n, lab, st, _ = cv2.connectedComponentsWithStats(shadow.astype(np.uint8))
    keep = np.zeros_like(shadow)
    for k in range(1, n):
        if st[k, 4] > 200:
            keep |= lab == k
    return peg, keep


def draw_hole(img, cx, cy, ax, ay, ink, brass, brass_hi, wall, deep, ss=8):
    """A small round peg hole as on P02: ink outline, brass sleeve ring with a lighter near lip, inside it the far
    wall in dark brass and the depth near black. Drawn at ss x and reduced, so its edges are soft like the take's."""
    x0, y0, x1, y1 = int(cx - ax - 4), int(cy - ay - 4), int(cx + ax + 5), int(cy + ay + 5)
    big = cv2.resize(img[y0:y1, x0:x1].astype(np.float32), None, fx=ss, fy=ss, interpolation=cv2.INTER_NEAREST)
    c = ((cx - x0) * ss, (cy - y0) * ss)

    def ell(a, b, col, dy=0.0):
        cv2.ellipse(big, (int(round(c[0])), int(round(c[1] + dy * ss))), (int(round(a * ss)), int(round(b * ss))),
                    0, 0, 360, tuple(float(v) for v in col), -1, cv2.LINE_AA)

    ell(ax + 0.9, ay + 0.9, ink)
    ell(ax, ay, brass)
    lip = np.zeros(big.shape[:2], np.uint8)
    cv2.ellipse(lip, (int(c[0]), int(c[1])), (int(ax * ss), int(ay * ss)), 0, 20, 160, 255, int(max(1, 0.9 * ss)),
                cv2.LINE_AA)
    al = (cv2.GaussianBlur(lip, (0, 0), ss * 0.4).astype(np.float32) / 255)[..., None] * 0.6
    big = big * (1 - al) + np.array(brass_hi, np.float32) * al
    ell(ax * 0.72 + 0.5, ay * 0.62 + 0.3, ink)
    ell(ax * 0.72, ay * 0.62, wall)
    ell(ax * 0.66, ay * 0.42, deep, dy=ay * 0.2)
    out = img.astype(np.float32).copy()
    out[y0:y1, x0:x1] = cv2.resize(big, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    return out


def peg_plate(p):
    """The plate with the peg and shadow filled from the base and the empty hole drawn; and the area it covers."""
    peg, shadow = peg_masks(p)
    area = cv2.dilate((peg | shadow).astype(np.uint8), np.ones((7, 7), np.uint8))
    filled = harmonic_fill(p, area)
    hsv = cv2.cvtColor(p, cv2.COLOR_BGR2HSV)
    lum = cv2.cvtColor(p, cv2.COLOR_BGR2LAB)[:, :, 0]
    px, lp, hp = p[peg], lum[peg], hsv[peg]
    lit = (hp[:, 1] > 90) & (hp[:, 2] > 90)
    brass, brass_hi = np.median(px[lit], 0), np.percentile(px[lit], 90, axis=0)
    wall = np.percentile(px[lit], 12, axis=0) * 0.8
    ink = np.median(px[lp < np.percentile(lp, 6)], 0)
    cx, cy, ax, ay = HOLE
    plate = draw_hole(filled, cx - PEG_BOX[0], cy - PEG_BOX[1], ax, ay, ink, brass, brass_hi, wall, ink * 0.55)
    return plate, area


def lay_in(frame, held, plate, area, tol=KEY):
    """The plate over its area, except where something passes over it (the frame no longer matches the held plate)."""
    occ = (np.abs(frame.astype(np.int16) - held.astype(np.int16)).max(2) > tol).astype(np.uint8)
    occ = cv2.dilate(cv2.morphologyEx(occ, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)), np.ones((5, 5), np.uint8))
    a = cv2.GaussianBlur(cv2.dilate(area, np.ones((3, 3), np.uint8)).astype(np.float32), (5, 5), 0)
    a *= 1 - cv2.GaussianBlur(occ.astype(np.float32), (5, 5), 0)
    a = a[:, :, None]
    return frame.astype(np.float32) * (1 - a) + plate * a


# ---------------------------------------------------------------- 3. the smudges
# The edges' places (full-frame pixels), read off the take under the mark (un-blended) and joined to their visible
# parts in K07_cel.mp4. Each line: points, width (px; a pair for a width growing from the first point to the last),
# colour (sampled from the line's own visible pixels, at the listed places), dark ink or light edge.
MERLON_BOX = (0, 0, 160, 80)
MERLON_CUTS = [(464, 535), (578, 616)]             # cuts 7 and 9
MERLON_LINES = [
    # the left merlon: its left edge's top, the front face's top edge, the side face's top edge and its right edge
    dict(pts=[(16.3, 53), (16.3, 46.6), (47.2, 36.0), (62.3, 48.0), (62.3, 54)], w=2.0, reach=12,
         sample=[(16, y) for y in range(50, 58)] + [(62, y) for y in range(49, 56)]),
    # the light edge between its front and side faces
    dict(pts=[(47.0, 36.6), (44.6, 52), (44.5, 56)], w=1.6, reach=3, light=True,
         sample=[(44, y) for y in range(52, 58)]),
    # the middle merlon's left edge
    dict(pts=[(87.5, 20.0), (86.0, 24.0), (84.5, 30.0), (84.0, 36.0), (84.0, 46.0), (82.3, 50.2)], w=2.0, reach=12,
         sample=[(88, 20), (84, 47), (82, 49), (82, 50)]),
    # the corner block's light front-to-side edge (light down to y 31; below it the faces simply meet)
    dict(pts=[(136.3, 7.5), (136.0, 31.0)], w=1.6, reach=18, light=True, fade=0.45,
         sample=[(136, y) for y in range(8, 15)]),
    # the block's foot, where its front face meets the wall top (the wedge had darkened the face above it)
    dict(pts=[(135.7, 43.8), (124.5, 46.2), (118.5, 48.0)], w=1.6, reach=4, sample=[(124, 46), (125, 46), (126, 46)]),
    dict(pts=[(136.0, 31.0), (135.7, 43.0)], w=0.0, reach=18),
    # the joint between the middle merlon and the corner block (a faint step; its short dark seam only at the foot,
    # which the fill had smeared up the face as a dark streak)
    dict(pts=[(115.5, 12.0), (115.5, 41.0)], w=0.0, reach=7),
    dict(pts=[(112.2, 42.0), (111.8, 48.5)], w=1.3, reach=7, sample=[(112, 46), (112, 47), (112, 48)]),
]
MERLON_REGIONS = [  # polygons; what is in none of them is the sky
    [(16.3, 46.6), (47.2, 36.0), (44.6, 52), (44.5, 80), (16.3, 80)],                       # left merlon, front
    [(47.2, 36.0), (62.3, 48.0), (62.3, 80), (44.5, 80), (44.6, 52)],                       # left merlon, side
    [(87.5, 20.0), (115.5, 11.7), (115.5, 52), (82.3, 52), (82.3, 50.2), (84.0, 46.0), (84.0, 36.0), (84.5, 30.0),
     (86.0, 24.0)],                                                                         # middle merlon
    [(115.5, 11.7), (136.3, 6.0), (136.0, 31.0), (135.7, 43.0), (135.7, 52), (115.5, 52)],  # corner block, front
    [(136.3, 6.0), (160, 6.0), (160, 52), (135.7, 52), (135.7, 43.0), (136.0, 31.0)],      # corner block, side
]
HORN_BOX = (0, 0, 140, 70)
HORN_CUTS = [(0, 73), (616, 721)]                  # cuts 1 and 10
HORN_OUTER = [(50.5, 0), (48.5, 4), (46.0, 6.5), (44.0, 9), (42.0, 13), (40.3, 17), (38.5, 20.5), (37.0, 24),
              (36.3, 28), (36.2, 36), (36.5, 44), (37.5, 48), (38.2, 52), (39.5, 56), (41.5, 60)]
HORN_INNER = [(63.5, 0), (62.0, 3), (61.5, 7), (60.3, 10), (60.0, 14), (60.0, 24), (61.0, 28), (62.5, 32), (64.0, 35),
              (65.2, 37), (66.6, 39), (68.2, 40.8), (70.2, 42.6), (72.6, 44.4), (75.0, 46), (79.0, 48), (83.5, 50),
              (88.0, 51.8), (93.0, 52.5), (97.0, 54)]
HORN_LINES = [
    dict(pts=HORN_OUTER, w=1.8, reach=12, sample=[(36, 46), (36, 47), (37, 48), (38, 49), (38, 50), (38, 51)]),
    dict(pts=HORN_INNER, w=(1.8, 3.0), reach=18, sample=[(60, y) for y in range(10, 21)],
         sample_end=[(78, 48), (79, 48), (82, 50), (83, 50), (84, 51), (86, 52)]),
]
HORN_REGIONS = [HORN_OUTER + [(41.5, 70), (140, 70), (140, 56)] + HORN_INNER[::-1]]   # the horn; else the wall


def seg_dist(px, py, pts):
    """Distance of every pixel centre to a polyline, and the position along it (0-1) of the nearest point."""
    best = np.full(px.shape, np.inf)
    pos = np.zeros(px.shape)
    lens = [np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts[:-1], pts[1:])]
    total, run = sum(lens), 0.0
    for (ax, ay), (bx, by), ln in zip(pts[:-1], pts[1:], lens):
        dx, dy = bx - ax, by - ay
        u = np.clip(((px - ax) * dx + (py - ay) * dy) / max(ln ** 2, 1e-9), 0, 1)
        d = np.hypot(px - (ax + u * dx), py - (ay + u * dy))
        closer = d < best
        best[closer] = d[closer]
        pos[closer] = ((run + u * ln) / total)[closer]
        run += ln
    return best, pos


def region_fill(img, unknown, labels, known_ok, iters=2500):
    """Each region's unknown pixels filled smoothly (harmonic) from that region's own known pixels round them (within
    6 px); a known pixel more than 18 L from their median (a remnant of the smudge just outside the footprint) is not
    used."""
    out = img.astype(np.float32).copy()
    lum = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)[:, :, 0].astype(np.float32)
    for lab in np.unique(labels[unknown]):
        reg = labels == lab
        u = unknown & reg
        k = reg & known_ok & ~unknown & (cv2.dilate(u.astype(np.uint8), np.ones((13, 13), np.uint8)) > 0)
        if k.any():
            k &= np.abs(lum - np.median(lum[k])) <= 18
        if not k.any():
            continue
        valid = (u | k).astype(np.float32)
        out[u] = out[k].mean(0)
        for _ in range(iters):
            num = cv2.blur(out * valid[:, :, None], (3, 3))
            den = cv2.blur(valid, (3, 3))
            out[u] = (num[u] / np.maximum(den[u], 1e-6)[:, None])
    return out


def redraw(crop, mask, lines, regions):
    """Inside the fill's footprint and near the edges: regions filled from their own pixels, the lines drawn over."""
    h, w = crop.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    labels = np.zeros((h, w), np.int32)
    for i, poly in enumerate(regions, 1):
        m = np.zeros((h * 8, w * 8), np.uint8)
        cv2.fillPoly(m, [np.round((np.array(poly) + 0.5) * 8 - 0.5).astype(np.int32)], 1)
        labels[cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA) > 0.5] = i
    near = np.zeros((h, w), bool)
    on_line = np.full((h, w), np.inf)
    for ln in lines:
        d, _ = seg_dist(xx, yy, ln["pts"])
        near |= d <= ln["reach"]
        on_line = np.minimum(on_line, d)
    region = (cv2.dilate(mask, np.ones((5, 5), np.uint8)) > 0) & near
    out = region_fill(crop, region, labels, on_line > 2.0)
    for ln in lines:
        w0, w1 = ln["w"] if isinstance(ln["w"], tuple) else (ln["w"], ln["w"])
        if max(w0, w1) <= 0:
            continue                                   # a boundary between two regions only, no line drawn
        d, pos = seg_dist(xx, yy, ln["pts"])
        width = w0 + (w1 - w0) * pos
        col0 = line_colour(crop, ln["sample"], ln.get("light", False))
        col1 = line_colour(crop, ln.get("sample_end", ln["sample"]), ln.get("light", False))
        col = col0[None, None, :] * (1 - pos[:, :, None]) + col1[None, None, :] * pos[:, :, None]
        a = np.clip(width / 2 - d + 0.6, 0, 1)
        if ln.get("fade"):                             # a light edge that dies away towards its end, as drawn
            a = a * np.clip((1 - pos) / ln["fade"], 0, 1)
        a = a[:, :, None] * region[:, :, None]
        out = out * (1 - a) + col * a
    soft = cv2.GaussianBlur(region.astype(np.float32), (3, 3), 0)[:, :, None]
    return crop.astype(np.float32) * (1 - soft) + out * soft, region


def line_colour(crop, places, light):
    """A line's colour: per sampled place the darkest (or lightest) pixel of its 3 x 3 neighbourhood; the median."""
    lum = cv2.cvtColor(crop, cv2.COLOR_BGR2LAB)[:, :, 0].astype(int)
    vals = []
    for x, y in places:
        ys, xs = slice(max(0, y - 1), y + 2), slice(max(0, x - 1), x + 2)
        patch, pl = crop[ys, xs].reshape(-1, 3), lum[ys, xs].reshape(-1)
        vals.append(patch[np.argmax(pl) if light else np.argmin(pl)])
    return np.median(np.array(vals, np.float32), 0)


def smudge_patch(crop, mask, lines, regions):
    patch, region = redraw(crop, mask, lines, regions)
    return patch, region.astype(np.uint8)


# ---------------------------------------------------------------- the passes
MARK_BOX, MARK_GROW = (0.0, 0.0, 0.16, 0.07), 2    # remove_watermark.py's settings for take 7


def stream(path):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "2", "-i", path, *SWS, "-f", "rawvideo", "-pix_fmt",
                          "bgr24", "-"], stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    p.wait()


def crop_of(f, box):
    x0, y0, x1, y1 = box
    return f[y0:y1, x0:x1]


def key_alpha(f, held, region, tol=16):
    """The patch's own area, except where the frame no longer matches the cut's held crop (nothing passes here in
    take 7; the key is there in case)."""
    ok = (np.abs(f.astype(np.int16) - held.astype(np.int16)).max(2) <= tol).astype(np.float32)
    a = cv2.GaussianBlur(cv2.dilate(region, np.ones((3, 3), np.uint8)).astype(np.float32), (3, 3), 0) * ok
    return a[:, :, None]


def main():
    cel, take, fixed, outp = sys.argv[1:5]
    check = sys.argv[sys.argv.index("--check") + 1] if "--check" in sys.argv else None
    tmp = tempfile.mkdtemp()
    m4a, clean_wav, events, (tt, f0) = fix_sound(take, tmp)
    print("sound: taps kept at", [round(float(e), 3) for e in events], "s; hum followed in", int((f0 > 0).sum()),
          "frames,", f"{f0[f0 > 0].min():.0f}-{f0.max():.0f} Hz")
    mask = remove_watermark.find_mask(fixed, MARK_BOX, MARK_GROW)
    print("the mark's mask:", int((mask > 0).sum()), "px")

    # pass 1: the held crops of each cut (their median, so the twos' encoding noise averages out)
    want = {}
    for c0, c1, plate in PEG_CUTS:
        want.setdefault(("peg", c0), list(range(plate - 6, plate + 7)))
    for c0, c1 in MERLON_CUTS:
        want[("merlon", c0)] = list(range(c0 + 2, c1 - 2, 3))
    for c0, c1 in HORN_CUTS:
        want[("horn", c0)] = list(range(c0 + 2, c1 - 2, 3))
    boxes = {"peg": PEG_BOX, "merlon": MERLON_BOX, "horn": HORN_BOX}
    got = {k: [] for k in want}
    for i, f in enumerate(stream(cel)):
        for k, idx in want.items():
            if i in idx:
                got[k].append(crop_of(f, boxes[k[0]]).copy())
    held = {k: np.median(np.stack(v), 0).astype(np.uint8) for k, v in got.items()}
    patches = []   # (first, end, box, held crop, patch, area, kind)
    for c0, c1, plate in PEG_CUTS:
        h = held[("peg", c0)]
        p, area = peg_plate(h)
        patches.append((c0, c1, PEG_BOX, h, p, area, "peg"))
    for c0, c1 in MERLON_CUTS:
        h = held[("merlon", c0)]
        p, area = smudge_patch(h, crop_of(mask, MERLON_BOX), MERLON_LINES, MERLON_REGIONS)
        patches.append((c0, c1, MERLON_BOX, h, p, area, "smudge"))
    for c0, c1 in HORN_CUTS:
        h = held[("horn", c0)]
        p, area = smudge_patch(h, crop_of(mask, HORN_BOX), HORN_LINES, HORN_REGIONS)
        patches.append((c0, c1, HORN_BOX, h, p, area, "smudge"))

    # pass 2: lay them in and encode, with the cleaned sound
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                            "-r", "24", "-i", "-", "-i", m4a, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                            "-crf", "12", "-preset", "slow", "-threads", "3", *SWS, "-pix_fmt", "yuv420p",
                            "-c:a", "copy", outp], stdin=subprocess.PIPE)
    n = 0
    shown = {500, 510, 534, 578, 586, 590, 30, 700, 520, 600}
    for i, f in enumerate(stream(cel)):
        g = f.copy()
        for c0, c1, box, h, p, area, kind in patches:
            if c0 <= i < c1:
                x0, y0, x1, y1 = box
                cr = g[y0:y1, x0:x1]
                if kind == "peg":
                    out = lay_in(cr, h, p, area)
                else:
                    a = key_alpha(cr, h, area)
                    out = cr.astype(np.float32) * (1 - a) + p * a
                g[y0:y1, x0:x1] = np.clip(np.round(out), 0, 255).astype(np.uint8)
        if check and i in shown:
            for c0, c1, box, *_ in patches:
                if c0 <= i < c1:
                    a_, b_ = crop_of(f, box), crop_of(g, box)
                    for z in (2, 4):
                        big = [cv2.resize(v, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC if z == 2 else
                                          cv2.INTER_NEAREST) for v in (a_, b_)]
                        cv2.imwrite(f"{check}/v2_{i:03d}_{box[0]}_{z}x.png", np.vstack(big))
        enc.stdin.write(g.tobytes())
        n += 1
    enc.stdin.close()
    enc.wait()
    print("wrote", outp, n, "frames")


if __name__ == "__main__":
    main()
