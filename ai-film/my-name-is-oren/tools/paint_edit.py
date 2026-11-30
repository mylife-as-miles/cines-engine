"""Free painterly pass: push an illustrated frame toward a hand-painted feature look
(visible brush strokes that follow the forms, flat painted colour patches, painted
variation on large surfaces, glowing warm light against teal shadow, a darker frame edge).

Core OpenCV + numpy only. No grain is added: the stroke texture is long, directional and
low-frequency.

Usage: python -I tools/paint_edit.py IN OUT [--strength 1.0] [--strokes 1.0] [--grade 1.0]
"""
import argparse
import cv2
import numpy as np


def tangent_field(gray, sigma=6.0, fallback_deg=None, coh_lo=0.15, coh_hi=0.5):
    """Unit vectors along edges (the direction a painter's stroke would follow).
    With fallback_deg, flat areas (low coherence) take that one steady direction
    instead of a random swirl."""
    g = cv2.GaussianBlur(gray, (0, 0), 1.5)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    jxx = cv2.GaussianBlur(gx * gx, (0, 0), sigma)
    jyy = cv2.GaussianBlur(gy * gy, (0, 0), sigma)
    jxy = cv2.GaussianBlur(gx * gy, (0, 0), sigma)
    tmp = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2)
    l1, l2 = (jxx + jyy + tmp) / 2, (jxx + jyy - tmp) / 2
    coh = (((l1 - l2) / (l1 + l2 + 1e-6)) ** 2).astype(np.float32)
    # doubled-angle vector of the edge direction (handles the 180-degree ambiguity)
    c2, s2 = (jxx - jyy), 2 * jxy
    nrm = np.sqrt(c2 ** 2 + s2 ** 2) + 1e-9
    c2, s2 = -c2 / nrm, -s2 / nrm  # rotate by 90 degrees: along the edge, not across
    if fallback_deg is not None:
        w = np.clip((coh - coh_lo) / (coh_hi - coh_lo), 0, 1)
        f2 = np.deg2rad(2 * fallback_deg)
        c2 = w * c2 + (1 - w) * np.cos(f2)
        s2 = w * s2 + (1 - w) * np.sin(f2)
    theta = 0.5 * np.arctan2(s2, c2)
    return np.cos(theta).astype(np.float32), np.sin(theta).astype(np.float32), coh


