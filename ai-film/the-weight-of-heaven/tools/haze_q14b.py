#!/usr/bin/env python3
"""Q14 shot 1 (the fleet comes down), take 1: low haze drifting through the armies' ranks.

In the take the armies stand almost still. An edit cannot make men move; what it can do is
put moving air among them. This lays thin veils of ground haze over the ranks, drifting
left to right with the wind the clouds already show, coloured by the light that is already
on the plain at each place (warm on the left where the low sun is, grey on the right).
It is a separate version, made from the version with the small ships painted out, so the
author can take the one without it.

What it does not touch: the sky, the ships, the Weir above its foot, the cobbles in front
of the first rank, and the two stacks of basalt nearest the camera.

Usage:  python tools/haze_q14b.py
Out:    out/edits/Q14B_t1_clear_haze.mp4 (the take's size, speed and sound), copy in out/review/
"""
import shutil
import subprocess
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "out/edits/Q14B_t1_clear.mp4"
OUT = ROOT / "out/edits/Q14B_t1_clear_haze.mp4"
REVIEW = ROOT / "out/review"
W, H, FPS = 2206, 946, 25

TOP, FULL0, FULL1, BOTTOM = 632, 672, 722, 800      # rows: nothing above TOP or below BOTTOM
LEFT0, LEFT1, RIGHT1, RIGHT0 = 170, 330, 1700, 1860  # columns: nothing over the near basalt
PEAK = 0.30                                         # most a veil covers
FAR_SPEED, NEAR_SPEED = 13.0, 29.0                  # px per second, left to right
LIGHT_ROWS = (596, 640)                             # the light on the plain is read here


def read_frames(path):
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def cloud_noise(rs, w, h, cells):
    """Soft noise 0..1, stretched along the ground as haze lies."""
    out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0.0
    for cw, ch in cells:
        g = rs.rand(h // ch + 3, w // cw + 3).astype(np.float32)
        out += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); tot += amp; amp *= 0.5
    out /= tot
    lo, hi = np.percentile(out, [2, 98])
    return np.clip((out - lo) / (hi - lo), 0, 1)


def ramp(v, a, b):
    t = np.clip((v - a) / float(b - a), 0, 1)
    return t * t * (3 - 2 * t)


def main():
    F = read_frames(SRC); n = len(F)
    band_h = BOTTOM - TOP
    ys = np.arange(TOP, BOTTOM, dtype=np.float32)[:, None]
    xs = np.arange(W, dtype=np.float32)[None, :]
    env = ramp(ys, TOP, FULL0) * (1 - ramp(ys, FULL1, BOTTOM)) * ramp(xs, LEFT0, LEFT1) * (1 - ramp(xs, RIGHT1, RIGHT0))
    rs = np.random.RandomState(1414)
    travel = int(NEAR_SPEED * n / FPS) + 8
    far = cloud_noise(rs, W + travel, band_h, [(520, 70), (260, 40), (130, 22), (64, 12)])
    near = cloud_noise(rs, W + travel, band_h, [(380, 46), (190, 26), (96, 14), (48, 8)])
    out = np.empty_like(F)
    for i in range(n):
        f = F[i].astype(np.float32)
        # the light already on the plain, per column: haze can only be the colour of what lights it
        light = cv2.GaussianBlur(f[LIGHT_ROWS[0]:LIGHT_ROWS[1]].mean(axis=0)[None], (0, 0), sigmaX=70, sigmaY=0.01)
        light = np.clip(light * 1.12 + 6, 0, 255)                     # (1, W, 3)
        t = i / FPS

        def slide(noise, speed):
            off = travel - speed * t                                  # moving right = reading further left
            M = np.float32([[1, 0, -off], [0, 1, 0]])
            return cv2.warpAffine(noise, M, (W, band_h), flags=cv2.INTER_LINEAR)
        veil = ramp(slide(far, FAR_SPEED) * 0.55 + slide(near, NEAR_SPEED) * 0.45, 0.42, 0.78)
        a = (PEAK * env * veil)[..., None]
        band = f[TOP:BOTTOM]
        o = F[i].copy()
        o[TOP:BOTTOM] = np.clip(band * (1 - a) + light * a + 0.5, 0, 255).astype(np.uint8)
        out[i] = o

    tmp = OUT.with_suffix(".v.mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "slow",
                            "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    enc.stdin.write(out.tobytes()); enc.stdin.close(); enc.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-i", str(SRC), "-map", "0:v", "-map", "1:a",
                    "-c", "copy", "-shortest", str(OUT)], check=True)
    tmp.unlink()
    shutil.copy(OUT, REVIEW / OUT.name)
    d = np.abs(out.astype(np.int16) - F.astype(np.int16)).max(axis=3)
    rows = np.where(d.max(axis=(0, 2)) > 0)[0]; cols = np.where(d.max(axis=(0, 1)) > 0)[0]
    print("pixels changed lie in x %d-%d, y %d-%d; largest change %d levels" % (cols.min(), cols.max(), rows.min(), rows.max(), d.max()))
    move = lambda V: float(np.mean([np.abs(V[k][TOP:BOTTOM, LEFT1:RIGHT1].astype(np.int16) - V[k - 1][TOP:BOTTOM, LEFT1:RIGHT1].astype(np.int16)).mean() for k in range(1, n)]))
    print("frame-to-frame change in the ranks: %.2f levels before, %.2f after" % (move(F), move(out)))
    print("wrote", OUT.relative_to(ROOT), "(%d frames)" % n)


if __name__ == "__main__":
    main()
