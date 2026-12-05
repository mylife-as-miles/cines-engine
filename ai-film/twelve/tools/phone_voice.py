#!/usr/bin/env python3
"""TWELVE: make a voice sound as if it comes out of a real mobile phone's earpiece, held at Daniel's ear on a
quiet snowy street at night, and heard from just beside him. Free, made here (numpy, scipy, librosa, ffmpeg).

    python tools/phone_voice.py <in.wav|in.mp4> <out.wav> [--from S --to S ...] [options]

Each --from/--to pair marks one phrase in the input (give them roughly; the speech inside is found and trimmed).
The phrases are joined with a natural gap (--gap, 0.4 s; --gap -1 keeps the take's own spacing) and the whole
line goes through the phone as one call. A JSON file beside the output (or --json) gives each phrase's start and
end in the output. Use the same settings for every one of Anna's lines (L08, L10, L15, L17) and they will match.

What happens, in order:

1. Her voice alone. The take is read as mono at 16 kHz (nothing above 4 kHz survives a phone call anyway).
   a. Held notes and steady noise out: for every frequency, what stays put for most of the last 0.7 s (the video
      model's held music, the wind's hiss) is measured and subtracted; a voice moves, so it stays.
   b. Steps out of the vowels: while she is voicing, the part of the sound that is a short broadband crack (boots
      in snow) is pushed down by a harmonic/percussive split; her consonants, which fall between voicing, are left.
   c. Only speech: where she is voicing is found with a pitch tracker, widened a little either side to keep the
      "sh" before a word and the "p" or "t" after it; the rest is gated off. Each phrase is trimmed to its speech.
2. Her phone (the sending end). A phone microphone's high-pass, the phone's own level control (it evens her out,
   as phones do), then down to 8 kHz with the telephone send curve: 300 to 3,400 Hz, a little lift near 2.5 kHz.
3. The call. A real speech codec round trip through ffmpeg: GSM full-rate (libgsm, 13 kbit/s, 20 ms frames), the
   G.711 mu-law of the network, and (by default) GSM again on Daniel's side, as a mobile-to-mobile call is. A
   faint line noise goes in first so the codec makes its own quiet "open line" between the words. Optional:
   --drops N lost 20 ms frames, covered as a phone covers them (the last frame repeated, quieter).
4. His phone (the receiving end). The receive curve, a slower level control, and up to 48 kHz.
5. The earpiece. A tiny receiver: no bass at all (it rolls off below about 450 Hz, and more because the phone is
   not sealed to his ear and we hear it from outside), its resonances (a hump near 1.1 kHz and a sharper one near
   2.8 kHz), and slight distortion (the cone's travel limits its low end, a little buzz in the top, about 2 to 3 %).
   The distortion is what puts the thin edge above 3.4 kHz that a filter alone never has.
6. The street. Heard from 20 to 30 cm away beside his head: his cheek and the phone's body give one very short
   reflection (a fraction of a millisecond), and the open street gives a few faint, far, dull reflections off the
   house fronts (snow eats the rest). No room, no reverb tail.
7. Out: 48 kHz mono, leading and trailing silence trimmed to 50 ms, peak at -6 dBFS (--peak).

Checks: run tools in ../the-weight-of-heaven/tools/hear.py for the words and earshot describe for what it hears.
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np
import librosa
import soundfile as sf
from scipy import signal
from scipy.ndimage import percentile_filter, uniform_filter1d, maximum_filter1d, binary_closing

WORK_SR = 16000
OUT_SR = 48000


# ----------------------------------------------------------------------------------------------------------- io
def read_mono(path, sr):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def ffmpeg_roundtrip(x, sr, enc_args, fmt):
    """Encode float audio with ffmpeg and decode it again; returns the decoded float audio (same length)."""
    pcm = np.clip(x, -1, 1).astype(np.float32).tobytes()
    enc = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-'] + enc_args +
                         ['-f', fmt, '-'], input=pcm, capture_output=True, check=True).stdout
    dec = subprocess.run(['ffmpeg', '-v', 'error', '-f', fmt] + (['-ar', str(sr), '-ac', '1'] if fmt in ('mulaw', 'alaw') else []) +
                         ['-i', '-', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-'],
                         input=enc, capture_output=True, check=True).stdout
    y = np.frombuffer(dec, np.float32).astype(np.float64)
    if len(y) < len(x):
        y = np.pad(y, (0, len(x) - len(y)))
    return y[:len(x)]


def db(v):
    return 20 * np.log10(np.maximum(v, 1e-12))


# ----------------------------------------------------------------------------------------- 1. her voice alone
N_FFT, HOP = 2048, 128          # at 16 kHz: 7.8 Hz bins, 8 ms frames


def voicing(x, sr):
    """Per frame (HOP), is she voicing: pYIN's voiced decision over a woman's range, not at its floor (a bass
    note), and no more than 26 dB under the loudest voiced frame."""
    f0, vflag, _ = librosa.pyin(x, fmin=110, fmax=520, sr=sr, frame_length=1024, hop_length=HOP, center=True)
    f0 = np.nan_to_num(f0)
    e = db(np.sqrt(np.mean(np.abs(librosa.stft(x, n_fft=1024, hop_length=HOP)) ** 2, axis=0)))
    n = min(len(f0), len(e)); f0, vflag, e = f0[:n], vflag[:n], e[:n]
    v = vflag & (f0 > 125)
    if v.any():
        v &= e > e[v].max() - 26
    return v


def clean(x, sr):
    D = librosa.stft(x, n_fft=N_FFT, hop_length=HOP)
    S = np.abs(D)
    # a. what holds still: per bin, the 35th percentile over 0.7 s (a note or a hiss that lasts most of that time)
    W = int(0.7 * sr / HOP) | 1
    B = percentile_filter(S, percentile=35, size=(1, W), mode='reflect')
    B = uniform_filter1d(B, 3, axis=0)
    g = np.clip(1.0 - 1.8 * (B / (S + 1e-9)) ** 2, 0.0, 1.0) ** 0.5      # power subtraction, 1.8 times over
    g = np.maximum(g, 10 ** (-24 / 20))
    g = uniform_filter1d(uniform_filter1d(g, 3, axis=0), 3, axis=1)       # smoothed: no twittering
    S1 = S * g
    # b. steps out of the vowels: while voiced, the broadband cracks are pushed down
    H, P = librosa.decompose.hpss(S1, kernel_size=(31, 17), power=2.0, mask=True)   # (time frames, freq bins)
    vf = voicing(librosa.istft(D * g, hop_length=HOP, length=len(x)), sr)
    voiced = np.zeros(S.shape[1], bool); n = min(len(vf), S.shape[1]); voiced[:n] = vf[:n]
    keep = np.where(voiced[None, :], H + 0.5 * P, 1.0)
    y = librosa.istft(D * g * keep, hop_length=HOP, length=len(x))
    return y, voiced


def speech_spans(y, voiced, sr, windows):
    """Inside each (from, to) window, the span of speech: voiced frames, widened back over a fricative onset
    and forward over a final release, judged by the 1.5-7 kHz energy."""
    fps = sr / HOP
    hi = librosa.stft(y, n_fft=512, hop_length=HOP)
    fr = librosa.fft_frequencies(sr=sr, n_fft=512)
    e_hi = db(np.sqrt(np.mean(np.abs(hi[(fr > 1500) & (fr < 7000)]) ** 2, axis=0)))
    e_all = db(np.sqrt(np.mean(np.abs(hi) ** 2, axis=0)))
    n = min(len(voiced), len(e_hi))
    spans = []
    for a_s, b_s in windows:
        a, b = int(a_s * fps), min(int(b_s * fps), n)
        idx = np.where(voiced[a:b])[0]
        if len(idx) == 0:
            spans.append((a_s, b_s)); continue
        v0, v1 = a + idx[0], a + idx[-1]
        ref_hi = np.percentile(e_hi[v0:v1 + 1], 90)
        ref_all = np.percentile(e_all[v0:v1 + 1], 90)
        s = v0                                            # back over "sh" / "s" (up to 220 ms)
        while s > max(a, v0 - int(0.22 * fps)) and e_hi[s - 1] > ref_hi - 22:
            s -= 1
        e = v1 + int(0.05 * fps)                          # the vowel's own fade, then a late "p" / "t" release
        late = np.where(e_hi[v1:min(b, v1 + int(0.18 * fps) + 1)] > ref_hi - 15)[0]   # (a burst in the top, 180 ms)
        if len(late):
            e = max(e, v1 + late[-1])
        spans.append((max(a_s, (s / fps) - 0.02), min(b_s, (e / fps) + 0.04)))
    return spans


# ------------------------------------------------------------------------------------- dynamics and filters
def level_control(x, sr, attack, release, thresh_db, ratio, makeup_db=0.0):
    """A phone's automatic level control: a feed-forward compressor on a smoothed RMS envelope."""
    a_a = np.exp(-1 / (attack * sr)); a_r = np.exp(-1 / (release * sr))
    p = x ** 2
    env = np.empty_like(p); e = 0.0
    for i, v in enumerate(p):
        c = a_a if v > e else a_r
        e = c * e + (1 - c) * v
        env[i] = e
    lv = 10 * np.log10(env + 1e-12)
    over = np.maximum(lv - thresh_db, 0)
    gain_db = -over * (1 - 1 / ratio) + makeup_db
    return x * 10 ** (gain_db / 20)


