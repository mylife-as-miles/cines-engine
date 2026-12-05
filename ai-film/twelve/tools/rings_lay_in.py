"""TWELVE: lay the fifth ring of the generated five-rings still into the untouched four-rings still.

The five-rings picture is an edit of the four-rings picture, but the image model redrew the whole
frame a little (the scratches on the fourth ring, the tone of the velvet). Clip L opens on the one
and ends on the other, so everything but the fifth ring should be the same pixels. This cuts the
ring (and the bead of water on it) out of the generated picture, matches its velvet to the
four-rings picture's velvet, and lays it in with a soft edge. The generated picture is kept.

    python tools/rings_lay_in.py out/refs/S5_four-rings_t1.png out/refs/S6_five-rings_t1.png out/refs/S6_five-rings_laid-in.png
"""
import sys

import cv2
import numpy as np

# The fifth slot and a margin of velvet round it, in the 6336 x 2688 frame.
SLOT = (4020, 880, 4720, 1880)  # x0, y0, x1, y1


def ring_mask(a, b):
    """Where the generated picture differs strongly from the four-rings one inside the slot:
    the ring itself. Closed, filled, grown a little and feathered."""
    d = np.abs(a.astype(np.int16) - b.astype(np.int16)).max(axis=2).astype(np.uint8)
    d = cv2.GaussianBlur(d, (0, 0), 3)
    m = (d > 22).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
    # Keep the largest piece and fill its holes.
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m, 8)
    if n < 2:
        raise SystemExit("no ring found in the slot")
    big = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    m = (lab == big).astype(np.uint8) * 255
    cnt, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    m = np.zeros_like(m)
    cv2.drawContours(m, cnt, -1, 255, -1)
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
    return cv2.GaussianBlur(m, (0, 0), 7).astype(np.float32) / 255.0


def main(four, five, out):
    A = cv2.imread(four, cv2.IMREAD_COLOR)
    B = cv2.imread(five, cv2.IMREAD_COLOR)
    assert A.shape == B.shape, (A.shape, B.shape)
    x0, y0, x1, y1 = SLOT
    a = A[y0:y1, x0:x1].astype(np.float32)
    b = B[y0:y1, x0:x1].astype(np.float32)
    m = ring_mask(a, b)
    # Match the generated patch's velvet to the four-rings velvet: the median difference of the
    # pixels well outside the ring, per channel.
    out_ring = m < 0.02
    shift = np.median((a - b)[out_ring], axis=0)
    b2 = np.clip(b + shift, 0, 255)
    res = a * (1 - m[..., None]) + b2 * m[..., None]
    C = A.copy()
    C[y0:y1, x0:x1] = np.clip(res + 0.5, 0, 255).astype(np.uint8)
    cv2.imwrite(out, C)
    changed = np.abs(C.astype(np.int16) - A.astype(np.int16)).max(axis=2) > 0
    ys, xs = np.where(changed)
    print("velvet shift (B,G,R):", np.round(shift, 2))
    print("pixels changed from the four-rings picture: %.3f %%" % (100 * changed.mean()))
    print("all inside x %d..%d, y %d..%d" % (xs.min(), xs.max(), ys.min(), ys.max()))


if __name__ == "__main__":
    main(*sys.argv[1:4])
