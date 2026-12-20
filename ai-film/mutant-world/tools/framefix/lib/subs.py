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
