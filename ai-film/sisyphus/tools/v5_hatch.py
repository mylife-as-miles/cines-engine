"""SISYPHUS v5. Tapered pen strokes for the boulder's lower-right shadow.

Call hatch(frame, n, circle) on each 1920x1080 BGR drawing from C1. The caller
pins the stone track over the long hold. Draw one plate at 3x, using that same
plate throughout so no new noise appears during a hold. The dark side faces
the slope. Keep the marks within 88% of the stone radius, clear of the rim.
Bring them in over the colour drain and lift the pen as the rock breaks free.
"""
from functools import lru_cache

import cv2
import numpy as np


@lru_cache(maxsize=1)
def _plate():
    rng = np.random.default_rng(511)
    r = 960
    plate = np.zeros((2*r, 2*r), np.uint8)
    # Local u points along the light, v runs across it. The long strokes
    # bend with the mass, breaking into smaller groups near their ends.
    def stroke(depth, start, stop, width, strength, cross=False):
        t = np.linspace(0., 1., 96)
        v = start + (stop - start) * t
        pressure = np.sin(np.pi*t)**0.55 * (1.2 - .4*t)
        pressure *= np.interp(t, np.linspace(0., 1., 10), rng.uniform(.64, 1.21, 10))
        w = width * pressure / 640.
        sway = np.interp(t, np.linspace(0., 1., 15), rng.normal(0., .00175, 15))
        u = depth + rng.uniform(-.037, .037)*(t - .5) + sway
        u = np.r_[u + w, (u - w)[::-1]]
        v = np.r_[v, v[::-1]]
        if cross:
            u, v = v, u + .4*(v - .7)
        u = u - (.185 + .31*u)*v*v
        xy = np.array([.68*u - .733*v, .733*u + .68*v]).T
        points = np.rint((xy+1)*r).astype(np.int32)
        cv2.fillPoly(plate, [points], int(strength), lineType=cv2.LINE_AA)

    # Leave space between packets of strokes. The weight builds toward the foot.
    depths = (.32, .365, .393, .458, .495, .522, .545,
              .603, .63, .659, .681, .708, .731, .755, .794, .822, .847)
    for i, u in enumerate(depths):
        length = min(.83, 1.35*np.sqrt(.865-u))
        width = (.78 + u*2.1) * rng.uniform(.86, 1.24)
        density = 130 + 138*u
        p = -length * rng.uniform(.46, .98)
        while p < length - .11:
            end = min(length - rng.uniform(0.,.07), p + rng.uniform(.16, .46))
            stroke(u, p, end, width, density)
            p = end + rng.uniform(.016, .14)
    for v in (-.42, -.39, -.31, -.28, -.245, -.195, -.12, -.083, -.054,
              .015, .047, .088, .12, .16, .22, .25, .29, .33, .395, .43):
        stroke(v, rng.uniform(.535, .72), rng.uniform(.79, .85),
               rng.uniform(1.15, 1.8), 193, True)
    cv2.circle(plate, (r, r), round(r*.94), 0, round(r*.12))
    return plate


def hatch(frame, n, circle):
    """Return a BGR drawing with ink anchored to (cx, cy, radius) in pixels."""
    def ease(t):
        t = min(1., max(0., t))
        return t*t*(3.-2.*t)

    amount = ease((n - 234)/16.) * ease((564 - n)/32.)
    if amount <= 0 or circle is None:
        return frame
    cx, cy, radius = (int(round(v)) for v in circle)
    if radius <= 0:
        return frame
    h, w = frame.shape[:2]
    left, top = cx - radius, cy - radius
    x0, y0 = max(0, left), max(0, top)
    x1, y1 = min(w, cx + radius), min(h, cy + radius)
    if x0 >= x1 or y0 >= y1:
        return frame
    size = 2 * radius
    plate = cv2.resize(_plate(), (size, size), interpolation=cv2.INTER_AREA)
    mask = plate[y0-top:y1-top, x0-left:x1-left]
    out = frame.copy()
    region = out[y0:y1, x0:x1]
    ink = cv2.convertScaleAbs(mask, alpha=-amount * 238/255, beta=255)
    cv2.min(region, cv2.cvtColor(ink, cv2.COLOR_GRAY2BGR), dst=region)
    return out
