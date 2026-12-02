"""Take 7's free fixes, second round (the author's CapCut take "Don't.", 2 December 2026): the music bed under cut 10,
the doubled peg in cuts 7 and 9, and the watermark's smudges on the merlons and the neon horn. Made on K07_cel.mp4
(fix_k07.py's cut-8 head fix, the watermark out, the cel pass), so that file is kept and this one is K07_cel_v2.mp4;
fix_k07.py is not changed.

1. The sound. A faint C-major music bed plays under cut 10 from about 26.3 s to the end (lines at 130, 196, 260, 328,
   389, 522 Hz and up to about 5 kHz, several of them close pairs and triplets a few Hz apart that beat, a chorus;
   G and D added from 28.8 s; about -31 to -36 dBFS), and the package says "no music". It is taken out where it is,
   in the take's own sound (the CapCut take's AAC, decoded at its 32 kHz; the cel pass's 256k re-encode is a second
   generation), as lines, so that nothing but the bed's lines is touched:
   - The bed's lines are fitted as sinusoids and subtracted (sin_pass): frames of 0.06-0.30 s, the spectral peaks
     standing 3 x over the room's median there (the room: 25.30-26.12 s, just before the bed) fitted jointly by
     weighted least squares with a linear envelope, the frames' models overlap-added; nine passes, three per band
     (55-620 Hz, 0.58-1.65 kHz, 1.55-9 kHz), long frames that part the close pairs first, then shorter ones that
     follow the beating. Each line is left at half the room's own magnitude there, so the room is not hollowed out.
   - The events weigh nothing in those fits (event_mask: a 16 ms spectral-flux detector, robust deviations from the
     room before the bed): Stan's steps and scuff (26.25, 26.30, 26.40 s), the taps (26.45, 26.95, 27.59, 27.78 s), the
     angel's nudge (27.90 s) and the brush at the end (29.89-30.03 s). A footstep or a tap never enters a fit, so it is
     never taken out; its own sound stays as the take has it (the round-one cut turned them down 3-13 dB).
   - Under those events the frame model cannot follow the bed's beating pairs through the gap (the round-one 'ting'
     at 2.09 kHz under the nudge), so there the bed's lines above 600 Hz are notched out instead (notch_in: a 1 s
     spectrum round the gap, every bin 10 dB over its +-25 Hz median, +-2 Hz and the window's main lobe): the event
     keeps all but its own content in those narrow bands. The same, from 100 Hz and against the bed's spectrum just
     after (26.48-27.25 s), over its onset (26.26-26.50 s), which rises under Stan's steps; and from 55 Hz, on the
     take itself, over the last 0.18 s (29.85 s to the cut), where the brush's stroke leaves the frames too little.
   - Gary's two-note hum (28.17-28.75 s, 195 gliding to 171 Hz, then about 150 Hz) is no event and no line of the
     bed: wherever its fundamental stands 15 x over the room, no line within its harmonics' reach is fitted, so the
     hum stays as the take has it. The room's own hum lines stay where they are no louder than in the room.
   - Everything before 26.208 s is the take's own AAC, packet for packet, so it decodes bit for bit as the take: the
     new sound is encoded (AAC, 192k) and spliced in from the AAC frame whose sound starts at 26.208 s (frame 820 of
     941). That frame overlaps the take's last kept frame over 26.208-26.240 s, and the two cancel each other's
     aliasing only if both carry the same sound there, so the cleaned sound starts at 26.240 s (a 5 ms ramp; the bed
     there is no line yet, only a faint rise under Stan's scuff). The take's 1024-sample priming and edit list are
     kept, so the sound is sample-aligned with the picture as before (0 samples' lag) and runs to the take's own end
     at 30.08 s (the cel pass's -shortest had cut its last 64 ms); after the take's own cut at 30.029 s nothing is
     taken out, so its last 50 ms are the take's near-silence, re-encoded.
2. The doubled peg (cuts 7 and 9). While the angel is lifted away (frames 500-534 in cut 7 and 578-591 in cut 9; it
   sits on its peg in 464-499 and from 592), a brass peg stays standing on the base, with the angel's shadow beside
   it, though the angel carries its own peg. P02 shows an empty hole. Per cut, on a frame where nothing passes (520,
   580): the peg (its brass and its dark outline) and the shadow (darker than L 100 in the ellipse right of it, the
   base's front edge excluded) are filled from the base round them (a smooth, harmonic fill), and a small round hole
   is drawn where the peg stood (centre 673.5, 542; 31 x 7 px): the ink outline, a brass sleeve ring with a lighter
   near lip, the far inner wall dark brass and the depth near black, in the peg's own colours (as P02's hole), drawn
   at 8x and reduced; the base's own fine paint grain is laid back over the fill (base_grain), so it does not read as
   an airbrushed patch. The plate is laid in over its own area wherever the frame still matches the cut's plate (within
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
   line from 1.8 px at its top to 3 px where it runs out along the glow, as drawn); the light edges first, then the
   ink over them, and the left merlon's light front-to-side edge starts below the outline's ink at its peak. The
   horn's outer contour is drawn with the art's own falloff (edge_glow): the wall, a soft glow band 4-5 px wide, then
   the ink, a profile measured on the contour's own rows outside the footprint, laid on the ink's centre line read off
   the take row by row, and only on the rows the fill damaged (y 23-41; elsewhere the cel's own edge stays). The
   layouts are held in these cuts (the crops repeat exactly), so one patch per cut, made on the cut's median crop, is
   laid over every frame of the cut (keyed in case anything passed; nothing does). The vending machine glass, the
   clouds and the ceiling seam are left as the clean pass left them.

Second round of this script (2 December, after the check of the first K07_cel_v2.mp4): the sound rebuilt as above
(the bed's lines subtracted instead of its bins replaced by room-like noise, which had turned Stan's steps and the
taps down, left the bed's onset at the splice and a 2.09 kHz 'ting' under the nudge, made the room too even and filled
the take's last 50 ms with noise); the horn's outer contour on the take's centre line with the art's falloff, and only
where damaged; the merlon's light edge kept off the ink at the peak; grain on the peg's fill.

Usage: fix_k07_v2.py CEL.mp4 TAKE.mp4 FIXED.mp4 OUT.mp4 [--check DIR] [--sound-only]
  (CEL out/takes/K07_cel.mp4, TAKE out/takes/K07_capcut_take1.mp4, FIXED out/takes/K07_fixed.mp4 for the mark's mask;
  with --sound-only OUT is the cleaned sound alone, an .m4a)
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
from scipy.ndimage import maximum_filter1d, median_filter, uniform_filter1d

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import remove_watermark   # noqa: E402  the mark's mask, as the clean pass made it

cv2.setNumThreads(2)
SWS = ["-sws_flags", "bicubic+accurate_rnd+full_chroma_int"]
W, H = 1280, 720

# ---------------------------------------------------------------- 1. the sound
SR = 32000
SPLICE = 820                       # the first AAC frame replaced; its sound starts at 26.208 s
T0 = (SPLICE - 1) * 1024 / SR      # 838656 / 32000 = 26.208 s: the take's own samples, bit for bit, up to here
CF0 = SPLICE * 1024 / SR           # 26.240 s: the cleaned sound starts here, after the frame's overlap with the take's
#                                    last frame (26.208-26.240 s), where both frames must carry the same sound or
#                                    their aliasing does not cancel
T_START, T_END = 26.15, 30.029     # the frames' span; the take's sound is cut off at 30.029 s (then its codec tail)
ROOM = (25.30, 26.12)              # the room just before the bed
HUM = (28.10, 28.82)               # round Gary's hum (no event masks; its harmonics are kept out of the fits)
ONSET, ONSET_REF = (26.26, 26.50), (26.48, 27.25)
END = (29.85, T_END)               # the last 0.18 s: the brush's stroke masks the frames, and the take is cut at T_END
PASSES = [  # (low, high Hz, frame s, step s, one line per this x 1/frame Hz)
    (55, 620, 0.30, 0.030, 1.2), (55, 620, 0.20, 0.020, 1.2), (55, 620, 0.30, 0.030, 1.2),
    (580, 1650, 0.30, 0.020, 0.8), (580, 1650, 0.16, 0.016, 1.2), (580, 1650, 0.10, 0.010, 1.2),
    (1550, 9000, 0.10, 0.010, 1.2), (1550, 9000, 0.06, 0.006, 1.2), (1550, 9000, 0.10, 0.010, 1.2)]


def stft_mag(m, n, hop, t0, t1):
    seg = m[int(t0 * SR):int(t1 * SR)]
    fr = np.lib.stride_tricks.sliding_window_view(seg, n)[::hop] * np.hanning(n)
    t = t0 + (np.arange(len(fr)) * hop + n / 2) / SR
    return t, np.fft.rfftfreq(n, 1 / SR), np.abs(np.fft.rfft(fr, axis=1)) ** 2


def event_mask(m, quiet=(25.35, 26.02), grow=0.012, ramp=0.004):
    """1 where the fits may use the sound, 0 on the transients (Stan's steps, the scuff, the taps, the brush): 16 ms
    spectra in 2 ms steps; per bin the log of the power over its running median (+-150 ms), its positive part averaged
    over 60 Hz-12 kHz, 60-600 Hz, 0.6-1.6 kHz and 1.5-12 kHz, in robust deviations from the room just before the bed;
    over 3 (60-600 Hz: 4, 0.6-1.6 kHz: 3.5) in any of them is an event, widened by 12 ms each side."""
    t, f, P = stft_mag(m, 512, 64, T_START - 2.8, T_END + 0.05)
    med = median_filter(P, size=(151, 1), mode="nearest")
    r = np.maximum(0, np.log((P + 1e-20) / (med + 1e-20)))
    q = (t > quiet[0]) & (t < quiet[1])
    ev = np.zeros(len(t), bool)
    for (lo, hi), z in (((60, 12000), 3.0), ((60, 600), 4.0), ((600, 1600), 3.5), ((1500, 12000), 3.0)):
        d = r[:, (f >= lo) & (f <= hi)].mean(1)
        b = np.median(d[q]); s = 1.4826 * np.median(np.abs(d[q] - b))
        ev |= (d - b) / s > z
    ev &= ~((t > HUM[0]) & (t < HUM[1])) & (t > T_START)
    mask = np.ones(len(m))
    for i in np.where(ev)[0]:
        mask[max(0, int((t[i] - 0.008 - grow) * SR)):int((t[i] + 0.008 + grow) * SR)] = 0
    mask[int(T_END * SR):] = 0
    k = int(ramp * SR)
    return np.clip(np.where(mask == 0, 0, uniform_filter1d(mask, 2 * k + 1)), 0, 1)


def hum_track(m):
    """Gary's hum: its fundamental (135-215 Hz) wherever it stands 15 times over the room, in 128 ms spectra."""
    _, _, P = stft_mag(m, 4096, 256, ROOM[0], ROOM[1])
    room = np.sqrt(np.median(P, 0))
    t, f, P = stft_mag(m, 4096, 256, HUM[0] - 0.1, HUM[1] + 0.1)
    a = np.sqrt(P)
    kk = np.where((f > 135) & (f < 215))[0]
    f0 = np.zeros(len(t))
    for i in range(len(t)):
        j = kk[np.argmax(a[i, kk])]
        if a[i, j] > 15 * room[j] and HUM[0] < t[i] < HUM[1]:
            l0, l1, l2 = np.log(a[i, j - 1:j + 2] + 1e-12)
            f0[i] = f[j] + 0.5 * (l0 - l2) / (l0 - 2 * l1 + l2) * (f[1] - f[0])
    return t, f0


def room_mag(m, n, nfft):
    win = np.hanning(n)
    seg = m[int(ROOM[0] * SR):int(ROOM[1] * SR)]
    fr = np.lib.stride_tricks.sliding_window_view(seg, n)[::max(1, n // 8)] * win
    return np.median(np.abs(np.fft.rfft(fr, nfft, axis=1)) * 2 / win.sum(), 0)


def sin_pass(xc, flo, fhi, L, hop_s, nms, wmask, hum, thr=3.0, shrink=0.5, gap=4.0, qmin=0.2, ridge=1e-4,
             ridge_lin=3e-2, reject=2.5):
    """One pass of the bed's lines as sinusoids. Frames of L s (Hann) every hop_s s; in each, the spectral peaks
    standing thr x over the room's median magnitude between flo and fhi (one per nms/L Hz; none on Gary's hum's
    harmonics) are fitted jointly, block by block, by weighted least squares: cos and sin, and each times the time (a
    linear envelope), the events weighted 0, so a footstep or a tap never enters the fit and is never taken out. Each
    line is shrunk to leave half the room's own magnitude there; the frames' models are overlap-added."""
    n = int(round(L * SR)) // 2 * 2
    nfft = 1 << int(np.ceil(np.log2(8 * n)))
    win = np.hanning(n)
    fq = np.fft.rfftfreq(nfft, 1 / SR)
    ref = room_mag(xc.mean(1), n, nfft)
    acc, wacc = np.zeros_like(xc), np.zeros(len(xc))
    tau = (np.arange(n) - n / 2) / SR
    taun = tau / (L / 2)
    hum_t, hum_f0 = hum
    for tc in np.arange(T_START, T_END + 0.1 + 1e-9, hop_s):
        i0 = int(round(tc * SR)) - n // 2
        if i0 < 0 or i0 + n > len(xc):
            continue
        seg = xc[i0:i0 + n]
        w = win * wmask[i0:i0 + n]
        q = w.sum() / win.sum()
        if q < qmin:
            continue
        mag = np.abs(np.fft.rfft(seg.mean(1) * w, nfft)) * 2 / w.sum()
        band = (fq >= flo) & (fq <= fhi)
        mid = mag[1:-1]
        pk = np.where(band[1:-1] & (mid > mag[:-2]) & (mid >= mag[2:]) & (mid > thr * ref[1:-1]))[0] + 1
        sel = (hum_t >= tc - L / 3) & (hum_t <= tc + L / 3) & (hum_f0 > 0)
        if sel.any() and len(pk):
            lo, hi = hum_f0[sel].min(), hum_f0[sel].max()
            keep = np.ones(len(pk), bool)
            for h in range(1, 60):
                keep &= ~((fq[pk] > h * lo - 1.5 / L - 4) & (fq[pk] < h * hi + 1.5 / L + 4))
            pk = pk[keep]
        if len(pk):
            sc, kept = mag[pk] / ref[pk], []
            for j in np.argsort(sc)[::-1]:
                if all(abs(fq[pk[j]] - fq[a]) > nms / L for a in kept):
                    kept.append(pk[j])
            pk = np.array(sorted(kept), int)
        if len(pk) == 0:
            wacc[i0:i0 + n] += win * q
            continue
        l0, l1, l2 = (np.log(mag[pk + d] + 1e-15) for d in (-1, 0, 1))
        den = l0 - 2 * l1 + l2
        fr = fq[pk] + np.clip(np.where(np.abs(den) > 1e-12, 0.5 * (l0 - l2) / den, 0), -0.5, 0.5) * fq[1]
        rr, mm = ref[pk], mag[pk]
        cuts = list(np.where(np.diff(fr) > gap / L)[0] + 1)
        bounds, extra = [0] + cuts + [len(fr)], []
        for b0, b1 in zip(bounds[:-1], bounds[1:]):          # at most 24 lines a block: split at the widest gaps
            stack = [(b0, b1)]
            while stack:
                c0, c1 = stack.pop()
                if c1 - c0 <= 24:
                    continue
                j = c0 + 5 + int(np.argmax(np.diff(fr[c0:c1])[4:-4]))
                extra.append(j)
                stack += [(c0, j), (j, c1)]
        cuts = sorted(set(cuts + extra))
        model = np.zeros_like(seg)
        for bf, br, bm in zip(np.split(fr, cuts), np.split(rr, cuts), np.split(mm, cuts)):
            ph = 2 * np.pi * np.outer(tau, bf)
            c, s_ = np.cos(ph), np.sin(ph)
            B = np.concatenate([c, s_, c * taun[:, None], s_ * taun[:, None]], 1)
            k = len(bf)
            Bw = B * w[:, None]
            BtB = Bw.T @ B
            d = np.diag(BtB).mean()
            BtB[np.arange(2 * k), np.arange(2 * k)] += ridge * d
            BtB[np.arange(2 * k, 4 * k), np.arange(2 * k, 4 * k)] += ridge_lin * d
            th = np.linalg.solve(BtB, Bw.T @ seg)
            amp = np.hypot(th[:k].mean(1), th[k:2 * k].mean(1))
            fac = np.clip(1 - shrink * br / np.maximum(amp, 1e-15), 0, 1)
            fac[amp > reject * bm + 1e-9] = 0                    # a fit that runs away from the spectrum: dropped
            model += B @ (th * np.tile(fac, 4)[:, None])
        acc[i0:i0 + n] += model * (win * q)[:, None]
        wacc[i0:i0 + n] += win * q
    out = np.where(wacc[:, None] > 1e-6, acc / np.maximum(wacc, 1e-6)[:, None], 0)
    out[:int(T_START * SR)] = 0
    out[int(T_END * SR):] = 0
    return out


def notch_in(x, clean, spans, flo, thr_db, halfw, ref_span=None, side=0.5, fhi=9000, xf=0.008, on_take=False):
    """Within each span, the cleaned sound with the bed's lines notched out above flo: a Hann-windowed spectrum of
    the span and 0.5 s each side; every bin standing thr_db over its +-25 Hz median (in the take round the span, or
    in ref_span), widened by the window's main lobe and halfw Hz, set to zero with soft edges. The lines hold steady
    over that second, so the notch takes them out whatever their beating; whatever else sounds there loses only its
    own content in those narrow bands. Crossfaded in over 8 ms at the span's edges. With on_take, the take itself is
    notched there instead of the cleaned sound (where the frames had too little to fit, at the very end)."""
    out = clean.copy()
    for a, b in spans:
        a, b = int(a * SR), int(b * SR)
        s0, s1 = max(0, a - int(side * SR)), b + int(side * SR)
        n = s1 - s0
        pad = max(0, s1 - len(x))                         # past the file's end: silence, so the span stays centred
        xs = np.concatenate([x[s0:s1], np.zeros((pad, x.shape[1]))])
        cs = np.concatenate([out[s0:s1], np.zeros((pad, x.shape[1]))])
        src = xs if on_take else cs
        win = np.hanning(n)
        f = np.fft.rfftfreq(n, 1 / SR)
        if ref_span is None:
            mag = np.abs(np.fft.rfft(xs.mean(1) * win))
        else:
            r0, r1 = int(ref_span[0] * SR), int(ref_span[1] * SR)
            mag = np.abs(np.fft.rfft(x[r0:r1].mean(1) * np.hanning(r1 - r0), n))
        ldb = 20 * np.log10(mag + 1e-15)
        pk = (ldb - median_filter(ldb, size=int(50 / f[1]) | 1, mode="nearest") > thr_db) & (f >= flo) & (f <= fhi)
        wide = maximum_filter1d(pk.astype(np.uint8), int(2 * (2 + halfw / f[1])) + 1) > 0
        gain = 1 - uniform_filter1d(wide.astype(float), 3)
        hi = np.clip((f - (flo - 40)) / 80, 0, 1)
        y = np.fft.irfft(np.fft.rfft(src * win[:, None], axis=0) * (1 - hi + gain * hi)[:, None], n, axis=0)
        g = ((np.arange(s0, s1) >= a) & (np.arange(s0, s1) < b)).astype(float)
        k = int(xf * SR)
        g = np.clip(uniform_filter1d(np.minimum(1, uniform_filter1d(g, 2 * k + 1) * 3), k + 1), 0, 1)
        g[np.arange(s0, s1) >= int(T_END * SR)] = 0
        rec = np.where((win > 0.5)[:, None], y / np.maximum(win, 1e-3)[:, None], cs)
        e = s1 - pad
        out[s0:e] = (cs * (1 - g[:, None]) + rec * g[:, None])[:e - s0]
    return out


def remove_bed(a):
    m = a.mean(1)
    wm = event_mask(m)
    hum = hum_track(m)
    cur = a.copy()
    for flo, fhi, L, hop, nms in PASSES:
        cur = cur - sin_pass(cur, flo, fhi, L, hop, nms, wm, hum)
    z = (wm < 0.5).astype(int)
    d = np.diff(np.r_[0, z, 0])
    gaps = [(s / SR, e / SR) for s, e in zip(np.where(d == 1)[0], np.where(d == -1)[0]) if T_START < s / SR < T_END]
    cur = notch_in(a, cur, gaps, 600, 10.0, 2.0)                       # under the events, above 600 Hz
    cur = notch_in(a, cur, [ONSET], 100, 10.0, 1.5, ref_span=ONSET_REF)  # the bed's onset, under Stan's steps
    cur = notch_in(a, cur, [END], 55, 10.0, 2.0, on_take=True)         # the brush's last stroke up to the cut
    gate = np.clip((np.arange(len(a)) / SR - CF0) / 0.005, 0, 1)
    gate[int(T_END * SR):] = 0
    return a - (a - cur) * gate[:, None], gaps, hum


def adts_frames(data):
    frames, i = [], 0
    while i < len(data):
        assert data[i] == 0xFF and (data[i + 1] & 0xF0) == 0xF0, f"not an ADTS frame at byte {i}"
        size = ((data[i + 3] & 3) << 11) | (data[i + 4] << 3) | (data[i + 5] >> 5)
        frames.append(data[i:i + size])
        i += size
    return frames


def fix_sound(take, tmp):
    """The take's sound with the bed taken out from 26.240 s, as an .m4a of the take's own AAC frames up to 26.208 s."""
    run = lambda *c: subprocess.run(["ffmpeg", "-v", "error", "-y", *c], check=True)
    wav, adts = os.path.join(tmp, "take.wav"), os.path.join(tmp, "take.aac")
    run("-i", take, "-vn", "-c:a", "pcm_f32le", wav)
    run("-i", take, "-vn", "-c:a", "copy", "-f", "adts", adts)
    a, sr = sf.read(wav, always_2d=True, dtype="float64")
    assert sr == SR
    out, events, track = remove_bed(a)
    assert np.array_equal(out[:int(round(CF0 * SR))], a[:int(round(CF0 * SR))])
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


def base_grain(p, area, inside, block=12, step=6, seed=7):
    """The base's own fine paint texture for the filled area (a smooth fill alone reads as an airbrushed patch under a
    contrast stretch): the detail of the base round it (the crop less its 1.2 px blur), in a ring 4-16 px outside the
    area and away from its sharper edges, copied in as random 12 x 12 blocks (Hann-feathered, seeded, so the plate
    holds still through the cut), scaled to the ring's own detail level."""
    rng = np.random.default_rng(seed)
    pf = p.astype(np.float32)
    hp = pf - cv2.GaussianBlur(pf, (0, 0), 1.2)
    lum = cv2.cvtColor(p, cv2.COLOR_BGR2LAB)[:, :, 0].astype(np.float32)
    grad = cv2.magnitude(cv2.Sobel(cv2.GaussianBlur(lum, (0, 0), 1.5), cv2.CV_32F, 1, 0),
                         cv2.Sobel(cv2.GaussianBlur(lum, (0, 0), 1.5), cv2.CV_32F, 0, 1))
    a8 = area.astype(np.uint8)
    ring = (cv2.dilate(a8, np.ones((33, 33), np.uint8)) > 0) & ~(cv2.dilate(a8, np.ones((9, 9), np.uint8)) > 0)
    ring &= (grad < 20) & ~inside
    ok = cv2.erode(ring.astype(np.uint8), np.ones((block, block), np.uint8)) > 0
    src = np.argwhere(ok)
    tex, wt = np.zeros_like(hp), np.zeros(hp.shape[:2], np.float32)
    hw = np.outer(np.hanning(block + 2)[1:-1], np.hanning(block + 2)[1:-1]).astype(np.float32)
    ys, xs = np.where(cv2.dilate(a8, np.ones((5, 5), np.uint8)) > 0)
    h = block // 2
    for y in range(ys.min() - h, ys.max() + 1, step):
        for x in range(xs.min() - h, xs.max() + 1, step):
            if y - h < 0 or x - h < 0 or y + h > p.shape[0] or x + h > p.shape[1]:
                continue
            sy, sx = src[rng.integers(len(src))]
            tex[y - h:y + h, x - h:x + h] += hp[sy - h:sy + h, sx - h:sx + h] * hw[:, :, None]
            wt[y - h:y + h, x - h:x + h] += hw
    tex /= np.maximum(wt, 1e-6)[:, :, None]
    soft = cv2.GaussianBlur(a8.astype(np.float32), (5, 5), 0)
    sd_ring = hp[ring].std(0)
    sd_tex = tex[area > 0].std(0)
    return tex * (sd_ring / np.maximum(sd_tex, 1e-6))[None, None, :] * soft[:, :, None]


def peg_plate(p):
    """The plate with the peg and shadow filled from the base and the empty hole drawn; and the area it covers."""
    peg, shadow = peg_masks(p)
    area = cv2.dilate((peg | shadow).astype(np.uint8), np.ones((7, 7), np.uint8))
    filled = harmonic_fill(p, area) + base_grain(p, area, peg | shadow)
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
    dict(pts=[(46.85, 38.4), (44.6, 52), (44.5, 56)], w=1.6, reach=3, light=True,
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
HORN_OUTER = [(50.5, 0), (48.5, 4), (46.0, 6.5), (44.2, 9), (42.2, 12), (41.2, 14), (40.4, 16), (39.6, 18),
              (38.4, 20), (37.8, 22), (37.5, 24), (37.0, 26), (36.8, 28), (36.3, 30), (35.9, 32), (35.7, 34),
              (35.7, 36), (35.8, 38), (36.1, 40), (36.3, 42), (36.5, 44), (36.9, 46), (37.2, 48), (38.0, 50),
              (38.3, 52), (39.0, 54), (39.9, 56), (41.5, 60)]   # the ink's centre row by row, read off the take
HORN_INNER = [(63.5, 0), (62.0, 3), (61.5, 7), (60.3, 10), (60.0, 14), (60.0, 24), (61.0, 28), (62.5, 32), (64.0, 35),
              (65.2, 37), (66.6, 39), (68.2, 40.8), (70.2, 42.6), (72.6, 44.4), (75.0, 46), (79.0, 48), (83.5, 50),
              (88.0, 51.8), (93.0, 52.5), (97.0, 54)]
HORN_LINES = [
    dict(pts=HORN_OUTER, w=1.8, reach=12, sample=[(36, 46), (36, 47), (37, 48), (38, 49), (38, 50), (38, 51)],
         glow=(-7.5, 1.0)),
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
    for ln in sorted(lines, key=lambda q: not q.get("light", False)):   # light edges first, the ink over them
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
    for ln in lines:
        if ln.get("glow"):
            out = edge_glow(crop, out, region, ln["pts"], *ln["glow"])
    soft = cv2.GaussianBlur(region.astype(np.float32), (3, 3), 0)[:, :, None]
    return crop.astype(np.float32) * (1 - soft) + out * soft, region


def edge_glow(crop, out, region, pts, s0, s1, wall=(-11.0, -8.5), step=0.5):
    """An edge drawn with the art's own falloff rather than a hard line: across the edge (signed distance s from the
    ink's centre line, negative on the left, the wall's side) the drawing goes from the wall's colour through a soft
    glow band 4-5 px wide to the ink. That profile (each pixel's offset from its row's wall colour, by s, the median
    in 0.5 px steps) is measured on the edge's own rows outside the fill's footprint and laid over the footprint's
    rows from s0 to s1, on that row's filled wall colour; it fades out over the last px at each end."""
    h, w = crop.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    d, pos = seg_dist(xx, yy, pts)
    xs = np.interp(yy, [p[1] for p in pts], [p[0] for p in pts])
    sd = np.where(xx < xs, -d, d)
    cf, of = crop.astype(np.float32), out.astype(np.float32)
    clean = ~(cv2.dilate(region.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & (pos > 0.08) & (pos < 0.92)
    def row_wall(img, ok):
        wl = np.full((h, 3), np.nan, np.float32)
        band = (sd >= wall[0]) & (sd <= wall[1]) & ok
        for y in range(h):
            if band[y].sum() >= 1:
                wl[y] = np.median(img[y][band[y]], 0)
        return wl
    wc = row_wall(cf, clean)
    bins = np.arange(s0 - 1.0, s1 + 1.0 + 1e-9, step)
    prof = np.full((len(bins), 3), np.nan, np.float32)
    for i, b in enumerate(bins):
        sel = clean & (np.abs(sd - b) <= step / 2) & ~np.isnan(wc[:, 0])[:, None]
        if sel.sum() >= 3:
            prof[i] = np.median(cf[sel] - wc[np.where(sel)[0]], 0)
    good = ~np.isnan(prof[:, 0])
    for c in range(3):
        prof[:, c] = np.interp(bins, bins[good], prof[good, c])
    wo = row_wall(of, region | clean)
    for y in range(h):                                  # rows without wall pixels in the band: the nearest row's
        if np.isnan(wo[y, 0]):
            ok = np.where(~np.isnan(wo[:, 0]))[0]
            wo[y] = wo[ok[np.argmin(np.abs(ok - y))]]
    colour = wo[:, None, :] + np.stack([np.interp(sd, bins, prof[:, c]) for c in range(3)], -1)
    a = np.clip(np.minimum(sd - (s0 - 1.0), (s1 + 1.0) - sd), 0, 1) * region
    a = a[:, :, None]
    res = of * (1 - a) + colour * a
    # rows the fill left right (the edge already as drawn, within 5 L of the profile): the crop's own pixels back
    lum = lambda im: cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB)[:, :, 0].astype(np.float32)
    sq = (lum(cf) - lum(colour)) ** 2
    band = region & (sd >= s0 + 1.0) & (sd <= s1 + 1.0)
    dmg = np.array([np.sqrt(sq[y][band[y]].mean()) if band[y].sum() >= 4 else 99.0 for y in range(h)])
    edge_glow.rows = dmg
    keep = np.convolve(np.clip((9.0 - dmg) / 3.0, 0, 1), np.ones(3) / 3, mode="same")
    near = np.clip(9.5 - np.abs(sd), 0, 1) * region
    k = (keep[:, None] * near)[:, :, None]
    return res * (1 - k) + cf * k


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
    m4a, clean_wav, gaps, (tt, f0) = fix_sound(take, tmp)
    print("sound: events kept out of the fits at", [(round(a, 3), round(b, 3)) for a, b in gaps], "s; hum followed in",
          int((f0 > 0).sum()), "frames,", f"{f0[f0 > 0].min():.0f}-{f0.max():.0f} Hz")
    if "--sound-only" in sys.argv:
        subprocess.run(["cp", m4a, outp], check=True)
        return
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
