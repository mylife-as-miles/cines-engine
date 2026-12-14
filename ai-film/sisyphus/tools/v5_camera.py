"""Follow the rollback on the ink cels into the live impact.

Use follow(frame, n) last, with n in C1 time. Pull back and pan down
the hill on frames 544–624. The last stone at (344, 788), 460 px wide,
lands at (939, 436), 391 px wide, one frame before the live (925, 437).
The dry edge of the slope extends in drawing coordinates as it is revealed.
"""
import cv2
import numpy as np


def _slope(image, scale, dx, dy, t):
    # Extend the measured diagonal with a split nib and broken hairlines.
    # The short tip grows out of the shot before the main pan starts.
    left = 272 - 1200 * min(1., t * 3)
    for x0, x1, weight, bias, tilt in [
            (-896, 325, 4.9, 0., 0.),
            (-715, 240, 1.9, -6., .005),
            (-511, 47, 1.3, 7., -.008),
            (-540, -281, .75, -10., -.008),
            (-270, 128, .9, -8., -.008),
            (-184, -63, .75, 6., .009)]:
        start = max(left, x0)
        if start >= x1:
            continue
        x = np.arange(start, x1+2, 2.)
        y = (1112 - .274*x + bias + tilt*x + 1.7*np.sin(x*.019)
             + .57*np.sin(x*.041) + .25*np.sin(x*.155))
        width = weight * np.clip((x1-x)/205, 0, 1)**.5
        width *= np.clip((x-start)/135, 0, 1)**.55
        width *= 1 + .11*np.sin(.023*x) + .05*np.sin(.135*x)
        poly = np.vstack([np.column_stack((x, y-width)),
                          np.column_stack((x, y+width))[::-1]])
        pts = np.rint((scale*poly + [dx, dy])*16).astype(np.int32)
        cv2.fillPoly(image, [pts], (17,)*3, lineType=cv2.LINE_AA, shift=4)


def follow(frame, n):
    if n <= 544:
        return frame
    t = min(1., (n-544)/80.)
    scale = 1 - .15*t*t*(3-2*t)
    dx = 344*(1-scale) + 595*t*t*(1.55-.55*t)
    dy = 462*(1-scale) - 303.1*t**2.25
    matrix = np.array([[scale, 0, dx], [0, scale, dy]])
    out = cv2.warpAffine(frame, matrix, (1920, 1080),
                         flags=cv2.INTER_CUBIC, borderValue=(255,)*3)
    _slope(out, scale, dx, dy, t)
    return out