def peaking(f, gain_db, q, sr):
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f / sr; al = np.sin(w) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w), 1 - al * A]; a = [1 + al / A, -2 * np.cos(w), 1 - al / A]
    return np.array(b) / a[0], np.array(a) / a[0]


def shelf_hi(f, gain_db, sr, s=0.8):
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f / sr
    al = np.sin(w) / 2 * np.sqrt((A + 1 / A) * (1 / s - 1) + 2); c = np.cos(w)
    b = [A * ((A + 1) + (A - 1) * c + 2 * np.sqrt(A) * al), -2 * A * ((A - 1) + (A + 1) * c),
         A * ((A + 1) + (A - 1) * c - 2 * np.sqrt(A) * al)]
    a = [(A + 1) - (A - 1) * c + 2 * np.sqrt(A) * al, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - 2 * np.sqrt(A) * al]
    return np.array(b) / a[0], np.array(a) / a[0]


def telephone_band(x, sr):
    """The telephone send/receive curve at 8 kHz: 300-3,400 Hz, steep outside, a little lift towards 2.5 kHz."""
    y = signal.sosfilt(signal.ellip(6, 0.3, 50, 3450, btype='lowpass', fs=sr, output='sos'), x)
    y = signal.sosfilt(signal.butter(4, 290, btype='highpass', fs=sr, output='sos'), y)
    b, a = shelf_hi(1800, 2.0, sr); y = signal.lfilter(b, a, y)
    return y


