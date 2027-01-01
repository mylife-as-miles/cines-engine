"""romania_table_flame: one candle flame as a small cloud of glowing soot and blue gas, looked through along every line of sight. Worked out at the desk
(numpy and numba), scene linear, so it stands in the kept light of a render with the same lens as everything else.

The method, and much of the arithmetic of `_through`, is from glsl-studies, thermal/lib/04_laminar_to_turbulent_candle_flame.glsl, MIT licence,
Copyright (c) 2026 Gokay Aydogan (notice: gfx/THIRD_PARTY.md). Changed here: quiet air, a time that never repeats, our own lean and size, straight lines of sight.
"""
import math

import numba as nb
import numpy as np


@nb.njit(fastmath=True, cache=False)
def _step(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


@nb.njit(fastmath=True, cache=False)
def _bell(x):
    return math.exp(-x * x)


@nb.njit(parallel=True, fastmath=True, cache=False)
def _through(X, Y, right, up, fwd, phase, draft, strength, height, lx, ly, sway, N):
    """X, Y: where each line of sight passes, in the flame's own units (1.11 high), right and up of its foot. right, up, fwd: the camera's, as (x, height, y)."""
    h_, w_ = X.shape
    out = np.zeros((h_, w_, 3), np.float32)
    half = 0.52
    dt = 2 * half / N
    for j in nb.prange(h_):
        for i in range(w_):
            r0 = g0 = b0 = 0.0
            tr = 1.0
            for n in range(N):
                s = -half + (n + 0.5) * dt
                px = X[j, i] * right[0] + Y[j, i] * up[0] + s * fwd[0]
                py = X[j, i] * right[1] + Y[j, i] * up[1] + s * fwd[1]
                pz = X[j, i] * right[2] + Y[j, i] * up[2] + s * fwd[2]
                h = py / height
                if h < 0.0 or h > 1.18:
                    continue
                a, b = h * 6.1 - 3 * phase, h * 10 - 5 * phase
                k = h * h / (1 + 2.3 * max(0.0, h - 0.66) ** 2)
                qx = px - k * (0.050 * math.sin(a) + lx + sway + draft * (0.111 * math.sin(b) + 0.029 * math.sin(1.7 * h + 2 * b)))
                qy = pz - k * (0.030 * math.cos(a) + ly + draft * 0.07 * math.cos(b))
                eddy = 1.18 * draft * _step(0.24, 0.88, h)
                u = h * 13 - phase * 6
                qx, qy = qx + eddy * 0.031 * math.sin(u + qy * 15), qy + eddy * 0.031 * math.sin(1.4 * h + u * 2 + qx * 15)
                r = math.sqrt(qx * qx + qy * qy)
                if r > 0.32:
                    continue
                pulse = math.sin(u + 1.6 * math.sin(h * 4 - phase * 2))
                R = 0.194 * math.sqrt(1 - math.exp(-14 * h)) * max(0.0, 1 - h) * (1 + eddy * 0.39 * pulse) + 0.033 * eddy * _bell((h - 0.94) / 0.105) * pulse
                edge = r - R
                blue = _bell((edge - 0.005) / 0.0115) * _step(0.0, 0.047, h) * (1 - _step(0.12, 0.32, h))
                vapour = 0.158 * (1 - _step(0.105, 0.43, h - 0.30 * qx))
                hot = _step(0.118, 0.325, h + 0.28 * qx - 0.42 * qy + 0.025 * math.sin(u) * draft + 0.048 * (r / 0.15) ** 2) * _step(-0.024, 0.024, r - vapour)
                soot = hot * (1 - _step(-0.022, 0.003, edge)) * _step(0.0, 0.038, R) * (1 - _step(0.975, 1.12, h))
                heat = _bell((h - 0.42) / 0.35) * (1 - 0.33 * _step(-0.06, 0.0, edge))
                e = soot * (11 + 10 * heat) * strength
                r0 += tr * dt * (e + 0.045 * blue)
                g0 += tr * dt * (e * (0.225 + 0.405 * heat) + 0.30 * blue)
                b0 += tr * dt * (e * (0.012 + 0.180 * heat) + 1.90 * blue)
                tr *= math.exp(-dt * (1.65 * soot + 0.18 * blue))
            out[j, i, 0], out[j, i, 1], out[j, i, 2] = r0, g0, b0
    return out


def look(X, Y, cam, state, lean):
    """X right, Y up of the foot, in units of a flame 1.11 high. state: romania_table_alive.flame_state; lean: (x, y) in the room."""
    turn = lambda v: np.array((v[0], v[2], v[1]), np.float64)
    return _through(X.astype(np.float32), Y.astype(np.float32), turn(cam["right"]), turn(cam["up"]), turn(cam["fwd"]), state["phase"], state["draft"], state["strength"], 1.11 * state["high"],
                    1.11 * float(lean[0]), 1.11 * float(lean[1]), 1.11 * state["sway"], 72)
