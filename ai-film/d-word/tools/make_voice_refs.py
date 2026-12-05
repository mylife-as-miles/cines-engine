"""Reference voice clips for the re-voicing of THE D-WORD, made here for free: audio/voices/ref_<NAME>.wav.

The author, 2 December 2026: "Pick one voice per character, from the take where they sound right": Stan take 1, Karen
take 4, Chaz and Ron take 5, Piper take 6, Gary take 7, the announcer take 3 (before the PA treatment). Every other line
will later be re-spoken in that character's reference voice and laid back where the old line was.

Each reference holds only that character's voice:
  * the lines are cut 80 ms outside their measured edges (the edges were read here from 10 ms band levels, the pitch
    track and spectrograms; they are listed in REFS below with what was found at each);
  * a character with more than one line in the take gets all of them, in order, joined by 0.3 s of the same take's
    own room tone (so the clip sounds like one recording, not like cut-outs in digital silence);
  * a gentle spectral gate takes the room tone down by at most 10 dB (in practice 4-9 dB) where the sound is near
    the room tone's own level (the profile is the take's room tone next to the lines; threshold its mean + 2.5 sigma
    per bin, 1.5 for Stan, whose low creaky voice sits in take 1's hum). It is a gain on each STFT bin with the phase
    kept, so the pitch cannot move; the mask opens on the voice and is only ever softened outward, so the voice's
    harmonics keep their level (checked: harmonic energy in the voiced frames unchanged to 0.02 dB), and the room
    tone left in the pauses is the same texture, quieter, with no "musical" chirps;
  * one small tick inside Piper's "Oh my God" (8.68-8.72 s, a broadband click 10-15 dB over her own sound above
    4 kHz) is taken down to the level of the sound around it, above 4 kHz only;
  * 50 ms fades at the very start and end (inside the pads, never on a word), resampled to 44.1 kHz, normalised to
    -20 LUFS (gain only; less where the true peak would pass -1 dBTP), written mono 24-bit.

Usage: make_voice_refs.py [--out audio/voices] [--tmp DIR]       (from ai-film/d-word)
"""
import argparse
import json
import os
import subprocess
import tempfile
from math import gcd

import numpy as np
import pyloudnorm
import soundfile as sf
from scipy.ndimage import convolve, maximum_filter, uniform_filter
from scipy.signal import firwin, istft, kaiserord, resample_poly, stft

PAD = 0.08
GAP = 0.30
XF = 0.02          # crossfade between a pad and the room tone of a gap
FADE = 0.05        # at the very start and end of a file
TARGET_LUFS = -20.0
TP_CEIL = -1.0
OUT_SR = 44100

TAKES = {  # the take files to use (the author's chosen takes as they stand in the film)
    "K01": "out/takes/K01_cel.mp4",
    "K03": "out/takes/K03_cel_before-pa.mp4",
    "K04": "out/takes/K04_cel.mp4",
    "K05": "out/takes/K05_cel.mp4",
    "K06": "out/takes/K06_cel.mp4",
    "K07": "out/takes/K07_cel.mp4",
}