# --------------------------------------------------------------------------------------------------- 3. call
def gsm(x, sr):
    return ffmpeg_roundtrip(x, sr, ['-c:a', 'libgsm', '-ar', '8000'], 'gsm')


def mulaw(x, sr):
    return ffmpeg_roundtrip(x, sr, ['-c:a', 'pcm_mulaw', '-ar', '8000'], 'mulaw')


def drop_frames(x, sr, n, rng, protect=None):
    """n lost 20 ms frames, concealed as GSM does: the previous frame again, 6 dB down, cross-faded."""
    L = int(0.02 * sr); y = x.copy()
    frames = np.arange(1, len(x) // L - 1)
    rms = np.array([np.sqrt(np.mean(x[i * L:(i + 1) * L] ** 2)) for i in frames])
    cand = frames[rms > np.percentile(rms, 60)]               # only where she is speaking
    for i in rng.choice(cand, size=min(n, len(cand)), replace=False):
        seg = 0.5 * x[(i - 1) * L:i * L]
        w = np.ones(L); k = L // 4; w[:k] = np.linspace(0, 1, k); w[-k:] = np.linspace(1, 0, k)
        y[i * L:(i + 1) * L] = w * seg + (1 - w) * x[i * L:(i + 1) * L]
    return y


# ---------------------------------------------------------------------------------------------- 5. earpiece
def earpiece(x, sr, drive=1.0, hp=450.0, hp_out=700.0):
    """x is the phone's output at near full volume (peak about 0.9). drive 0 is a perfect (linear) receiver."""
    # the receiver's travel: its low end is driven hardest and squashes first
    lo = signal.sosfilt(signal.butter(2, 900, btype='lowpass', fs=sr, output='sos'), x)
    if drive > 0:
        k = 1.3 * drive
        lo = np.tanh(k * lo) / k
    y = lo + (x - signal.sosfilt(signal.butter(2, 900, btype='lowpass', fs=sr, output='sos'), x))
    # a little buzz: asymmetric, so even and odd harmonics both
    y = y + drive * (0.09 * y ** 2 - 0.07 * y ** 3)
    y = signal.sosfilt(signal.butter(1, 30, btype='highpass', fs=sr, output='sos'), y)   # the DC it makes
    # the receiver's response: no bass, a hump near 1.1 kHz, a firmer one near 2.8 kHz, little above 4.5k
    y = signal.sosfilt(signal.butter(3, hp, btype='highpass', fs=sr, output='sos'), y)
    for f, g, q in [(1100, 3.0, 1.1), (2800, 3.5, 2.0), (3900, -3.0, 2.0)]:
        b, a = peaking(f, g, q, sr); y = signal.lfilter(b, a, y)
    y = signal.sosfilt(signal.butter(4, 5200, btype='lowpass', fs=sr, output='sos'), y)
    # heard from outside, not sealed to an ear: the bottom goes further
    y = signal.sosfilt(signal.butter(1, hp_out, btype='highpass', fs=sr, output='sos'), y)
    return y


def street(x, sr, air_db, rng):
    """Heard from 20-30 cm beside his head on a snowy street: one tiny reflection off his cheek and the phone,
    a few faint, dull reflections off house fronts far off. No room."""
    d = int(0.00045 * sr)
    y = x.copy(); y[d:] += 0.35 * x[:-d]
    ir = np.zeros(int(0.12 * sr))
    for t_ms, g in [(23, 1.0), (41, 0.7), (58, 0.55), (87, 0.4), (104, 0.3)]:
        ir[int(t_ms * sr / 1000)] = g * rng.choice([-1, 1])
    far = signal.fftconvolve(y, ir)[:len(y)]
    far = signal.sosfilt(signal.butter(2, [600, 2500], btype='bandpass', fs=sr, output='sos'), far)
    rms = lambda v: np.sqrt(np.mean(v ** 2)) + 1e-12
    return y + far * (rms(y) / rms(far)) * 10 ** (air_db / 20)


# ----------------------------------------------------------------------------------------------------- main
def trim(x, sr, pad):
    env = maximum_filter1d(np.abs(x), int(0.01 * sr))
    thr = np.max(env) * 10 ** (-45 / 20)
    idx = np.where(env > thr)[0]
    a = max(0, idx[0] - int(pad * sr)); b = min(len(x), idx[-1] + int(pad * sr))
    return x[a:b], a


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('src'); ap.add_argument('dst')
    ap.add_argument('--from', dest='frm', type=float, action='append', default=[], help='phrase start (s), repeatable')
    ap.add_argument('--to', dest='to', type=float, action='append', default=[], help='phrase end (s), repeatable')
    ap.add_argument('--gap', type=float, default=0.4, help='silence between phrases (s); -1 keeps the take\'s spacing')
    ap.add_argument('--pad', type=float, default=0.05, help='silence kept before and after (s)')
    ap.add_argument('--peak', type=float, default=-6.0, help='output peak (dBFS)')
    ap.add_argument('--codec', default='gsm-tandem', choices=['gsm-tandem', 'gsm', 'opus', 'none'],
                    help='gsm-tandem: GSM, mu-law, GSM (mobile to mobile); gsm: GSM then mu-law; opus: 8 kbit/s '
                         'narrowband Opus (an internet call); none: band only')
    ap.add_argument('--drops', type=int, default=0, help='lost 20 ms frames, concealed (default none)')
    ap.add_argument('--line-noise', type=float, default=-52.0, help='the line\'s own faint noise, dB under her speech')
    ap.add_argument('--air', type=float, default=-30.0, help='the street\'s far reflections, dB under the direct sound')
    ap.add_argument('--drive', type=float, default=0.8, help='the earpiece\'s distortion: 0 clean, 0.8 slight (about 4 %%), 1.5 rough')
    ap.add_argument('--receiver-hp', type=float, default=450.0, help='where the earpiece loses its bass (Hz)')
    ap.add_argument('--outside-hp', type=float, default=700.0,
                    help='how much more bass goes because we hear the phone from outside the ear (Hz; lower keeps more)')
    ap.add_argument('--no-clean', action='store_true', help='skip stage 1 (the input is already a clean voice)')
    ap.add_argument('--json', help='where to write the phrase times (default: beside the output)')
    ap.add_argument('--seed', type=int, default=8)
    ap.add_argument('--stage', choices=['clean', 'all'], default='all', help='stop after the cleaning (to check it)')
    a = ap.parse_args()
    if len(a.frm) != len(a.to):
        sys.exit('give --from and --to in pairs')
    rng = np.random.default_rng(a.seed)

    x = read_mono(a.src, WORK_SR)
    windows = list(zip(a.frm, a.to)) or [(0.0, len(x) / WORK_SR)]
    lo = max(0.0, min(w[0] for w in windows) - 1.5); hi = min(len(x) / WORK_SR, max(w[1] for w in windows) + 1.5)
    seg = x[int(lo * WORK_SR):int(hi * WORK_SR)]
    win = [(f - lo, t - lo) for f, t in windows]

    # 1. her voice alone
    if a.no_clean:
        y = seg
        voiced = voicing(seg, WORK_SR)
    else:
        y, voiced = clean(seg, WORK_SR)
    spans = speech_spans(y, voiced, WORK_SR, win)
    f_in, f_out = int(0.02 * WORK_SR), int(0.06 * WORK_SR)
    pieces = []
    for s, e in spans:
        i, j = int(s * WORK_SR), int(e * WORK_SR)
        p = y[i:j].copy()
        w = np.ones(len(p)); w[:f_in] = np.linspace(0, 1, f_in) ** 2; w[-f_out:] = np.linspace(1, 0, f_out) ** 2
        pieces.append(p * w)
    gap = a.gap
    line, times, t = [], [], 0.0
    lead = int(0.25 * WORK_SR)                                # room for the codec to settle before her first word
    line.append(np.zeros(lead)); t = lead / WORK_SR
    for k, p in enumerate(pieces):
        if k:
            g = (spans[k][0] - spans[k - 1][1]) if gap < 0 else gap
            line.append(np.zeros(int(g * WORK_SR))); t += int(g * WORK_SR) / WORK_SR
        times.append([t, t + len(p) / WORK_SR]); line.append(p); t += len(p) / WORK_SR
    line.append(np.zeros(lead))
    v = np.concatenate(line)
    if a.stage == 'clean':
        v = v / (np.max(np.abs(v)) + 1e-9) * 10 ** (a.peak / 20)
        sf.write(a.dst, v, WORK_SR, subtype='PCM_24'); print('clean only:', spans); return

    rms_speech = np.sqrt(np.mean(np.concatenate(pieces) ** 2))
    # 2. her phone: mic high-pass, level control, a faint line noise, down to 8 kHz on the send curve
    v = signal.sosfilt(signal.butter(2, 150, btype='highpass', fs=WORK_SR, output='sos'), v)
    v = v / (np.max(np.abs(v)) + 1e-9) * 0.5
    v = level_control(v, WORK_SR, 0.005, 0.15, -22, 2.5, 4)
    noise = rng.standard_normal(len(v))
    noise = signal.sosfilt(signal.butter(2, [200, 3800], btype='bandpass', fs=WORK_SR, output='sos'), noise)
    r = np.sqrt(np.mean(v[v != 0] ** 2)) if np.any(v) else 1e-3
    v = v + noise / np.sqrt(np.mean(noise ** 2)) * r * 10 ** (a.line_noise / 20)
    v8 = signal.resample_poly(v, 1, 2)
    v8 = telephone_band(v8, 8000)
    v8 = v8 / (np.max(np.abs(v8)) + 1e-9) * 0.6
    # 3. the call
    if a.codec in ('gsm', 'gsm-tandem'):
        v8 = gsm(v8, 8000)
        v8 = mulaw(v8, 8000)
        if a.codec == 'gsm-tandem':
            v8 = gsm(v8, 8000)
    elif a.codec == 'opus':
        v8 = ffmpeg_roundtrip(v8, 8000, ['-c:a', 'libopus', '-b:a', '8k', '-application', 'voip', '-ar', '8000'], 'ogg')
    if a.drops:
        v8 = drop_frames(v8, 8000, a.drops, rng)
    # 4. his phone: receive curve, a slower level control, up to 48 kHz
    v8 = telephone_band(v8, 8000)
    v8 = level_control(v8 / (np.max(np.abs(v8)) + 1e-9) * 0.5, 8000, 0.01, 0.4, -20, 2.0, 3)
    v48 = signal.resample_poly(v8, 6, 1)
    # 5. the earpiece   6. the street
    v48 = v48 / (np.max(np.abs(v48)) + 1e-9) * 0.9
    v48 = earpiece(v48, OUT_SR, a.drive, a.receiver_hp, a.outside_hp)
    v48 = street(v48, OUT_SR, a.air, rng)
    # 7. out: trimmed to the pad, peak at --peak
    t0 = lead / WORK_SR
    start = max(0, int((times[0][0] - a.pad) * OUT_SR)); end = min(len(v48), int((times[-1][1] + a.pad) * OUT_SR))
    out = v48[start:end]
    k = int(0.01 * OUT_SR); out[:k] *= np.linspace(0, 1, k); out[-k:] *= np.linspace(1, 0, k)
    out = out / (np.max(np.abs(out)) + 1e-9) * 10 ** (a.peak / 20)
    sf.write(a.dst, out.astype(np.float32), OUT_SR, subtype='PCM_24')
    off = start / OUT_SR
    phr = [{'start': round(s - off, 3), 'end': round(e - off, 3)} for s, e in times]
    meta = {'source': os.path.relpath(a.src), 'source_phrases': [{'start': round(s + lo, 3), 'end': round(e + lo, 3)} for s, e in spans],
            'phrases': phr, 'duration': round(len(out) / OUT_SR, 3), 'sample_rate': OUT_SR,
            'chain': {'codec': a.codec, 'drops': a.drops, 'drive': a.drive, 'gap': a.gap, 'line_noise_db': a.line_noise,
                      'air_db': a.air, 'peak_dbfs': a.peak, 'cleaned': not a.no_clean}}
    jp = a.json or os.path.splitext(a.dst)[0] + '.json'
    with open(jp, 'w') as f:
        json.dump(meta, f, indent=1)
    print('phrases in the take:', ', '.join('%.2f-%.2f' % (d['start'], d['end']) for d in meta['source_phrases']))
    print('phrases in the output:', ', '.join('%.3f-%.3f' % (d['start'], d['end']) for d in phr), '| %.2f s' % meta['duration'])
    print('wrote', a.dst, 'and', jp)


if __name__ == '__main__':
    main()
