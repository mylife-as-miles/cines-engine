"""The light a television throws on a wall: how bright and what colour, 24 times a second, measured from a film of our own.

The idea is gokayfem/video-light-transfer's (MIT, (c) 2026 Goekay Aydogan): one film's light lights another. We keep only its first step,
the measured light; the lamp it drives is our own in Blender, so nothing has to be guessed from a picture.
  python scenes/tv_light.py film.mp4 out.json [start s] [seconds]     -> {"fps": 24, "rgb": [[r, g, b], ...]}, mean brightness 1
Multiply the television's own light layer with rgb[frame]. Cuts stay hard, as on a real set; no frame under .35 or over 1.9 of the mean.
"""
import json
import subprocess
import sys

import numpy as np

film, out = sys.argv[1:3]; start, secs = (sys.argv[3:5] + ["0", "24"][len(sys.argv) - 3:])[:2]
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", start, "-t", secs, "-i", film, "-vf", "fps=24,scale=32:18:flags=area,format=rgb24", "-f", "rawvideo", "-"],
                     check=True, capture_output=True).stdout
f = (np.frombuffer(raw, np.uint8).reshape(-1, 18 * 32, 3) / 255.) ** 2.2; c = f.mean(1)
y = c @ [.2126, .7152, .0722]; k = np.clip(y / y.mean(), .35, 1.9); hue = c / np.maximum(y, 1e-4)[:, None]; hue = .45 * hue + .55   # a room greys the colour
rgb = hue * (k / k.mean())[:, None]
json.dump(dict(fps=24, rgb=np.round(rgb, 3).tolist()), open(out, "w")); print(len(rgb), "frames, brightness", k.min().round(2), "to", k.max().round(2), "| cuts", int((np.abs(np.diff(k)) > .25).sum()))
