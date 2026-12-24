import sys, math
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages")
import numpy as np
import canyon_river_geo as g
ASPECT = 720/1280
def basis(C, A):
    f = np.asarray(A, float) - C; f /= np.linalg.norm(f)
    r = np.cross(f, (0,0,1.0)); r /= np.linalg.norm(r)
    return f, r, np.cross(r, f)
def project(C, A, lens, X):
    C = np.asarray(C, float); f, r, u = basis(C, A); d = np.asarray(X, float) - C; z = d @ f
    return np.array([(0.5 + (d @ r)/z*lens/36)*1280, (0.5 - (d @ u)/z*lens/(36*ASPECT))*720, z])
def w(s,t,z): return np.asarray(g.to_world(s,t,z), float)
gz = float(g.height(-4.0, -11.5))
for dz, aimz in ((2.2, 13.0), (4.7, 13.0), (5.2, 12.0), (5.7, 12.0)):
    C = w(-4.0, -11.5, gz + dz); A = w(105.0, 8.0, aimz)
    print(f"cam z {gz+dz:.2f} aim z {aimz}")
    for s in (20, 40, 60, 80, 100):
        rt = project(C, A, 28, w(s, 12.74, 5.225)); el = project(C, A, 28, w(s, 13.45, 4.45)); fe = project(C, A, 28, w(s, 20.65, 4.45))
        cl = project(C, A, 28, w(s, 18.0, 4.45))
        print(f"  s={s}: rail top y={rt[1]:.0f} x={rt[0]:.0f}; edge line y={el[1]:.0f}; lane centre y={cl[1]:.0f}; far edge y={fe[1]:.0f}")
    car = project(C, A, 28, w(104, 18.75, 4.45+0.9)); print("  car", car[:2])
    wat = project(C, A, 28, w(10, 0, 0)); print("  water s10 t0", wat[:2])
