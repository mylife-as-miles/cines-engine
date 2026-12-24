import sys, math
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages")
import numpy as np
import canyon_river_geo as g
for s in (0, 50, 100, 128, 160, 200, 250, 300, 400, 500, 700):
    print(s, round(math.degrees(g.heading(s)),1), np.round(g.to_world(s,0,0),1))
a = np.asarray(g.to_world(40,0,0)); 
for s in (200, 300, 400):
    b = np.asarray(g.to_world(s,0,0)); d = b-a; print("dir 40->", s, np.round(d/np.linalg.norm(d),3), "az", round(math.degrees(math.atan2(d[0], d[1])),1))
