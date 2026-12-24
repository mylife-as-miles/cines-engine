"""LOOK C, flat cel repaint, for Mutant World master v3.

Shader()(idx, rgb) -> shaded uint8 RGB frame (1080x1920x3).

What it does to a frame:
  1. grades the picture into a gloomy, limited night palette (3-D LUT): cold, desaturated
     shadows, muted highlights; Lucy's red and the purple-black oil keep their colour.
  2. finds the well-drawn parts (crisp ink lines, sharp detail) and keeps them as drawn.
  3. everywhere else (the AI mush) it segments the frame into regions (edge-preserving
     smoothing + watershed + edge-aware region merging) and repaints each region as one flat
     cel colour with one deliberate form shadow on the side away from the light (crisp,
     following the shape), big quiet areas (sky) as one smooth painted gradient, the
     deepest darks as graphic black blocks, thin dark features (oil tendrils, legs, rails)
     as solid dark strokes, and a drawn ink outline where character shapes meet.
  4. on badly smeared stretches (per-shot smear score) it replaces the smear: the
     environment becomes a few flat straight-edged shapes in three dark values plus ink,
     dark masses become ink silhouettes with a thin rim light on the edge facing the light,
     and Lucy's red and skin stay as flat cel shapes, so the pose reads at a glance.
Deterministic; no randomness. Held drawings (same frames.drawing_id, near-identical input)
reuse the previous output, so holds cannot crawl.
"""
import os
import sys
import csv
import numpy as np
import cv2

sys.path.insert(0, '/dev/shm/mw/lib')
import frames  # noqa: E402
import subs    # noqa: E402

cv2.setNumThreads(1)
H, W = 1080, 1920
h, w = 540, 960          # analysis / segmentation scale
INK = np.array([16, 13, 26], np.float32)   # ink and deep-shadow colour (blue-black)
DEFAULT_LIGHT = np.array([-0.45, -0.89])    # from upper left (x right, y down)
TABLE = '/dev/shm/mw/look_c/smear_table.csv'


def _near(hue, h0, wdt):
    return np.clip(1 - np.abs(((hue - h0 + 180) % 360) - 180) / wdt, 0, 1)


# ----------------------------------------------------------------------------- palette
def _grade_lab(lab):
    """Gloomy night grade on an (N,3) float32 Lab array. Returns Lab."""
    L, a, b = lab[:, 0], lab[:, 1], lab[:, 2]
    C = np.sqrt(a * a + b * b) + 1e-6
    hue = np.degrees(np.arctan2(b, a)) % 360
    red = np.clip((C - 26) / 16, 0, 1) * _near(hue, 32, 22)                 # Lucy's red, blood
    pur = np.clip((C - 10) / 14, 0, 1) * _near(hue, 312, 40) * np.clip((62 - L) / 20, 0, 1)  # oil
    acc = np.maximum(red, pur)
    skin = _near(hue, 62, 25) * np.clip((C - 10) / 10, 0, 1) * np.clip((L - 25) / 15, 0, 1)
    x = L / 100.0
    Ln = 100 * (0.90 * x ** 1.3)
    Ln = np.where(Ln < 12, Ln * (0.6 + 0.4 * Ln / 12), Ln)
    Ln = np.minimum(Ln, 84 + 0.15 * (Ln - 84))
    Ln = Ln + 3.0 * skin * np.clip((L - 35) / 20, 0, 1)                      # faces stay readable
    s = 0.40 + 0.28 * skin * (1 - acc) + 0.55 * acc
    an, bn = a * s, b * s
    warm = np.clip(bn / 25, 0, 1) * (1 - acc) * (1 - 0.7 * skin)            # dusk orange -> dull mauve
    bn = bn - 10 * warm
    an = an + 2 * warm
    sh = np.clip(1 - Ln / 70, 0, 1) ** 1.2 * (1 - 0.75 * acc)              # cold shadows
    an = an + 5 * sh
    bn = bn - 18 * sh
    hl = np.clip((Ln - 55) / 35, 0, 1) * (1 - acc) * (1 - skin)            # faint cold highs
    an = an + 1 * hl
    bn = bn - 6 * hl
    return np.stack([Ln, an, bn], 1).astype(np.float32)


