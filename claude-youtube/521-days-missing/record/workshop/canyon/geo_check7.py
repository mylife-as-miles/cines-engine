exec(open("geo_check5.py").read().split("for (s0, t0")[0])
# bank profiles: edge (12.05, 4.30), toe (t_toe, 0.0)
for t_toe in (8.3, 6.6):
  for (s0, tc, dz, aim, lens) in ((48.0, 13.45, 1.30, (10.0, 1.5, 0.0), 30), (48.0, 13.05, 1.65, (10.0, 2.0, 0.0), 30),
                                   (48.0, 13.0, 1.65, (14.0, 4.0, 0.0), 28), (46.0, 12.95, 1.70, (16.0, 5.0, -0.5), 26)):
    C = w(s0, tc, g.ROAD_Z + dz); A = w(*aim)
    res = []
    for s in (44, 40, 34, 26, 16):
        e = project(C, A, lens, w(s, 12.05, 4.30)); t = project(C, A, lens, w(s, t_toe, 0.0)); r = project(C, A, lens, w(s, 12.74, 5.225))
        res.append(f"s{s}: rail({r[0]:.0f},{r[1]:.0f}) edge({e[0]:.0f},{e[1]:.0f}) toe({t[0]:.0f},{t[1]:.0f}) gap {np.hypot(*(t[:2]-e[:2])):.0f}")
    print(f"toe {t_toe} cam t{tc} z+{dz} lens {lens}: " + "; ".join(res))
