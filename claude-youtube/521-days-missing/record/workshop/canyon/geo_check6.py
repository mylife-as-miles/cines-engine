exec(open("geo_check5.py").read().split("for (s0, t0")[0])
for (s0, t0, dz, lens, A) in ((-10, -19.0, 1.7, 32, (105, 8, 9)), (-14, -26.0, 1.7, 30, (105, 8, 8)), (-16, -30.0, 1.7, 30, (105, 8, 8)), (-4, -11.5, 6.0, 30, (105, 8, 11)), (-4, -11.5, 8.0, 30, (105, 8, 10))):
    z = float(g.height(s0, t0)) + dz
    C = w(s0, t0, z); Aw = w(*A)
    print(f"cam s{s0} t{t0} z{z:.2f} lens{lens}:", strip(C, Aw, lens))
    car = project(C, Aw, lens, w(104, 18.75, 5.3)); wat = project(C, Aw, lens, w(30, 6.35, 0)); print("   car", car[:2].round(), "eddy", wat[:2].round())
