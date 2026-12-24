exec(open("geo_check5.py").read().split("for (s0, t0")[0])
gz = float(g.height(-4.0, -11.5)); C = w(-4.0, -11.5, gz + 8.5); A = w(105.0, 8.0, 10.0)
for (s, t, h) in ((6, -16, 17), (10, -18, 18), (4, -15, 15), (14, -20, 19), (2, -14.5, 14)):
    z = float(g.height(s, t)); b = project(C, A, 30, w(s, t, z)); tp = project(C, A, 30, w(s, t, z + h)); 
    r = project(C, A, 30, w(s, t + 0.2*h*0.6, z + 0.3*h))
    print(s, t, "z", round(z,1), "base", b[:2].round(), "top", tp[:2].round(), "dist", round(b[2],1), "crown half-width px", round(abs(r[0]-b[0])))
