def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
p="gfx3/shots_lines.py"; s=open(p).read()
r("((2.55, 12.0, 1.95, -.60)","((3.05, 12.6, 1.75, -.60)")
r("((1.22, 8.5, 2.05, -.85)","((1.62, 8.3, 2.45, -.85)")
open(p,"w").write(s)
