import math, sys, json
import numpy as np
def basis(loc, aim):
    f = np.array(aim, float) - np.array(loc, float); f /= np.linalg.norm(f)
    r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return f, r, u
def proj(loc, aim, lens, p, aspect=16/9):
    f, r, u = basis(loc, aim)
    d = np.array(p, float) - np.array(loc, float)
    z = d @ f
    x = (d @ r) / z * lens / 36.0 + 0.5
    y = (d @ u) / z * lens / 36.0 * aspect + 0.5
    return x, y
def solve(loc, lens, p, want, aim0):
    # adjust aim (yaw, pitch) so that p lands at want=(x,y)
    a = np.array(aim0, float); L = np.array(loc, float)
    d = a - L; dist = np.linalg.norm(d)
    yaw = math.atan2(d[1], d[0]); pit = math.asin(d[2] / dist)
    for _ in range(200):
        aim = L + dist * np.array([math.cos(pit)*math.cos(yaw), math.cos(pit)*math.sin(yaw), math.sin(pit)])
        x, y = proj(L, aim, lens, p)
        ex, ey = x - want[0], y - want[1]
        if abs(ex) < 1e-4 and abs(ey) < 1e-4: break
        yaw -= ex * 0.5 * 36 / lens; pit += ey * 0.5 * 36 / lens / (16/9)
    return [round(v, 3) for v in aim]
cfg = json.loads(sys.argv[1])
for name, c in cfg.items():
    aim = solve(c["loc"], c["lens"], c["p"], c["want"], c.get("aim0", c["p"]))
    out = {k: [round(v, 2) for v in proj(c["loc"], aim, c["lens"], q)] for k, q in c.get("show", {}).items()}
    print(name, "aim", [float(v) for v in aim], {k: [float(a) for a in v] for k, v in out.items()})
