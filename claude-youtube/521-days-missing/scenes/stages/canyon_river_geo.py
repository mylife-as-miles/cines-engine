"""Geometry of the canyon (numpy only, no bpy): the river's bending centre line, the lateral profile of the canyon
(river, rip-rap bank, guardrail, road, rock cut, cliffs, forested far slope) and its noise, so the set, the cameras
and the line-of-sight checks all use one description.

Coordinates along the canyon: s (metres along the river's centre line, 0 at the water camera's stretch, + is up the
road, the way the vehicle drives) and t (metres to the right of the centre line looking along +s: the road side).
World: Z up, the water at z = 0.
"""
import math

import numpy as np

DS = 1.5
S0, S1 = -320.0, 820.0
ROAD_Z = 4.45            # road surface at its edges (crown adds a few cm)
RAIL_T = 12.78           # traffic face of the W-beam
POST_T = 12.50           # post centre (behind the rail, on the river side)
LANE_T = (13.25, 16.95, 20.65)   # road edge, centre line, road edge
EDDY = (30.0, 5.6)       # (s, t): where the rings spread, slack water a metre out from the rip-rap toe


# ---------------------------------------------------------------- the bending centre line
def _kappa(s):
    k = np.zeros_like(s)
    def bump(c, w, v):
        return v * np.exp(-((s - c) / w) ** 2)
    k += bump(-150, 70, -1 / 300)      # a long easy left bend behind the cameras
    k += bump(128, 52, 1 / 86)         # the right bend round the rock spur, where the road leaves sight
    k += bump(330, 80, -1 / 140)       # then back left
    k += bump(560, 90, 1 / 170)
    return k


_S = np.arange(S0, S1 + DS / 2, DS)
_K = _kappa(_S)
_TH = np.cumsum(_K) * DS
_TH -= np.interp(0.0, _S, _TH)
_X = np.cumsum(np.sin(_TH)) * DS
_Y = np.cumsum(np.cos(_TH)) * DS
_X -= np.interp(0.0, _S, _X)
_Y -= np.interp(0.0, _S, _Y)


def frame(s):
    """Centre point (x, y), heading angle (0 = +Y, positive turns right)."""
    s = np.asarray(s, float)
    return np.interp(s, _S, _X), np.interp(s, _S, _Y), np.interp(s, _S, _TH)


def to_world(s, t, z=0.0):
    x, y, th = frame(s)
    t = np.asarray(t, float)
    return np.stack(np.broadcast_arrays(x + t * np.cos(th), y - t * np.sin(th), np.asarray(z, float) + 0 * t), -1)


def heading(s):
    return float(frame(s)[2])


# ---------------------------------------------------------------- noise (value noise, fbm), deterministic
_rs = np.random.RandomState(7)
_PERM = _rs.permutation(1024)
_VAL = _rs.rand(1024) * 2 - 1


def _hash(ix, iy, iz):
    h = _PERM[(ix * 73856093 ^ iy * 19349663 ^ iz * 83492791) & 1023]
    return _VAL[h]


def vnoise(x, y, z=0.0):
    x, y, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(z, float))
    ix, iy, iz = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64), np.floor(z).astype(np.int64)
    fx, fy, fz = x - ix, y - iy, z - iz
    ux, uy, uz = (fx * fx * (3 - 2 * fx)), (fy * fy * (3 - 2 * fy)), (fz * fz * (3 - 2 * fz))
    out = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (ux if dx else 1 - ux) * (uy if dy else 1 - uy) * (uz if dz else 1 - uz)
                out = out + w * _hash(ix + dx, iy + dy, iz + dz)
    return out


def fbm(x, y, z=0.0, octaves=5, gain=0.5, lac=2.03):
    a, f, tot = 1.0, 1.0, 0.0
    for o in range(octaves):
        tot = tot + a * vnoise(np.asarray(x) * f + 17.1 * o, np.asarray(y) * f - 5.3 * o, np.asarray(z) * f + 3.7 * o)
        a *= gain
        f *= lac
    return tot


# ---------------------------------------------------------------- the canyon's cross-section
# the road-side bank (fix round 1): a rip-rap embankment at about 1.27:1 (38 degrees) from the shoulder (t 12.05,
# z 4.30) down to its toe in the water at t 6.6, so the drop from the road to the river shows from the rail; it was
# 49 degrees, steeper than the eye line from the road, and could not be seen
_PT = np.array([-330, -230, -165, -125, -92, -66, -48, -34, -22, -14, -10.6, -9.1, -8.0, -5, 0, 4.6, 6.0, 6.6, 8.0,
                9.5, 11.0, 11.7, 12.05, 13.25, 20.65, 21.4, 22.0, 22.7, 23.6, 25.0, 27.5, 31.5, 37.0, 45.0, 57.0, 74.0,
                100.0, 140.0, 200.0, 330.0])
_PZ = np.array([380, 330, 255, 195, 135, 92, 45, 17, 9.0, 5.0, 2.0, 0.55, -0.35, -0.95, -1.25, -1.0, -0.42, 0.02, 1.12,
                2.30, 3.48, 4.03, 4.30, 4.40, 4.40, 4.22, 4.10, 4.30, 5.2, 9.0, 17.0, 31.0, 50.0, 74.0, 102.0, 138.0,
                178.0, 225.0, 290.0, 380.0])
