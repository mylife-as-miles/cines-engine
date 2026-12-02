"""Take 1's chatter fix ("Another miserable day", out/takes/K01_cel.mp4, 2 December 2026): sound only.

The package (prompts/K01_another-miserable-day.md) wants everyone's talk to be indistinct office chatter with no clear
words; Stan's line ("Another beautiful day in the worst place imaginable.", 26.22-29.6 s) is the only speech. A check
heard "Yeah! I'm sorry, we're chachers. Quiet!" in the chatter. This tool takes out every clear word found and leaves
everything else as it was: Stan's line and every sample outside the three edited spans are the original's.

WHAT WAS HEARD WHERE (Whisper small and base, word timestamps, 12 s windows every 1.5 s over 0-26 s, plain decodes over
8-26 s, short windows round each find; then judged on the signal: voicing, a syllable envelope, level above the bed):

  * 11.50-11.80 s, Ron and Chaz: "Yeah!" (small once "Yes!"). Both models in every window that covers it (small 5, base
    8 runs); the word ends agree at 11.8-12.0 s. Strongly voiced, 20-25 dB above the cut's bed (about -47 dB): the
    onset of their laugh. Both have their mouths wide open from 11.5 s.                            -> MUFFLED
  * 13.54-15.44 s, Piper: "I'm sorry, we're / worse / worst chachers" ("where's Jake" once). Both models in every
    window that covers it (small 9, base 10 runs, and 13 plain decodes) with the same word times to 0.1 s. Five voiced
    syllables (13.54-13.70, 13.80-14.27, 14.42-14.63, 14.80-14.97, 15.08-15.43), 25 dB above the bed, deep gaps
    between them. Piper is in close-up, talking.                                                  -> MUFFLED
  * 19.46-20.30 s, the elevator: a clerk off in the crowd. "Quiet!" (the first check, and small again over 9-21 s once
    the other words were gone), "Why?", "Bye!", "Hey!", "Come on!", "Oh my God", then "yeah" at 20.0-20.4 s: the models
    agree on the time (word ends 19.9-20.0 and 20.4-20.6 s) if not on the word. A voiced two-syllable shout,
    19.48-19.74 and 19.80-19.98 s (pitch 350-400 Hz, second formant rising 1700->2100 Hz), 6-9 dB above the crowd, then
    a weaker glide 20.06-20.27 s. No mouth on screen moves on it: the clerk with the stack runs past with his mouth
    shut, the girl clerk after him is smiling, mouth closed.                                     -> REPLACED

Heard but kept (not clear words):
  * 1.2-3.5 s, the corridor rush: grunts under the footsteps. Small hears "Oh, wow! Ugh! Ugh!", base "Ow! Ow!",
    "Ah, ah, ah!" or "Oh my God, I'm going to die!": no word both models agree on, weak voicing, part of the rush.
  * 12.06-13.50 and 15.52-16.16 s: Ron and Chaz's laugh and Piper's laugh ("Ha ha ha"): laughter the package asks for.
  * The floor, Gary, Karen (3.5-11.4 and 16.2-18.0 s): only "Thank you (for watching / very much)", Whisper's
    invention on near-silence; the one voiced blip in Karen's cut (17.40-17.50 s) is a tenth of a second long.

WHAT IS DONE. Each edit splits the sound at a knee with a zero-phase low-pass and its exact complement, so below the
knee the original runs on untouched; above it, over the word plus 60 ms each side, the original is crossfaded out
with equal-power fades and the take's own bed, taken from a stretch where Whisper hears nothing, is crossfaded in,
level-matched (RMS above the knee) to the bed it stands in for.
  * MUFFLE (Ron and Chaz's "Yeah!", Piper's phrase): knee 380 Hz, fades 50 ms (40 ms at Piper's end: her laugh starts
    90 ms after her last word). What stays of the voice is the bottom of it, a murmur that moves with the mouths:
    Piper's phrase from -29.3 to -41.8 dBFS, still 2.6 dB over the room tone (-44.4); the "Yeah!" from -24.7 to
    -44.8, a breath before the laugh. Above the knee the floor's room tone from Stan's Corner goes in (23.44-25.54 s
    for Piper, 25.60-26.12 s for the "Yeah!", before Stan speaks), matched to the floor's bed in Ron and Chaz's cut
    before the laugh (10.95-11.35 s; the gaps in Piper's phrase sit at the same level), so the room does not drop out.
    Why so deep: the brief's 15-20 dB cut of the 300-3500 Hz band left the words readable. At 18 dB both models still
    read "Yeah!" and "I'm sorry, we're teachers"; at 30 dB above 300 Hz Whisper small still read "I'm sorry". With the
    band above the knee replaced by room tone, at a 450 Hz knee base still called Piper's murmur "yeah, yeah, yeah"
    and the 0.8 s window "Yeah."; at 380 Hz neither model hears a word ("ha ha", "Thank you").
  * REPLACE (the elevator shout): knee 250 Hz (the shout has nothing below it; the footsteps and rumble stay), fades
    60 ms; above the knee, chatter bed from the floor cut, 4.35-5.43 s: Whisper hears nothing there, a steady murmur
    with no voice or transient standing out (peak 4.9 dB over its median), its spectrum above 250 Hz within 1.4 dB of
    the elevator's bed, and 14 s away, so nothing repeats. Level-matched to the elevator's bed either side
    (18.84-19.34 and 20.42-20.92 s).

OUTPUTS: the fixed take, picture stream copied bit for bit (-c:v copy), the sound encoded as the original's (AAC-LC,
32 kHz stereo, 196 kb/s asked; ffmpeg's encoder spends about 184 kb/s on it and tops out near 190 however high it is
asked), the same 960512 samples with the same 1024-sample priming skip, so the same length and in sync; and a
before/after clip for the author: for each fix the original stretch (2 s, 2.4 s for Piper's phrase) then the same
stretch fixed, with the take's own picture, no labels.

Usage:
  fix_k01_chatter.py IN.mp4 OUT.mp4 [--before-after CLIP.mp4] [--wav-dir DIR] [--pcm-dir DIR]
    --wav-dir  writes every candidate looked at (kept or fixed), 0.5 s each side, as _orig / _fixed WAVs
    --pcm-dir  writes the original's decode and the fixed sound before encoding, as WAVs, for checks
e.g. tools/fix_k01_chatter.py out/takes/K01_cel.mp4 out/takes/K01_cel_v2.mp4 \\
        --before-after out/checks/K01_chatter_before_after.mp4
"""
import argparse
import subprocess
import sys

