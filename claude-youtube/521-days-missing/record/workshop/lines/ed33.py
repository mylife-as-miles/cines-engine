p="gfx3/shaders/lines_ring.glsl"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
r("vec3 lit=mix(C,body*1.25+back*tr*.12,dq);","vec3 lit=mix(C,mix(body*1.25+back*tr*.12,body*(.22+.95*exp(-dc*dc*16.)+.55*pow(1.-nv,2.))*vec3(.9,.8,1.)+back*tr*.35+trace(wp+n*.004,reflect(T,vec3(bk,0.)),id,.03)*tr*.55,cold),dq);")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("V, T, B, I = (.30, .05, 1.0), (.0, .62, .74),","V, T, B, I = (.30, .05, 1.0), (.0, .50, .66),")
r("        yaw = np.zeros(10)\n        for i in range(10):\n            lag","        yaw = np.zeros(10); away = np.zeros(10)\n        for i in range(10):\n            lag")
r("u = io((t - .62 - .05 * ((i * 3) % 10)) / .42, 2.4); yaw[i]","u = away[i] = io((t - .62 - .05 * ((i * 3) % 10)) / .42, 2.4); yaw[i]")
r("return dict(glow=np.minimum(gl, 1.6), talk=talk, turn=yaw","return dict(glow=np.minimum(gl * (.42 + .58 * away), 1.6), talk=talk, turn=yaw")
open(p,"w").write(s)
