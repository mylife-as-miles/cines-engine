"""Fix for the catching palm in "Second heel hook and catch" (master v2 frame 2722).

The cleanup pass had painted a flat vector palm with zigzag shading over the take's
morph frame (take A2 frame 561, where the take itself has no clean hand). Frame 2722
is replaced in its palm region by a redrawing made in code (build_patch.py): rounded
finger ends with one even ink line, a rounded thumb and smooth heel, two-tone cel
shading matched to the clean Gaku drawings at 2724+, thin tapered creases, the take's
orange smudge around the old palm repainted as sky, and the dark sleeve shape below
carried up so the heel meets it with no gap. The catch keeps its timing: only the
drawing on 2722 changes; 2721 and 2723 are untouched.

FRAMES      sorted list of master frame indices this module changes
apply(i, rgb)  rgb: uint8 (1080, 1920, 3) RGB from frames.read; returns the fixed frame
               (frames outside FRAMES are returned untouched). Deterministic.
"""
import os
import numpy as np
import cv2

FRAMES = [2722]
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROI = (0, 780, 230, 1360)  # y0, y1, x0, x1 (must match build_patch.ROI)
_PATCH = None


def _patch():
    global _PATCH
    if _PATCH is None:
        bgra = cv2.imread(os.path.join(_HERE, 'catch_2722_patch.png'), cv2.IMREAD_UNCHANGED)
        if bgra is None or bgra.shape[2] != 4:
            raise FileNotFoundError('catch_2722_patch.png missing next to fix_catch.py')
        rgb = cv2.cvtColor(bgra[..., :3], cv2.COLOR_BGR2RGB)
        _PATCH = (rgb, bgra[..., 3] > 0)
    return _PATCH


def apply(idx, rgb):
    if idx not in FRAMES:
        return rgb
    prgb, mask = _patch()
    y0, y1, x0, x1 = _ROI
    out = np.array(rgb, dtype=np.uint8, copy=True)
    roi = out[y0:y1, x0:x1]
    roi[mask] = prgb[mask]
    return out