def _build_lut(bits=7):
    n = 1 << bits
    v = (np.arange(n, dtype=np.float32) + 0.5) * (256.0 / n) / 255.0
    r, g, b = np.meshgrid(v, v, v, indexing='ij')
    rgb = np.stack([r.ravel(), g.ravel(), b.ravel()], 1).astype(np.float32)
    lab = cv2.cvtColor(rgb.reshape(-1, 1, 3), cv2.COLOR_RGB2Lab).reshape(-1, 3)
    out = cv2.cvtColor(_grade_lab(lab).reshape(-1, 1, 3), cv2.COLOR_Lab2RGB).reshape(-1, 3)
    return np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8)


_LUT = None


def grade(rgb):
    """Apply the night grade to a uint8 RGB image of any size."""
    global _LUT
    if _LUT is None:
        _LUT = _build_lut()
    r = (rgb[..., 0] >> 1).astype(np.int32)
    g = (rgb[..., 1] >> 1).astype(np.int32)
    b = (rgb[..., 2] >> 1).astype(np.int32)
    return _LUT[(r << 14) | (g << 7) | b]


# ----------------------------------------------------------------------------- analysis
def _gmag(a):
    gx = cv2.Sobel(a, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(a, cv2.CV_32F, 0, 1, ksize=3)
    return cv2.magnitude(gx, gy)


def crisp_maps(gray):
    """gray: full-res float32. Returns (keep map at half res, frame smear score 0..1, Rmed).
    keep = where the picture is genuinely drawn (crisp ink lines or sharp detail).
    Rmed = median ratio of fine-scale to coarse-scale edge strength (sharp ~2, smear ~1.2)."""
    g1 = _gmag(cv2.GaussianBlur(gray, (0, 0), 0.8))
    y4 = cv2.resize(gray, (480, 270), interpolation=cv2.INTER_AREA)
    g3 = _gmag(cv2.GaussianBlur(y4, (0, 0), 0.8)) / 4.0
    g1s = cv2.resize(g1, (480, 270), interpolation=cv2.INTER_AREA)
    E1 = cv2.GaussianBlur(g1s, (0, 0), 3)
    E3 = cv2.GaussianBlur(g3, (0, 0), 3)
    R = E1 / (E3 + 0.5)
    act = E3 > 1.0
    Rmed = float(np.median(R[act])) if act.mean() > 0.02 else 1.9
    smear = smear_from_R(Rmed)
    bh = cv2.morphologyEx(gray, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    line = ((bh > 18) & (g1 > 25)).astype(np.float32)
    ld = cv2.GaussianBlur(cv2.resize(line, (480, 270), interpolation=cv2.INTER_AREA), (0, 0), 3)
    k1 = np.clip((ld - 0.03) / 0.06, 0, 1)
    k2 = np.clip((R - 1.95) / 0.5, 0, 1) * np.clip((E3 - 2.0) / 3.0, 0, 1)
    K = cv2.GaussianBlur(np.maximum(k1, k2), (0, 0), 1.5)
    return cv2.resize(K, (w, h), interpolation=cv2.INTER_LINEAR), smear, Rmed


def smear_from_R(Rmed):
    return float(np.clip((1.72 - Rmed) / 0.42, 0, 1))


_SMEAR = None


def shot_smear(idx):
    """Smear score of frame idx smoothed over its stretch (median of +-6 frames within the same
    frame-log moment), so the treatment does not flip back and forth inside a shot.
    None if the table is missing or idx is outside the film."""
    global _SMEAR
    if _SMEAR is None:
        if not os.path.exists(TABLE):
            _SMEAR = {}
        else:
            R = {}
            for r in list(csv.reader(open(TABLE)))[1:]:
                R[int(r[0])] = float(r[1])
            L = frames.log()
            sm = {}
            for i in R:
                mo = L[i]['moment'] if i in L else ''
                vals = [R[j] for j in range(i - 6, i + 7) if j in R and (L.get(j, {}).get('moment', '') == mo)]
                sm[i] = smear_from_R(float(np.median(vals)))
            _SMEAR = sm
    return _SMEAR.get(idx)


