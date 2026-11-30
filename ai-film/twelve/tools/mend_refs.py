#!/usr/bin/env python3
"""TWELVE: free mends of reference images, made here. Each writes a new file under refs/; the take under out/refs/ is
never changed.

    python tools/mend_refs.py

  P01 the red box   The take printed a caption under each view ("HERO 3/4 VIEW", ...) and drew the open box with three
                    ring slots, not five. A reference with words on it puts words into frames, and a wrong insert would
                    teach the rings still the wrong count. The captions and the open view are painted out to the grey
                    of the backdrop; the four closed views are untouched.
  C02 Daniel        The take's third panel is a right hand (seen from the back, the thumb is on the left). The ring is
                    on his left hand in the film. The panel is mirrored, so it is a left hand; nothing else changes.
"""
import os
import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)


def fill(img, boxes, sigma=110):
    """Paint the boxes out with the grey backdrop: a wide blur of the backdrop's own pixels only (grey, mid-toned, not
    masked), so that no red of a box and no black of velvet runs into the fill. (The first try blurred everything that
    was not masked: red smears under each view, and a black square where the open box had been.)"""
    f = img.astype(np.float32); m = np.zeros(img.shape[:2], np.float32)
    for x0, y0, x1, y1 in boxes:
        m[y0:y1, x0:x1] = 1
    g = f.mean(2); backdrop = ((f.max(2) - f.min(2)) < 12) & (g > 95) & (g < 165)
    keep = (backdrop & (cv2.dilate(m, np.ones((15, 15), np.uint8)) == 0)).astype(np.float32)
    keep = cv2.erode(keep, np.ones((9, 9), np.uint8))
    num = cv2.GaussianBlur(f * keep[..., None], (0, 0), sigma); den = cv2.GaussianBlur(keep, (0, 0), sigma)[..., None]
    med = np.median(f[keep > 0], axis=0)
    bg = np.where(den > 0.01, num / np.maximum(den, 1e-4), med)
    soft = np.maximum(cv2.GaussianBlur(m, (0, 0), 5), m)[..., None]
    out = f * (1 - soft) + bg * soft
    grain = np.random.default_rng(1).normal(0, 1.2, img.shape).astype(np.float32) * soft       # the take's own fine grain
    return np.clip(out + grain + 0.5, 0, 255).astype(np.uint8)


def main():
    b = cv2.imread(P('out/refs/PROP_P01_red-box_t1.png')); assert b is not None
    boxes = [(470, 760, 810, 840), (390, 1440, 690, 1520), (2150, 415, 2440, 490), (2165, 890, 2430, 968),      # four captions
             (930, 880, 2030, 1536)]                                                                               # the open box and its caption
    r = fill(b, boxes); cv2.imwrite(P('refs/P01_red-box.jpg'), r, [cv2.IMWRITE_JPEG_QUALITY, 95]); print('wrote refs/P01_red-box.jpg', r.shape)
    d = cv2.imread(P('out/refs/CAST_C02_daniel_t1.png')); assert d is not None
    x0 = 1835; d2 = d.copy(); d2[:, x0:] = d[:, x0:][:, ::-1]
    cv2.imwrite(P('refs/C02_daniel_cast.jpg'), d2, [cv2.IMWRITE_JPEG_QUALITY, 95]); print('wrote refs/C02_daniel_cast.jpg', d2.shape)
    hand = d2[:, x0:]; cv2.imwrite(P('refs/C02_daniel_left-hand.jpg'), hand, [cv2.IMWRITE_JPEG_QUALITY, 95]); print('wrote refs/C02_daniel_left-hand.jpg', hand.shape)
    for code, name in (('C01', 'detective'), ('C03', 'mother'), ('C04', 'father'), ('C05', 'girl'), ('C06', 'anna'), ('C07', 'young-officer')):
        im = cv2.imread(P('out/refs/CAST_%s_%s_t1.png' % (code, name))); cv2.imwrite(P('refs/%s_%s_cast.jpg' % (code, name)), im, [cv2.IMWRITE_JPEG_QUALITY, 95])


if __name__ == '__main__':
    main()
