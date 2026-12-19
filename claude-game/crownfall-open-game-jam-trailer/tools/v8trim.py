#!/usr/bin/env python3
"""The two-minute cut (v8) of the browser trailer, made from the finished v7.

v7 runs 125.667 s (3016 frames at 24 fps). v8 runs exactly 120.0 s (2880 frames). Only the wordless gameplay
montage changes: the eclipse wyvern shot goes, because the next shot is the wyvern again over the board, and the
montage's other shots give up a few frames each. The "Desktop and Mobile" shot and every narrated part stay whole.
Subtitles and the end card are already in v7's picture, so they move with it.

The music loses the same 5.667 s from the quiet held passage before the narration returns (85.60 s to 91.27 s
on v7's clock, chosen where level and tone match best), joined by an equal-power crossfade.

Usage: python3 tools/v8trim.py [v7.mp4] [out.mp4]
"""
import os
import subprocess
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "out/v7/crownfall-trailer-browser-v7.mp4")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "out/v8/crownfall-trailer-browser-v8-2min.mp4")
FPS, SR = 24, 48000

# v7 frame ranges removed, inclusive. Montage shots on v7's clock: wyvern 1912-1959, dragon 1960-2007,
# sorcerer 2008-2037, army 2038-2073, phone 2074-2137 (kept whole), lava 2138-2207, gold promotion 2208-2271,
# knight bash 2272-2303; the library follows at 2304.
CUTS = [
    (1912, 1959),  # eclipse wyvern: the wyvern again, next shot
    (2004, 2007),  # dragon tail
    (2028, 2037),  # sorcerer tail
    (2066, 2073),  # army tail
    (2174, 2207),  # half the lava's static hold
    (2208, 2229),  # gold promotion: the wait before the change
    (2272, 2281),  # knight bash: its dark opening
]
REMOVED = sum(b - a + 1 for a, b in CUTS)
assert REMOVED == 136, REMOVED

AUDIO_CUT = 85.60          # seconds on v7's clock
AUDIO_LEN = REMOVED / FPS  # 5.6667 s
XFADE = 0.6                # equal-power crossfade across the join


def splice_audio(wav_out):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    a, b, h = int(AUDIO_CUT * SR), int((AUDIO_CUT + AUDIO_LEN) * SR), int(XFADE * SR / 2)
    t = np.linspace(0, np.pi / 2, 2 * h)[:, None]
    blend = x[a - h:a + h] * np.cos(t) + x[b - h:b + h] * np.sin(t)
    y = np.concatenate([x[:a - h], blend, x[b + h:]])
    y = y[: int(round((len(x) / SR - AUDIO_LEN) * SR))]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-", wav_out],
                   input=y.tobytes(), check=True)
    return len(y) / SR


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wav = os.path.splitext(OUT)[0] + "-audio.wav"
    dur = splice_audio(wav)
    drop = "+".join(f"between(n,{a},{b})" for a, b in CUTS)
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-i", SRC, "-i", wav,
        "-filter_complex", f"[0:v]select='not({drop})',setpts=N/{FPS}/TB[v]",
        "-map", "[v]", "-map", "1:a", "-r", str(FPS),
        "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-threads", "3",
        "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-t", f"{dur:.4f}", OUT,
    ], check=True)
    os.remove(wav)
    print(OUT)


if __name__ == "__main__":
    main()
