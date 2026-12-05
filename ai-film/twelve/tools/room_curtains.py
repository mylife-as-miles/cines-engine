"""TWELVE: the room reference (E06) came back with dark plum check curtains at the two edges of the pane.

Red belongs to the boxes, and a place reference with plum cloth in it invites red curtains into the
clips (the stopped window still had them). This turns only the dark plum cloth to the dark grey-blue
of the window frame, keeping its folds and its check as light and shade. The lit wall beside it is
never touched: the cloth is picked by being dark as well as plum, inside two narrow strips whose
sides are feathered.

    python tools/room_curtains.py out/refs/E06_the-room_t2.png refs/E06_the-room.jpg
"""
import sys

import cv2
import numpy as np


def strips(width):
    """The two curtains, in the 3168-wide frame: x0, y0, x1, y1."""
    return [(235, 30, 306, 1200), (width - 372, 30, width - 300, 1200)]


def regrade(img):
    out = img.copy()
    for x0, y0, x1, y1 in strips(img.shape[1]):
        hsv = cv2.cvtColor(out[y0:y1, x0:x1], cv2.COLOR_BGR2HSV).astype(np.float32)
        h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        plum = (((h >= 118) | (h <= 6)) & (s > 60) & (v < 72)).astype(np.uint8)
        plum = cv2.morphologyEx(plum, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        m = cv2.GaussianBlur(cv2.dilate(plum, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 2.0)
        m *= (v < 80).astype(np.float32)                      # never the lit wall
        ramp = np.clip(np.minimum(np.arange(x1 - x0), np.arange(x1 - x0)[::-1]) / 10.0, 0, 1)
        m *= ramp[None, :].astype(np.float32)                 # no edge where a strip ends
        cool = hsv.copy()
        cool[..., 0] = 108
        cool[..., 1] = s * 0.42
        a = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
        b = cv2.cvtColor(np.clip(cool, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
        out[y0:y1, x0:x1] = np.clip(a * (1 - m[..., None]) + b * m[..., None] + 0.5, 0, 255).astype(np.uint8)
    return out


if __name__ == "__main__":
    src, dst = sys.argv[1:3]
    im = cv2.imread(src)
    out = regrade(im)
    cv2.imwrite(dst, out, [cv2.IMWRITE_JPEG_QUALITY, 95])
    d = np.abs(out.astype(int) - im.astype(int)).max(axis=2)
    print("changed: %.2f %% of the frame" % (100 * (d > 2).mean()))
