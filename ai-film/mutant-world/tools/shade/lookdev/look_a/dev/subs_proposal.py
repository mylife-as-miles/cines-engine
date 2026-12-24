"""Proposal for /dev/shm/mw/lib/subs.py (not applied; the lib is not Look A's to edit).
protect2 puts the burnt-in text back over the DRAWN frame instead of pasting the original's
background round each letter: white text from the source, plus a synthesized dark glow, so the
graded picture runs right up to the letters and there is no fringe of ungraded colour."""
import numpy as np, cv2
from frames import in_subtitle
BOX = (890, 1020, 360, 1560)

def text_alpha(original):
    y0, y1, x0, x1 = BOX
    roi = original[y0:y1, x0:x1].astype(np.int16)
    lum = roi.mean(2); sat = roi.max(2) - roi.min(2)
    core = ((lum > 205) & (sat < 40)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(core, 8)
    keep = np.zeros(n, bool)
    keep[1:] = (st[1:, cv2.CC_STAT_HEIGHT] >= 6) & (st[1:, cv2.CC_STAT_HEIGHT] <= 70) & (st[1:, cv2.CC_STAT_AREA] >= 8)
    letters = cv2.dilate(keep[lab].astype(np.uint8), np.ones((3, 3), np.uint8))
    # anti-aliased letter alpha from the source's own brightness, only on and next to the letters
    a = np.clip((lum.astype(np.float32) - 120) / (215 - 120), 0, 1) * (sat < 70) * letters
    return a.astype(np.float32)

def protect2(idx, original, drawn, glow=0.55, sigma=3.0):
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
