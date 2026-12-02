"""Take 1's chatter fix ("Another miserable day", out/takes/K01_cel.mp4, 2 December 2026): sound only.

The package (prompts/K01_another-miserable-day.md) wants everyone's talk to be indistinct office chatter with no clear
words; Stan's line (about 26.2-29.6 s) is the only speech. A check heard "Yeah! I'm sorry, we're chachers. Quiet!" in
the chatter. This tool takes out every clear word found and leaves the rest of the sound as it was.

What was heard where (Whisper small and base, word timestamps, 12 s windows every 1.5 s over 0-26 s, plus plain
decodes and short windows; then judged on the signal: voicing, a syllable envelope, level above the bed):

  * 11.50-11.80 s, Ron and Chaz's cut: "Yeah!" (small "Yes!" once). Both models, every window that covers it (small 5,
    base 8 runs), word ends agree at 11.8-12.0 s. Strongly voiced, 20-25 dB above the bed (about -47 dB), the onset of
    their laugh. Both have their mouths wide open from 11.5 s -> MUFFLED.
  * 13.54-15.44 s, Piper's cut: "I'm sorry, we're / worse / worst chachers" (base once "where's Jake"). Both models in
    every window that covers it (small 9, base 10 runs, plus 13 plain decodes), the same word times to 0.1 s. Five
    voiced syllables (13.54-13.70, 13.80-14.27, 14.42-14.63, 14.80-14.97, 15.08-15.43), 25 dB above the bed with deep
    gaps between them. Piper is in close-up talking -> MUFFLED.
  * 19.46-20.30 s, the elevator cut: a clerk off in the crowd, heard as "Quiet!" (the first check), "Why?", "Bye!",
    "Hey!", "Come on!", then "yeah" at 20.0-20.4. The models agree on the time (word ends 19.9-20.0 and 20.4-20.6 s) if
    not on the word. A voiced two-syllable shout, 19.48-19.74 and 19.80-19.98 (pitch 350-400 Hz, a rising second
    formant 1700->2100 Hz), 6-9 dB above the crowd, then a weaker "yeah" glide 20.06-20.27. Nobody on screen has a
    moving mouth on it (the clerk carrying the stack runs past with his mouth shut; the girl clerk who follows is
    smiling with her mouth closed) -> REPLACED with chatter bed.

Heard but kept (not clear words):
  * 1.2-3.5 s, the corridor rush: grunts under the footsteps. Small hears "Oh, wow! Ugh! Ugh!", base "Ow! Ow!",
    "Ah, ah, ah!" or "Oh my God, I'm going to die!": the models do not agree on any word, the voicing is weak and the
    grunts are part of the rush.
  * 12.06-13.50 s and 15.52-16.16 s: Ron and Chaz's laugh and Piper's laugh ("Ha ha ha"), laughter the package asks for.
  * 16.2-18.0 s (Karen) and the floor and Gary's cuts: only "Thank you (for watching / very much)", Whisper's invention
    on near-silence; the one voiced blip in Karen's cut (17.40-17.50 s) is 0.1 s long.

What is done (every edit is local; every sample outside the edited spans below is the original's decode, unchanged):
  * MUFFLE (Ron and Chaz's "Yeah!", Piper's phrase): over the word span plus 60 ms each side, everything above 300 Hz
    (the 300-3500 Hz speech band and the hiss above it) is turned down by MUFFLE_DB, with raised-cosine ramps of 50 ms
    in and out (40 ms at Piper's end, where her laugh starts 90 ms after the last word). The cut never goes below the
    cut's own bed: each frequency is held at least at that cut's bed level (its 15th-percentile STFT magnitude), so
    the voice drops to a murmur that still moves with the mouths while the room tone stays where it was (no gap, no
    pump). Done as an STFT gain (Hann, 1024 / hop 256 at 32 kHz) on the original's own phase.
  * REPLACE (the elevator shout): over 19.40-20.36 s (the word span plus 60 ms each side), the band above 250 Hz is
    replaced by chatter bed from the floor cut, 4.35-5.43 s: Whisper hears nothing there (only its "Thank you" on
    near-silence), it is a steady murmur with no voice or transient standing out (peak 4.9 dB over its median), its
    spectrum above 250 Hz is within 1.4 dB of the elevator cut's bed, and it is 14 s away, so nothing repeats. It is
    level-matched to the elevator bed either side (18.84-19.34 and 20.42-20.92 s, RMS above 250 Hz, within 0.5 dB) and
    crossfaded in and out with 60 ms equal-power fades. Below 250 Hz the original stays (footsteps, rumble), so the
    cut's low end runs on unbroken. The split is zero-phase and complementary, so outside the fades the signal is the
    original exactly.

Outputs: the fixed take, with the picture stream copied bit for bit (-c:v copy) and the sound encoded as the original's
(AAC-LC, 32 kHz stereo, ~196 kb/s), same length, in sync; and a before/after clip for the author: for each fix, the
original 2 s (a little more for Piper's phrase) followed by the same stretch fixed, with the take's own picture, no
labels.

Usage:
  fix_k01_chatter.py IN.mp4 OUT.mp4 [--before-after CLIP.mp4] [--wav-dir DIR] [--pcm-dir DIR]
    --wav-dir  writes every candidate (kept or fixed), 0.5 s each side, as orig/fixed WAVs
    --pcm-dir  writes the original's decode and the fixed PCM (before encoding) as WAVs, for checks
e.g. tools/fix_k01_chatter.py out/takes/K01_cel.mp4 out/takes/K01_cel_v2.mp4 \
        --before-after out/checks/K01_chatter_before_after.mp4
"""
import argparse
import subprocess
import sys

