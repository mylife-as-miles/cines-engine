def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
p="gfx3/shots_lines.py"; s=open(p).read()
r("s._pane((x, y, z, a), hs, (*s.TEALG, 1.0), 0.)","s._pane((x, y, z, a), hs, (*s.TEALG, 1.0 if x < 3 else .10 + .90 * ss(1.92, 2.30, t) + .8 * math.exp(-((t - 2.24) / .12) ** 2)), 0.)     # the one on the right lights up on \"different\", when her line has passed it")
open(p,"w").write(s)