# name: take, [(line id, measured first and last sound of the line, s)], room tone spans for the gate's profile,
# room tone span for the gaps between lines, de-click spans, expected words.
REFS = {
    "STAN": dict(take="K01", lines=[("L05", 26.245, 29.665)],
                 # 26.245: the "A" (from the floor's bed at -42 dB to -24 dB in 10 ms). 29.665: the end of the weak
                 # last syllable "-ble" (29.54-29.66 s, voiced, mostly below 300 Hz), back to the bed.
                 profile=[(23.50, 26.10)], gapfill=None, declick=[], gate_std=1.5,
                 text="Another beautiful day in the worst place imaginable."),
    "KAREN": dict(take="K04", lines=[("L16", 13.225, 15.470)],
                  # 13.225: "Extended" out of a quiet 80 ms after the cut (-54 dB). 15.47: the end of "reachable";
                  # the next cut's floor sound rises from 15.55 s, where the pad ends.
                  profile=[(13.14, 13.22), (15.48, 15.545)], gapfill=None, declick=[],
                  text="Extended break, everyone. Stay reachable."),
    "CHAZ": dict(take="K05", lines=[("L19", 6.195, 7.860), ("L20", 16.255, 17.450)],
                 # L19 after his closed-mouth giggle (5.45-5.70 s) and before the phone insert's cheering (from
                 # 7.95 s). L20 from the "D" burst to the end of "me".
                 profile=[(18.30, 18.82), (17.48, 17.74), (20.04, 20.45)], gapfill=(18.30, 18.82), declick=[],
                 text="Nothing. Just this idiot. Dude, you're scaring me."),
    "RON": dict(take="K05", lines=[("L23", 18.900, 19.950), ("L25", 22.475, 23.215)],
                # L23 after Stan's "What?" (its "t" ends at 18.28 s). L25: "laugh-" to 22.98, the "f" 23.00-23.05,
                # "-ing" to 23.215.
                profile=[(18.30, 18.82), (17.48, 17.74), (20.04, 20.45)], gapfill=(18.30, 18.82), declick=[],
                text="Are we getting fired? You're laughing."),
    "PIPER": dict(take="K06", lines=[("L27", 8.415, 10.985), ("L29", 17.855, 18.750), ("L31", 22.065, 22.430)],
                  # L27's "that?" runs 0.11 s over the cut (10.875) and ends at 10.985, before Stan's line (11.8).
                  profile=[(18.78, 19.45), (8.28, 8.41), (11.00, 11.12)], gapfill=(18.78, 19.45),
                  declick=[(8.680, 8.725, 4000.0)],
                  text="Oh my God, she actually said that? Did you need something? Okay."),
    "GARY": dict(take="K07", lines=[("L33", 5.865, 9.040), ("L35", 14.305, 18.895), ("L36", 21.725, 22.170),
                                    ("L38", 24.975, 25.480)],
                 # L36: "Do-" 21.73-21.99, "n" 22.00-22.06, the "t" released 22.07-22.17. L38: "Do-n" 24.98-25.26,
                 # a 0.1 s hold, then its "t" released 25.36-25.48 (spectrum like the first "Don't"'s "t", unlike the
                 # angel's click at 24.81 s, which is over by 24.89 s).
                 profile=[(13.82, 14.22), (9.06, 9.20), (19.00, 19.30), (22.68, 23.12), (24.06, 24.72)],
                 gapfill=(13.82, 14.22), declick=[],
                 text=("A historically accurate reconstruction of the Siege of Heaven. People also watch reality "
                       "television, Stan. Civilization has a broad spectrum. Don't. Don't.")),
    "ANNOUNCER": dict(take="K03", lines=[("L14", 15.585, 21.585), ("L15", 26.375, 29.890)],
                      # L14 after the chime before it (fading out, -43 dB at 15.5 s; the 50 ms fade-in takes the
                      # rest). L15 to the end of "-ty" (29.89 s; one pitch track throughout, no other voice over
                      # Chaz and Ron's cut from 28.1 s).
                      profile=[(21.60, 21.95), (22.38, 22.94), (23.32, 23.88), (24.26, 24.72)],
                      gapfill=(21.60, 21.95), declick=[],
                      text=("Due to an unprecedented decline in human fatalities, soul-processing operations have been "
                            "temporarily suspended. We sincerely apologize for the continued survival of humanity.")),
}


def decode(path, tmp):
    out = os.path.join(tmp, os.path.basename(path) + ".wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vn", "-c:a", "pcm_f32le", out], check=True)
    x, sr = sf.read(out, dtype="float64")
    os.remove(out)
    return x.mean(axis=1) if x.ndim > 1 else x, sr


