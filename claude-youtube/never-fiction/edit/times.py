#!/usr/bin/env python3
"""When things happen in a part of the film, to judge rhythm and sound: every cut, what happens inside a shot, the first and last sound of every
spoken line (measured on the recording, not its file's length), the effects, and where the music comes in.

    <gfx python> edit/times.py [--from 0.01 --to 0.07]        seconds from the first picture of the part, and the frame
"""
import argparse
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402

P = lambda *a: os.path.join(ROOT, *a)


def level(f, start=0.0, seconds=None, step=.02):
    """The level of a sound every 20 ms, dBFS."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start:.4f}", *(["-t", f"{seconds:.4f}"] if seconds else []), "-i", f, "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(r, np.float32); n = int(48000 * step); m = len(x) // n
    return 20 * np.log10(np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(1)) + 1e-9)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("--from", dest="a"); a.add_argument("--to", dest="b"); a = a.parse_args()
    import film
    import mix
    cut = json.load(open(os.path.join(HERE, "cut.json"), encoding="utf8")); fps = cut["fps"]; take = film.shots_of(cut, a.a, a.b, None); shots = [cut["shots"][k] for k in take]
    t0, t1 = shots[0]["start"] / fps, shots[-1]["end"] / fps; lines = []
    put = lambda t, what: lines.append((t - t0, what))
    for s in shots:
        put(s["start"] / fps, f"CUT    {s['id']}  {s['place']}/{s['cam']}, {s['frames']} frames, {s['frames'] / fps:.2f} s")
        for m, x in (s.get("marks") or {}).items(): put(s["start"] / fps + x, f"       in the picture: {m}")
    for r in cut["rows"]:
        if r.get("voice") != "take" or not t0 - .01 <= r["t"] < t1 - .02: continue
        v = level(P(r["file"])); on = np.nonzero(v > v.max() - 32)[0]
        put(r["t"] + on[0] * .02, f"voice  {r['id']} begins: {' '.join(r['say'].split()[:4])} ..."); put(r["t"] + (on[-1] + 1) * .02, f"voice  {r['id']} ends:   ... {' '.join(r['say'].split()[-3:])}")
    d = mix.folder(cut); book = json.load(open(os.path.join(d, "stems.json"), encoding="utf8"))
    for e in book["effects"]:
        if t0 <= e["at"] < t1: put(e["at"], f"sound  {e['sound']} ({e['shot']})")
    m = np.maximum(level(os.path.join(d, "music.wav"), t0, t1 - t0), level(os.path.join(d, "tune.wav"), t0, t1 - t0))
    for db, say in ((-70, "music  can be measured (-70 dB)"), (-50, "music  can just be heard (-50 dB)"), (-35, "music  is clearly there (-35 dB)")):
        k = np.nonzero(m > db)[0]
        if len(k): put(t0 + k[0] * .02, say)
    for t, what in sorted(lines, key=lambda q: q[0]): print(f"{int(t // 60)}:{t % 60:05.2f}  {round(t * fps):5d}  {what}")
    print(f"{int((t1 - t0) // 60)}:{(t1 - t0) % 60:05.2f}  {round((t1 - t0) * fps):5d}  end of the part; sound from {os.path.relpath(d, ROOT)}")


if __name__ == "__main__":
    main()
