"""Take 1's chatter fix ("Another miserable day", out/takes/K01_cel.mp4, 2 December 2026): sound only.

The package (prompts/K01_another-miserable-day.md) wants everyone's talk to be indistinct office chatter with no clear
words; Stan's line ("Another beautiful day in the worst place imaginable.", 26.22-29.6 s) is the only speech. A check
heard "Yeah! I'm sorry, we're chachers. Quiet!" in the chatter. This tool takes out every clear word found and leaves
everything else as it was: Stan's line and every sample outside the three edited spans are the original's.

WHAT WAS HEARD WHERE (Whisper small and base, word timestamps, 12 s windows every 1.5 s over 0-26 s, plain decodes over
8-26 s, short windows round each find; then judged on the signal: voicing, a syllable envelope, level above the bed):

  * 11.50-11.80 s, Ron and Chaz: "Yeah!" (small once "Yes!"). Both models in every window that covers it (small 5, base
    8 runs); the word ends agree at 11.8-12.0 s. Strongly voiced, 20-25 dB above the cut's bed (about -47 dB): the
    onset of their laugh. Both have their mouths wide open from 11.5 s. The voiced word ends at 11.795 s in a 10 ms dip
    to the bed's level; from 11.81 s a breathy, weakly voiced exhale (-35 dBFS) runs on to the laugh at 12.06 s.
                                                                                                  -> MUFFLED
  * 13.54-15.44 s, Piper: "I'm sorry, we're / worse / worst chachers" ("where's Jake" once). Both models in every
    window that covers it (small 9, base 10 runs, and 13 plain decodes) with the same word times to 0.1 s. Five voiced
    syllables (13.55-13.70, 13.80-14.27, 14.42-14.63, 14.80-14.97, 15.08-15.46), 25 dB above the bed, deep gaps
    between them; then a breathy tail (-44 dBFS, sibilant above 6 kHz) to her laugh's attack at 15.546 s. Her first
    syllable starts at 13.549 s, a frame after the picture cut (13.542 s). Piper is in close-up, talking. -> MUFFLED
  * 19.46-20.30 s, the elevator: a clerk off in the crowd. "Quiet!" (the first check, and small again over 9-21 s once
    the other words were gone), "Why?", "Bye!", "Hey!", "Come on!", "Oh my God", then "yeah" at 20.0-20.4 s: the models
    agree on the time (word ends 19.9-20.0 and 20.4-20.6 s) if not on the word. A voiced two-syllable shout,
    19.48-19.74 and 19.80-19.98 s (pitch 350-400 Hz, second formant rising 1700->2100 Hz), 6-9 dB above the crowd, then
    a weaker glide 20.06-20.27 s. No mouth on screen moves on it: the clerk with the stack runs past with his mouth
    shut, the girl clerk after him is smiling, mouth closed.                                     -> REPLACED

Heard but kept (not clear words):
  * 1.2-3.5 s, the corridor rush: grunts under the footsteps. Small hears "Oh, wow! Ugh! Ugh!", base "Ow! Ow!",
    "Ah, ah, ah!" or "Oh my God, I'm going to die!": no word both models agree on, weak voicing, part of the rush.
  * 11.81-12.06 s, Ron and Chaz's exhale before the laugh; 12.06-13.50 and 15.546-16.16 s, their laugh and Piper's
    ("Ha ha ha"): laughter the package asks for.
  * The floor, Gary, Karen (3.5-11.4 and 16.2-18.0 s): only "Thank you (for watching / very much)", Whisper's
    invention on near-silence; the one voiced blip in Karen's cut (17.40-17.50 s) is a tenth of a second long.

WHAT IS DONE. Each edit splits the sound at a knee with a zero-phase low-pass and its exact complement, so below the
knee the original runs on untouched; above it the original is crossfaded out (equal-power fades at the times listed
in EDITS) and a laid-in bed from a stretch of the same take where Whisper hears nothing is crossfaded in.
  * MUFFLE (Ron and Chaz's "Yeah!", Piper's phrase): knee 380 Hz. What stays of the voice is the bottom of it, a
    murmur that moves with the mouths. Above the knee goes room tone from Stan's Corner (23.62-25.68 s for Piper,
    25.68-26.12 s for the "Yeah!": before Stan speaks, 10-14 s from where it lands, no stretch used twice), first
    cleaned: the corner's clock-like ticks (every 0.4 s: 24.24, 24.64, 25.04, 25.39, 25.82 s) and every other event
    standing 4.5 dB or more out of its own 0.3 s median in 5 ms frames (above the knee, or 12 dB above 6 kHz) are
    replaced by the room tone 40-200 ms beside them with 5 ms equal-power joins, and its slow level held steady (0.15 s
    envelope, at most 4 dB). It is then shaped, octave by octave above the knee, to the floor's bed in Ron and Chaz's
    cut before the laugh (10.95-11.35 s; the gaps in Piper's phrase sit at the same level) and its RMS above the knee
    set equal to that bed's, so the room does not drop out or change colour.
    The fades sit where the original already changes: the "Yeah!" goes in on the bed (11.39-11.44 s) and comes back
    out in the 10 ms dip where the voiced word ends (11.795-11.835 s), so the exhale after it grows out of the word as
    in the original; Piper's goes in at the picture cut, after Ron and Chaz's laugh has decayed to the bed
    (13.507-13.547 s), and comes back out on her laugh's attack (15.526-15.566 s), so her breathy tail stays muffled
    and the laugh is whole.
    Why so deep: the brief's 15-20 dB cut of the 300-3500 Hz band left the words readable. At 18 dB both models still
    read "Yeah!" and "I'm sorry, we're teachers"; at 30 dB above 300 Hz Whisper small still read "I'm sorry". With the
    band above the knee replaced by room tone, at a 450 Hz knee base still called Piper's murmur "yeah, yeah, yeah"
    and the 0.8 s window "Yeah."; at 380 Hz neither model hears a word ("ha ha", "Thank you").
  * REPLACE (the elevator shout): knee 250 Hz (the shout has nothing below it; the footsteps and rumble stay), fades
    60 ms (19.34-19.40 and 20.36-20.42 s); above the knee, chatter bed from the floor cut, 4.35-5.43 s: Whisper hears
    nothing there, a steady murmur with no voice or transient standing out (peak 6 dB over its median, inside the
    elevator crowd's own 7-10 dB), and 14 s away, so nothing repeats. The elevator's crowd fades 6-7 dB across the
    span, so one gain cannot meet both sides: octave by octave above the knee, the laid-in chatter is matched to the
    original just before the edit (median of 10 ms frames, 19.14-19.34 s) and just after it (20.42-20.57 s), and its
    gain runs in a straight line in dB between the two (twice refined on the result), so each fade joins like to like.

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
from scipy.ndimage import median_filter, uniform_filter1d
from scipy.signal import butter, istft, sosfiltfilt, stft

SR = 32000
FPS = 24
AAC_BITRATE = "196k"
PAD = 0.8                       # s of context each side for the zero-phase split

FLOOR_BED = ((10.95, 11.35),)   # the floor's bed in Ron and Chaz's cut, before the laugh

# t0-t1: the word as heard; fade_in / fade_out: the equal-power crossfades (s); src: where the laid-in bed starts
# (it lines up with fade_in[0]); detick: dB over its own median at which an event in the laid-in bed is replaced;
# match: ("bed", windows) = shaped and set to that bed; ("edges", before, after, inner) = the laid-in bed over each fade
# and `inner` s inside it matched to the original over `before` s just before the edit and `after` s just after it,
# the gain running in a line in dB between the two
EDITS = [
    dict(name="ron_chaz_yeah", heard='"Yeah!"', t0=11.50, t1=11.80, mode="muffle", knee=380.0,
         fade_in=(11.39, 11.44), fade_out=(11.795, 11.835), src=25.68, detick=4.5, flatten=True,
         match=("bed", FLOOR_BED)),
    dict(name="piper_im_sorry", heard='"I\'m sorry, we\'re chachers"', t0=13.54, t1=15.44, mode="muffle",
         knee=380.0, fade_in=(13.507, 13.547), fade_out=(15.526, 15.566), src=23.62, detick=4.5, flatten=True,
         match=("bed", FLOOR_BED)),
    dict(name="elevator_quiet", heard='"Quiet!" / "Why?" / "Bye!", "yeah"', t0=19.46, t1=20.30, mode="replace",
         knee=250.0, fade_in=(19.34, 19.40), fade_out=(20.36, 20.42), src=5.13, detick=8.0, flatten=False,
         match=("edges", 0.30, 0.15, 0.15)),
]

# every candidate looked at, for --wav-dir (name, t0, t1)
CANDIDATES = [
    ("corridor_wow_ugh", 1.20, 3.50),
    ("ron_chaz_yeah", 11.50, 11.80),
    ("ron_chaz_exhale", 11.81, 12.06),
    ("ron_chaz_laugh", 12.06, 13.50),
    ("piper_im_sorry", 13.54, 15.44),
    ("piper_laugh", 15.546, 16.16),
    ("karen_blip_thank_you", 17.40, 17.50),
    ("elevator_quiet", 19.46, 20.30),
    ("stan_line", 26.22, 29.60),
]


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0", "-f", "f32le", "-ac", "2",
                          "-ar", str(SR), "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)


def edited_span(e):
    """The samples an edit changes: from the start of the fade in to the end of the fade out."""
    return e["fade_in"][0], e["fade_out"][1]


def crossfade(t, e):
    """0 outside, linear 0..1 over the fade in, 1 between the fades, 1..0 over the fade out."""
    (a0, a1), (b0, b1) = e["fade_in"], e["fade_out"]
    p = np.zeros_like(t)
    p[(t >= a1) & (t <= b0)] = 1.0
    up = (t > a0) & (t < a1)
    p[up] = (t[up] - a0) / (a1 - a0)
    dn = (t > b0) & (t < b1)
    p[dn] = 1.0 - (t[dn] - b0) / (b1 - b0)
    return p


def lowpass(sig, hz):
    return sosfiltfilt(butter(4, hz, btype="low", fs=SR, output="sos"), sig, axis=0)


def highpass(sig, hz):
    return sosfiltfilt(butter(4, hz, btype="high", fs=SR, output="sos"), sig, axis=0)


def above(sig, knee):
    """The part above the knee, the exact complement of the zero-phase low-pass."""
    return sig - lowpass(sig, knee)


def rms(sig):
    return np.sqrt(np.mean(sig ** 2))


def db(v):
    return 10 * np.log10(v + 1e-20)


# ---- levels -------------------------------------------------------------------------------------------------------

def band_edges(knee):
    """Octave bands from the knee up to 16 kHz."""
    e = [knee]
    while e[-1] * 2 < 15000:
        e.append(e[-1] * 2)
    return e + [16000.0]


def band_frames(sig):
    """Power spectrum of the mono mix in 10 ms frames (32 ms Hann); frame times from the start of sig."""
    f, t, z = stft(sig.mean(1), SR, nperseg=1024, noverlap=1024 - 320, boundary=None, padded=False)
    return f, t, np.abs(z) ** 2


def band_medians(sig, start, windows, edges):
    """Median over the 10 ms frames centred in the windows (absolute s; sig starts at `start`) of each band's power."""
    f, t, p = band_frames(sig)
    t = t + start
    keep = np.zeros(len(t), bool)
    for a, b in windows:
        keep |= (t >= a) & (t <= b)
    return np.array([db(np.median(p[(f >= lo) & (f < hi)][:, keep].sum(0))) for lo, hi in zip(edges[:-1], edges[1:])])


