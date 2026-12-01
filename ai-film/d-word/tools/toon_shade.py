"""Flat two-tone cel shading for the characters, done here for free. TRIED AND NOT USED (1 December 2026): on T01 and
the intro it broke faces into patchy islands with ragged edges, turned eye whites blue and shifted hair colour, even with
the shadow judged on a broad blur; the model's soft shading cannot be turned into a designed shadow shape afterwards.
The flat look has to be in the drawing the model is given (a flat-shaded reference frame), not added after.

The author (1 December 2026): "paint his cheek as one solid green shape, then add one darker, hard-edged shadow beneath
the jaw. Keep the nose readable with a short ink line... keep a richly painted office behind him while simplifying how
light falls on the character" (the Spider-Verse approach: graphic shapes, expressive lines, simplified shading).

How: per cut, the characters' colours are grouped by hue and colourfulness (not brightness), so a cheek in light and the
same cheek in shadow belong to one group. Each group gets exactly two tones, its lit colour and its shadow colour, taken
from the cut as a whole so they do not change from drawing to drawing. Every character pixel then takes its group's
lit or shadow tone, split hard at the middle: soft gradients become one flat shape and one hard-edged shadow. The ink
lines are laid back on top, so a nose or a jaw stays readable as a line.
"""
import cv2
import numpy as np


def build_palette(frames, masks, k=18, seed=0):
    """Per cut: hue groups from the characters' pixels, each with a lit tone and a shadow tone (Lab)."""
    px = []
    for f, m in zip(frames, masks):
        lab = cv2.cvtColor(cv2.resize(f, None, fx=0.5, fy=0.5), cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32)
        mm = cv2.resize(m, None, fx=0.5, fy=0.5).reshape(-1) > 127
        px.append(lab[mm])
    px = np.concatenate(px)
    rng = np.random.default_rng(seed)
    px = px[rng.choice(len(px), min(len(px), 80000), replace=False)]
    # group by hue and colourfulness, plus a little brightness so near-black, white and mid tones stay apart
    feat = np.column_stack([px[:, 1], px[:, 2], px[:, 0] * 0.35])
    _, lbl, cen = cv2.kmeans(feat, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.3), 4,
                             cv2.KMEANS_PP_CENTERS)
    lbl = lbl.ravel()
    tones = []
    for c in range(k):
        L = px[lbl == c, 0]
        ab = px[lbl == c, 1:].mean(0) if (lbl == c).any() else np.array([128, 128], np.float32)
        if len(L) < 50:
            lit = shadow = float(np.median(L)) if len(L) else 128.0
        else:
            lit, shadow = float(np.percentile(L, 70)), float(np.percentile(L, 15))
            if lit - shadow < 10:  # a flat colour already: one tone
                shadow = lit
        tones.append((lit, shadow, ab))
    return cen, tones


def shade(img, mask, palette, ink=None):
    """Two-tone shading inside the mask; the rest of the picture untouched."""
    cen, tones = palette
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    h, w = lab.shape[:2]
    # smooth first so tiny speckle does not become shadow islands
    sm = cv2.cvtColor(cv2.bilateralFilter(img, 9, 30, 7), cv2.COLOR_BGR2LAB).astype(np.float32)
    feat = np.dstack([sm[:, :, 1], sm[:, :, 2], sm[:, :, 0] * 0.35]).reshape(-1, 3)
    c2 = (cen ** 2).sum(1)
    idx = np.empty(len(feat), np.int32)
    for s in range(0, len(feat), 262144):
        idx[s:s + 262144] = (c2[None, :] - 2.0 * feat[s:s + 262144] @ cen.T).argmin(1)
    idx = cv2.medianBlur(idx.reshape(h, w).astype(np.uint8), 5)
    lit = np.array([t[0] for t in tones], np.float32)[idx]
    shd = np.array([t[1] for t in tones], np.float32)[idx]
    ab = np.array([t[2] for t in tones], np.float32)[idx]
    # the shadow as one smooth designed shape, not the model's noisy shading: judge it on a broad blur of the light,
    # then drop small islands and fill small holes, so each colour gets one lit area and one clean shadow
    L = cv2.GaussianBlur(sm[:, :, 0], (0, 0), 7)
    in_shadow = (L < (lit + shd) / 2).astype(np.uint8)
    in_shadow = cv2.morphologyEx(in_shadow, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    in_shadow = cv2.morphologyEx(in_shadow, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    n, lab_, st, _ = cv2.connectedComponentsWithStats(in_shadow, 8)
    keep = np.zeros(n, bool)
    keep[1:] = st[1:, cv2.CC_STAT_AREA] >= 0.0008 * h * w
    in_shadow = keep[lab_]
    dark_tone = lit < 55  # near-black (hair, horns, ink-dark cloth): one tone only
    in_shadow &= ~dark_tone
    outL = np.where(in_shadow, shd, lit)
    out = np.dstack([outL, ab[:, :, 0], ab[:, :, 1]])
    flat = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    a = (cv2.GaussianBlur(mask, (3, 3), 0).astype(np.float32) / 255.0)[:, :, None]
    res = img.astype(np.float32) * (1 - a) + flat.astype(np.float32) * a
    if ink is not None:  # the drawn lines back on top
        ia = (cv2.GaussianBlur(ink, (3, 3), 0).astype(np.float32) / 255.0 * 0.95)[:, :, None]
        res = res * (1 - ia * a) + np.array([28, 24, 38], np.float32) * ia * a
    return np.clip(res, 0, 255).astype(np.uint8)