import numpy as np
from scipy.signal import butter, sosfiltfilt

SR = 32000
FPS = 24
AAC_BITRATE = "196k"

FLOOR_BED = ((10.95, 11.35),)   # the floor's bed in Ron and Chaz's cut, before the laugh

# t0-t1: the word as heard and measured; margins and fades in seconds; src: where the laid-in bed starts
EDITS = [
    dict(name="ron_chaz_yeah", heard='"Yeah!"', t0=11.50, t1=11.80, mode="muffle", knee=380.0,
         margin=(0.06, 0.06), fade=(0.05, 0.05), src=25.60, level_ref=FLOOR_BED),
    dict(name="piper_im_sorry", heard='"I\'m sorry, we\'re chachers"', t0=13.54, t1=15.44, mode="muffle", knee=380.0,
         margin=(0.06, 0.05), fade=(0.05, 0.04), src=23.44, level_ref=FLOOR_BED),
    dict(name="elevator_quiet", heard='"Quiet!" / "Why?" / "Bye!", "yeah"', t0=19.46, t1=20.30, mode="replace",
         knee=250.0, margin=(0.06, 0.06), fade=(0.06, 0.06), src=4.35,
         level_ref=((18.84, 19.34), (20.42, 20.92))),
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
    ("stan_line", 26.22, 29.60),
]


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0", "-f", "f32le", "-ac", "2",
                          "-ar", str(SR), "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)


def edited_span(e):
    """The samples an edit changes: the word, its margins and the fades."""
    return e["t0"] - e["margin"][0] - e["fade"][0], e["t1"] + e["margin"][1] + e["fade"][1]