def frame_levels(sig, hop=0.005):
    """Level (dB) of the mono mix in `hop` frames."""
    m = sig.mean(1)
    h = int(round(hop * SR))
    n = len(m) // h
    return db(np.mean(m[:n * h].reshape(n, h) ** 2, axis=1))


# ---- the laid-in bed ----------------------------------------------------------------------------------------------

def events(sig, thr):
    """5 ms frames standing out of their own 0.3 s median: above the knee by thr dB, or above 6 kHz by thr + 7.5."""
    flag = np.zeros(len(sig) // int(0.005 * SR), bool)
    for part, t in ((sig, thr), (highpass(sig, 6000.0), thr + 7.5)):
        lv = frame_levels(part)[:len(flag)]
        flag |= lv - median_filter(lv, size=61, mode="nearest") >= t
    return flag


def detick(seg, lo, hi, thr, log):
    """Replace each event in seg[lo:hi] with the bed 40-200 ms beside it (5 ms equal-power joins)."""
    h = int(0.005 * SR)
    xf = h
    for _ in range(4):
        flag = events(seg, thr)
        idx = np.flatnonzero(flag)
        idx = idx[(idx * h >= lo) & (idx * h < hi)]
        if not len(idx):
            return seg
        runs = np.split(idx, np.flatnonzero(np.diff(idx) > 3) + 1)
        for r in runs:
            r0, r1 = r[0] * h - 2 * h, (r[-1] + 1) * h + 2 * h          # 10 ms either side of the event
            for d in [s * k * h for k in range(8, 41, 4) for s in (-1, 1)]:
                a, b = r0 + d - xf, r1 + d + xf
                if a < lo or b > hi or flag[max(0, a // h):b // h + 1].any():
                    continue
                theta = np.full(r1 - r0 + 2 * xf, np.pi / 2)
                theta[:xf] = np.linspace(0, np.pi / 2, xf)
                theta[-xf:] = np.linspace(np.pi / 2, 0, xf)
                theta = theta[:, None]
                seg[r0 - xf:r1 + xf] = seg[r0 - xf:r1 + xf] * np.cos(theta) + seg[a:b] * np.sin(theta)
                flag[r0 // h:r1 // h + 1] = False
                log.append((r0 / SR, r1 / SR, d / SR))
                break
    return seg


def flatten(seg, lo, hi, limit=4.0):
    """Hold the bed's slow level (0.15 s envelope) at its median over seg[lo:hi], by at most `limit` dB."""
    env = db(uniform_filter1d(seg[lo:hi].mean(1) ** 2, int(0.15 * SR), mode="nearest"))   # the bed's own stretch
    g = np.clip(np.median(env) - env, -limit, limit)
    g = np.concatenate([np.full(lo, g[0]), g, np.full(len(seg) - hi, g[-1])])
    return seg * (10 ** (g / 20))[:, None]


def band_gain(sig, edges, gains_db, times):
    """Apply gains (bands x len(times), dB) to sig over frequency and time, by STFT (32 ms Hann, 8 ms hop)."""
    centres = np.sqrt(np.array(edges[:-1]) * np.array(edges[1:]))
    out = np.zeros_like(sig)
    for ch in range(sig.shape[1]):
        f, t, z = stft(sig[:, ch], SR, nperseg=1024, noverlap=768)
        g = np.empty((len(f), len(t)))
        gt = np.array([np.interp(t, times, row) for row in gains_db])          # bands x frames
        lf = np.log2(np.maximum(f, 1.0))
        for k in range(len(t)):
            g[:, k] = np.interp(lf, np.log2(centres), gt[:, k])
        _, y = istft(z * 10 ** (g / 20), SR, nperseg=1024, noverlap=768)
        out[:, ch] = y[:len(sig)]
    return out


def lay_in(x, e, report):
    """Above the knee: the original out, the cleaned, matched bed from e['src'] in (equal power). Below it: the original."""
    a, b = edited_span(e)
    k0, k1 = int(round(a * SR)), int(round(b * SR))
    n = k1 - k0
    pad = int(PAD * SR)
    knee = e["knee"]
    edges = band_edges(knee)
    win = x[k0 - pad:k1 + pad]
    lo = lowpass(win, knee)
    hi = win - lo                                          # exact complement: lo + hi == win
    s0 = int(round(e["src"] * SR))
    seg = above(x[s0 - pad:s0 + n + pad], knee)
    log = []
    seg = detick(seg, pad, pad + n, e["detick"], log)
    if e["flatten"]:
        seg = flatten(seg, pad, pad + n)
    src_hi = seg                                           # aligned with win: sample pad is time a
    t_rel = np.arange(-pad, n + pad) / SR                  # s from a
    (a0, a1), (b0, b1) = e["fade_in"], e["fade_out"]

    def windows_src(ws):                                   # absolute destination windows -> src's own timeline
        return [(p - a + e["src"], q - a + e["src"]) for p, q in ws]

    kind = e["match"][0]
    if kind == "bed":
        ref = band_medians(above(x, knee), 0.0, e["match"][1], edges)
        have = band_medians(src_hi, e["src"] - PAD, windows_src([(a1, b0)]), edges)
        gains = np.stack([ref - have, ref - have], axis=1)
        times = np.array([0.0, 1.0])
        patch = band_gain(src_hi, edges, gains, times)
        bed_hi = np.concatenate([above(x[int(round(p * SR)) - pad:int(round(q * SR)) + pad], knee)[pad:-pad]
                                 for p, q in e["match"][1]])
        core = slice(pad + int(round((a1 - a) * SR)), pad + int(round((b0 - a) * SR)))
        scale = rms(bed_hi) / rms(patch[core])
        patch *= scale
        level_note = (f"shaped to the bed {e['match'][1]} (octave gains {', '.join(f'{v:+.1f}' for v in ref - have)}"
                      f" dB, then {20 * np.log10(scale):+.2f} dB); RMS above the knee between the fades "
                      f"{20 * np.log10(rms(patch[core]) / rms(bed_hi)):+.2f} dB against the bed")
    else:
        before, after, inner = e["match"][1:]
        hi_full = above(x, knee)
        w_in_orig, w_out_orig = [(a0 - before, a0)], [(b1, b1 + after)]
        w_in_new, w_out_new = [(a0, a1 + inner)], [(b0 - inner, b1)]
        ref_in = band_medians(hi_full, 0.0, w_in_orig, edges)
        ref_out = band_medians(hi_full, 0.0, w_out_orig, edges)
        g_in = ref_in - band_medians(src_hi, e["src"] - PAD, windows_src(w_in_new), edges)
        g_out = ref_out - band_medians(src_hi, e["src"] - PAD, windows_src(w_out_new), edges)
        times = np.array([a1 - a, b0 - a]) + PAD           # s from the start of src_hi
        for _ in range(3):                                 # refine on the result
            patch = band_gain(src_hi, edges, np.stack([g_in, g_out], axis=1), times)
            got_in = band_medians(patch, a - PAD, w_in_new, edges)
            got_out = band_medians(patch, a - PAD, w_out_new, edges)
            g_in += ref_in - got_in
            g_out += ref_out - got_out
        patch = band_gain(src_hi, edges, np.stack([g_in, g_out], axis=1), times)
        got_in = band_medians(patch, a - PAD, w_in_new, edges)
        got_out = band_medians(patch, a - PAD, w_out_new, edges)
        level_note = (f"matched octave by octave to the original before ({a0 - before:.2f}-{a0:.2f} s) and after "
                      f"({b1:.2f}-{b1 + after:.2f} s): left at {', '.join(f'{v:+.1f}' for v in got_in - ref_in)} dB, "
                      f"right at {', '.join(f'{v:+.1f}' for v in got_out - ref_out)} dB; gain "
                      f"{', '.join(f'{u:+.1f}>{v:+.1f}' for u, v in zip(g_in, g_out))} dB")
    patch = patch[pad:pad + n]
    theta = (np.pi / 2) * crossfade(a + np.arange(n) / SR, e)[:, None]
    new_hi = hi[pad:pad + n] * np.cos(theta) + patch * np.sin(theta)
    out = x.copy()
    out[k0:k1] = lo[pad:pad + n] + new_hi
    ticks = ", ".join(f"{e['src'] + (p * SR - pad) / SR:.3f}" for p, q, d in log) or "none"
    report.append(f"{e['name']}: above {knee:.0f} Hz, bed from {e['src']:.2f}-{e['src'] + n / SR:.2f} s; events "
                  f"replaced in it at {ticks} s; {level_note}")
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
              f"edited {a:.3f}-{b:.3f} s")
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
