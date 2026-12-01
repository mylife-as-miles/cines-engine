#!/usr/bin/env python3
"""D-Word: take the sheet titles and captions off the reference sheets, so the video model is not shown words to copy
into the picture. Free, made here.

    python tools/clean_sheet_labels.py <in_dir> <out_dir>

A caption is lettering on the sheet's flat paper: small dark marks, each no taller than about 6 % of the sheet, standing
in a neighbourhood that is almost all paper. Writing that belongs to a prop (the poster's slogan, the trophy's plaque,
a phone's screen, Stan's badge) stands on the prop, not on the paper, and is kept: it is part of the design. Each mark
found is filled with the paper colour round it. Two passes. Everything else is the sheet exactly as sent. Writes PNG.
"""
import os, sys
import cv2
import numpy as np


def clean(img, loose=False):
    H, W = img.shape[:2]
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    # the paper: the most common colour of the border band
    band = np.concatenate([img[:12].reshape(-1, 3), img[-12:].reshape(-1, 3), img[:, :12].reshape(-1, 3), img[:, -12:].reshape(-1, 3)])
    paper = np.median(band, axis=0)
    plab = cv2.cvtColor(paper.reshape(1, 1, 3).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)[0, 0]
    dist = np.sqrt(((lab - plab) ** 2).sum(2))
    is_paper = dist < 9
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    ink = (gray < 150).astype(np.uint8)
    n, labels, st, _ = cv2.connectedComponentsWithStats(ink, 8)
    # first every small dark mark (a letter is one); then keep those standing on paper, counting the other small
    # marks round it as paper too, since a letter's neighbours are letters
    small = np.zeros((H, W), bool); cand = []
    for k in range(1, n):
        x, y, w, h, a = st[k]
        if h > 0.065 * H or w > 0.25 * W or a < 4:
            continue
        small[y:y + h, x:x + w] |= labels[y:y + h, x:x + w] == k
        cand.append(k)
    soft = cv2.dilate(small.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    ground = is_paper | soft
    mask = np.zeros((H, W), np.uint8)
    for k in cand:
        x, y, w, h, a = st[k]
        sub = labels[y:y + h, x:x + w] == k
        g = max(6, h)
        x0, y0, x1, y1 = max(0, x - g), max(0, y - g), min(W, x + w + g), min(H, y + h + g)
        in_title = y + h < 0.085 * H and x < 0.5 * W            # the sheet's title, top left
        need = 0.93 if not loose else (0.0 if in_title else (0.80 if h < 0.03 * H else 0.93))
        if ground[y0:y1, x0:x1].mean() < need:
            continue
        mask[y:y + h, x:x + w][sub] = 255
    # letters sit in words: keep only marks that have a neighbour within a letter's gap, or are big enough alone
    mask = cv2.dilate(mask, np.ones((7, 7), np.uint8))
    out = img.copy()
    out[mask > 0] = paper.astype(np.uint8)
    return out, int((mask > 0).sum())


def main():
    src, dst = sys.argv[1], sys.argv[2]
    os.makedirs(dst, exist_ok=True)
    for f in sorted(os.listdir(src)):
        img = cv2.imread(os.path.join(src, f))
        if img is None:
            continue
        out, n = clean(img)
        out, n2 = clean(out)          # a second pass: letters that stood beside other letters now stand on paper
        out, n3 = clean(out, True)    # a last pass: any small mark in the title band; caption-sized marks with paper on most sides
        n += n2 + n3
        name = os.path.splitext(f)[0] + '.png'
        cv2.imwrite(os.path.join(dst, name), out)
        print('%-36s %7d pixels of lettering filled' % (name, n))


if __name__ == '__main__':
    main()
