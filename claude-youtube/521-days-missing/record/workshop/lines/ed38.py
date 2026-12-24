p="gfx3/shaders/lines_panes.glsl"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
r("o=vec4(c,sat(c.r*1.6)); }","o=vec4(c,smoothstep(.16,.62,c.r)); }")
r("for(int i=0;i<40;i++){ h=map(p);","for(int i=0;i<72;i++){ h=map(p);")
r("float el=col.r>.9?.92:","float el=col.r>.9?1.12:")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("sub = moments(t, sub, (.7, 5), (2.45, 8), (9, 4)); return dict(hdr=R.frame(view, state, t, sub), finish=dict(glow=.11, exposure=1.15))",
  "sub = moments(t, sub, (.7, 5), (2.55, 8), (2.90, 4), (3.10, 8), (3.38, 4), (3.58, 8), (3.84, 4), (4.04, 8), (9, 4)); return dict(hdr=R.frame(view, state, t, sub), finish=dict(glow=.11, exposure=1.15))    # more moments only where a bubble opens")
r("else .80 + 1.6 * math.exp(-(t - t0) * 5) + .10 * math.sin((t - t0) * 6)","else (1.25 if col[0] > .9 else .80) + 1.6 * math.exp(-(t - t0) * 5) + .14 * math.sin((t - t0) * 6)")
r("(1 + .9 * math.exp(-(t - t0) * 9) * math.sin((t - t0) * 21 - 1.35) if","(1 - math.exp(-(t - t0) * 11) * math.cos((t - t0) * 17) if") if "(1 + .9 * math.exp(-(t - t0) * 9)" in s else r("1 + .9 * math.exp(-(t - t0) * 9) * math.sin((t - t0) * 21 - 1.35) if","1 - math.exp(-(t - t0) * 11) * math.cos((t - t0) * 17) if")
open(p,"w").write(s)