def flow_smooth(img, tx, ty, length=8, step=1.25):
    """Average samples along the tangent line through each pixel (straight-line LIC)."""
    h, w = img.shape[:2]
    xs, ys = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    acc = np.zeros_like(img, dtype=np.float32)
    wsum = 0.0
    for k in range(-length, length + 1):
        wk = np.exp(-0.5 * (k / (length / 2.0)) ** 2)
        mx = xs + tx * k * step
        my = ys + ty * k * step
        acc += wk * cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        wsum += wk
    return acc / wsum


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('inp'); ap.add_argument('out')
    ap.add_argument('--strength', type=float, default=1.0, help='painterly flattening')
    ap.add_argument('--strokes', type=float, default=1.0, help='brush-stroke texture')
    ap.add_argument('--grade', type=float, default=1.0, help='colour grade and glow')
    a = ap.parse_args()

    src = cv2.imread(a.inp)
    H, W = src.shape[:2]
    f = src.astype(np.float32) / 255.0
    gray = cv2.cvtColor(src, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0

    # --- 1. flat painted colour patches (mean shift at half size) ---
    half = cv2.resize(src, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    ms = cv2.pyrMeanShiftFiltering(half, sp=int(9 * a.strength) + 3, sr=int(22 * a.strength) + 8)
    ms = cv2.resize(ms, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255.0

    # --- 2. strokes along the forms ---
    tx, ty, coh = tangent_field(gray)
    flowed = flow_smooth(ms, tx, ty, length=int(10 * a.strength) + 4, step=1.6)
    cw = np.clip((coh - 0.15) / 0.35, 0, 1)[..., None]  # follow edges only where they are clear
    painted = flowed * cw + ms * (1 - cw)
    sx, sy, _ = tangent_field(gray, sigma=10.0, fallback_deg=70)  # stroke direction, steady on flat areas

    # keep structure: edges and fine detail come back from the original
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    mag = cv2.GaussianBlur(np.hypot(gx, gy), (0, 0), 1.2)
    edge = np.clip(mag / np.float32(np.percentile(mag, 97) + 1e-6), 0, 1).astype(np.float32)[..., None]
    keep = np.clip((0.12 + 0.40 * edge) / max(a.strength, 0.5), 0, 0.9)  # how much of the original survives
    out = painted * (1 - keep) + f * keep

    # --- 3. brush-stroke texture on flat surfaces (long, directional, not grain) ---
    rng = np.random.default_rng(7)
    n = rng.standard_normal((H // 2, W // 2)).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), 2.5)
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC)
    st = flow_smooth(n, sx, sy, length=20, step=2.0)
    st = st - cv2.GaussianBlur(st, (0, 0), 14)
    st /= (st.std() + 1e-6)
    st = np.tanh(1.0 * st)  # distinct marks rather than a smooth ripple
    flat = (1 - edge[..., 0])
    # strokes show most in the mid and dark values, hardly at all in bright flat shapes
    # (bright blanks such as paper notices must not pick up marks that read as writing)
    Lf = cv2.GaussianBlur(gray, (0, 0), 3)
    tone = np.clip(1.15 - Lf * 1.25, 0.08, 1)
    lum_mod = 1 + 0.05 * a.strokes * st * flat * tone
    out = out * lum_mod[..., None]

    # painted variation across large surfaces (slow mottling of value and warmth)
    m1 = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 28)
    m1 /= (m1.std() + 1e-6)
    out = out * (1 + 0.05 * a.strokes * m1[..., None]) + 0.02 * a.strokes * m1[..., None] * np.array([-1, 0, 1], np.float32)

    # --- 4. ink lines from the original, laid back on top ---
    g8 = (gray * 255).astype(np.uint8)
    bh = cv2.morphologyEx(g8, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))).astype(np.float32) / 255.0
    ink = np.clip((bh - 0.06) * 4.0, 0, 1)
    out = out * (1 - 0.55 * ink[..., None])

    out = out.astype(np.float32)
    # --- 5. grade: teal shadow, warm light, glow, darker frame edge ---
    g = a.grade
    L = cv2.cvtColor(np.clip(out, 0, 1), cv2.COLOR_BGR2GRAY)[..., None]
    shadow = np.clip(1 - L / 0.45, 0, 1) ** 1.5
    light = np.clip((L - 0.55) / 0.45, 0, 1) ** 1.2
    teal = np.array([0.16, 0.07, -0.06], np.float32)   # BGR push in shadow
    amber = np.array([-0.06, 0.03, 0.09], np.float32)  # BGR push in light
    out = out + g * (shadow * teal * 0.55 + light * amber * 0.6)
    # local contrast (painted chiaroscuro)
    blur = cv2.GaussianBlur(out, (0, 0), 24)
    out = out + g * 0.22 * (out - blur)
    # saturation in the midtones
    hsv = cv2.cvtColor(np.clip(out, 0, 1), cv2.COLOR_BGR2HSV)
    mid = 1 - np.abs(L[..., 0] - 0.5) * 1.6
    hsv[..., 1] = np.clip(hsv[..., 1] * (1 + g * 0.18 * np.clip(mid, 0, 1)), 0, 1)
    out = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    # glow off the brightest light
    hi = np.clip((cv2.cvtColor(out, cv2.COLOR_BGR2GRAY) - 0.72) / 0.28, 0, 1)[..., None]
    glow = cv2.GaussianBlur(out * hi, (0, 0), 30) * np.array([0.75, 0.95, 1.15], np.float32)
    out = 1 - (1 - out) * (1 - g * 0.35 * glow)
    # darker frame edge
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    vig = 1 - g * 0.22 * np.clip(r - 0.55, 0, 1) ** 1.4
    out = out * vig[..., None]

    cv2.imwrite(a.out, np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8))
    print('wrote', a.out)


if __name__ == '__main__':
    main()