BANK_TOE_T = 6.6         # where the rip-rap meets the water

# sample spacing across the canyon: fine where the camera looks closely, coarse far off
T_SAMPLES = np.unique(np.concatenate([
    np.linspace(-330, -70, 40), np.linspace(-70, -14, 46), np.linspace(-14, -7, 12), np.linspace(-7, 7, 15),
    np.linspace(5.6, 12.05, 30), [13.25, 15.0, 17.0, 19.0, 20.65, 21.4, 22.0, 22.7],
    np.linspace(23.2, 60, 64), np.linspace(60, 330, 34)]))


def cliff_push(s):
    """How far the right-hand cliffs stand back from the rock cut, varying along the canyon (never closer)."""
    return 3.5 + 3.5 * vnoise(np.asarray(s) / 55.0, 4.2) + 2.0 * vnoise(np.asarray(s) / 19.0, 9.1)


def height(s, t):
    """Terrain height (without the road and water meshes) at (s, t). Vectorised."""
    s, t = np.broadcast_arrays(np.asarray(s, float), np.asarray(t, float))
    # the rock cut keeps its foot at the road; the cliff above it stands back by a varying amount
    push = np.where(t > 25.0, np.clip((t - 25.0) / 6.0, 0, 1) * cliff_push(s), 0.0)
    left_push = np.where(t < -14, np.clip((-14 - t) / 10.0, 0, 1) * (4.0 * vnoise(s / 70.0, 1.3)), 0.0)
    z = np.interp(t - push + left_push, _PT, _PZ)
    # noise: none on the road and shoulders, a little on the banks, a lot on the cliffs and slopes
    amp = np.interp(t, [-330, -60, -16, -10, -8.6, -6.5, 5.0, 7.0, 10, 11.4, 12.0, 22.2, 22.9, 24.5, 32, 330],
                       [26, 10, 3.2, 1.0, 0.7, 0.2, 0.2, 0.35, 0.3, 0.2, 0.0, 0.0, 0.15, 1.6, 5.0, 26])
    n = fbm(s / 38.0, t / 30.0, 0.0, octaves=6)
    # limestone ledges: a terraced component on the steep faces
    ledge = np.floor(z / 7.0 + 0.6 * vnoise(s / 25.0, z / 13.0)) * 7.0
    steep = np.interp(np.abs(t), [0, 24, 30, 330], [0, 0, 0.18, 0.25])
    # finer relief: spurs, gullies and outcrops so no slope reads as one smooth plane
    n = n + 0.45 * fbm(s / 11.0, t / 9.0, 5.0, octaves=4)
    gully = np.abs(vnoise(s / 17.0 + t / 90.0, 2.5, 8.0))
    n = n - 0.5 * np.clip(np.abs(t) - 14.0, 0, 1) * (0.5 - gully)
    z = z + amp * n
    z = z * (1 - steep) + steep * (ledge + amp * n)
    return z


def tree_slots(seed=11):
    """(s, t, z, height, radius, variant) for conifers: dense on the far slope and the bank tops, sparse on ledges."""
    rs = np.random.RandomState(seed)
    out = []
    n = 30000
    s = rs.uniform(-300, 800, n)
    t = np.concatenate([rs.uniform(-150, -10.4, int(n * 0.72)), rs.uniform(26, 230, n - int(n * 0.72))])
    rs.shuffle(t)
    z = height(s, t)
    dz = (height(s, t + 1.0) - height(s, t - 1.0)) / 2.0
    slope = np.degrees(np.arctan(np.abs(dz)))
    dens = np.where(t < 0, np.interp(slope, [0, 30, 48, 60], [1.0, 0.95, 0.45, 0.06]),
                    np.interp(slope, [0, 30, 50, 62], [0.75, 0.55, 0.12, 0.02]))
    clump = 0.5 + 0.5 * vnoise(s / 28.0, t / 28.0, 5.0)
    keep = rs.rand(n) < dens * np.clip(clump * 1.35, 0, 1)
    # nothing on the road, the shoulders, the rail or in the water
    keep &= (t < -10.4) | (t > 26.0)
    for i in np.nonzero(keep)[0]:
        h = rs.uniform(9.0, 24.0) * (0.75 if t[i] > 0 else 1.0)
        out.append((s[i], t[i], z[i] - 0.3, h, h * rs.uniform(0.16, 0.23), rs.randint(0, 5)))
    return out


def sight_clear(a, b, steps=400, clearance=0.0):
    """True if the straight line from world point a to world point b stays above the terrain (s, t lookup by search)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    pts = a[None, :] + (b - a)[None, :] * np.linspace(0.02, 0.98, steps)[:, None]
    s, t = world_to_st(pts[:, 0], pts[:, 1])
    return bool(np.all(pts[:, 2] > height(s, t) + clearance)), pts, height(s, t)


def world_to_st(x, y):
    """Nearest point on the centre line for each (x, y): s and the signed lateral offset t."""
    x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float))
    d2 = (x[:, None] - _X[None, :]) ** 2 + (y[:, None] - _Y[None, :]) ** 2
    i = np.argmin(d2, axis=1)
    th = _TH[i]
    dx, dy = x - _X[i], y - _Y[i]
    s = _S[i] + dx * np.sin(th) + dy * np.cos(th)
    t = dx * np.cos(th) - dy * np.sin(th)
    return s, t
