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
  fill               tools/voice_bed.py's room-tone sources for the line (the quietest steady 0.2 s of the take
                     within 1.5 s before it and after it, outside every line, in the line's shot where it can) and
                     their levels; dip_filled: the dip once the fill is laid in under W; room_match (and
                     _unfilled): the median 20 ms level of the bed with the fill (of the background stem alone) over
                     the first and the last third of W, minus that of the room before and after: 0 dB = the room
                     carries on
  bed_tf_leak        the same as tf_leak for the bed (old line out, leak held down, room tone in): what is left in
                     the old voice's bins against the voice, and (bed_tf_over_room) against the spectrum of the room
                     tone the bed is filled from (about 0 dB: nothing there but the room)
  edge               the loudest 20 ms of the voice stem 0.03-0.3 s before and after the span (outside other
                     lines), against the room tone; flagged 10 dB over it (a breath, a word's tail past the span)
  removed            (with --whisper) the bed from tools/voice_bed.py (the old line taken out of the voice stem over
                     W, 30 ms ramps outside its edges, the room tone laid in), W +-0.8 s with whatever is around it,
                     through Whisper small: the share of the line's words (those not in a neighbouring line) it still
                     hears
  whisper            (with --whisper) Whisper small on the voice stem, on the background stem and on the bed alone,
                     in W +-0.25 s;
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
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voice_bed import cuts_of, fill_spans, make_bed, room_spectrum  # noqa: E402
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


def med20(x):
    """Median of x's 20 ms levels (dBFS): the steady level under passing sounds."""
    n = int(0.02 * SR)
    return float(np.median([db(p(x[i:i + n])) for i in range(0, len(x) - n + 1, n)]))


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
        cuts = cuts_of(take)
        vs, bs = bandpass(v, 250, 4000), bandpass(b, 250, 4000)
        bb = {f: bandpass(b, f / np.sqrt(2), f * np.sqrt(2)) for f in BANDS}
        fq, tt, PV = stft_pow(v)
        _, _, PB = stft_pow(b)
        inl = np.zeros(len(tt), bool)
        for w0, w1 in wins:
            inl |= (tt >= w0 - 0.15) & (tt <= w1 + 0.15)
        band = (fq >= 100) & (fq <= 8000)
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
            # take the old line out: the bed (tools/voice_bed.py: leak held down, room tone laid in)
            spans = fill_spans(mix, tl, s0, s1, cuts)
            have = [sp for sp in spans if sp is not None]
            bed_f, _ = make_bed(v, b, tl, [ln["id"]], fill=True, cuts=cuts)
            _, _, PBED = stft_pow(bed_f)
            tf = dict(strong=None, leak=None, over_room=None, bed_leak=None, bed_over_room=None)
            if room_spec is not None:
                pvw, pbw, pdw = PV[band][:, fw], PB[band][:, fw], PBED[band][:, fw]
                rm = np.broadcast_to(room_spec, pvw.shape)
                st = pvw > rm * 100
                if st.any():
                    tf = dict(strong=round(float(st.mean()), 2), leak=round(db(pbw[st].sum() / pvw[st].sum()), 1),
                              over_room=round(db(pbw[st].mean() / rm[st].mean()), 1),
                              bed_leak=round(db(pdw[st].sum() / pvw[st].sum()), 1))
                    if have:
                        srcs = [mix[sl(*sp)].mean(axis=1, keepdims=True) if sp is not None else None for sp in spans]
                        fi = np.flatnonzero(fw)
                        rs = room_spectrum(srcs, len(tt), fi[0], fi[-1])[:, :, 0][band][:, fw] + 1e-14
                        tf["bed_over_room"] = round(db(pdw[st].mean() / rs[st].mean()), 1)
            around = db(p(mix[R]))
            fill = None
            if have:
                sb, sa = (sp if sp is not None else have[0] for sp in spans)
                third = (s1 - s0) / 3
                Wa, Wz = sl(s0, s0 + third), sl(s1 - third, s1)
                fill = dict(before=None if spans[0] is None else [round(x, 3) for x in spans[0]],
                            after=None if spans[1] is None else [round(x, 3) for x in spans[1]],
                            level=[round(db(p(mix[sl(*sp)])), 1) for sp in (sb, sa)],
                            dip_filled=round(db(p(bed_f[W])) - around, 1),
                            room_match=[round(med20(bed_f[Wa]) - med20(mix[sl(*sb)]), 1),
                                        round(med20(bed_f[Wz]) - med20(mix[sl(*sa)]), 1)],
                            room_match_unfilled=[round(med20(b[Wa]) - med20(mix[sl(*sb)]), 1),
                                                 round(med20(b[Wz]) - med20(mix[sl(*sa)]), 1)],
                            voiced_bed=round(voiced_frames(bed_f[W], max(db(p(mix[sl(*sp)])) for sp in have) + 6), 2))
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
                       bed_tf_leak=tf["bed_leak"], bed_tf_over_room=tf["bed_over_room"],
                       around=round(around, 1), dip=round(db(p(b[W])) - around, 1), fill=fill)
            if a.whisper:
                P = sl(s0 - 0.25, s1 + 0.25)
                row["whisper_voice"] = whisper(v[P])
                row["whisper_bg"] = whisper(b[P])
                row["voice_words"] = round(hit_rate(row["whisper_voice"], ln["text"]), 2)
                row["bg_words"] = round(hit_rate(row["whisper_bg"], ln["text"]), 2)
                row["whisper_bed"] = whisper(bed_f[P])
                row["bed_words"] = round(hit_rate(row["whisper_bed"], ln["text"]), 2)
                c0, c1 = max(0.0, s0 - 0.8), min(len(b) / SR, s1 + 0.8)
                row["whisper_removed"] = whisper(bed_f[sl(c0, c1)])
                others = set()
                for o in tl:
                    if o is not ln and o["start"] < c1 and o["end"] > c0:
                        others |= set(words(o["text"]))
                uniq = " ".join(w for w in words(ln["text"]) if w not in others)
                row["removed_words"] = round(hit_rate(row["whisper_removed"], uniq), 2) if uniq else None
            # the loudest 20 ms of the voice stem just outside the span (0.03-0.3 s, not inside another line)
            edge = {}
            n20 = int(0.02 * SR)
            for side, (e0, e1) in (("before", (s0 - 0.3, s0 - 0.03)), ("after", (s1 + 0.03, s1 + 0.3))):
                best = None
                for t in np.arange(max(0.0, e0), min(e1, len(v) / SR - 0.021) - 0.02 + 1e-9, 0.01):
                    if any(o["start"] - 0.03 < t + 0.02 and o["end"] + 0.03 > t for o in tl if o is not ln):
                        continue
                    lev = db(p(v[int(t * SR):int(t * SR) + n20]))
                    if best is None or lev > best[0]:
                        best = (lev, t)
                edge[side] = None if best is None else [round(best[0], 1), round(float(best[1]), 2)]
            edge["room"] = max(fill["level"]) if fill else None
            edge["flag"] = [k for k in ("before", "after") if edge[k] and fill and edge[k][0] > edge["room"] + 10]
            row["edge"] = edge
            rows.append(row)
            le = "<room" if row["leak_est"] is None else f"{row['leak_est']:+.1f}"
            msg = (f"{row['id']} {take} {row['who']:9s} {s0:6.2f}-{s1:6.2f} mix {row['mix']:6.1f} voice "
                   f"{row['voice']:6.1f} bg {row['bg']:6.1f} room {row['bg_room']:6.1f} rise {row['bg_rise']:+5.1f} "
                   f"res<line {row['res_under_line']:5.1f} leak {le:>6s} voiced {row['voiced_mix']:.2f}/"
                   f"{row['voiced_bg']:.2f} bands " + " ".join(f"{row['bands'][f]:+.0f}" for f in BANDS)
                   + f"\n      tf strong {row['tf_strong']} leak {row['tf_leak']} over room {row['tf_over_room']} "
                   f"(bed: {row['bed_tf_leak']} / {row['bed_tf_over_room']}) | "
                   f"around {row['around']:.1f} dip {row['dip']:+.1f} | fill {fill}")
            if a.whisper:
                msg += (f"\n      voice[{row['voice_words']:.2f}]: {row['whisper_voice']!r}"
                        f"\n      bg   [{row['bg_words']:.2f}]: {row['whisper_bg']!r}"
                        f"\n      bed  [{row['bed_words']:.2f}]: {row['whisper_bed']!r}"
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
