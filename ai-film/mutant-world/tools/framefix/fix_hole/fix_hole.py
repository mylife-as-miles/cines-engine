"""Palm repair and dialogue shot (master v2 frames 2175-2196): take Lucy and her oil
out of the view through the stabbed palm, and out of the finger gap at top left
(2175-2178), so only the field, the track and the sky show through.

FRAMES  sorted frame indices this module changes.
apply(idx, rgb) -> fixed frame (uint8 1080x1920x3 RGB as given by frames.read).
Frames outside FRAMES are returned untouched. Deterministic: every change is a
stored patch (fill colour + alpha, built in dev/ from a clean plate of the field
assembled from the shot's own frames), composited with integer maths, then the
burned-in subtitle is copied back from the original with subs.protect.
"""
import os, sys, json
import numpy as np, cv2

_HERE = os.path.dirname(os.path.abspath(__file__))
_LIB = '/dev/shm/mw/lib'
if _LIB not in sys.path:
    sys.path.insert(0, _LIB)
import subs  # noqa: E402

_ASSETS = os.path.join(_HERE, 'assets')
with open(os.path.join(_ASSETS, 'index.json')) as _f:
    _INDEX = {int(k): v for k, v in json.load(_f).items()}
FRAMES = sorted(_INDEX)
_CACHE = {}


def _patch(name):
    if name not in _CACHE:
        bgra = cv2.imread(os.path.join(_ASSETS, name), cv2.IMREAD_UNCHANGED)
        if bgra is None or bgra.ndim != 3 or bgra.shape[2] != 4:
            raise IOError('fix_hole: bad patch ' + name)
        fill = np.ascontiguousarray(bgra[:, :, 2::-1]).astype(np.uint32)
        alpha = bgra[:, :, 3].astype(np.uint32)[..., None]
        _CACHE[name] = (fill, alpha)
    return _CACHE[name]


def apply(idx, rgb):
    idx = int(idx)
    if idx not in _INDEX:
        return rgb
    e = _INDEX[idx]
    fill, a = _patch(e['file'])
    x, y = e['x'], e['y']
    h, w = a.shape[:2]
    src = np.asarray(rgb)
    out = src.copy()
    roi = src[y:y + h, x:x + w].astype(np.uint32)
    out[y:y + h, x:x + w] = ((roi * (255 - a) + fill * a + 127) // 255).astype(np.uint8)
    return subs.protect(idx, src, out)
