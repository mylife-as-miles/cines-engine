    def lit(s, t):
        """How each room is lit: the colour it has while dark and its gain; the light that spreads in it (from u, v, how far it has come, how bright before)."""
        on = cl((t - 3.02) / .40); gC = 1. + .22 * ss(3.02, 3.12, t) * math.exp(-max(0, t - 3.12) * 4.)
        return dict(tint=np.array([(.62, .72, 1.25, 1.), (1., 1., 1., 1.), (.30, .62, 1.55, gC)]), wave=np.array([(.436, .42, 1.7 * out(cl((t - .26) / .34), 2.), .42), (.5, .5, 9., 1.), (0, 0, 1.8 * out(on, 2.), .012 + .15 * ss(2.30, 2.75, t))]))

    RAD = .0095

    def power(s, t): return 1. + .18 * ss(3.0, 3.3, t)

    def light(s, t, L1, L2, k):
        """How far the light has run on each line, how bright its tip is, and the one surge that carries the pictures off."""
        h1 = L1 * float(s.h1(t)); a = [k[6] + .06, k[7] + .06, k[8] + .06, L2 + .03]; h2 = -1.
        for t0, d, x, y in ((s.FL[0], .34, 0., a[0]), (s.FL[1], .30, a[0], a[1]), (s.FL[2], .32, a[1], a[2]), (1.72, .30, a[2], a[3])):
            if t > t0: h2 = mixf(x, y, out((t - t0) / d, 2.2))
        if t > s.GO: h2 = L2 + .03
        fly = ss(2.02, 2.24, t) * (1 - ss(2.96, 3.16, t)); return h1, h2, 1.25 * (1 - ss(.42, .62, t)), .45 + 1.1 * fly - .20 * ss(3.1, 3.6, t), (mixf(-.6, L2 + .6, io((t - 1.96) / .36, 2.)), ss(1.96, 2.02, t) * (1 - ss(2.26, 2.36, t)))

    def focus(s, t, cam):
        """What the lens is sharp on, and how open it is: the rooms, the prints, and with "investigators" the people at the table."""
        g = s.g; p = s.print_(1, max(t, 1.4))[0]; dist = lambda q: max(.4, float((q - cam.eye) @ cam.f)); room = dist(s.pane(1, 0.)[0]) + .9; crew = dist(s.world(2, s.inside(2, (0, .1, 1.1)), t)); u, v = ss(.75, 1.25, t), ss(3.04, 3.46, t); near = dist(p)
        z = 1 / mixf(mixf(1 / room, 1 / near, u), 1 / crew, v); return z, float(s.ap(t))
