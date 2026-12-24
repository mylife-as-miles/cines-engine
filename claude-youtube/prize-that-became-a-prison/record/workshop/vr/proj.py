import numpy as np
def proj(loc, aim, lens, pts, W=1280, H=720, sensor=36.0):
    loc, aim = np.array(loc, float), np.array(aim, float)
    f = aim - loc; f /= np.linalg.norm(f)
    up = np.array([0, 0, 1.0])
    r = np.cross(f, up); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    out = []
    for p in pts:
        d = np.array(p, float) - loc
        z = d @ f
        x = (d @ r) / z * lens / sensor * W
        y = (d @ u) / z * lens / sensor * W
        out.append((round(W / 2 + x), round(H / 2 - y), round(z, 2)))
    return out
if __name__ == "__main__":
    import sys
