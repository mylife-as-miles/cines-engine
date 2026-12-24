p="gfx3/shots_lines.py"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
r("moderngl.ZERO, moderngl.ONE_MINUS_SRC_ALPHA; s.V[s.thr].render(moderngl.TRIANGLES, (j - i) * 6, first=i * 6); c.disable(moderngl.BLEND)","moderngl.ZERO, moderngl.ONE_MINUS_SRC_ALPHA; c.blend_equation = moderngl.MAX, moderngl.FUNC_ADD; s.V[s.thr].render(moderngl.TRIANGLES, (j - i) * 6, first=i * 6); c.blend_equation = moderngl.FUNC_ADD; c.disable(moderngl.BLEND)")
r("moderngl.ZERO, moderngl.ONE; s.V[s.thr].render(moderngl.TRIANGLES, s.iY * 6); c.disable(moderngl.BLEND)","moderngl.ZERO, moderngl.ONE; c.blend_equation = moderngl.MAX, moderngl.FUNC_ADD; s.V[s.thr].render(moderngl.TRIANGLES, s.iY * 6); c.blend_equation = moderngl.FUNC_ADD; c.disable(moderngl.BLEND)")
open(p,"w").write(s)