import numpy as np
from scipy.ndimage import uniform_filter
from scipy.signal import butter, istft, sosfiltfilt, stft

SR = 32000
FPS = 24
AAC_BITRATE = "196k"
MUFFLE_DB = 18.0

# word span (t0, t1) as heard and measured; margins and ramps in seconds
EDITS = [
    dict(name="ron_chaz_yeah", heard='"Yeah!"', t0=11.50, t1=11.80, mode="muffle",
         margin=(0.06, 0.06), ramp=(0.05, 0.05), bed=(10.92, 13.50)),
    dict(name="piper_im_sorry", heard='"I\'m sorry, we\'re chachers"', t0=13.54, t1=15.44, mode="muffle",
         margin=(0.06, 0.05), ramp=(0.05, 0.04), bed=(13.56, 16.16)),
    dict(name="elevator_quiet", heard='"Quiet!" / "Why?" / "Bye!" + "yeah"', t0=19.46, t1=20.30, mode="replace",
         margin=(0.06, 0.06), ramp=(0.06, 0.06), src=4.35, xover=250.0,
         context=((18.84, 19.34), (20.42, 20.92))),
]

# every candidate looked at, for --wav-dir (name, t0, t1)
CANDIDATES = [
    ("corridor_wow_ugh", 1.20, 3.50),
    ("ron_chaz_yeah", 11.50, 11.80),
    ("ron_chaz_laugh", 12.06, 13.50),
    ("piper_im_sorry", 13.54, 15.44),
    ("piper_laugh", 15.52, 16.16),
    ("karen_blip_thank_you", 17.40, 17.50),
    ("elevator_quiet", 19.46, 20.30),
    ("stan_line", 26.20, 29.60),
]

GUARD = 0.04  # STFT half-frame and a little: the spliced span extends this far past the ramps


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0", "-f", "f32le", "-ac", "2",
                          "-ar", str(SR), "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)


def edited_span(e):
    """The samples an edit may change: ramps included, plus the STFT guard for muffles."""
    a = e["t0"] - e["margin"][0] - e["ramp"][0]
    b = e["t1"] + e["margin"][1] + e["ramp"][1]
    if e["mode"] == "muffle":
        a, b = a - GUARD, b + GUARD
    return a, b


def ramp_curve(t, e):
    """0 outside, raised-cosine up over the in-ramp, 1 over the word plus margins, down over the out-ramp."""
    h0, h1 = e["t0"] - e["margin"][0], e["t1"] + e["margin"][1]
    r0, r1 = e["ramp"]
    r = np.zeros_like(t)
    r[(t >= h0) & (t <= h1)] = 1.0
    up = (t > h0 - r0) & (t < h0)
    r[up] = 0.5 - 0.5 * np.cos(np.pi * (t[up] - (h0 - r0)) / r0)
    dn = (t > h1) & (t < h1 + r1)
    r[dn] = 0.5 + 0.5 * np.cos(np.pi * (t[dn] - h1) / r1)
    return r


