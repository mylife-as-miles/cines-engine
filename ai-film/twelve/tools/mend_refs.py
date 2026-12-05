#!/usr/bin/env python3
"""TWELVE: free mends of reference images, made here. Each writes a new file under refs/; the take under out/refs/ is
never changed.

    python tools/mend_refs.py

  P01 the red box   The take printed a caption under each view ("HERO 3/4 VIEW", ...) and drew the open box with three
                    ring slots, not five. A reference with words on it puts words into frames, and a wrong insert would
                    teach the rings still the wrong count. The captions and the open view are painted out to the grey
                    of the backdrop; the four closed views are untouched.
  P04 the glove     Captions again ("HERO 3/4", "FRONT", ...) and black lines between the views. The reference kept is the
                    hero view alone, cut out above its caption. (A rule that painted out "anything small and white or
                    dark on the backdrop" also ate the leather's highlights: not used.)
  P05 the shopping  Measurements printed beside the bags ("41 cm", ...): the dark figures painted out where they stand on
                    the backdrop; their thin rules are left. (The same rule's white half ate the wrapping paper's
                    silver dots: not used.)
  E01, E03, K01     Small red things (the print on the advent calendar, a child's coat among the families, a camera
                    strap): red belongs to the boxes only, so those few pixels are drained of their colour.
  the rest          Copied as they came.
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


def marks_on_backdrop(img, use_white=True, use_lines=True):
    """Everything written or ruled on the grey backdrop: white captions, dark lettering, thin black lines. A mask."""
    f = img.astype(np.float32); g = f.mean(2); sat = f.max(2) - f.min(2)
    white = ((g > 188) & (sat < 22)).astype(np.uint8)
    n, cc, st, _ = cv2.connectedComponentsWithStats(white, 8)                    # letters are small; a white card or a lit screen is not
    keep = np.zeros_like(white)
    for i in range(1, n):
        if st[i, 4] < 900 and max(st[i, 2], st[i, 3]) < 90: keep[cc == i] = 1
    dark = (g < 60).astype(np.uint8)
    thick = cv2.dilate(cv2.morphologyEx(dark, cv2.MORPH_OPEN, np.ones((13, 13), np.uint8)), np.ones((9, 9), np.uint8))
    thin = dark & (1 - thick)
    lines = cv2.morphologyEx(thin, cv2.MORPH_OPEN, np.ones((1, 160), np.uint8)) | cv2.morphologyEx(thin, cv2.MORPH_OPEN, np.ones((160, 1), np.uint8))
    backdrop = ((sat < 14) & (g > 95) & (g < 170)).astype(np.uint8)
    near = cv2.erode(cv2.morphologyEx(backdrop, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)), np.ones((15, 15), np.uint8))   # well inside the backdrop
    n, cc, st, _ = cv2.connectedComponentsWithStats(thin, 8); letters = np.zeros_like(thin)
    for i in range(1, n):
        if st[i, 4] < 500 and max(st[i, 2], st[i, 3]) < 70: letters[cc == i] = 1
    letters &= near
    m = letters.copy()
    if use_white: m |= keep
    if use_lines: m |= lines
    return cv2.dilate(m, np.ones((9, 9), np.uint8))


def fill_mask(img, m, sigma=60):
    f = img.astype(np.float32); m = m.astype(np.float32); g = f.mean(2)
    backdrop = ((f.max(2) - f.min(2)) < 12) & (g > 95) & (g < 170)
    keep = cv2.erode((backdrop & (cv2.dilate(m, np.ones((11, 11), np.uint8)) == 0)).astype(np.float32), np.ones((5, 5), np.uint8))
    num = cv2.GaussianBlur(f * keep[..., None], (0, 0), sigma); den = cv2.GaussianBlur(keep, (0, 0), sigma)[..., None]
    bg = np.where(den > 0.01, num / np.maximum(den, 1e-4), np.median(f[keep > 0], axis=0))
    soft = np.maximum(cv2.GaussianBlur(m, (0, 0), 3), m)[..., None]
    return np.clip(f * (1 - soft) + bg * soft + np.random.default_rng(1).normal(0, 1.2, img.shape).astype(np.float32) * soft + 0.5, 0, 255).astype(np.uint8)


def drain_red(img, boxes):
    """Inside the boxes, anything red is drained to grey."""
    out = img.copy()
    for x0, y0, x1, y1 in boxes:
        hsv = cv2.cvtColor(out[y0:y1, x0:x1], cv2.COLOR_BGR2HSV).astype(np.float32); h = hsv[..., 0]
        m = cv2.dilate((((h <= 9) | (h >= 168)) & (hsv[..., 1] > 70)).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
        m = cv2.GaussianBlur(m, (0, 0), 1.5)
        hsv[..., 1] *= (1 - 0.9 * m); out[y0:y1, x0:x1] = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR)
    return out


def second_batch():
    names = ['P02_daniels-ring', 'P03_four-worn-rings', 'P04_the-glove', 'P05_daniels-shopping', 'P06_daniels-phone', 'P07_photograph-and-candle', 'P08_the-microphones',
             'K01_press', 'K02_families', 'K03_officers', 'E01_station-corridor', 'E03_station-steps', 'E04_the-street', 'E05_the-house', 'E06_the-room', 'S1_evidence-table']
    red = {'E01_station-corridor': [(420, 1140, 720, 1270)], 'E03_station-steps': [(1990, 560, 2310, 710)], 'K01_press': [(540, 420, 610, 610), (2460, 330, 2530, 410), (1430, 1370, 1680, 1440)]}
    for n in names:
        src = P('out/refs/%s_t1.png' % n)
        if not os.path.exists(src): continue
        im = cv2.imread(src)
        if n == 'P04_the-glove':
            im = im[0:1470, 0:1085]            # the hero view alone, above its caption and left of the first ruled line: the gloved hand and the sleeve
        if n == 'P05_daniels-shopping':
            im = fill_mask(im, marks_on_backdrop(im, use_white=False, use_lines=False))    # the dark figures only: the paper's white dots are not lettering
        if n in red:
            im = drain_red(im, red[n])
        cv2.imwrite(P('refs/%s.jpg' % n), im, [cv2.IMWRITE_JPEG_QUALITY, 95]); print('wrote refs/%s.jpg' % n, im.shape)


def main():
    b = cv2.imread(P('out/refs/PROP_P01_red-box_t1.png')); assert b is not None
    boxes = [(470, 760, 810, 840), (390, 1440, 690, 1520), (2150, 415, 2440, 490), (2165, 890, 2430, 968),      # four captions
             (930, 880, 2030, 1536)]                                                                               # the open box and its caption
    r = fill(b, boxes); cv2.imwrite(P('refs/P01_red-box.jpg'), r, [cv2.IMWRITE_JPEG_QUALITY, 95]); print('wrote refs/P01_red-box.jpg', r.shape)
    d = cv2.imread(P('out/refs/CAST_C02_daniel_t1.png')); assert d is not None
    x0 = 1835; d2 = d.copy(); d2[:, x0:] = d[:, x0:][:, ::-1]
    cv2.imwrite(P('refs/C02_daniel_cast.jpg'), d2, [cv2.IMWRITE_JPEG_QUALITY, 95]); print('wrote refs/C02_daniel_cast.jpg', d2.shape)
    hand = d2[:, x0:]; cv2.imwrite(P('refs/C02_daniel_left-hand.jpg'), hand, [cv2.IMWRITE_JPEG_QUALITY, 95]); print('wrote refs/C02_daniel_left-hand.jpg', hand.shape)
    # The Girl's kept still is her second take: the first was remade at the author's word. (Until 30 November this
    # loop copied take 1 for everyone, so a later run put her first take back over the remake.)
    for code, name, take in (('C01', 'detective', 1), ('C03', 'mother', 1), ('C04', 'father', 1), ('C05', 'girl', 2), ('C06', 'anna', 1), ('C07', 'young-officer', 1)):
        im = cv2.imread(P('out/refs/CAST_%s_%s_t%d.png' % (code, name, take))); assert im is not None, (code, take)
        cv2.imwrite(P('refs/%s_%s_cast.jpg' % (code, name)), im, [cv2.IMWRITE_JPEG_QUALITY, 95])


if __name__ == '__main__':
    main(); second_batch()
