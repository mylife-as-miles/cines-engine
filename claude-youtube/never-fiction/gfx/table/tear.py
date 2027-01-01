"""The one tear of the film, in millimetres. The slip with the time of the arrest on it is torn lengthwise; both halves are
made from the same curve, so they fit each other and nothing else. Used by the printed textures (prints.py), by the
Blender stage (scenes/stages/evidence_table.py) and by the moving renderer. Plain numpy, no Blender, no skia."""
import numpy as np

W, H = 84.0, 36.0            # the whole slip
PAD = 4.0                    # the textures reach this far past the slip
SEED = 342


def noise1(x, wl, seed):
    """Smooth noise in -1..1 along x with features about `wl` long."""
    x = np.asarray(x, float) / wl + 1000.0
    i = np.floor(x).astype(int); u = x - i
    r = np.random.default_rng(seed).uniform(-1, 1, 4096)
    a, b, c, d = (r[(i + k) % 4096] for k in (-1, 0, 1, 2))
    return np.clip(b + .5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a))), -1.2, 1.2)


def tear(x):
    """Where the back of the paper parted (y at x): the edge of the upper half."""
    return (-0.55 + .010 * np.asarray(x, float) + 1.35 * noise1(x, 31, SEED) + .62 * noise1(x, 9.5, SEED + 1) + .26 * noise1(x, 3.1, SEED + 2)
            + .11 * noise1(x, 1.05, SEED + 3) + .05 * noise1(x, .38, SEED + 4))


def band(x):
    """How far beyond it the printed face held on to the lower half: the white band along the upper half's tear."""
    return np.clip(.75 + .80 * noise1(x, 14, SEED + 5) + .38 * noise1(x, 3.6, SEED + 6) + .16 * noise1(x, .9, SEED + 7), .10, 2.3)


def face(x):
    """Where the printed face parted: the edge of the lower half."""
    return tear(x) + band(x)