def muffle(x, e):
    nper, hop = 1024, 256
    g = 10 ** (-MUFFLE_DB / 20)
    a, b = edited_span(e)
    pad = 0.1
    i0, i1 = int(round((a - pad) * SR)), int(round((b + pad) * SR))
    j0, j1 = int(round(e["bed"][0] * SR)), int(round(e["bed"][1] * SR))
    out = x.copy()
    for c in range(x.shape[1]):
        f, tb, Zb = stft(x[j0:j1, c], SR, window="hann", nperseg=nper, noverlap=nper - hop, boundary=None,
                         padded=False)
        floor = np.percentile(np.abs(Zb), 15, axis=1)[:, None]
        f, t, Z = stft(x[i0:i1, c], SR, window="hann", nperseg=nper, noverlap=nper - hop, boundary="even")
        mag = np.abs(Z) + 1e-12
        G0 = np.clip(np.maximum(g, floor / mag), 0, 1)
        G0[f < 300.0, :] = 1.0
        G0 = uniform_filter(G0, size=(3, 3), mode="nearest")
        r = ramp_curve(t + (i0 / SR), e)[None, :]
        G = 1.0 - r * (1.0 - G0)
        _, y = istft(Z * G, SR, window="hann", nperseg=nper, noverlap=nper - hop, boundary=True)
        y = y[: i1 - i0]
        k0, k1 = int(round(a * SR)), int(round(b * SR))
        out[k0:k1, c] = y[k0 - i0:k1 - i0]
    return out


def lowpass(sig, hz):
    return sosfiltfilt(butter(4, hz, btype="low", fs=SR, output="sos"), sig, axis=0)


def replace(x, e, report):
    a, b = edited_span(e)
    k0, k1 = int(round(a * SR)), int(round(b * SR))
    n = k1 - k0
    pad = int(0.2 * SR)
    # complementary zero-phase split of the take around the span
    w0, w1 = k0 - pad - int(0.6 * SR), k1 + pad + int(0.6 * SR)
    win = x[w0:w1]
    lo = lowpass(win, e["xover"])
    hi = win - lo
    # the source bed, same split
    s0 = int(round(e["src"] * SR))
    sw = x[s0 - pad:s0 + n + pad]
    src_hi = (sw - lowpass(sw, e["xover"]))[pad:pad + n]

    def rms(sig):
        return np.sqrt(np.mean(sig ** 2))

    ctx = np.concatenate([hi[int(round(p * SR)) - w0:int(round(q * SR)) - w0] for p, q in e["context"]])
    h0, h1 = e["t0"] - e["margin"][0], e["t1"] + e["margin"][1]
    core = slice(int(round(h0 * SR)) - k0, int(round(h1 * SR)) - k0)
    gain = rms(ctx) / rms(src_hi[core])
    t = (k0 + np.arange(n)) / SR
    theta = (np.pi / 2) * ramp_curve_linear_eqpow(t, e)
    seg_hi = hi[k0 - w0:k1 - w0]
    new_hi = seg_hi * np.cos(theta)[:, None] + gain * src_hi * np.sin(theta)[:, None]
    out = x.copy()
    out[k0:k1] = lo[k0 - w0:k1 - w0] + new_hi
    report.append(f"{e['name']}: bed {e['src']:.2f}-{e['src'] + n / SR:.2f} s, gain {20 * np.log10(gain):+.2f} dB, "
                  f"core above {e['xover']:.0f} Hz {20 * np.log10(rms(new_hi[core]) / rms(ctx)):+.2f} dB "
                  f"against the bed either side")
    return out


def ramp_curve_linear_eqpow(t, e):
    """For equal-power fades: 0..1 linear in angle over each fade (cos/sin then give constant power)."""
    h0, h1 = e["t0"] - e["margin"][0], e["t1"] + e["margin"][1]
    r0, r1 = e["ramp"]
    r = np.zeros_like(t)
    r[(t >= h0) & (t <= h1)] = 1.0
    up = (t > h0 - r0) & (t < h0)
    r[up] = (t[up] - (h0 - r0)) / r0
    dn = (t > h1) & (t < h1 + r1)
    r[dn] = 1.0 - (t[dn] - h1) / r1
    return r


def encode(video_in, pcm, out):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-i", video_in, "-f", "f32le", "-ar", str(SR), "-ac", "2",
                          "-i", "-", "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
                          "-b:a", AAC_BITRATE, "-ar", str(SR), "-ac", "2", "-map_metadata", "0",
                          "-metadata:s:v:0", "handler_name=VideoHandler",
                          "-metadata:s:a:0", "handler_name=SoundHandler", out], stdin=subprocess.PIPE)
    p.stdin.write(pcm.astype(np.float32).tobytes())
    p.stdin.close()
    if p.wait():
        sys.exit("ffmpeg encode failed")


