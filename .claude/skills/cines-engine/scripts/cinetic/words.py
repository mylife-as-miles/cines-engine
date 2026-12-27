"""Time every spoken word of a voice-over, so type can land on the voice. Local and free (faster-whisper on the CPU).

    cinetic words take.wav words.json
    cinetic words take.wav words.json --script "Your mum has just discovered WhatsApp."
    cinetic words take.wav words.json --script design/script.txt --model base.en

Writes the studio's words format, {"source", "words": [{"w", "t0", "t1"}]}, in seconds of the take. With --script the words are
spelled as approved (Whisper writes "mom" for "mum") while the times stay Whisper's; every place where the two differ is printed.
A word that follows a real pause starts where the sound does: Whisper is up to 0.15 s out there.
"""
import argparse, difflib, json, os, re, subprocess as sp
import numpy as np

RATE = 16000


def norm(w):
    return re.sub(r"[^\w]", "", w.casefold())


def onsets(x, pause=.25):
    """Seconds where sound starts after at least `pause` of quiet."""
    h = RATE // 100
    level = np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1))
    loud = level > .06 * level.max()
    n = round(pause * 100)
    return [i / 100 for i in range(len(loud)) if loud[i] and not loud[max(0, i - n):i].any()]


def spell(words, script):
    """Put the approved words on the heard times."""
    want, heard = script.split(), [norm(w["w"]) for w in words]
    out = []
    for op, a, b, c, d in difflib.SequenceMatcher(None, heard, [norm(w) for w in want], autojunk=False).get_opcodes():
        if op == "equal" or op == "replace" and b - a == d - c:
            out += [{**w, "w": s} for w, s in zip(words[a:b], want[c:d])]
        elif d > c:
            t0 = words[a]["t0"] if b > a else (out[-1]["t1"] if out else 0.)
            t1 = words[b - 1]["t1"] if b > a else (words[a]["t0"] if a < len(words) else t0 + .3 * (d - c))
            step = (t1 - t0) / (d - c)
            out += [{"w": s, "t0": round(t0 + i * step, 2), "t1": round(t0 + (i + 1) * step, 2)} for i, s in enumerate(want[c:d])]
        if op != "equal":
            print(f"  heard {' '.join(w['w'] for w in words[a:b])!r} where the script says {' '.join(want[c:d])!r}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio"); ap.add_argument("out"); ap.add_argument("--script")
    ap.add_argument("--model", default="small.en", help="base.en is faster; small (no .en) for other languages")
    ap.add_argument("--language", default="en")
    a = ap.parse_args()
    # ffmpeg decodes, not faster-whisper's own reader: that one breaks with recent PyAV releases.
    x = np.frombuffer(sp.check_output(["ffmpeg", "-v", "error", "-i", a.audio, "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"]), "<f4")
    from faster_whisper import WhisperModel
    model = WhisperModel(a.model, device="cpu", compute_type="int8", cpu_threads=min(4, os.cpu_count() or 1))
    segments, _ = model.transcribe(x, word_timestamps=True, language=a.language)
    words = [{"w": w.word.strip(), "t0": round(float(w.start), 2), "t1": round(float(w.end), 2)} for s in segments for w in s.words]
    for t in onsets(x):
        near = min(words, key=lambda w: abs(w["t0"] - t), default=None)
        if near and abs(near["t0"] - t) <= .2 and t < near["t1"]:
            near["t0"] = round(t, 2)
    if a.script:
        text = open(a.script, encoding="utf8").read() if os.path.isfile(a.script) else a.script
        words = spell(words, text)
    with open(a.out, "w", encoding="utf8") as f:
        json.dump({"source": os.path.basename(a.audio), "words": words}, f, ensure_ascii=False, indent=0)
    print(f"{len(words)} words over {len(x) / RATE:.2f} s -> {a.out}")


if __name__ == "__main__":
    main()
