exec(open("geo_check5.py").read().split("for (s0, t0")[0])
C = w(-62.0, 13.75, g.ROAD_Z + 0.70)
for A in ((117.0, 18.6, g.ROAD_Z + 6.3), (112.0, 18.4, g.ROAD_Z + 5.6), (110.0, 18.0, g.ROAD_Z + 5.0)):
    Aw = w(*A)
    car = project(C, Aw, 135, w(106, 18.75, g.ROAD_Z + 0.9)); spur = project(C, Aw, 135, w(125, 26, 12))
    print(A, "car", car[:2].round(), "spur", spur[:2].round())
