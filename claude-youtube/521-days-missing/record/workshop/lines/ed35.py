p="gfx3/shots_lines.py"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
r("c = s.c; fb.use(); c.disable(moderngl.DEPTH_TEST); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE, moderngl.ZERO, moderngl.ONE_MINUS_SRC_ALPHA; c.blend_equation",
  "c = s.c; fb.use(); c.disable(moderngl.DEPTH_TEST); c.enable(moderngl.BLEND); c.blend_func = moderngl.ZERO, moderngl.ONE_MINUS_SRC_ALPHA; s.V[s.thr].render(moderngl.TRIANGLES, (j - i) * 6, first=i * 6)  # first it covers what is behind, so the orange stays deep over the teal\n            c.blend_func = moderngl.ONE, moderngl.ONE, moderngl.ZERO, moderngl.ONE; c.blend_equation")
open(p,"w").write(s)
