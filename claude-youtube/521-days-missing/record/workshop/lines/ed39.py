def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a)); s=s.replace(a,b)
p="gfx3/shaders/lines_ring.glsl"; s=open(p).read()
r("ar+=g*Rr*Rr/(k*k+1.)/56.; } }","ar+=g*min(.04,Rr*Rr/(k*k+1.)/56.); } }"); open(p,"w").write(s)
p="gfx3/shaders/lines_panes.glsl"; s=open(p).read()
r("for(int i=0;i<72;i++){ h=map(p);","for(int i=0;i<44;i++){ h=map(p);"); open(p,"w").write(s)
p="gfx3/shots_lines.py"; s=open(p).read()
r("(.7, 5), (2.55, 8), (2.90, 4), (3.10, 8), (3.38, 4), (3.58, 8), (3.84, 4), (4.04, 8), (9, 4))","(.8, 4), (1.3, 6), (2.15, 8), (2.52, 6), (2.90, 4), (3.05, 7), (3.38, 4), (3.53, 7), (3.84, 4), (3.99, 7), (9, 4))"); open(p,"w").write(s)
