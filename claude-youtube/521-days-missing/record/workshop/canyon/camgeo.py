import sys, numpy as np
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages")
import canyon_river_geo as g

def basis(C, A):
    f = A - C; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return f, r, u

def project(C, A, lens, X, W=1280, H=720):
    f, r, u = basis(np.asarray(C, float), np.asarray(A, float))
    d = np.asarray(X, float) - C
    z = d @ f
    x = (d @ r) / z * lens / 36.0
    y = (d @ u) / z * lens / (36.0 * H / W)
    return np.stack([0.5 + x, 0.5 - y, z], -1)

def w(s, t, z):
    return np.asarray(g.to_world(s, t, z), float)
