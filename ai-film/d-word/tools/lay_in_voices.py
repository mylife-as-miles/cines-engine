"""Lay the re-spoken lines (audio/voices/new/LNN.flac, Seed Audio 1.5 in each character's reference voice) into the
takes' sound, in place of the old lines. Free and local (2 December 2026).

For each take with lines to re-speak (edit/voice/lines.json, respeak true):
1. The bed: the take's sound with those old lines taken out of the voice stem, the leak held down and the room tone
   laid in under them (tools/voice_bed.py make_bed, on the Demucs split in out/voice/). The bed differs from the take
   only inside the lines' windows, so it is applied as a difference to the take version the edit uses (BASE below):
   for take 7 that keeps the music-bed fix of K07_cel_v2 after 26 s.
2. Each new line: cut to its speech (-35 dB under its peak, 40 ms before, 80 ms after); fitted to its slot with
   rubberband (formants kept): the slot is the old line's window plus up to 0.3 s of the silence after it, never past
   the next line; a line longer than its slot is sped up (at most x1.30), a line much shorter than the old window is
   slowed a little (at most x0.87) so it does not stop while the mouth still moves; it starts where the old line
   started. Its tone is brought toward the old line's (octave-smoothed long-term spectrum, at most +-4 dB) so it
   sits in the take's sound; its level is matched to the old line's (speech-band RMS); its left/right balance is the
   old line's.
3. The take's new sound = BASE + (bed - take) + new lines, 48 kHz float, out/voice/revoiced/K0N.wav.
Take 13 is built on its sound before the PA treatment (K13_quickclean); the PA (tools/pa_voice.py) is put back on
afterwards by the caller, over the Announcer's new line.

Usage: lay_in_voices.py [K02 K05 ...]   (default: every take with lines to re-speak)
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf
from scipy.signal import fftconvolve

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import voice_bed  # noqa: E402

SR = 48000
BASE = {f"K{n:02d}": f"out/takes/K{n:02d}_cel.mp4" for n in range(1, 15)}
BASE.update({"K07": "out/takes/K07_cel_v2.mp4", "K13": "out/takes/K13_quickclean.mp4"})
STEMS = {"K13": "K13_raw"}            # take 13's split was made on its sound before the PA
ROOM_MAX, FAST_MAX, SLOW_MAX = 0.3, 1.30, 1 / 0.87
# Chosen by checking the placed line with Whisper: L56 at x1.27 read "one end, climbing"; at x1.12 it is clear, and it
# runs 0.6 s past the old end, over the cut to Gary at the copier (Karen off screen). L21 slowed read "One."
TEMPO = {"L56": 1.12, "L21": 1.0}
POST = {"L21": 0.15}
# Hand-set gains (dB) after calibration; none needed since the level is calibrated as heard (the independent check
# had found L17 1.5-2.7 dB under and L59 4 dB over the old line with the first, voice-stem match).
GAIN = {}
# Karen's two-sentence lines in take 8 (on screen): the new line is split at its pause and the second sentence starts
# where the old one did (old voice stem: L44 "Go enjoy yourself." from 13.23 s, L46 "That's depressing." from 24.91 s).
SPLIT = {"L44": 13.23, "L46": 24.91}
# L21 "What?": the room under the old word is taken from just before it (the default fill was 15 dB louder than the
# room there, and with it Whisper read the word as "One."; with this room it reads "What?" in every window tried).
# The new word ends without a released "t"; laying the old take's own "t" after it was tried and read as "was".
FILL_FROM = {"L21": (17.50, 17.70)}
BORROW = {}                                         # {line: (old voice stem t0, t1, laid at)}; none used


def decode(path, n=None):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "2", "-ar", str(SR), "-af",
                        "aresample=resampler=soxr", "-f", "f32le", "-"], capture_output=True, check=True)
    x = np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64)
    if n is not None:
        x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
    return x


def speech_span(m, pre=0.04, post=0.08):
    hop = SR // 100
    fr = np.array([np.sqrt(np.mean(m[i:i + hop] ** 2)) for i in range(0, len(m) - hop, hop)])
    db = 20 * np.log10(fr + 1e-9)
    on = np.flatnonzero(db > db.max() - 35)
    a = max(0, int((on[0] * 0.01 - pre) * SR))
    b = min(len(m), int(((on[-1] + 1) * 0.01 + post) * SR))
    return a, b


def rubberband(x, tempo):
    if abs(tempo - 1) < 0.01:
        return x
    with tempfile.TemporaryDirectory() as td:
        sf.write(f"{td}/i.wav", x.astype(np.float32), SR, subtype="FLOAT")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{td}/i.wav", "-af",
                        f"rubberband=tempo={tempo:.4f}:transients=mixed:formant=preserved:pitchq=quality:window=standard",
                        "-c:a", "pcm_f32le", f"{td}/o.wav"], check=True)
        y, _ = sf.read(f"{td}/o.wav", dtype="float64")
    return y


def band_rms(m):
    from scipy.signal import butter, sosfiltfilt
    y = sosfiltfilt(butter(4, [150, 6000], btype="band", fs=SR, output="sos"), m)
    hop = SR // 100
    fr = np.array([np.sqrt(np.mean(y[i:i + hop] ** 2)) for i in range(0, len(y) - hop, hop)])
    fr = fr[fr > fr.max() * 10 ** (-30 / 20)] if len(fr) else fr      # speech frames only
    return np.sqrt(np.mean(fr ** 2)) if len(fr) else 1e-9


def heard(x):
    """Speech-band (300-3400 Hz) level in dB over the frames within 30 dB of the loudest 10 ms frame."""
    from scipy.signal import butter, sosfiltfilt
    y = sosfiltfilt(butter(4, [300, 3400], btype="band", fs=SR, output="sos"), x)
    hop = SR // 100
    fr = np.array([np.sqrt(np.mean(y[i:i + hop] ** 2)) for i in range(0, len(y) - hop, hop)])
    fr = fr[fr > fr.max() * 10 ** (-30 / 20)]
    return 20 * np.log10(np.sqrt(np.mean(fr ** 2)) + 1e-12)


def ltas(m, nfft=4096):
    f = np.fft.rfftfreq(nfft, 1 / SR)
    if len(m) < nfft:
        m = np.pad(m, (0, nfft - len(m)))
    win = np.hanning(nfft)
    frames = [m[i:i + nfft] * win for i in range(0, len(m) - nfft + 1, nfft // 4)]
    p = np.mean([np.abs(np.fft.rfft(fr)) ** 2 for fr in frames], axis=0)
    return f, 10 * np.log10(p + 1e-20)


def tone_match(new, old, limit=4.0):
    """A linear-phase EQ bringing new's octave-smoothed long-term spectrum toward old's, 120 Hz-10 kHz, +-limit dB."""
    f, pn = ltas(new)
    _, po = ltas(old)
    d = po - pn
    d -= np.median(d[(f > 300) & (f < 3000)])                      # tone only; level is matched separately
    sm = np.zeros_like(d)
    for i, fc in enumerate(f):
        if fc < 20:
            continue
        sel = (f >= fc / 2 ** 0.5) & (f <= fc * 2 ** 0.5)
        sm[i] = np.mean(d[sel])
    sm[(f < 120) | (f > 10000)] = 0
    sm = np.clip(sm, -limit, limit)
    h = np.fft.irfft(10 ** (sm / 20))
    h = np.roll(h, len(h) // 2) * np.hanning(len(h))
    return fftconvolve(new, h, mode="same")


def split_place(m, s0, s1, second_at):
    """Split a two-sentence line at its longest inner pause and space the parts so the second sentence's speech starts
    at second_at (absolute time in the take), the first at s0 (the line is laid from 40 ms before s0). Each part is
    sped up only if it would not fit its old span (at most FAST_MAX), never slowed."""
    hop = SR // 100
    fr = np.array([np.sqrt(np.mean(m[i:i + hop] ** 2)) for i in range(0, len(m) - hop, hop)])
    on = 20 * np.log10(fr + 1e-9) > 20 * np.log10(fr.max()) - 35
    gaps, i = [], 0
    while i < len(on):
        if not on[i]:
            j = i
            while j < len(on) and not on[j]:
                j += 1
            if i > 0 and j < len(on):
                gaps.append((j - i, i, j))
            i = j
        else:
            i += 1
    _, g0, g1 = max(gaps)
    a = m[:min(len(m), (g0 + 8) * hop)]                        # first sentence + 80 ms
    b = m[max(0, (g1 - 4) * hop):]                             # 40 ms before the second sentence
    ta = max(1.0, min(FAST_MAX, len(a) / SR / (second_at - 0.04 - (s0 - 0.04))))
    tb = max(1.0, min(FAST_MAX, len(b) / SR / (s1 + ROOM_MAX - (second_at - 0.04))))
    a, b = rubberband(a, ta), rubberband(b, tb)
    gap = int(round((second_at - s0) * SR)) - len(a)           # b starts 40 ms before second_at, a 40 ms before s0
    out = np.concatenate([a, np.zeros(max(0, gap)), b]) if gap >= 0 else np.concatenate([a[:len(a) + gap], b])
    return out, max(ta, tb)


def limit(x, thr, look=0.003, rel=0.04):
    """A plain look-ahead peak limiter: gain is the running minimum of thr/|x| over `look`, smoothed (release `rel`)."""
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g = np.minimum(1.0, thr / (np.abs(x) + 1e-12))
    g = minimum_filter1d(g, int(look * SR) * 2 + 1)
    g = np.minimum(g, uniform_filter1d(g, int(rel * SR)))
    g = minimum_filter1d(g, int(look * SR) * 2 + 1)
    return x * g


def main():
    lines = json.load(open(os.path.join(ROOT, "edit/voice/lines.json")))
    takes = sorted({x["take"] for x in lines if x.get("respeak")})
    if len(sys.argv) > 1:
        takes = [t for t in takes if t in sys.argv[1:]]
    os.makedirs(os.path.join(ROOT, "out/voice/revoiced"), exist_ok=True)
    report = []
    for take in takes:
        stem = STEMS.get(take, take)
        v, b = voice_bed.load(stem)
        n = len(v)
        ids = [x["id"] for x in lines if x["take"] == take and x.get("respeak")]
        bed, info = voice_bed.make_bed(v, b, voice_bed.lines_of(take), ids, fill=True,
                                       cuts=voice_bed.cuts_of(stem), cap=True,
                                       fill_from={k: x for k, x in FILL_FROM.items() if k in ids})
        base = decode(os.path.join(ROOT, BASE[take]), n)
        out = base + (bed - (v + b))
        tl = [x for x in lines if x["take"] == take]
        for lid in ids:
            ln = next(x for x in lines if x["id"] == lid)
            s0, s1 = ln["start"], ln["end"]
            nxt = [y["start"] for y in tl if y["start"] > s0]
            room = max(0.0, (min(nxt) if nxt else n / SR) - s1)
            slot = (s1 - s0) + min(room, ROOM_MAX)
            g, gsr = sf.read(os.path.join(ROOT, f"audio/voices/new/{lid}.flac"), dtype="float64", always_2d=True)
            assert gsr == SR, (lid, gsr)
            m = g.mean(1)
            a, z = speech_span(m, post=POST.get(lid, 0.08))
            m = m[a:z]
            sp = len(m) / SR
            win = s1 - s0
            if sp > slot:
                tempo = min(sp / slot, FAST_MAX)
            elif sp < 0.8 * win:
                tempo = max(sp / (0.9 * win), 1 / SLOW_MAX)
            else:
                tempo = 1.0
            tempo = TEMPO.get(lid, tempo)
            if lid in SPLIT:
                m, tempo = split_place(m, s0, s1, SPLIT[lid])
            else:
                m = rubberband(m, tempo)
            i0, i1 = int(s0 * SR), int(s1 * SR)
            old_v = v[i0:i1]
            m = tone_match(m, old_v.mean(1))
            m *= np.clip(band_rms(old_v.mean(1)) / band_rms(m), 10 ** (-12 / 20), 10 ** (12 / 20))
            # calibrate as heard: the new line over the bed against the old take over the old line, speech band
            # (300-3400 Hz), speech frames only (a first pass matched voice stems and left lines ~3 dB under)
            j0 = max(0, i0 - int(0.04 * SR))
            seg = bed[j0:j0 + len(m)].mean(1)
            seg = np.pad(seg, (0, len(m) - len(seg)))
            fix = heard(v[i0:i1].mean(1) + b[i0:i1].mean(1)) - heard(seg + m)
            m *= 10 ** (np.clip(fix, -6, 6) / 20)
            m *= 10 ** (GAIN.get(lid, 0.0) / 20)
            m = limit(m, min(max(np.abs(old_v).max() * 10 ** (6 / 20), 10 ** (-6 / 20)), 10 ** (-1 / 20)))
            # peaks at most 6 dB over the old line's, never over -1 dBFS (held to the old peak, short loud words
            # such as L28 "Classic." and L30 "No." lost 3-6 dB of level; the merge's own limiter holds the take)
            fade = int(0.01 * SR)
            m[:fade] *= np.linspace(0, 1, fade)
            m[-fade:] *= np.linspace(1, 0, fade)
            lr = np.sqrt(np.mean(old_v ** 2, axis=0))
            pan = lr / np.sqrt(np.mean(lr ** 2))
            # (j0, set above: the cut kept 40 ms before the speech)
            j1 = min(n, j0 + len(m))
            out[j0:j1] += m[:j1 - j0, None] * pan[None, :]
            if lid in BORROW:
                b0, b1, at = BORROW[lid]
                burst = v[int(b0 * SR):int(b1 * SR)].copy()
                f5 = int(0.005 * SR)
                burst[:f5] *= np.linspace(0, 1, f5)[:, None]
                burst[-f5:] *= np.linspace(1, 0, f5)[:, None]
                out[int(at * SR):int(at * SR) + len(burst)] += burst
            end = (j0 + len(m)) / SR
            over = end - (min(nxt) if nxt else n / SR)
            report.append(dict(id=lid, take=take, speaker=ln["speaker"], start=round(j0 / SR, 3), end=round(end, 3),
                               old=[s0, s1], tempo=round(tempo, 3), new_speech=round(sp, 2),
                               runs_into_next=round(over, 2) if over > 0 else 0))
            print(f"{take} {lid} {ln['speaker']:9s} old {s0:.2f}-{s1:.2f} new {j0 / SR:.2f}-{end:.2f} "
                  f"(speech {sp:.2f} s, tempo x{tempo:.2f}){'  RUNS INTO NEXT LINE by %.2f s' % over if over > 0 else ''}")
        pk = np.abs(out).max()
        if pk > 0.99:
            print(f"  {take}: peak {20 * np.log10(pk):.1f} dBFS, scaled to -0.1 dBFS")
            out *= 0.989 / pk
        sf.write(os.path.join(ROOT, f"out/voice/revoiced/{take}.wav"), out.astype(np.float32), SR, subtype="FLOAT")
    pj = os.path.join(ROOT, "out/voice/revoiced/placements.json")
    keep = [r for r in (json.load(open(pj)) if os.path.exists(pj) else []) if r["take"] not in takes]
    report = sorted(keep + report, key=lambda r: r["id"])         # a run on some takes keeps the others' entries
    json.dump(report, open(pj, "w"), indent=1)


if __name__ == "__main__":
    main()
