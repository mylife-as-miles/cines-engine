#!/usr/bin/env python3
"""TWELVE take 1: the fourth card came back reading X. Paint IV over it in every frame it is seen, free.

    python tools/card_numeral_fix.py <frames dir> <track json of card III> <ref frame> <first> <last> <out dir>

The card is followed through the shot by the third card, which is never hidden (tools/card_track.py): both stand on
the same steel table, so the affine map that carries card III from the reference frame to any frame carries card IV
too. In each frame: the X's dark strokes are found inside its box and filled from the paper round them; IV is drawn
in the same place, a serif at the X's own height, in the X's own ink, as soft as the X; nothing is drawn over a dark
thing that stands in front of the card (the door frame as the camera turns in). Frames outside first..last are not
touched; the untouched frames are copied as they are.
"""
import json, os, shutil, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'
SS = 8                                         # supersampling for the glyph

# In the reference frame (992 x 432, 15.0 s): the fourth card's paper, and the X on it.
CARD = (631, 282, 699, 320)                    # x0, y0, x1, y1 of the paper, inside its edges
XBOX = (655, 292, 675, 314)                    # the X and a margin


def glyph_alpha(ref_shape, xh, cx, cy):
    """IV as an alpha mask in reference-frame pixels, cap height xh, centred on (cx, cy)."""
    H, W = ref_shape
    size = int(xh * SS / 0.66)                 # cap height of Liberation Serif is about 0.66 of the em
    font = ImageFont.truetype(FONT, size)
    im = Image.new('L', (W * SS, H * SS), 0); d = ImageDraw.Draw(im)
    bb = d.textbbox((0, 0), 'IV', font=font)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.text((cx * SS - w / 2 - bb[0], cy * SS - h / 2 - bb[1]), 'IV', font=font, fill=255)
    a = np.asarray(im, np.float32) / 255.0
    a = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)
    return a


def main():
    d, trk, r, a, b, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
    os.makedirs(out, exist_ok=True)
    T = json.load(open(trk))
    ref = cv2.imread('%s/f_%04d.png' % (d, r)); H, W = ref.shape[:2]
    A_ref = np.array(T[str(r)]['A'], np.float32)
    # map from reference coordinates to frame coordinates is A_i composed with the inverse of A_ref
    Ar3 = np.vstack([A_ref, [0, 0, 1]])
    # measure the X in the reference frame
    x0, y0, x1, y1 = XBOX
    box = cv2.cvtColor(ref[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY).astype(np.float32)
    paper_ref = np.median(cv2.cvtColor(ref[CARD[1]:CARD[3], CARD[0]:CARD[2]], cv2.COLOR_BGR2GRAY))
    ink = box < paper_ref - 45
    ys, xs = np.where(ink)
    xh = ys.max() - ys.min() + 1
    cx, cy = x0 + (xs.min() + xs.max()) / 2.0, y0 + (ys.min() + ys.max()) / 2.0
    ink_bgr = np.percentile(ref[y0:y1, x0:x1][ink].astype(np.float32), 15, axis=0)
    paper_bgr_ref = np.median(ref[CARD[1]:CARD[3], CARD[0]:CARD[2]].reshape(-1, 3).astype(np.float32), axis=0)
    print('X: height %d px, centre %.1f,%.1f, ink %s, paper %s' % (xh, cx, cy, ink_bgr.round(), paper_bgr_ref.round()))
    G = glyph_alpha((H, W), xh, cx, cy)
    G = cv2.GaussianBlur(G, (0, 0), 0.55)     # as soft as the X at this size
    card_m = np.zeros((H, W), np.uint8); card_m[CARD[1]:CARD[3], CARD[0]:CARD[2]] = 255
    xbox_m = np.zeros((H, W), np.uint8); xbox_m[y0:y1, x0:x1] = 255
    for i in range(1, 100000):
        src = '%s/f_%04d.png' % (d, i)
        if not os.path.exists(src): break
        dst = '%s/f_%04d.png' % (out, i)
        if i < a or i > b:
            shutil.copyfile(src, dst); continue
        f = cv2.imread(src)
        Ai = np.vstack([np.array(T[str(i)]['A'], np.float32), [0, 0, 1]])
        M = (Ai @ np.linalg.inv(Ar3))[:2]
        warp = lambda m, interp=cv2.INTER_LINEAR: cv2.warpAffine(m, M, (W, H), flags=interp, borderValue=0)
        cm = warp(card_m, cv2.INTER_NEAREST) > 0
        xm = cv2.dilate((warp(xbox_m, cv2.INTER_NEAREST) > 0).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        g = warp(G)
        gray = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
        paper = cm & ~xm
        if paper.sum() < 30:
            shutil.copyfile(src, dst); continue
        pL = np.percentile(gray[paper], 60)
        # what stands in front of the card: dark pixels in and round the card joined to dark outside it
        ring = cv2.dilate(cm.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0
        dark = (gray < 0.55 * pL) & ring
        n, lab = cv2.connectedComponents(dark.astype(np.uint8), 8)
        occ = np.zeros_like(dark)
        outside = ring & ~cv2.dilate(cm.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
        for k in range(1, n):
            comp = lab == k
            if (comp & outside).sum() > 4: occ |= comp
        occ = cv2.dilate(occ.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        # remove the X: its strokes are the dark pixels in its box that are not the thing in front
        inkm = xm & (gray < pL - 0.22 * pL) & ~occ
        inkm = cv2.dilate(inkm.astype(np.uint8), np.ones((3, 3), np.uint8)) & xm.astype(np.uint8) & (~occ).astype(np.uint8)
        clean = cv2.inpaint(f, inkm * 255, 3, cv2.INPAINT_TELEA)
        # IV in this frame's ink
        paper_bgr = np.median(f[paper & ~occ].reshape(-1, 3).astype(np.float32), axis=0)
        ink_now = ink_bgr * (paper_bgr / np.maximum(paper_bgr_ref, 1))
        alpha = (np.clip(g * 1.3, 0, 1) * (~occ)).astype(np.float32)[..., None]   # as dark as the X it replaces
        o = clean.astype(np.float32) * (1 - alpha) + ink_now[None, None, :] * alpha
        cv2.imwrite(dst, np.clip(o + 0.5, 0, 255).astype(np.uint8))
    print('done')


if __name__ == '__main__':
    main()