def declick(x, sr, t0, t1, fmin):
    """Above fmin, inside [t0, t1], no STFT bin louder than the median of the same bin just around the span."""
    n, hop = 256 if sr <= 32000 else 384, 64 if sr <= 32000 else 96
    a, b = int((t0 - 0.12) * sr), int((t1 + 0.12) * sr)
    seg = x[a:b]
    f, t, X = stft(seg, fs=sr, window="hann", nperseg=n, noverlap=n - hop)
    tc = t + (a / sr)
    inside = (tc >= t0) & (tc <= t1)
    around = ((tc >= t0 - 0.06) & (tc < t0 - 0.01)) | ((tc > t1 + 0.01) & (tc <= t1 + 0.06))
    hi = f >= fmin
    ref = np.median(np.abs(X[np.ix_(hi, around)]), axis=1, keepdims=True)
    mag = np.abs(X[np.ix_(hi, inside)])
    scale = np.minimum(1.0, ref / np.maximum(mag, 1e-12))
    X[np.ix_(hi, inside)] *= scale
    _, y = istft(X, fs=sr, window="hann", nperseg=n, noverlap=n - hop)
    y = y[:len(seg)]
    # put back only around the span (the round trip is exact elsewhere, but keep the original samples there)
    out = x.copy()
    c0, c1 = int((t0 - 0.03) * sr) - a, int((t1 + 0.03) * sr) - a
    w = np.ones(c1 - c0)
    r = int(0.01 * sr)
    w[:r] = np.sin(np.linspace(0, np.pi / 2, r)) ** 2
    w[-r:] = np.cos(np.linspace(0, np.pi / 2, r)) ** 2
    out[a + c0:a + c1] = seg[c0:c1] * (1 - w) + y[c0:c1] * w
    return out, float(np.max(1 / np.maximum(scale, 1e-6)))


def gate(x, sr, spans, max_red_db=10.0, n_std=2.5, knee_db=6.0, smooth_hz=150.0, smooth_ms=50.0):
    """Gentle stationary spectral gate: profile from the room-tone spans, at most max_red_db down, phase kept.

    The open/closed decision is made on a locally averaged spectrogram (3 bins x 5 frames), so single random peaks
    of the room tone do not open (no musical noise), while a voice's harmonics, which last, do. The mask is then
    dilated (+-2 bins, +-2 frames) and only ever softened outward, never pulled down, so a bin of the voice keeps
    its full level: the gate takes away room tone in the pauses and between the harmonics, not the voice."""
    n = int(round(0.032 * sr))
    hop = n // 4
    f, t, X = stft(x, fs=sr, window="hann", nperseg=n, noverlap=n - hop)
    db = 10 * np.log10(uniform_filter(np.abs(X) ** 2, size=(3, 5), mode="nearest") + 1e-24)
    sel = np.zeros(len(t), bool)
    for a, b in spans:
        sel |= (t - n / 2 / sr >= a) & (t + n / 2 / sr <= b)
    prof = db[:, sel]
    thr = prof.mean(axis=1, keepdims=True) + n_std * prof.std(axis=1, keepdims=True)
    m = np.clip((db - thr) / knee_db, 0.0, 1.0)
    m = maximum_filter(m, size=(5, 5), mode="nearest")
    kf = max(1, int(round(smooth_hz / (sr / n))))
    kt = max(1, int(round(smooth_ms / 1000 * sr / hop / 2)))
    kern = np.outer(np.bartlett(2 * kf + 3)[1:-1], np.bartlett(2 * kt + 3)[1:-1])
    m = np.maximum(m, convolve(m, kern / kern.sum(), mode="nearest"))
    floor = 10 ** (-max_red_db / 20)
    g = floor + (1 - floor) * m
    _, y = istft(X * g, fs=sr, window="hann", nperseg=n, noverlap=n - hop)
    return y[:len(x)], int(sel.sum())


