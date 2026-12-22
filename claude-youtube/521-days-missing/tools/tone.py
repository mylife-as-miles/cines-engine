"""tone.py: one light for a finished picture, made in the edit the way a colourist does it.

A shot's entry in design/edit/tones.json (key: the shot's id) darkens the whole frame and leaves one or more soft pools of
light. It works on the light itself (linear), after the camera and before the film grade, on pictures and on finished clips.

  "ev"     stops over the whole frame (-0.6 is a little darker)
  "out"    stops outside the pools, on top of "ev"
  "pools"  [{"xy": [x, y], "r": [rx, ry], "soft": 0.7, "ev": 0, "to": {"xy", "r"}}]   place and half size in shares of the
           frame's width and height; "soft" is the share of the radius that fades; "to": where it has moved by the shot's end
  "sat"    colour left (1 = all); "keep": colour left where the picture has the signal's deep orange (default: like "sat")
  "sig"    stops on the signal alone (a screen that glows too evenly: -1)
  "tint"   [r, g, b] over everything but the signal
  "gamma"  over 1 pulls the middle down and leaves the lights; "floor": what stays of the deepest shade (0 to 0.02)
  "steady" 0 to 1: how much of a clip's flicker (day and night racing by) is taken out, measured on the clip first
  "fade"   [t0, t1, ev]: the light goes down (or up) by ev stops between two times of the shot

Try one:  $S/gfxenv/bin/python tools/tone.py try PICTURE[.png|.mp4@seconds] '{"ev": -0.5, ...}' OUT.jpg
"""
import json, os, subprocess, sys
from pathlib import Path

import numpy as np
from numba import njit, prange

ROOT = Path(__file__).resolve().parents[1]
_LIN = np.float32([(x / 255) ** 2.2 for x in range(256)])
_OUT = (np.linspace(0, 1, 8193) ** (1 / 2.2) * 255).astype(np.float32)


@njit(parallel=True, fastmath=True, cache=True)
def _pass(img, lin, out, gain, sat, keep, sig, tr, tg, tb, gam, floor, dither, res):
    h, w = img.shape[:2]
    for y in prange(h):
        for x in range(w):
            r, g, b = lin[img[y, x, 0]], lin[img[y, x, 1]], lin[img[y, x, 2]]
            k = gain[y, x]
            mx, mn = max(r, max(g, b)), min(r, min(g, b))
            m = 0.0                                          # how much this is the signal: red over green over blue, deep
            if mx > 1e-5 and r >= g >= b:
                d = (mx - mn) / mx
                hue = (g - b) / (mx - mn + 1e-6)             # 0 red, 1 yellow (linear light): the signal sits near 0.28
                a = min(1.0, max(0.0, (d - 0.72) / 0.2))
                c = min(1.0, max(0.0, (0.62 - hue) / 0.22)) * min(1.0, max(0.0, (hue - 0.03) / 0.08))
                m = a * c
            lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
            s = sat + (keep - sat) * m
            r, g, b = lum + (r - lum) * s, lum + (g - lum) * s, lum + (b - lum) * s
            q = 1.0 - m
            k *= 1.0 + (sig - 1.0) * m
            r *= k * (1 + (tr - 1) * q); g *= k * (1 + (tg - 1) * q); b *= k * (1 + (tb - 1) * q)
            if gam != 1.0:
                l2 = max(1e-6, 0.2126 * r + 0.7152 * g + 0.0722 * b)
                f = l2 ** (gam - 1.0)
                r *= f; g *= f; b *= f
            r = r * (1 - floor) + floor * 0.8; g = g * (1 - floor) + floor * 0.9; b = b * (1 - floor) + floor * 1.2
            n = dither[(y * 131 + x * 17) & 65535]
            res[y, x, 0] = min(255.0, out[int(min(1.0, max(0.0, r)) * 8192)] + n)
            res[y, x, 1] = min(255.0, out[int(min(1.0, max(0.0, g)) * 8192)] + n)
            res[y, x, 2] = min(255.0, out[int(min(1.0, max(0.0, b)) * 8192)] + n)


def _gain(tone, u, w, h):
    """The light over the frame at the share u of the shot, on a small map (it is soft everywhere)."""
    import cv2
    sw, sh = 240, 135
    yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32)
    xx, yy = (xx + 0.5) / sw, (yy + 0.5) / sh
    ev = np.full((sh, sw), float(tone.get("out", 0.0)), np.float32)
    for p in tone.get("pools", []):
        q = p.get("to", {})
        mid = [a + (b - a) * u for a, b in zip(p["xy"], q.get("xy", p["xy"]))]
        rad = [a + (b - a) * u for a, b in zip(p["r"], q.get("r", p["r"]))]
        d = np.sqrt(((xx - mid[0]) / rad[0]) ** 2 + ((yy - mid[1]) / rad[1]) ** 2)
        soft = float(p.get("soft", 0.8))
        k = np.clip((1 + soft * 0.5 - d) / max(1e-3, soft), 0, 1)
        k = k * k * (3 - 2 * k)
        ev = ev + (float(p.get("ev", 0.0)) - ev) * k
    ev = ev + float(tone.get("ev", 0.0))
    return cv2.resize(np.exp2(ev), (w, h), interpolation=cv2.INTER_LINEAR)


