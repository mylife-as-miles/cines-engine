def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
p="gfx3/shaders/lines_ring.glsl"; s=open(p).read()
r("vec3(.0003,.0004,.0026)+","vec3(.0003,.0004,.0026)*(1.-.62*cold)+")
r("lc=lm*1.05; C*=lc","lc=lm*mix(1.05,.60+.30*sat(col.g*1.6),cold); C*=lc")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("V, T, B, I = (.30, .05, 1.0), (.0, .50, .66), (.03, .16, 1.0), (.38, .05, 1.0)","V, T, B, I = (.32, .06, 1.0), (.0, .60, .74), (.03, .20, 1.0), (.40, .06, 1.0)")
open(p,"w").write(s)