def to_out_rate(y, sr):
    """Resample to 44.1 kHz. Up from 32 kHz (the takes' own rate) with a long Kaiser filter, flat to 15.5 kHz and
    90 dB down from 16 kHz, so the takes' strong 15-16 kHz content leaves no images above 16 kHz (scipy's default
    filter let them through at about -40 dB)."""
    if sr == OUT_SR:
        return y
    k = gcd(OUT_SR, sr)
    up, down = OUT_SR // k, sr // k
    if sr < OUT_SR:
        fs_hi = sr * up
        edge = sr / 2
        numtaps, beta = kaiserord(90.0, 0.03 * edge / (fs_hi / 2))
        h = firwin(numtaps | 1, edge * 0.985, window=("kaiser", beta), fs=fs_hi)
        return resample_poly(y, up, down, window=h)
    return resample_poly(y, up, down)


def ramp(n, up=True):
    w = np.sin(np.linspace(0, np.pi / 2, n)) ** 2
    return w if up else w[::-1]


def true_peak_db(y, sr):
    return 20 * np.log10(np.max(np.abs(resample_poly(y, 4, 1))) + 1e-12)


def build(name, spec, audio, out_dir):
    x, sr = audio[spec["take"]]
    for t0, t1, fmin in spec["declick"]:
        x, worst = declick(x, sr, t0, t1, fmin)
        print(f"  {name}: de-click {t0:.3f}-{t1:.3f} s above {fmin:.0f} Hz, at most {20 * np.log10(worst):.1f} dB")
    g, nprof = gate(x, sr, spec["profile"], n_std=spec.get("gate_std", 2.5))
    pieces = []
    for _, e0, e1 in spec["lines"]:
        a, b = int(round((e0 - PAD) * sr)), int(round((e1 + PAD) * sr))
        pieces.append(g[a:b].copy())
    xf = int(XF * sr)
    out = pieces[0]
    for p in pieces[1:]:
        ga = int(round(spec["gapfill"][0] * sr))
        need = int(round(GAP * sr)) + 2 * xf
        tone = g[ga:ga + need].copy()
        assert len(tone) == need and spec["gapfill"][1] * sr >= ga + need - 1, (name, "room tone span too short")
        joined = np.concatenate([out[:-xf], out[-xf:] * ramp(xf, False) + tone[:xf] * ramp(xf, True), tone[xf:-xf]])
        out = np.concatenate([joined, tone[-xf:] * ramp(xf, False) + p[:xf] * ramp(xf, True), p[xf:]])
    fd = int(FADE * sr)
    out[:fd] *= ramp(fd, True)
    out[-fd:] *= ramp(fd, False)
    out = to_out_rate(out, sr)
    meter = pyloudnorm.Meter(OUT_SR)
    src_lufs = meter.integrated_loudness(out)
    gain = TARGET_LUFS - src_lufs
    tp = true_peak_db(out, OUT_SR) + gain
    if tp > TP_CEIL:
        gain -= tp - TP_CEIL
    out = out * 10 ** (gain / 20)
    path = os.path.join(out_dir, f"ref_{name}.wav")
    sf.write(path, out.astype(np.float32), OUT_SR, subtype="PCM_24")
    return dict(name=name, take=spec["take"], file=TAKES[spec["take"]],
                lines=[(i, e0, e1) for i, e0, e1 in spec["lines"]],
                profile_frames=nprof, take_lufs=round(src_lufs, 2), gain_db=round(gain, 2), path=path,
                text=spec["text"], take_sr=sr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="audio/voices")
    ap.add_argument("--tmp", default=None)
    ap.add_argument("--only", default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    names = a.only.split(",") if a.only else list(REFS)
    need = sorted({REFS[n]["take"] for n in names})
    with tempfile.TemporaryDirectory(dir=a.tmp) as tmp:
        audio = {k: decode(TAKES[k], tmp) for k in need}
    info = [build(n, REFS[n], audio, a.out) for n in names]
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
