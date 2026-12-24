def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
p="gfx3/shaders/lines_panes.glsl"; s=open(p).read()
# her line in the glass is a soft warm light, never a drawn curve
r("glint(wp+N*.01,R,.012)*1.6;","glint(wp+N*.01,R,kindB>.5?.030:.150)*(kindB>.5?1.3:.62);")
open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("((1.62, 8.3, 2.45, -.85)","((1.86, 8.3, 2.78, -.85)")
open(p,"w").write(s)
