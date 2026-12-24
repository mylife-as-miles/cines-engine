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
    return np.array([0.5 + (d @ r)/z*lens/36, 0.5 - (d @ u)/z*lens/(36*ASPECT), z])
def w(s,t,z): return np.asarray(g.to_world(s,t,z), float)
# away camera
C = w(-62.0, 13.75, g.ROAD_Z + 0.70); A = w(117.0, 18.6, g.ROAD_Z + 6.3)
for s in (104, 106, 108, 110, 112, 117):
    th = g.heading(s)
    fwd = np.array([math.sin(th), math.cos(th), 0])
    car = w(s, 18.75, g.ROAD_Z)
    v = car - C; v[2] = 0; v /= np.linalg.norm(v)
    ang = math.degrees(math.acos(np.clip(fwd @ v, -1, 1)))
    # car corners
    ok = True
    for dx in (-0.95, 0.95):
        for dy in (-2.4, 2.4):
            for dz in (0.3, 1.7):
                # local -> world
                p = car + np.array([dx*math.cos(th) + dy*math.sin(th), -dx*math.sin(th) + dy*math.cos(th), dz])
                clear, _, _ = g.sight_clear(C, p, steps=600, clearance=0.0)
                ok &= clear
    ss, tt = g.world_to_st(np.array([car[0]]), np.array([car[1]]))
    print(f"s={s} heading={math.degrees(th):.1f} rear-vs-view angle={ang:.1f} sight_clear={ok} px={project(C,A,135,car)[:2]*[1280,720]}")
# cliff height near lane
for s in (104,108,112,117,122):
    print(s, [round(float(g.height(s, t)),2) for t in (20.65, 21.4, 22.0, 22.7, 23.6, 25.0, 27.5)])
# road camera: current
gz = float(g.height(-4.0, -11.5)); print("road cam ground z", gz)
