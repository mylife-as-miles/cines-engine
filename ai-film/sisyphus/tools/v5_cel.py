"""Flat cel paint and weighted outlines for the colour drawings in SISYPHUS C1.

Use cel(bgr, n) on each new drawing from C1_2d.mp4, before holding it.
The source already draws the lit side and the shadow as separate shapes.
A fixed paint table flattens small colour variations inside those shapes and
preserves intermediate colours along their antialiased edges. No per-frame
clustering, so paint colours stay put even as the camera pulls back.
"""
import cv2
import numpy as np


# Reference colours in the take and the paint that replaces each (RGB).
# The stone has clay and rust paints, the skin has ochre and umber.
_PAINTS = [
    ((9, 6, 5), (13, 11, 12)),           # contour
    ((28, 24, 21), (30, 25, 23)),        # hair
    ((52, 43, 37), (53, 41, 37)),        # wrap, shade
    ((73, 60, 51), (81, 62, 51)),        # wrap
    ((62, 65, 61), (60, 64, 63)),        # cast shadow
    ((91, 95, 89), (103, 108, 101)),     # slope
    ((165, 167, 166), (185, 188, 186)),  # sky
    ((235, 224, 208), (247, 237, 217)),  # sclera
    ((109, 57, 41), (124, 57, 40)),      # stone, shade
    ((150, 84, 59), (175, 93, 64)),      # stone
    ((129, 68, 46), (143, 68, 45)),      # stone, close-up
    ((170, 114, 80), (187, 127, 87)),    # temple, reflected light
    ((123, 82, 59), (130, 82, 56)),      # skin, deep shade
    ((149, 101, 71), (149, 94, 63)),     # skin, shade
    ((181, 127, 91), (199, 141, 95)),    # skin
]


# Sampled colours at 190, 200, 210 and 220 as the colour drains.
# Follow the four big planes so their values never cross unrelated paints.
_DRAIN = [
    [(91, 95, 89), (107, 111, 105), (132, 135, 130), (159, 162, 159)],
    [(165, 167, 166), (176, 178, 178), (189, 191, 191), (205, 207, 207)],
    [(109, 57, 41), (119, 69, 52), (136, 92, 75), (158, 124, 110)],
    [(150, 84, 59), (157, 96, 72), (170, 114, 92), (188, 140, 123)],
]


def _drain_paints(n):
    t = (n - 190) / 10
    i = min(int(t), 2)
    for index, colours in zip((5, 6, 8, 9), _DRAIN):
        src = np.array(colours[i]) * (1 - (t - i)) + np.array(colours[i + 1]) * (t - i)
        old, new = _PAINTS[index]
        yield src, src + np.subtract(new, old)


def _paint_table(paints=_PAINTS):
    # Red and green distinguish the pigments in this specific muted palette.
    # Soft weights go to zero 22 levels from each paint sample.
    g, r = np.indices((256, 256), dtype=np.float32)
    weight = np.zeros_like(g)
    paint = np.zeros((256, 256, 3), np.float32)
    for (sr, sg, _), rgb in paints:
        distance = np.hypot(r - float(sr), g - float(sg))
        w = np.clip((22 - distance) / 13, 0, 1)
        w = (w * w * (3 - 2 * w)) ** 2
        weight += w
        paint += w[..., None] * np.array(rgb[::-1], np.float32)
    paint /= np.maximum(weight[..., None], 1e-6)
    # Premultiply so the two tables can dissolve without darkening the
    # pixels where only one of them calls for paint.
    weight = np.clip(weight, 0, 1)
    premul = np.rint(paint * weight[..., None]).astype(np.uint8)
    return premul, np.rint(weight * 255).astype(np.uint8)


_PAINT, _STRENGTH = _paint_table()
_NIB = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))


def cel(frame, n):
    """Style one uint8 BGR drawing at C1 frame n, without changing geometry."""
    if n >= 250:
        return frame
    y = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    if n < 220:
        # Let the take's own drain carry the colour away.
        t = np.clip((n - 190) / 30, 0, 1)
        strength = 1 - t * t * (3 - 2 * t)
        _, g, r = cv2.split(frame)
        p, w = _PAINT, _STRENGTH
        if n > 190:
            p2, w2 = _paint_table(_drain_paints(n))
            mix = min(1, (n - 190) / 12)
            p = cv2.addWeighted(p, 1 - mix, p2, mix, 0)
            w = cv2.addWeighted(w, 1 - mix, w2, mix, 0)
            p = cv2.convertScaleAbs(p, alpha=strength)
            w = cv2.convertScaleAbs(w, alpha=strength)
        x, z = r.astype(np.float32), g.astype(np.float32)
        paint = cv2.remap(p, x, z, cv2.INTER_NEAREST)
        alpha = cv2.remap(w, x, z, cv2.INTER_NEAREST)
        keep = cv2.cvtColor(cv2.bitwise_not(alpha), cv2.COLOR_GRAY2BGR)
        frame = cv2.add(paint, cv2.multiply(frame, keep, scale=1/255))
    # Add a fraction of a pixel along the source's darkest contours.
    # This keeps the fingers separate and the brush tips tapered.
    low = cv2.erode(y, _NIB)
    edge = cv2.subtract(y, low)
    edge = cv2.multiply(edge, cv2.subtract(64, low), scale=1/64)
    pen = 0.45 * min(1, max(0, (n - 22) / 44), (250 - n) / 16)
    return cv2.subtract(frame, cv2.cvtColor(cv2.convertScaleAbs(edge, alpha=pen), cv2.COLOR_GRAY2BGR))
