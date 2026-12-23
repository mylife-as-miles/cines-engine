#!/usr/bin/env python3
"""voice_words.py: when each word of a real person's recording is heard, for the words on screen (tools/voice_cards.py).

  python3 tools/voice_words.py 02.07r 09_03r          the recogniser listens, the times go into design/edit/voice_cards.json
  python3 tools/voice_words.py --all --from FILE      the recogniser's words from an earlier run (its {id: {"words": [[word,
                                                      start, end, ...]]}}), only the corrections are made again
  python3 tools/voice_words.py 09.03r --dry           prints the times, writes nothing

The words themselves come from the timing file (audio/vo/timing_v2.json: its spelling and punctuation), never from the
recogniser; that one only says when, and mostly 50 to 150 ms too early. Three corrections by the recording itself:
  - the first word starts where the voice really starts (the recogniser puts it in the silence before);
  - a word that the recogniser starts inside the pause before it starts after the pause;
  - a word that begins with a hiss or a burst (s, sh, t, k, p, ch, f ...) starts where that is heard (above 3 kHz), and a
    word that follows the hiss at the end of another one starts after it.
What is still wrong is set by hand in the cards file: "set": {"27 her": 9.53} (the word's number in the line, counted
from 0, and the word itself); this tool keeps those and writes the rest of the line's words anew.
Needs faster-whisper (small.en, local, free) unless --from is given. Recordings: audio/vo/scratch/v2/<id>.wav.
"""
import argparse
import difflib
import json
import re
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
VO = ROOT / "audio/vo/scratch/v2"
TIMING = ROOT / "audio/vo/timing_v2.json"
CARDS = ROOT / "design/edit/voice_cards.json"


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower().replace("’", "'"))


def lid(s):
    """A line's id, written with a dot or as its file is named: 02_07r -> 02.07r."""
    return re.sub(r"^(\d\d)_", r"\1.", s)


def recording(i):
    w = wave.open(str(VO / (i.replace(".", "_") + ".wav")))
    sr, ch = w.getframerate(), w.getnchannels()
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return (x.reshape(-1, ch).mean(1) if ch > 1 else x), sr