_DITHER = (np.random.RandomState(5).rand(65536) - 0.5 + 0.5).astype(np.float32)


def apply(img, tone, u=0.0, t=0.0, cache=None):
    h, w = img.shape[:2]
    moves = any("to" in p for p in tone.get("pools", []))
    if cache is None or moves or "gain" not in cache:
        g = _gain(tone, u, w, h)
        if cache is not None:
            cache["gain"] = g
    else:
        g = cache["gain"]
    if "fade" in tone:
        a, b, ev = tone["fade"]
        k = min(1.0, max(0.0, (t - a) / max(1e-6, b - a)))
        g = g * np.float32(2.0 ** (ev * k * k * (3 - 2 * k)))
    res = np.empty((h, w, 3), np.uint8)
    sat = float(tone.get("sat", 1.0))
    tint = tone.get("tint", [1, 1, 1])
    _pass(img, _LIN, _OUT, g, sat, float(tone.get("keep", sat)), 2.0 ** float(tone.get("sig", 0.0)), float(tint[0]), float(tint[1]), float(tint[2]), float(tone.get("gamma", 1.0)),
          float(tone.get("floor", 0.0)), _DITHER, res)
    return res


def steady(clip, start, n, share, fps=24):
    """Stops per frame that bring a clip's jumping light back towards its own slow trend."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start:.4f}", "-i", str(clip), "-frames:v", str(n), "-vf", "scale=96:54:flags=area,format=gray", "-f", "rawvideo", "-"],
                       capture_output=True).stdout
    a = np.frombuffer(r, np.uint8).reshape(-1, 54 * 96)
    ev = np.log2(np.mean((a / 255.0) ** 2.2, 1) + 1e-4)
    x = np.arange(-30, 31); k = np.exp(-0.5 * (x / 11.0) ** 2); k /= k.sum()
    trend = np.convolve(np.pad(ev, 30, mode="edge"), k, "valid")
    return (trend - ev) * share


def frames(tone, n, gen, w, h, fps=24, clip=None, start=0.0):
    cache = {}
    base = float(tone.get("ev", 0.0))
    calm = steady(clip, start, n, float(tone["steady"]), fps) if tone.get("steady") and clip else None
    for i, raw in enumerate(gen):
        if calm is not None:
            cache.pop("gain", None)
            tone = {**tone, "ev": base + float(calm[min(i, len(calm) - 1)])}
        yield apply(np.frombuffer(raw, np.uint8).reshape(h, w, 3), tone, i / max(1, n - 1), i / fps, cache).tobytes()


def table():
    f = ROOT / "design/edit/tones.json"
    return json.load(open(f)) if f.exists() else {}


def picture(name):
    """A picture or one moment of a clip as RGB, 1920 wide."""
    import cv2
    f, _, t = str(name).partition("@")
    if t or f.endswith(".mp4"):
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", t or "0", "-i", f, "-frames:v", "1", "-vf", "scale=1920:1080:in_color_matrix=bt709,format=rgb24", "-f", "rawvideo", "-"],
                           capture_output=True).stdout
        return np.frombuffer(r, np.uint8).reshape(1080, 1920, 3), True
    a = cv2.cvtColor(cv2.imread(f, cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)
    return (a if a.shape[1] == 1920 else cv2.resize(a, (1920, 1080), interpolation=cv2.INTER_AREA)), False


def graded(img):
    """The film grade of a picture (scenes/shoot.py GRADE), as the edit lays it over every plate."""
    import re
    src = (ROOT / "scenes/shoot.py").read_text()
    m = re.search(r'^GRADE = \((.*?)\)\s*(?:#.*)?$', src, re.S | re.M)
    vf = "".join(re.findall(r'"([^"]*)"', m.group(1)))
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-i", "-", "-vf", vf + ",format=rgb24", "-f", "rawvideo", "-"],
                       input=img.tobytes(), capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(1080, 1920, 3)


if __name__ == "__main__":
    import cv2
    if sys.argv[1] == "try":
        img, clip = picture(sys.argv[2])
        res = apply(img, json.loads(sys.argv[3]))
        cv2.imwrite(sys.argv[4], cv2.cvtColor(res if clip else graded(res), cv2.COLOR_RGB2BGR), [1, 92])
