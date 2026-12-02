"""Measure a voice / background split (tools/separate_dialogue.py) in every line window of edit/voice/lines.json.

For each line, inside its measured span W (start-end) and in the take's own sound around it R (2 s either side, every
line window in the take padded by 0.15 s left out; widened to 4 s if less than 0.3 s is left):
  mix / voice / bg   RMS level in W (dBFS, both channels)
  bg_room            the background stem's level in R: the room the line sits in
  bg_rise            bg in W minus bg in R: how far the background stem rises while the line is spoken
                     (0 dB or less: whatever voice is left in it is no louder than the room around the line)
  res_under_line     voice in W minus bg in W, speech band 250-4000 Hz: how far below the line the whole residual
                     sits (an upper bound on the leak: all of it counted as leak)
  leak_est           the residual's excess over the room in the speech band, against the line:
                     10 log10((P_bg,W - P_bg,R) / P_voice,W); "<room" when bg in W is no louder than in R
  voiced mix / bg    share of 10 ms frames in W that are pitched (70-450 Hz) and at least 6 dB over bg_room
  bands              bg in W minus bg in R per octave band 63 Hz-8 kHz (a hole if strongly negative)
  tf_leak            in the STFT bins of W where the voice stem is 20 dB or more over the room's spectrum (100 Hz-
                     8 kHz): the background stem against the voice there (dB), and against the room's own spectrum
                     there (tf_over_room: about 0 dB or less means no voice left in it above the room)
  around / dip       the take's sound (mix) in R, and bg in W minus that: how much quieter the window is once the old
                     line is taken out than the take right around it, before the new line goes in
  fill               the nearest 0.3 s outside every line (padded 0.1 s), within 6 s, with no pitched frame: where to
                     take the dialogue's own room tone from if the dip is to be filled (see audio/voices/SEPARATION.md)
  removed            (with --whisper) the take with the old line taken out (mix minus voice over W, 30 ms ramps
                     outside its edges), W +-0.8 s with whatever is around it, through Whisper small: the line's words
                     that are not in a neighbouring line and that Whisper still hears (0.00: none)
  whisper            (with --whisper) Whisper small on the voice stem and on the background stem in W +-0.25 s;
                     Whisper scales every clip to its own loudest part, so the background test is a harsh one:
                     it hears a leak at any level.
Usage: check_separation.py DIR [--suffix S] [--takes K11,...] [--whisper] [--json OUT]
"""
import argparse
import json
import os
import re
import sys
import warnings

import numpy as np
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfiltfilt

warnings.filterwarnings("ignore")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000
BANDS = [63, 125, 250, 500, 1000, 2000, 4000, 8000]


def p(x):
    return float(np.mean(x.astype(np.float64) ** 2)) + 1e-20


def db(pw):
    return 10 * np.log10(pw + 1e-20)


def bandpass(x, lo, hi):
    sos = butter(4, [lo, min(hi, SR / 2 * 0.95)], btype="band", fs=SR, output="sos")
    return sosfiltfilt(sos, x, axis=0)


def sl(t0, t1):
    return slice(max(0, int(round(t0 * SR))), int(round(t1 * SR)))


def mask_ref(n, start, end, windows, reach):
    keep = np.zeros(n, bool)
    keep[sl(start - reach, end + reach)] = True
    for a, b in windows:
        keep[sl(a - 0.15, b + 0.15)] = False
    return keep


def voiced_frames(x, floor_db):
    """Share of 10 ms frames (40 ms long) that are pitched 70-450 Hz and louder than floor_db."""
    m = bandpass(x.mean(axis=1), 70, 1000)
    n, hop = int(0.04 * SR), int(0.01 * SR)
    lo, hi = int(SR / 450), int(SR / 70)
    v, tot = 0, 0
    for i in range(0, len(m) - n, hop):
        f = m[i:i + n] - m[i:i + n].mean()
        e = np.mean(f ** 2)
        tot += 1
        if db(e) < floor_db:
            continue
        ac = np.correlate(f, f, "full")[n - 1:]
        if ac[0] <= 0:
            continue
        ac = ac / ac[0]
        if ac[lo:hi].max() > 0.5:
            v += 1
    return v / max(tot, 1)


def stft_pow(x):
    from scipy.signal import stft
    f, t, Z = stft(x.mean(axis=1), fs=SR, nperseg=2048, noverlap=2048 - 480)
    return f, t, np.abs(Z) ** 2


