"""Keep the burned-in subtitles exactly as they were under any drawn pass.
protect(idx, original, drawn) -> drawn with the subtitle text and its dark glow
copied back from the original (only during the three subtitle windows)."""
import numpy as np, cv2
from frames import in_subtitle
BOX = (890, 1020, 360, 1560)  # y0, y1, x0, x1: where the white text sits

def mask(original):
    y0, y1, x0, x1 = BOX
    roi = original[y0:y1, x0:x1].astype(np.int16)
    lum = roi.mean(2); sat = roi.max(2) - roi.min(2)
    text = ((lum > 205) & (sat < 40)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(text, 8)
    keep = np.zeros_like(text)
    for k in range(1, n):  # letters: small, not long thin lines
        if 6 <= st[k, cv2.CC_STAT_HEIGHT] <= 70 and st[k, cv2.CC_STAT_AREA] >= 8:
            keep[lab == k] = 1
    m = cv2.dilate(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.5)
    full = np.zeros(original.shape[:2], np.float32); full[y0:y1, x0:x1] = np.clip(m * 1.4, 0, 1)
    return full

def protect(idx, original, drawn):
    if not in_subtitle(idx):
        return drawn
    m = mask(original)[..., None]
    return (drawn * (1 - m) + original * m).round().astype(np.uint8)

def text_alpha(original):
    """Anti-aliased alpha of the white letters only (no background), from the original."""
    y0, y1, x0, x1 = BOX
    roi = original[y0:y1, x0:x1].astype(np.int16)
    lum = roi.mean(2); sat = roi.max(2) - roi.min(2)
    core = ((lum > 205) & (sat < 40)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(core, 8)
    keep = np.zeros(n, bool)
    keep[1:] = (st[1:, cv2.CC_STAT_HEIGHT] >= 6) & (st[1:, cv2.CC_STAT_HEIGHT] <= 70) & (st[1:, cv2.CC_STAT_AREA] >= 8)
    letters = cv2.dilate(keep[lab].astype(np.uint8), np.ones((3, 3), np.uint8))
    a = np.clip((lum.astype(np.float32) - 120) / (215 - 120), 0, 1) * (sat < 70) * letters
    return a.astype(np.float32)

def protect2(idx, original, drawn, glow=0.55, sigma=3.0):
    """Put the white text back over the DRAWN frame with a made-up dark glow, instead of
    pasting the original background round each letter (which left a fringe of ungraded colour)."""
    if not in_subtitle(idx):
        return drawn
    y0, y1, x0, x1 = BOX
    a = text_alpha(original)
    if a.max() <= 0:
        return drawn
    g = np.clip(cv2.GaussianBlur(cv2.dilate(a, np.ones((5, 5), np.uint8)), (0, 0), sigma) * 1.8, 0, 1) * glow
    out = drawn.astype(np.float32).copy()
    r = out[y0:y1, x0:x1]
    r *= (1 - g)[..., None]
    o = original[y0:y1, x0:x1].astype(np.float32)
    r += (o - r) * a[..., None]
    out[y0:y1, x0:x1] = r
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)
