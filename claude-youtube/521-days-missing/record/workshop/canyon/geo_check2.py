import sys, math
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages")
import numpy as np
import canyon_river_geo as g
def w(s,t,z): return np.asarray(g.to_world(s,t,z), float)
C = w(-62.0, 13.75, g.ROAD_Z + 0.70)
for s in (104, 106, 108, 110):
    th = g.heading(s) + math.radians(0)
    car = w(s, 18.75, g.ROAD_Z)
    for dx in (-0.95, 0.95):
        for dy in (-2.4, 2.4):
            for dz in (0.3, 1.0, 1.7):
                p = car + np.array([dx*math.cos(th) + dy*math.sin(th), -dx*math.sin(th) + dy*math.cos(th), dz])
                clear, pts, h = g.sight_clear(C, p, steps=1500)
                if not clear:
                    i = np.argmax(h - pts[:,2]); ss, tt = g.world_to_st(pts[i:i+1,0], pts[i:i+1,1])
                    print(f"s={s} corner dx={dx} dy={dy} dz={dz}: blocked by {h[i]-pts[i,2]:.2f} m at s={ss[0]:.1f} t={tt[0]:.2f}")
