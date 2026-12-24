import sys, math
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages")
import numpy as np
import canyon_river_geo as g
exec(open("geo_check3.py").read().split("gz = float")[0])
gz = float(g.height(-4.0, -11.5))
ss = np.linspace(5, 110, 400)
for dz, aimz, lens in ((2.2, 13.0, 28), (5.2, 12.0, 28), (5.7, 11.0, 28), (6.2, 11.0, 28)):
    C = w(-4.0, -11.5, gz + dz); A = w(105.0, 8.0, aimz)
    rail = np.array([project(C, A, lens, w(s, 12.74, 5.225)) for s in ss])
    edge = np.array([project(C, A, lens, w(s, 13.45, 4.46)) for s in ss])
    far = np.array([project(C, A, lens, w(s, 20.65, 4.45)) for s in ss])
    out = []
    for x in (700, 760, 850, 950, 1100, 1250):
        ry = np.interp(x, rail[::-1,0], rail[::-1,1]) if rail[0,0] > rail[-1,0] else np.interp(x, rail[:,0], rail[:,1])
        fy = np.interp(x, far[::-1,0], far[::-1,1]) if far[0,0] > far[-1,0] else np.interp(x, far[:,0], far[:,1])
        ey = np.interp(x, edge[::-1,0], edge[::-1,1]) if edge[0,0] > edge[-1,0] else np.interp(x, edge[:,0], edge[:,1])
        out.append(f"x{x}: rail {ry:.0f} edge {ey:.0f} far {fy:.0f} vis {max(0, ry-fy):.0f}px")
    print(f"cam z {gz+dz:.2f}:", "; ".join(out))
