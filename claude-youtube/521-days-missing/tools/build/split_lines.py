"""Two narrator lines play in pieces (another voice or a picture comes between their sentences). Each was recorded whole and cut in
its own silent pause; no word changes. Run after vo_kokoro.py:  <gfx python> tools/build/split_lines.py [TAKES_DIR]

    03_01 -> 03_01a, 03_01t          06_05 -> 06_05 (first sentence), 06_05t1, 06_05w      (the whole takes are kept as *_full.wav)"""
import shutil, sys, wave
from pathlib import Path
import numpy as np

SR = 24000
D = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "audio/vo/scratch/v2")
SPLITS = {"03_01": (["03_01a", "03_01t"], [6.15]),                 # pieces, and about where each pause is, seconds
          "06_05": (["06_05", "06_05t1", "06_05w"], [2.26, 5.96])}


def quietest(x, at, reach=0.35):
    """the middle of the quietest 80 ms within `reach` seconds of `at`, as a sample index"""
    hop, n = SR // 100, 8
    lo, hi = max(0, int((at - reach) * 100)), min(len(x) // hop - n, int((at + reach) * 100))
    e = [np.mean(x[i * hop:(i + n) * hop] ** 2) for i in range(lo, hi)]
    return (lo + int(np.argmin(e)) + n // 2) * hop


def trim(a):
    """vo_kokoro.py's own rule: 20 ms before and 80 ms after the sound above peak -48 dB, 10 ms edges"""
    i = np.where(np.abs(a) > np.abs(a).max() * 10 ** (-48 / 20))[0]
    o = a[max(0, i[0] - int(.02 * SR)):min(len(a), i[-1] + int(.08 * SR))].copy()
    f = int(.01 * SR)
    o[:f] *= np.linspace(0, 1, f)
    o[-f:] *= np.linspace(1, 0, f)
    return o


for name, (pieces, pauses) in SPLITS.items():
    full = D / f"{name}_full.wav"
    if not full.exists():
        shutil.copy2(D / f"{name}.wav", full)
    with wave.open(str(full)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64)
    cuts = [0] + [quietest(x, t) for t in pauses] + [len(x)]
    for piece, a, b in zip(pieces, cuts, cuts[1:]):
        o = np.round(trim(x[a:b])).astype(np.int16)
        with wave.open(str(D / f"{piece}.wav"), "wb") as s:
            s.setparams((1, 2, SR, 0, "NONE", "not compressed"))
            s.writeframes(o.tobytes())
        print(f"{piece}: {len(o) / SR:.3f} s (cut {a / SR:.3f} to {b / SR:.3f} of {name})")