def loudness(x, sr, per_s=100):
    n = sr // per_s
    m = max(1, len(x) // n)
    return 20 * np.log10(np.sqrt((x[:m * n].reshape(m, n).astype(np.float64) ** 2).mean(1)) + 1e-9)


def hiss(x, sr, per_s=100):
    """The level above 3 kHz every 10 ms: where an s, a t or a k stands in the voice."""
    n = 512
    w = np.hanning(n)
    y = np.concatenate([np.zeros(n // 2), x, np.zeros(n)])
    f = np.fft.rfftfreq(n, 1 / sr) > 3000
    m = int(len(x) / sr * per_s)
    fr = np.stack([y[int(k * sr / per_s):int(k * sr / per_s) + n] * w for k in range(m)])
    return 10 * np.log10((np.abs(np.fft.rfft(fr, axis=1))[:, f] ** 2).sum(1) + 1e-6)


HISS = re.compile(r"^(s|t(?!h)|k(?!n)|c(?!o?h)|p|ch|f|g(?!n)|d|b|j)")     # begins with a hiss or a burst
TAIL = re.compile(r"(s|se|ce|st|sh|ch|x|z|t|ts|ck|k)$")                     # ends with one


def listen(ids, texts):
    from faster_whisper import WhisperModel
    m = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=3)
    out = {}
    for i in ids:
        x, sr = recording(i)
        n = int(len(x) / sr * 16000)
        y = np.interp(np.arange(n) / 16000, np.arange(len(x)) / sr, x).astype(np.float32)
        pad = np.zeros(8000, np.float32)                       # half a second of silence on both sides: no word is cut
        segs, _ = m.transcribe(np.concatenate([pad, y, pad]), beam_size=5, language="en", vad_filter=False,
                               condition_on_previous_text=False, word_timestamps=True, initial_prompt=texts[i])
        out[i] = {"words": [[q.word.strip(), round(q.start - .5, 3), round(q.end - .5, 3)] for s in segs for q in s.words]}
    return out


def align(text, heard, dur):
    """[[word of the text, start, end], ...]: the times of the heard word that stands at the same place; a word that was
    not recognised gets its share of the gap between its neighbours."""
    want = text.split()
    a, b = [norm(w) for w in want], [norm(h[0]) for h in heard]
    t = [None] * len(want)
    for i, j, n in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(n):
            t[i + k] = [float(heard[j + k][1]), float(heard[j + k][2])]
    missed = [w for w, x in zip(want, t) if x is None]
    i = 0
    while i < len(t):
        if t[i] is None:
            j = i
            while j < len(t) and t[j] is None:
                j += 1
            lo = t[i - 1][1] if i else 0.0
            hi = t[j][0] if j < len(t) else dur
            for k in range(i, j):
                t[k] = [lo + (hi - lo) * (k - i) / (j - i), lo + (hi - lo) * (k - i + 1) / (j - i)]
            i = j
        else:
            i += 1
    return [[w, *x] for w, x in zip(want, t)], missed


def correct(words, db, hi):
    """The starts, set by the recording itself (see the docstring). Returns the words and what was moved."""
    top = np.percentile(db, 97)
    loud, moved = db > top - 15, []
    on = next((k for k in range(len(db) - 3) if loud[k:k + 3].all()), 0)
    if abs(words[0][1] - on / 100) > 0.005:
        moved.append((words[0][0], words[0][1], on / 100))
    words[0][1] = on / 100
    quiet = db < top - 21
    runs, k = [], 0
    while k < len(quiet):
        if quiet[k]:
            j = k
            while j < len(quiet) and quiet[j]:
                j += 1
            if j - k >= 7:                                      # 70 ms and more: a pause, not the closing of a t or a p
                runs.append((k / 100, j / 100))
            k = j
        else:
            k += 1
    for i in range(1, len(words)):
        w, s, e = words[i]
        for q0, q1 in runs:
            # the pause lies around the start the recogniser gave, in the first part of a word it made too long, or just
            # before a word it heard too late
            if q0 > words[i - 1][1] + 0.05 and (q0 < s + 0.45 * (e - s) and s + 0.02 < q1 < e - 0.05
                                                 or s - 0.2 < q1 <= s and q1 - q0 >= 0.12):
                moved.append((w, s, q1))
                words[i][1] = q1
                words[i - 1][2] = min(words[i - 1][2], max(q0, words[i - 1][1] + 0.05))
                break
    paused = {w for w, _, _ in moved}
    for i in range(1, len(words)):
        w, s, e = words[i]
        if w in paused and any(m[0] == w and m[2] == s for m in moved):
            continue
        k0, k1 = max(1, round((s - 0.02) * 100)), min(len(hi) - 3, round(min(s + 0.15, e - 0.03) * 100))
        if k1 <= k0:
            continue
        step = np.array([hi[k:k + 3].mean() - hi[max(0, k - 3):k].mean() for k in range(k0, k1)])
        if HISS.match(norm(w)) and step.max() > 6:
            q = (k0 + int(step.argmax())) / 100
        elif TAIL.search(norm(words[i - 1][0])) and not HISS.match(norm(w)) and step.min() < -6:
            q = (k0 + int(step.argmin())) / 100
        else:
            q = s + 0.03                                       # the recogniser's habit
        words[i][1] = q
        if abs(q - s) > 0.045:
            moved.append((w, s, q))
    for i in range(1, len(words)):                              # in order, and no two in one frame
        words[i][1] = max(words[i][1], words[i - 1][1] + 0.04)
        words[i][2] = max(words[i][2], words[i][1] + 0.04)
    return [[w, round(s, 3), round(e, 3)] for w, s, e in words], moved


def dump(cards):
    """The cards file as a person reads and edits it: short things on one line, a passage's words on one line."""
    def enc(v, ind):
        flat = json.dumps(v, ensure_ascii=False)
        words = isinstance(v, list) and v and isinstance(v[0], list)
        if not isinstance(v, (dict, list)) or words or len(flat) + ind <= 150 and not (isinstance(v, dict) and any(isinstance(x, (dict, list)) for x in v.values())):
            return flat
        pad = " " * (ind + 1)
        if isinstance(v, dict):
            return "{\n" + ",\n".join(f"{pad}{json.dumps(k, ensure_ascii=False)}: {enc(x, ind + 1)}" for k, x in v.items()) + "\n" + " " * ind + "}"
        return "[\n" + ",\n".join(pad + enc(x, ind + 1) for x in v) + "\n" + " " * ind + "]"
    return enc(cards, 0) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--all", action="store_true", help="every real voice of the timing file")
    ap.add_argument("--from", dest="src", help="words.json of an earlier run instead of the recogniser")
    ap.add_argument("--cards", default=str(CARDS))
    ap.add_argument("--timing", default=str(TIMING))
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    lines = {x["id"]: x for x in json.load(open(a.timing, encoding="utf8"))}
    ids = [i for i, x in lines.items() if x.get("real")] if a.all else [lid(i) for i in a.ids]
    if not ids:
        ap.error("name a line, or --all")
    texts = {i: lines[i]["text"] for i in ids}
    heard = {lid(k): v for k, v in json.load(open(a.src)).items()} if a.src else listen(ids, texts)
    p = Path(a.cards)
    cards = json.load(open(p, encoding="utf8")) if p.exists() else {"passages": {}}
    for i in ids:
        x, sr = recording(i)
        words, missed = align(texts[i], heard[i]["words"], len(x) / sr)
        words, moved = correct(words, loudness(x, sr), hiss(x, sr))
        c = cards["passages"].setdefault(i, {})
        for k, q in c.get("set", {}).items():                   # read by eye or ear: stronger than the tool
            n, w = k.split(" ", 1)
            if words[int(n)][0] != w:
                raise SystemExit(f"{i}: word {n} is {words[int(n)][0]!r}, not {w!r} (\"set\" in {p})")
            words[int(n)][1] = q
            words[int(n)][2] = max(words[int(n)][2], q + 0.04)
        c["words"] = words
        print(f"{i}: {len(words)} words, {len(x) / sr:.2f} s" + (f", NOT HEARD: {missed}" if missed else ""))
        for w, s, q in moved:
            print(f"   {w}: {s:.2f} -> {q:.2f}")
        print("  ", " ".join(f"{w}@{s:.2f}" for w, s, e in words))
    if not a.dry:
        p.write_text(dump(cards), encoding="utf8")
        print("wrote", p)


if __name__ == "__main__":
    main()
