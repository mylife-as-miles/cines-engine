import sys, math
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages")
import numpy as np
import canyon_river_geo as g
exec(open("geo_check3.py").read().split("gz = float")[0])
ss = np.linspace(5, 125, 500)
def strip(C, A, lens):
    rail = np.array([project(C, A, lens, w(s, 12.74, 5.225)) for s in ss])
    far = np.array([project(C, A, lens, w(s, 20.65, 4.45)) for s in ss])
    edge = np.array([project(C, A, lens, w(s, 13.45, 4.46)) for s in ss])
    out = []
    for x in (650, 700, 800, 900, 1000, 1150, 1250):
        def at(arr):
            o = np.argsort(arr[:,0]); return np.interp(x, arr[o,0], arr[o,1])
        ry, fy, ey = at(rail), at(far), at(edge)
        out.append(f"x{x}: rail {ry:.0f} edge {ey:.0f} far {fy:.0f} vis {max(0, ry-fy):.0f}")
    return "; ".join(out)
for (s0, t0, dz, lens, A) in ((-4, -11.5, 2.2, 28, (105, 8, 13)), (-8, -16.0, 1.7, 28, (105, 8, 11)), (-10, -19.0, 1.7, 28, (105, 8, 10)),
                              (-12, -22.0, 1.7, 28, (105, 8, 9)), (-6, -14.5, 1.7, 28, (105, 8, 11))):
    z = float(g.height(s0, t0)) + dz
    C = w(s0, t0, z); Aw = w(*A)
    print(f"cam s{s0} t{t0} z{z:.2f}:", strip(C, Aw, lens))
    car = project(C, Aw, lens, w(104, 18.75, 5.3)); wat = project(C, Aw, lens, w(30, 6.35, 0)); print("   car", car[:2].round(), "eddy", wat[:2].round())
