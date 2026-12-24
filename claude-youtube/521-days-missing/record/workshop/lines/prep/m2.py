p='$WORK/lines/work/gfx3/shots_monitor.py'; t=open(p).read()
def r(a,b):
    global t
    assert t.count(a)==1,(a[:70],t.count(a)); t=t.replace(a,b)
r("d, 11. * g.h / 540","d, 24. * g.h / 540")
r("s.put(s.card, time=t * .30)","s.put(s.card, time=t * .06)")
i=t.index("        s.far = np.array([("); j=t.index("        s.far = s.far[np.argsort")
t=t[:i]+"""        s.far = np.array([(-4.9, 9., .4, 2.0, 2.9, .30, .20, .10), (5.0, 10., .2, 2.2, 3.0, .62, .95, -.10), (-.2, 11., 2.0, 2.0, 1.5, .45, .55, .10),
                          (-4.6, 7., 1.3, 1.15, 1.15, 2.057, .10, .20), (-3.1, 8., -2.1, .95, .95, 2.20, .75, .16), (3.3, 7., 2.0, .95, .95, 2.343, .22, -.18), (4.9, 7., -1.2, 1.35, 1.35, 2.486, .95, -.20),
                          (-.7, 8., .9, 1.2, 1.2, 2.629, .30, .22), (2.7, 9., -2.7, .80, .80, 2.771, .60, .16)])
"""+t[j:]
r("lit = (1.12 + .10 * slow if hot else .66 + .12 * slow) if col[0] > .9 or col[1] > .9 else .22 + .26 * slow","lit = (2.2 + .25 * slow if hot else 1.45 + .25 * slow) if col[0] > .9 or col[1] > .9 else .55 + .45 * slow")
r("lit += 1.7 * math.exp(","lit += 3.0 * math.exp(")
r("lamps = sorted(((np.array(C[:3]), E) for C, H, E in q), key=lambda b: -b[1][3])[:5]","lamps = sorted(((np.array(C[:3]), (*E[:3], E[3] * .5)) for C, H, E in q), key=lambda b: -b[1][3])[:5]")
open(p,'w').write(t)