def write_wav(path, sig):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-c:a", "pcm_f32le", path], input=sig.astype(np.float32).tobytes(), check=True)


def before_after(video_in, orig, fixed, out):
    """Original stretch then the same stretch fixed, for every fix; picture from the take; 10 ms fades at the joins."""
    wins = []
    for e in EDITS:
        c = (e["t0"] + e["t1"]) / 2
        half = max(1.0, (e["t1"] - e["t0"]) / 2 + 0.25)
        a, b = round((c - half) * FPS) / FPS, round((c + half) * FPS) / FPS
        wins.append((a, b))
    parts, vf, n = [], [], 0
    fade = int(0.01 * SR)
    for a, b in wins:
        for src in (orig, fixed):
            seg = src[int(round(a * SR)):int(round(b * SR))].copy()
            env = np.ones(len(seg))
            env[:fade] = np.linspace(0, 1, fade)
            env[-fade:] = np.linspace(1, 0, fade)
            parts.append(seg * env[:, None])
            vf.append(f"[0:v]trim=start={a:.6f}:end={b:.6f},setpts=PTS-STARTPTS[v{n}]")
            n += 1
    graph = ";".join(vf) + ";" + "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[v]"
    pcm = np.concatenate(parts)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-i", video_in, "-f", "f32le", "-ar", str(SR), "-ac", "2",
                          "-i", "-", "-filter_complex", graph, "-map", "[v]", "-map", "1:a:0", "-c:v", "libx264",
                          "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac",
                          "-b:a", AAC_BITRATE, "-ar", str(SR), "-ac", "2", out], stdin=subprocess.PIPE)
    p.stdin.write(pcm.astype(np.float32).tobytes())
    p.stdin.close()
    if p.wait():
        sys.exit("ffmpeg before/after failed")
    return wins


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp")
    ap.add_argument("out")
    ap.add_argument("--before-after")
    ap.add_argument("--wav-dir")
    ap.add_argument("--pcm-dir")
    args = ap.parse_args()

    orig = decode(args.inp)
    fixed = orig.copy()
    report = []
    for e in EDITS:
        fixed = muffle(fixed, e) if e["mode"] == "muffle" else replace(fixed, e, report)

    # nothing outside the edited spans may change
    mask = np.ones(len(orig), bool)
    for e in EDITS:
        a, b = edited_span(e)
        mask[int(round(a * SR)):int(round(b * SR))] = False
    diff = np.abs(fixed - orig)[mask].max()
    assert diff == 0.0, f"samples outside the edits changed (max {diff})"
    peak = np.abs(fixed).max()
    assert peak < 1.0, f"fixed sound clips ({peak})"

    encode(args.inp, fixed, args.out)
    for e in EDITS:
        a, b = edited_span(e)
        print(f"{e['mode']:7s} {e['name']:16s} heard {e['heard']:38s} word {e['t0']:.2f}-{e['t1']:.2f} s, "
              f"edited {a:.2f}-{b:.2f} s")
    for line in report:
        print(line)
    print(f"outside the edits: identical (max diff {diff}); peak {peak:.3f}; wrote {args.out}")

    if args.pcm_dir:
        write_wav(f"{args.pcm_dir}/k01_orig_decode.wav", orig)
        write_wav(f"{args.pcm_dir}/k01_fixed_pcm.wav", fixed)
    if args.wav_dir:
        for name, t0, t1 in CANDIDATES:
            a, b = int(round((t0 - 0.5) * SR)), int(round((t1 + 0.5) * SR))
            write_wav(f"{args.wav_dir}/{name}_{t0:.2f}-{t1:.2f}_orig.wav", orig[a:b])
            if any(e["name"] == name for e in EDITS):
                write_wav(f"{args.wav_dir}/{name}_{t0:.2f}-{t1:.2f}_fixed.wav", fixed[a:b])
    if args.before_after:
        wins = before_after(args.inp, orig, fixed, args.before_after)
        print("before/after:", ", ".join(f"{a:.2f}-{b:.2f} s" for a, b in wins), "->", args.before_after)


if __name__ == "__main__":
    main()
