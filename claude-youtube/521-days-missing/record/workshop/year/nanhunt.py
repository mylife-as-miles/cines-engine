import sys; sys.path.insert(0,'/home/user/cines-engine/claude-youtube/521-days-missing/gfx3')
import numpy as np, gl, shots_year as Y
g=gl.GL(1920,1080); f=Y.make("v2-04-03",g,124/24); hit=[]
def rd(): return np.frombuffer(g.one.read(components=4,dtype="f4"),np.float32).reshape(1080,1920,4)[::-1]
def frame(draw,t,sub):
    for i in range(sub):
        j=((gl.halton(i+1,2)-.5)*2/1920,(gl.halton(i+1,3)-.5)*2/1080); tt=t+((i+.5)/sub-.5)*.5/24
        g.one.use(); draw(g.one,tt,j); m=~np.isfinite(rd()).all(-1)
        if m.any(): hit.append((i,tt,j)); print("moment",i,"pixels",np.argwhere(m)[:4].tolist(),rd()[tuple(np.argwhere(m)[0])],flush=True); g.D=draw
    return np.zeros((8,8,3))
def one(draw,t,sub):
    i=15; j=((gl.halton(i+1,2)-.5)*2/1920,(gl.halton(i+1,3)-.5)*2/1080); tt=t+((i+.5)/20-.5)*.5/24
    class Off:
        def render(s,*a,**k): pass
    V=f.Y.v
    def go(l):
        for _ in range(15): pass
        g.one.use(); draw(g.one,tt,j); m=~np.isfinite(rd()).all(-1); print(l,int(m.sum()),flush=True)
    # the counter inside draw starts at 0: step it to the same sun jitter
    c=draw.__closure__; k=[x for x in c if isinstance(x.cell_contents,list) and len(x.cell_contents)==1 and isinstance(x.cell_contents[0],int)][0].cell_contents
    for n in (None,):
        k[0]=15; o=V.get(n)
        if n: V[n]=Off()
        go(n or "all")
        if n: V[n]=o
    W=f.Y.words
    pass
    return np.zeros((8,8,3))
g.frame=one; f(23/24,4)