def crossfade(t, e):
    """0 outside, linear 0..1 over the fade in, 1 over the word and its margins, 1..0 over the fade out."""
    h0, h1 = e["t0"] - e["margin"][0], e["t1"] + e["margin"][1]
    f0, f1 = e["fade"]
    p = np.zeros_like(t)
    p[(t >= h0) & (t <= h1)] = 1.0
    up = (t > h0 - f0) & (t < h0)
    p[up] = (t[up] - (h0 - f0)) / f0
    dn = (t > h1) & (t < h1 + f1)
    p[dn] = 1.0 - (t[dn] - h1) / f1
    return p


def lowpass(sig, hz):
    return sosfiltfilt(butter(4, hz, btype="low", fs=SR, output="sos"), sig, axis=0)


def rms(sig):
    return np.sqrt(np.mean(sig ** 2))


def lay_in(x, e, report):
    """Above the knee: the original out, the bed from e['src'] in (equal power). Below it: the original."""
    a, b = edited_span(e)
    k0, k1 = int(round(a * SR)), int(round(b * SR))
    n = k1 - k0
    pad = int(0.8 * SR)
    win = x[k0 - pad:k1 + pad]
    lo = lowpass(win, e["knee"])
    hi = win - lo                                          # exact complement: lo + hi == win
    s0 = int(round(e["src"] * SR))
    sw = x[s0 - pad:s0 + n + pad]
    src_hi = (sw - lowpass(sw, e["knee"]))[pad:pad + n]
    # the bed it stands in for, above the knee, measured on the same split (padding trimmed off each piece)
    ref_hi = []
    for p, q in e["level_ref"]:
        w = x[int(round(p * SR)) - pad:int(round(q * SR)) + pad]
        ref_hi.append((w - lowpass(w, e["knee"]))[pad:-pad])
    ref_hi = np.concatenate(ref_hi)
    h0, h1 = e["t0"] - e["margin"][0], e["t1"] + e["margin"][1]
    core = slice(int(round(h0 * SR)) - k0, int(round(h1 * SR)) - k0)
    gain = rms(ref_hi) / rms(src_hi[core])
    theta = (np.pi / 2) * crossfade((k0 + np.arange(n)) / SR, e)[:, None]
    new_hi = hi[pad:pad + n] * np.cos(theta) + gain * src_hi * np.sin(theta)
    out = x.copy()
    out[k0:k1] = lo[pad:pad + n] + new_hi
    report.append(f"{e['name']}: above {e['knee']:.0f} Hz, bed from {e['src']:.2f}-{e['src'] + n / SR:.2f} s, "
                  f"gain {20 * np.log10(gain):+.2f} dB; over the word {20 * np.log10(rms(new_hi[core]) / rms(ref_hi)):+.2f}"
                  f" dB against the bed it stands in for; level there before {20 * np.log10(rms(x[k0:k1][core])):.1f},"
                  f" after {20 * np.log10(rms(out[k0:k1][core])):.1f} dBFS")
    return out


def fix(orig):
    fixed = orig.copy()
    report = []
    for e in EDITS:
        fixed = lay_in(fixed, e, report)
    return fixed, report


def outside_mask(n):
    mask = np.ones(n, bool)
    for e in EDITS:
        a, b = edited_span(e)
        mask[int(round(a * SR)):int(round(b * SR))] = False
    return mask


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
    """For every fix: the original stretch, then the same stretch fixed; the take's picture; 10 ms fades at joins."""
    wins = []
    for e in EDITS:
        c = (e["t0"] + e["t1"]) / 2
        half = max(1.0, (e["t1"] - e["t0"]) / 2 + 0.25)
        wins.append((round((c - half) * FPS) / FPS, round((c + half) * FPS) / FPS))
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
    fixed, report = fix(orig)

    # nothing outside the edited spans may change, nothing may clip
    mask = outside_mask(len(orig))
    diff = np.abs(fixed - orig)[mask].max()
    assert diff == 0.0, f"samples outside the edits changed (max {diff})"
    peak = np.abs(fixed).max()
    assert peak < 1.0, f"fixed sound clips ({peak})"

    encode(args.inp, fixed, args.out)
    for e in EDITS:
        a, b = edited_span(e)
        print(f"{e['mode']:7s} {e['name']:15s} heard {e['heard']:36s} word {e['t0']:.2f}-{e['t1']:.2f} s, "
              f"edited {a:.2f}-{b:.2f} s")
    for line in report:
        print("  " + line)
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