def ramp_window(n, s0, s1, r=0.03):
    """1 over s0-s1, raised-cosine ramps of r s outside each edge, 0 elsewhere."""
    t = np.arange(n) / SR
    w = np.zeros(n)
    w[(t >= s0) & (t <= s1)] = 1
    a = (t > s0 - r) & (t < s0)
    w[a] = 0.5 - 0.5 * np.cos(np.pi * (t[a] - (s0 - r)) / r)
    c = (t > s1) & (t < s1 + r)
    w[c] = 0.5 + 0.5 * np.cos(np.pi * (t[c] - s1) / r)
    return w


def words(s):
    return re.findall(r"[a-z']+", s.lower().replace("’", "'"))


_ASR = None


def whisper(x48):
    global _ASR
    import torch
    torch.set_num_threads(2)
    if _ASR is None:
        from transformers import pipeline
        _ASR = pipeline("automatic-speech-recognition", model="openai/whisper-small", device="cpu")
    y = resample_poly(x48.mean(axis=1), 1, 3).astype(np.float32)
    assert len(y) <= 12 * 16000
    out = _ASR({"raw": y, "sampling_rate": 16000},
               generate_kwargs={"max_new_tokens": 64, "language": "en", "task": "transcribe"})
    return out["text"].strip()


def hit_rate(text, ref):
    r, t = words(ref), words(text)
    if not r:
        return 0.0
    tt = list(t)
    hits = 0
    for w in r:
        if w in tt:
            hits += 1
            tt.remove(w)
    return hits / len(r)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--suffix", default="")
    ap.add_argument("--takes", default="")
    ap.add_argument("--whisper", action="store_true")
    ap.add_argument("--json", default="")
    a = ap.parse_args()
    lines = json.load(open(os.path.join(ROOT, "edit/voice/lines.json")))
    takes = a.takes.split(",") if a.takes else sorted({ln["take"] for ln in lines})
    rows = []
    for take in takes:
        v, sr = sf.read(os.path.join(a.dir, f"{take}_voice{a.suffix}.wav"), dtype="float64")
        b, _ = sf.read(os.path.join(a.dir, f"{take}_bg{a.suffix}.wav"), dtype="float64")
        assert sr == SR
        mix = v + b
        tk = take.split("_")[0]
        tl = [ln for ln in lines if ln["take"] == tk]
        wins = [(ln["start"], ln["end"]) for ln in tl]
        vs, bs = bandpass(v, 250, 4000), bandpass(b, 250, 4000)
        bb = {f: bandpass(b, f / np.sqrt(2), f * np.sqrt(2)) for f in BANDS}
        fq, tt, PV = stft_pow(v)
        _, _, PB = stft_pow(b)
        inl = np.zeros(len(tt), bool)
        for w0, w1 in wins:
            inl |= (tt >= w0 - 0.15) & (tt <= w1 + 0.15)
        band = (fq >= 100) & (fq <= 8000)
        free = np.ones(len(b), bool)
        for w0, w1 in wins:
            free[sl(w0 - 0.1, w1 + 0.1)] = False
        for ln in tl:
            s0, s1 = ln["start"], ln["end"]
            W = sl(s0, s1)
            for reach in (2.0, 4.0, 8.0):
                R = mask_ref(len(b), s0, s1, wins, reach)
                if R.sum() >= 0.3 * SR:
                    break
            room = db(p(b[R]))
            pv, pb, pbr = p(vs[W]), p(bs[W]), p(bs[R])
            leak = db((pb - pbr) / pv) if pb > pbr else None
            # STFT-bin leak where the voice is strong
            fw = (tt >= s0) & (tt <= s1)
            fr = (tt >= s0 - reach) & (tt <= s1 + reach) & ~inl
            room_spec = np.median(PB[:, fr], axis=1)[band][:, None] + 1e-14 if fr.sum() >= 3 else None
            tf = dict(strong=None, leak=None, over_room=None)
            if room_spec is not None:
                pvw, pbw = PV[band][:, fw], PB[band][:, fw]
                rm = np.broadcast_to(room_spec, pvw.shape)
                st = pvw > rm * 100
                if st.any():
                    tf = dict(strong=round(float(st.mean()), 2), leak=round(db(pbw[st].sum() / pvw[st].sum()), 1),
                              over_room=round(db(pbw[st].mean() / rm[st].mean()), 1))
            around = db(p(mix[R]))
            # nearest unpitched 0.3 s of the take outside every line, within 6 s
            fill = None
            step, ln03 = int(0.05 * SR), int(0.3 * SR)
            best = None
            for i in range(max(0, int((s0 - 6) * SR)), min(len(b) - ln03, int((s1 + 6) * SR)), step):
                if not free[i:i + ln03].all():
                    continue
                c = (i + ln03 / 2) / SR
                d = s0 - c if c < s0 else c - s1
                if best is not None and d >= best[0]:
                    continue
                if voiced_frames(mix[i:i + ln03], room + 6) > 0:
                    continue
                best = (d, i)
            if best is not None:
                i = best[1]
                fill = dict(span=[round(i / SR, 2), round((i + ln03) / SR, 2)],
                            voice=round(db(p(v[i:i + ln03])), 1), mix=round(db(p(mix[i:i + ln03])), 1))
            row = dict(id=ln["id"], take=take, who=ln["speaker"], start=s0, end=s1,
                       respeak=ln["respeak"], text=ln["text"],
                       mix=round(db(p(mix[W])), 1), voice=round(db(p(v[W])), 1), bg=round(db(p(b[W])), 1),
                       bg_room=round(room, 1), bg_rise=round(db(p(b[W])) - room, 1),
                       res_under_line=round(db(pv) - db(pb), 1),
                       leak_est=None if leak is None else round(leak, 1),
                       voiced_mix=round(voiced_frames(mix[W], room + 6), 2),
                       voiced_bg=round(voiced_frames(b[W], room + 6), 2),
                       bands={f: round(db(p(bb[f][W])) - db(p(bb[f][R])), 1) for f in BANDS},
                       tf_strong=tf["strong"], tf_leak=tf["leak"], tf_over_room=tf["over_room"],
                       around=round(around, 1), dip=round(db(p(b[W])) - around, 1), fill=fill)
            if a.whisper:
                P = sl(s0 - 0.25, s1 + 0.25)
                row["whisper_voice"] = whisper(v[P])
                row["whisper_bg"] = whisper(b[P])
                row["voice_words"] = round(hit_rate(row["whisper_voice"], ln["text"]), 2)
                row["bg_words"] = round(hit_rate(row["whisper_bg"], ln["text"]), 2)
                c0, c1 = max(0.0, s0 - 0.8), min(len(b) / SR, s1 + 0.8)
                rem = mix - v * ramp_window(len(b), s0, s1)[:, None]
                row["whisper_removed"] = whisper(rem[sl(c0, c1)])
                others = set()
                for o in tl:
                    if o is not ln and o["start"] < c1 and o["end"] > c0:
                        others |= set(words(o["text"]))
                uniq = " ".join(w for w in words(ln["text"]) if w not in others)
                row["removed_words"] = round(hit_rate(row["whisper_removed"], uniq), 2) if uniq else None
            rows.append(row)
            le = "<room" if row["leak_est"] is None else f"{row['leak_est']:+.1f}"
            msg = (f"{row['id']} {take} {row['who']:9s} {s0:6.2f}-{s1:6.2f} mix {row['mix']:6.1f} voice "
                   f"{row['voice']:6.1f} bg {row['bg']:6.1f} room {row['bg_room']:6.1f} rise {row['bg_rise']:+5.1f} "
                   f"res<line {row['res_under_line']:5.1f} leak {le:>6s} voiced {row['voiced_mix']:.2f}/"
                   f"{row['voiced_bg']:.2f} bands " + " ".join(f"{row['bands'][f]:+.0f}" for f in BANDS)
                   + f"\n      tf strong {row['tf_strong']} leak {row['tf_leak']} over room {row['tf_over_room']} | "
                   f"around {row['around']:.1f} dip {row['dip']:+.1f} | fill {fill}")
            if a.whisper:
                msg += (f"\n      voice[{row['voice_words']:.2f}]: {row['whisper_voice']!r}"
                        f"\n      bg   [{row['bg_words']:.2f}]: {row['whisper_bg']!r}"
                        f"\n      removed[{row['removed_words']}]: {row['whisper_removed']!r}")
            print(msg, flush=True)
        # how much of the take outside the lines the voice stem holds
        out = np.ones(len(b), bool)
        for s0, s1 in wins:
            out[sl(s0 - 0.15, s1 + 0.15)] = False
        print(f"   {take}: outside the lines, voice stem {db(p(v[out])):.1f} dBFS against the take's "
              f"{db(p(mix[out])):.1f} (bg {db(p(b[out])):.1f})", flush=True)
        rows.append(dict(take=take, outside_voice=round(db(p(v[out])), 1), outside_mix=round(db(p(mix[out])), 1),
                         outside_bg=round(db(p(b[out])), 1)))
    if a.json:
        json.dump(rows, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    sys.exit(main())
