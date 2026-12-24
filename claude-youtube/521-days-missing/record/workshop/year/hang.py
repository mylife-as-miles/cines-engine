import sys; sys.path.insert(0,'$WORK/year/work/gfx3')
import shots_year as Y, gl
f=Y.make("v2-08-05",gl.GL(64,36),111/24); c=dict(zip(f.__code__.co_freevars,[x.cell_contents for x in f.__closure__]))
for t in (0,.95,1.2,1.4,1.6,1.8,2.0,2.2,2.45,4): print(t, round(float((c.get('hang') or 0)(t)),2) if 'hang' in c else list(c))
