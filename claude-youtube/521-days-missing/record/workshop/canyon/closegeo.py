import os, sys, math
H = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path.insert(0, os.path.join(H, "..", "..", "noir-kit")); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "stages"))
import numpy as np
import canyon_river as cr
import canyon_river_geo as g
cfg = cr.CAMERAS["water_close"]
cf = cr._card_frame(cfg["loc"], cfg["aim"], cfg["lens"], 6.0)
g0 = cr._glass_mirror_local(cf, cfg["loc"], cr.PH_CLOSE, cr.YAW_CLOSE, cr.CLOSE_TILT)
dvec = cf["local"](0.20, 0.10) - cf["local"](0.50, 0.56)
dn = dvec / np.linalg.norm(dvec)
width = 2.2 * np.linalg.norm(dvec)
a = g0 + dn * 0.05 * width
print("C", np.round(cfg["loc"], 3), "PH", np.round(cr.PH_CLOSE, 3), "dist", np.linalg.norm(np.asarray(cfg["loc"]) - cr.PH_CLOSE))
print("width", width, "g0", g0, "a", a)
cs = cr.CLOSE_RING_ST
R = cr.RINGS["close"]
print("par grid (water mirror) / r grid / env")
rows_p, rows_r = [], []
for iy in np.linspace(0.02, 0.98, 10):
    lp, lr = [], []
    for ix in np.linspace(0.02, 0.98, 16):
        S, rd = cf["ray"](ix, iy)
        loc = cf["hit"](S, rd)
        par = (loc - a) @ dn / width
        s, t = [float(q[0]) for q in g.world_to_st(S[0], S[1])]
        r = math.hypot(s - cs[0], t - cs[1])
        lp.append(f"{par:+.2f}"); lr.append(f"{r:.2f}")
    rows_p.append(" ".join(lp)); rows_r.append(" ".join(lr))
print("\n".join(rows_p)); print(); print("\n".join(rows_r))
S0 = cr.surface_point(np.asarray(cfg["loc"], float), cr.PH_CLOSE)
print("phone surface st", g.world_to_st(S0[0], S0[1]), "ring centre", cs)
pc = cr.project(np.asarray(cfg["loc"], float), cfg["aim"], cfg["lens"], np.asarray(g.to_world(cs[0], cs[1], 0.0), float))
print("ring centre in frame", pc)
print("glass corners par (rim at a = g0 + 0.05 w):")
for q in cr.phone_corners_world(cr.PH_CLOSE, cr.YAW_CLOSE, cr.CLOSE_TILT, w=0.068, l=0.146):
    gl = cr._glass_mirror_local(cf, cfg["loc"], q, cr.YAW_CLOSE, cr.CLOSE_TILT)
    print("  ", round(float((gl - a) @ dn / width), 3), "frame", np.round(cr.project(np.asarray(cfg["loc"], float), cfg["aim"], cfg["lens"], cr.surface_point(np.asarray(cfg["loc"], float), q))[:2], 3))
print("centre", round(float((g0 - a) @ dn / width), 3))
