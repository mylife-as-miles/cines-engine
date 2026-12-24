p="gfx3/shaders/lines_ring.glsl"; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)>=1,(a[:70],s.count(a)); s=s.replace(a,b)
r("tea=mix(vec3(.001,.088,.125)","tea=mix(vec3(.000,.098,.118)"); r("+vio*.35); }" if "+vio*.35); }" in s else "+vio*.35);","+vio*.35*(1.-.85*side));")
r("return (.10+3.2*m)*exp(-dot(r-o,r-o)*mix(700.,190.,m)); }","return (.10+4.0*m)*exp(-dot(r-o,r-o)*mix(1500.,420.,m)); }")
r("stars(d,30.,.80)*1.5","stars(d,30.,.84)*1.6"); r("stars(d.yzx,57.,.80)*1.1","stars(d.yzx,57.,.86)*1.1"); r("stars(d.zxy,96.,.70)*.7","stars(d.zxy,96.,.82)*.7")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("yaw[5] = math.radians(-8 + 188 * u)","yaw[5] = math.radians(-48 + 212 * u)")
r("hits = [(a + f, j, .9 if a < 2.7 else .45, SIGNAL if i == 0 else R.COL[i]) for a, i, j, f, u in talk]","hits = [(a + f, j, .9 if a < 2.7 else .30, SIGNAL if i == 0 else R.COL[i]) for a, i, j, f, u in talk[:22]]")
open(p,"w").write(s)
