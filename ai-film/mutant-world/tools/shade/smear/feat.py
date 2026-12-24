"""Smear features for one frame (RGB uint8 1920x1080).
Works at 960x540. Returns a dict of whole-frame features plus a 6x4 tile grid
of the main features, for locating the smear."""
import numpy as np, cv2

K5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
K9 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
GX, GY = 6, 4  # tile grid


def tiles(a, gx=GX, gy=GY):
    h, w = a.shape
    return a[:h // gy * gy, :w // gx * gx].reshape(gy, h // gy, gx, w // gx).mean(axis=(1, 3))


def feats(rgb):
    sm = cv2.resize(rgb, (960, 540), interpolation=cv2.INTER_AREA) if rgb.shape[1] != 960 else rgb
    lab = cv2.cvtColor(sm, cv2.COLOR_RGB2LAB).astype(np.float32)
    L = lab[:, :, 0]
    # thin dark ink lines: black-hat (closing minus image) at line scale
    bh = cv2.morphologyEx(L, cv2.MORPH_BLACKHAT, K5)
    ink = (bh > 22) & (L < 150)
    near = cv2.dilate(ink.astype(np.uint8), K9) > 0
    # colour gradient (Lab), lightly smoothed
    lb = cv2.GaussianBlur(lab, (0, 0), 0.8)
    g2 = np.zeros(L.shape, np.float32)
    for c, wgt in ((0, 1.0), (1, 1.5), (2, 1.5)):
        gx = cv2.Sobel(lb[:, :, c], cv2.CV_32F, 1, 0, ksize=3)
        gy = cv2.Sobel(lb[:, :, c], cv2.CV_32F, 0, 1, ksize=3)
        g2 += wgt * (gx * gx + gy * gy)
    g = np.sqrt(g2) / 4.0
    strong = g > 12
    unl = strong & ~near           # colour edges with no ink line anywhere near
    # edge sharpness: fine vs coarse gradient at strong luminance edges
    Lf = cv2.GaussianBlur(L, (0, 0), 0.7)
    gf = np.hypot(cv2.Sobel(Lf, cv2.CV_32F, 1, 0), cv2.Sobel(Lf, cv2.CV_32F, 0, 1))
    Lc = cv2.GaussianBlur(L, (0, 0), 2.5)
    gc = cv2.dilate(np.hypot(cv2.Sobel(Lc, cv2.CV_32F, 1, 0), cv2.Sobel(Lc, cv2.CV_32F, 0, 1)), K5)
    em = gf > 60
    sharp = float(np.median(gf[em] / (gc[em] + 1))) if em.sum() > 200 else 1.0
    # painterly texture: mid local std with no ink nearby (brush streaks / mush)
    mu = cv2.blur(L, (7, 7)); mu2 = cv2.blur(L * L, (7, 7))
    sd = np.sqrt(np.maximum(mu2 - mu * mu, 0))
    tex = (sd > 4) & (sd < 18) & ~near
    # streak coherence: structure tensor, coherent texture with no ink
    Ix = cv2.Sobel(L, cv2.CV_32F, 1, 0); Iy = cv2.Sobel(L, cv2.CV_32F, 0, 1)
    Jxx = cv2.GaussianBlur(Ix * Ix, (0, 0), 4); Jyy = cv2.GaussianBlur(Iy * Iy, (0, 0), 4)
    Jxy = cv2.GaussianBlur(Ix * Iy, (0, 0), 4)
    tr = Jxx + Jyy
    coh = np.sqrt((Jxx - Jyy) ** 2 + 4 * Jxy ** 2) / (tr + 1e-3)
    streak = (coh > 0.6) & (tr > 400) & ~near
    # character colours
    hsv = cv2.cvtColor(sm, cv2.COLOR_RGB2HSV)
    H, S, V = hsv[:, :, 0].astype(int), hsv[:, :, 1].astype(int), hsv[:, :, 2].astype(int)
    skin = (H >= 6) & (H <= 22) & (S > 50) & (S < 190) & (V > 90)
    red = ((H <= 5) | (H >= 172)) & (S > 110) & (V > 60)
    navy = (H >= 100) & (H <= 128) & (S > 50) & (V > 25) & (V < 115)
    ch = cv2.morphologyEx((skin | red | navy).astype(np.uint8), cv2.MORPH_OPEN, K5)
    chb = cv2.morphologyEx(ch, cv2.MORPH_GRADIENT, K5) > 0
    chi = cv2.dilate(ch, K9) > 0
    out = dict(ink=float(ink.mean()), strong=float(strong.mean()), unl=float(unl.mean()),
               unl_r=float(unl.sum() / max(strong.sum(), 1)), sharp=sharp, tex=float(tex.mean()),
               streak=float(streak.mean()), ch=float(chi.mean()),
               ch_bink=float((chb & near).sum() / max(chb.sum(), 1)),
               ch_unl=float((unl & chi).sum() / max((strong & chi).sum(), 1)),
               ch_ink=float((ink & chi).sum() / max(chi.sum(), 1)))
    T = dict(unl=tiles(unl.astype(np.float32)), strong=tiles(strong.astype(np.float32)),
             ink=tiles(ink.astype(np.float32)), tex=tiles(tex.astype(np.float32)),
             streak=tiles(streak.astype(np.float32)))
    return out, T
