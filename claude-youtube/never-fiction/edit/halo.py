"""The film's light: lamps, lit windows and flames spread a little, the way they do in a lens and on film, and warm colours stay warm.

Our own numpy version of two ideas in gokayfem/imprint-chroma (MIT, (c) 2026 Goekay Aydogan): light sources found and blurred in
linear light at three widths, and a warm rim round the brightest edges. Never used on real photographs or real footage.
  halo(frame)            uint8 RGB in, uint8 RGB out, about the same brightness away from the lamps
  python edit/halo.py picture.png out.png [glow] [rim]
"""
import sys

import cv2
import numpy as np

GLOW, RIM = .9, .06
HOT = (.34, .95)                                                         # where a surface starts to count as a light, and where it fully does
WARM = np.float32([1.0, .84, .70])
Y = np.float32([.2126, .7152, .0722])
DE = (np.arange(256, dtype=np.float32) / 255) ** 2.25                    # display -> linear light


def halo(rgb, glow=GLOW, rim=RIM):
    h, w = rgb.shape[:2]; q = 4; small = cv2.resize(rgb, (w // q, h // q), interpolation=cv2.INTER_AREA)
    u = w / 1920 / q; s = small.astype(np.float32) / 255; lin = DE[small]
    k = np.clip((s.max(2) - HOT[0]) / (HOT[1] - HOT[0]), 0, 1); k = (k * k * (3 - 2 * k)) ** 2
    src = lin * k[..., None]; g = sum(a * cv2.GaussianBlur(src, (0, 0), d * u) for a, d in ((.27, 5), (.44, 22), (.29, 70)))
    add = WARM * np.maximum(g - .61 * lin, 0) * glow
    edge = np.maximum(cv2.GaussianBlur(k, (0, 0), 5 * u) - np.clip((s @ Y - .34) / .45, 0, 1), 0)
    add += np.float32([1, .16, .04]) * rim * edge[..., None]
    out = DE[rgb] + cv2.resize(add, (w, h), interpolation=cv2.INTER_LINEAR)
    return (np.clip(out, 0, 1) ** (1 / 2.25) * 255 + .5).astype(np.uint8)


if __name__ == "__main__":
    im = cv2.cvtColor(cv2.imread(sys.argv[1]), cv2.COLOR_BGR2RGB)
    cv2.imwrite(sys.argv[2], cv2.cvtColor(halo(im, *(float(v) for v in sys.argv[3:5])), cv2.COLOR_RGB2BGR))
